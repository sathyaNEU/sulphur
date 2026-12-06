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
def fit_delays(w, drv_cell="driver_dev", mu_cell="site_clerks", tail="mean", rows=None):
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
    if mu_cell == "site":
        gm, ngm = w["brn"], J
    else:
        gm, ngm = w["brn"] * 2 + (w["clerks"] - 1), 2 * J
    neg = use & (D < 0)
    mu_g, cnt = rate(-D[neg], gm[neg], ngm)
    st_g = w["st"] * 2 + (w["clerks"] - 1)
    mu_s, _ = rate(-D[neg], st_g[neg], 4)
    thin = (cnt < 25) | ~np.isfinite(mu_g)
    if mu_cell == "site_shrunk":
        wgt = cnt / (cnt + 60.0)
        back = mu_s[(np.arange(ngm) // 2 >= JD).astype(int) * 2 + np.arange(ngm) % 2]
        mu_g = 1.0 / (wgt / np.where(thin, back, mu_g) + (1 - wgt) / back)
    mu = np.where(thin[gm], mu_s[st_g], mu_g[gm])
    # the driver's rate and the share confirmed at once
    if drv_cell == "driver":
        gd, ngd = w["drv"], C * NDRV
    elif drv_cell == "carrier_dev":
        gd, ngd = car * 2 + w["new"], 2 * C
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
    thin_d = (cp < 12) | (ca < 40) | ~np.isfinite(lam_d)
    lam = np.where(thin_d[gd], lam_c[gc], lam_d[gd])
    pi = np.where(thin_d[gd], pi_c[gc], pi_d[gd])
    return lam, pi, mu


def kernels(rho, a, h, KE):
    """Mass of the residual (the earlier stamp less the arrival) on each cell difference, per class."""
    ke = np.arange(KE + 1)
    lo = np.maximum(ke * h - h / 2.0, 0.0)
    hi = ke * h + h / 2.0
    kv = (1 - a)[:, None] * (np.exp(-rho[:, None] * lo[None]) - np.exp(-rho[:, None] * hi[None]))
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


def deconvolve(o, rho, a, wt, h=2.0, iters=45, flat=False, sub=None):
    """The lateness distribution of one carrier and lane type from the earlier stamp, by expectation-maximisation
    on a grid of h minutes. Returns the on-time share, the late share of carriage, and the model's own prediction of
    the share of rows whose earlier stamp falls after the slot (all rows and each subset in sub) beside the observed."""
    kmin, kmax, KE = -int(260 / h), int(420 / h), int(160 / h)
    G = kmax - kmin + 1
    ko = np.clip(np.ceil(o / h).astype(int), kmin, kmax) - kmin
    cls, ncl, rm, am = classes(rho, a)
    kv = kernels(rm, am, h, KE)
    nn = np.zeros((ncl, G)); nw = np.zeros((ncl, G))
    np.add.at(nn, (cls, ko), 1.0)
    np.add.at(nw, (cls, ko), wt)
    kk = np.arange(G)[:, None] - np.arange(KE + 1)[None, :]
    ok = kk >= 0
    kkc = np.where(ok, kk, 0)
    g = np.full(G, 1.0 / G)
    zero = -kmin                              # cells at or below this index are on time
    for it in range(1 if flat else iters):
        gn = np.zeros(G)
        for c in range(ncl):
            if nn[c].sum() == 0:
                continue
            jt = g[kkc] * kv[c][None, :] * ok
            s = jt.sum(1, keepdims=True)
            r = jt / np.where(s > 0, s, 1.0)
            gn += np.bincount(kkc.ravel(), weights=(nn[c][:, None] * r).ravel(), minlength=G)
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
    for c in range(ncl):
        pm[c] = (g * np.where(need < 0, 1.0, 1.0 - cdf_e[c][np.maximum(need, 0)])).sum()
    return 1.0 - laten / nn.sum(), latec / nw.sum(), pm[cls]


def s1_golden(w, drv_cell="driver_dev", mu_cell="site_clerks", tail="mean", h=2.0, rows=None, flat=False, want_check=False, scale=1.0):
    lam, pi, mu = fit_delays(w, drv_cell, mu_cell, tail, rows)
    lam, mu = lam * scale, mu * scale          # scale moves both fitted delay rates together (the forcing table only)
    D = w["oP"] - w["oR"]
    o = np.minimum(w["oP"], w["oR"])
    rho = lam + mu
    a = np.where(D < 0, pi / (pi + (1 - pi) * lam / rho), 0.0)
    ont = np.zeros((C, 2)); late = np.zeros((C, 2))
    pred = np.zeros(w["n"])
    for c in range(C):
        for t in (0, 1):
            m = (w["car"] == c) & (w["st"] == t)
            ont[c, t], late[c, t], pred[m] = deconvolve(o[m], rho[m], a[m], w["charge"][m], h=h, flat=flat)
    return ont, late, (check_stat(w, pred) if want_check else None)


def check_stat(w, pred):
    """Three statistics of the two-stamp rows that no arrival time enters, as a model of arrival and stamps predicts
    them and as the record holds them, in points: the share of rows whose earlier stamp is after the slot end; that
    share's gap between one-clerk and two-clerk days at the same branch; and its gap between a driver's old and new
    handheld. pred is the model's probability, row by row, that the earlier stamp is after the slot end."""
    obs = (np.minimum(w["oP"], w["oR"]) > 0).astype(float)
    out = {"level": (100 * pred.mean(), 100 * obs.mean())}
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


def two_way_shift(w):
    """The rigorous standard route: the gap regressed on driver and desk effects, the promptest tenth of each set to
    zero, each stamp moved back by its effect, the two averaged."""
    D = w["oP"] - w["oR"]
    gd, gj = w["drv"] * 2 + w["new"], w["brn"] * 2 + (w["clerks"] - 1)
    al = np.zeros(2 * C * NDRV); be = np.zeros(2 * J)
    for _ in range(25):
        al, ca = gmean(D + be[gj], gd, len(al))
        be, cb = gmean(al[gd] - D, gj, len(be))
    shift = min(np.quantile(al[ca > 0], 0.10), np.quantile(be[cb > 0], 0.10))
    al = np.maximum(al - shift, 0.0); be = np.maximum(be - shift, 0.0)
    return al[gd], be[gj]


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
def s2_golden(w, controls="SK", weight=False, drop_first=False, trim=False, diff=False, level="bc", primary_only=False, mask=None):
    """The delivery coefficient of the count losses at the by-exception branches, by carrier: within each branch and
    category the loss, and each carrier's deliveries, are taken net of what moves with sales and stock there, and
    the pooled remainder is regressed. mask runs the same estimator on another set of branches."""
    ex = w["ex"] if mask is None else mask
    S, K, Y = w["S"][ex], w["K"][ex], w["Y"][ex].astype(float)
    Uc = np.moveaxis(w["Uc"][:, ex], 0, -1)            # (Jx, cat, win, C)
    if primary_only:
        keep = (w["second"][ex] < 0)
        S, K, Y, Uc = S[keep], K[keep], Y[keep], Uc[keep]
    if drop_first:
        S, K, Y, Uc = S[..., 1:], K[..., 1:], Y[..., 1:], Uc[..., 1:, :]
    if diff:
        S, K, Y, Uc = np.diff(S, axis=-1), np.diff(K, axis=-1), np.diff(Y, axis=-1), np.diff(Uc, axis=-2)
    if level == "b":                                   # one set of slopes per branch, categories stacked
        sh = S.shape
        S = S.reshape(sh[0], 1, -1); K = K.reshape(sh[0], 1, -1); Y = Y.reshape(sh[0], 1, -1)
        Uc = Uc.reshape(sh[0], 1, sh[1] * sh[2], C)
        cat = np.tile(np.repeat(np.arange(sh[1]), sh[2]), (sh[0], 1)).reshape(sh[0], 1, -1)
    nw = S.shape[-1]
    cols = [np.ones_like(S)] if not diff else []
    cols.append(S)
    if "K" in controls:
        cols.append(K)
    if level == "b":
        for k in range(1, NCAT):
            cols.append((cat == k).astype(float))
    Z = np.stack(cols, -1)                             # (.., win, p)
    wgt = 1.0 / np.sqrt(np.maximum(np.abs(S), 1.0)) if weight else np.ones_like(S)
    Zw = Z * wgt[..., None]
    ZtZ = np.einsum("...wp,...wq->...pq", Zw, Zw)
    inv = np.linalg.pinv(ZtZ)

    def resid(v):
        vw = v * wgt
        b = np.einsum("...pq,...wq,...w->...p", inv, Zw, vw)
        return vw - np.einsum("...wp,...p->...w", Zw, b)

    ry = resid(Y).ravel()
    ru = np.stack([resid(Uc[..., c]).ravel() for c in range(C)], 1)
    if trim:
        cap = np.quantile(np.abs(ry), 0.99)
        k2 = np.abs(ry) <= cap
        ry, ru = ry[k2], ru[k2]
    beta, *_ = np.linalg.lstsq(ru, ry, rcond=None)
    return beta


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
    # ---- the golden and its battery: fourteen rebuilds of each estimator's conventions, paired in order
    v1 = [dict(), dict(drv_cell="driver"), dict(drv_cell="carrier_dev"), dict(mu_cell="site"), dict(mu_cell="site_shrunk"),
          dict(tail="median"), dict(tail="trim"), dict(h=3.0), dict(rows=(w["day"] % 2 == 0)), dict(rows=(w["day"] % 2 == 1)),
          dict(drv_cell="driver", tail="trim"), dict(mu_cell="site_shrunk", tail="median"), dict(h=3.0, tail="trim"),
          dict(drv_cell="driver", mu_cell="site_shrunk")]
    v2 = [dict(), dict(weight=True, drop_first=True), dict(weight=True), dict(drop_first=True), dict(trim=True), dict(diff=True),
          dict(level="b"), dict(primary_only=True), dict(weight=True, trim=True), dict(level="b", trim=True),
          dict(level="b", weight=True), dict(diff=True, trim=True), dict(primary_only=True, weight=True),
          dict(drop_first=True, trim=True)]
    s1 = [s1_golden(w, want_check=(i == 0), **v) for i, v in enumerate(v1)]
    s2 = [s2_golden(w, **v) for v in v2]
    # two more rebuilds of the second estimator: the heavy-against-light contrast less its own reading at the counting
    # branches, where every transit loss is booked at the door and the contrast should read nothing
    for cut in (1.25, 1.5):
        s2.append(wald(w, cut, ex) - wald(w, cut, ~ex))
    s1 = s1 + [s1[0], s1[3]]
    r2 = s2_routes(w)
    r2["waldcal"] = s2[-2]
    g_ld = r2["door"]
    fit = fit_delays(w)
    r1, (al, be) = s1_routes(w, fit)
    f_ont, f_late, f_chk = s1_golden(w, flat=True, want_check=True)
    r1["flat"] = (f_ont, f_late)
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
    fam = [figures_for(s1[i][0], s1[i][1], s2[i], g_ld, W26, W27, N) for i in range(len(s2))]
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
    }
    sides = {"S1": {"over": F("generous", "gold"), "under": lat["S1"]}, "S2": {"over": F("gold", "all_loss"), "under": lat["S2"]}}
    ofs = {"S1": F("meanres", "gold"), "S2": F("gold", "excess")}

    # ---- the falsification check: three statistics of the two-stamp rows, each model's own prediction against the record
    def miss(chk):
        return sum(abs(p - o) for p, o in chk.values())

    g_chk = s1[0][2]
    om = np.minimum(w["oP"], w["oR"])
    rivals = {}
    for k, x in (("carrier stamp is the arrival", w["oP"]), ("desk stamp is the arrival", w["oR"]), ("earlier stamp is the arrival", om)):
        rivals[k] = miss(check_stat(w, np.full(w["n"], float((x > 0).mean()))))
    that = 0.5 * ((w["oP"] - al) + (w["oR"] - be))
    rivals["gap regressed on driver and desk, stamps shifted"] = miss(check_stat(w, ((that + np.minimum(al, be)) > 0).astype(float)))
    rivals["delay model applied row by row"] = miss(f_chk)
    fals = {"check": "total miss in points over three statistics of the two-stamp rows that no arrival time enters: the share of "
                     "rows whose earlier stamp is after the slot end, that share's gap between one-clerk and two-clerk days at "
                     "the same branch, and its gap between the same driver's old and new handheld, each as the estimator's own "
                     "model of arrival and stamps predicts it",
            "observes_target": False, "truth": 0.0, "golden": miss(g_chk), "rivals": rivals}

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
    for i, f in enumerate(fam):
        line("  rebuild %2d" % (i + 1), f)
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
    print("check, predicted and observed (points): golden %s" % "; ".join("%s %.3f against %.3f" % (k, p_, o_) for k, (p_, o_) in g_chk.items()))
    print("check misses: golden %.3f; %s" % (fals["golden"], "; ".join("%s %.3f" % kv for kv in rivals.items())))
    pl = {"golden": s2_golden(w, mask=~ex), "no stock term": s2_golden(w, controls="S", mask=~ex), "heavy against light": wald(w, 1.25, ~ex),
          "pooled": pooled(w, ~ex)}
    print("counting branches, delivery coefficient per 1,000 (true value nil), mean absolute over carriers: " +
          "; ".join("%s %.2f" % (k, 1000 * np.abs(v).mean()) for k, v in pl.items()))
    print("stock term at the counting branches: %.2f per 1,000 units held, t %.1f" % stock_term(w))
    # ---- forcing: each fitted input moved by its spread across the rebuilds, and by a fifth, with the call under each
    lam0, _, mu0 = fit
    dev = 0.0
    for v in v1:
        fv = fit_delays(w, **{k: x for k, x in v.items() if k in ("drv_cell", "mu_cell", "tail", "rows")})
        dev = max(dev, abs((1.0 / fv[0]).mean() / (1.0 / lam0).mean() - 1.0), abs((1.0 / fv[2]).mean() / (1.0 / mu0).mean() - 1.0))
    print("mean fitted delays across the rebuilds: within %.1f per cent of the golden's" % (100 * dev))

    def klass(f):
        return tuple(int(sum(f[m] >= x for x in LINES)) for m in NAMES)

    for tag, sc in (("delay rates down by their spread", 1 - dev), ("delay rates up by their spread", 1 + dev),
                    ("delay rates down a fifth", 0.8), ("delay rates up a fifth", 1.2)):
        o_, l_, _ = s1_golden(w, scale=sc)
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
    print("on-time share at the gate across the rebuilds, K1 to K6: low %s high %s" % (
        np.min([otc(x[0]) for x in s1], axis=0).round(2).tolist(), np.max([otc(x[0]) for x in s1], axis=0).round(2).tolist()))
    print("by-exception loss per 1,000 across the rebuilds, K1 to K6: low %s high %s" % (
        (1000 * np.min(s2, axis=0)).round(2).tolist(), (1000 * np.max(s2, axis=0)).round(2).tolist()))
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
    for k in sorted(priced):
        right, hs, v4, landed = price(priced[k])
        print("priced %-32s call %-5s house %5.1f  v4-ECF %5.1f  lands %s" % (k, "right" if right else "wrong", hs, v4, ", ".join(landed) or "none"))
    line("partial: no stock term", F("gold", "sales_only"))
    print("%-34s %s" % ("partial: no stock term", "  ".join("%9.3f" % F("gold", "sales_only")[i] for i in FIG_IDS)))
    return spec


if __name__ == "__main__":
    sys.exit(corelib.run(main()))
