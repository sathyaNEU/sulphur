#!/usr/bin/env python3
"""task31 core: work hubs in seven commuter towns, sized for the first operating year.

Arithmetic on this world's own arrays (standard library and numpy, seeded). Nothing here reads the prompt.

The world. A regional assembly funds work hubs in commuter towns. Its guidance sizes a hub at RHO desks per
eligible commuter working away from the workplace on an average weekday of the first operating year, and funds it
at LINE desks or more. An eligible commuter is a person in employment who lives in the hub's 15-minute catchment
in the operating year, whose workplace is 40 km or more away and who attends it on one to four days of a typical
week, so a commuter with k office days counts (5 - k) / 5. No record holds that count. A mobile operator's
commuting product (four quarterly editions, each its own eight weeks) is the nearest record, and two things about
how it came to hold what it holds decide the answer:

  S1 (what)  devices are counted by days seen at a regular daytime anchor over eight weeks, and labelled only at
             eight days or more. A day at the anchor is seen with a chance under one that differs by site, so a
             one-day commuter is labelled only when all eight days are seen, and everyone else sits a band or two
             below the days worked (at the weakest sites a five-day worker reads as a four-day one). Golden: a
             truncated binomial mixture fitted jointly with each site's chance of being seen, then carried to each
             district by site type.
  S2 (unit)  the product stops at the district and a catchment is part of one or two. Long-distance commuters sit
             in the new estates and by the junctions. Golden: per-address intensities by address class fitted
             across the outer districts with a distance term, used to place the district's commuters in the
             catchment and to weight the homes not yet occupied.

Each district draws from its own random stream, so one town's size never moves another town's records.
"""
import os
import sys

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")

import math

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = 31071
RHO = 0.04            # desks per eligible commuter away from the workplace on an average weekday (guidance)
LINE = 30.0           # funding floor, desks (guidance)
WEEKS = 8             # the product's window, weeks
EDITIONS = 4          # quarterly editions of the product in the year before, each its own eight weeks
THRESH = 8            # days seen at the anchor for the commuter label
NB = 8                # bands of days seen: 8-11, 12-15, ..., 32-35, 36-40
KS = np.arange(1, 6)  # office days in a typical week
AWAY = (5.0 - KS) / 5.0
TYPES = ("core", "park", "tech")
N_ANCHOR = {"core": 14, "park": 14, "tech": 12}
P_DET = {"core": 0.955, "park": 0.82, "tech": 0.905, "town": 0.885}
P_JIT = 0.012
BASE_FAR = {"core": (0.14, 0.27, 0.30, 0.11, 0.18), "park": (0.20, 0.24, 0.20, 0.10, 0.26),
            "tech": (0.07, 0.25, 0.34, 0.14, 0.20)}
BASE_NEAR = {"core": (0.02, 0.08, 0.31, 0.20, 0.39), "park": (0.02, 0.06, 0.17, 0.15, 0.60),
             "tech": (0.02, 0.12, 0.32, 0.16, 0.38)}
BASE_TOWN = (0.01, 0.03, 0.06, 0.06, 0.84)
GAMMA_D = 0.30        # how far the office-day mix leans to fewer days per 20 km beyond 45 km
TILT_SD = 0.45        # anchor-to-anchor lean in the office-day mix
BETA = np.array([0.42, 0.20, 0.065])   # long-distance commuters per address: new estate, junction, other
H_SCALE = 90.0        # km over which long-distance commuting per address falls by 1/e
U_SD = 0.14           # district-level clustering of long-distance commuting (lognormal sd)
LOCAL_RATE = 0.90
NEAR_RATE = 0.85
N_SUBURB = 14
N_OUTER_OTHER = 48

# The seven candidate towns: distance of the host district from the city (km); where its long-distance commuters
# work (core, park, tech shares); addresses by class (new estate, junction, other) inside and outside the
# catchment; homes to be occupied by the operating year and not occupied in the product's window (inside,
# outside); a slice of a neighbouring district inside the catchment (addresses by class); a size multiplier.
HOSTS = [
    dict(name="Dunaveel", D=88.0, dest=(0.05, 0.90, 0.05), a_in=(900, 1500, 3800), a_out=(940, 1700, 5640),
         new=(150, 36), nb=(0, 290, 520), scale=2.02),
    dict(name="Rathmulkeen", D=80.0, dest=(0.85, 0.08, 0.07), a_in=(1200, 800, 3000), a_out=(300, 1400, 6500),
         new=(60, 20), nb=None, scale=1.56),
    dict(name="Clonarra", D=50.0, dest=(0.80, 0.10, 0.10), a_in=(390, 1180, 6900), a_out=(2350, 2600, 4900),
         new=(30, 330), nb=None, scale=2.22),
    dict(name="Tullynure", D=96.0, dest=(0.22, 0.20, 0.58), a_in=(1150, 1500, 4200), a_out=(250, 1400, 7800),
         new=(60, 30), nb=(0, 300, 700), scale=1.06),
    dict(name="Ballyskerry", D=52.0, dest=(0.66, 0.24, 0.10), a_in=(2650, 3050, 5450), a_out=(1000, 2350, 7000),
         new=(300, 80), nb=(230, 470, 620), scale=2.075),
    dict(name="Carrigmoy", D=74.0, dest=(0.58, 0.22, 0.20), a_in=(900, 1300, 3000), a_out=(600, 1500, 7000),
         new=(40, 60), nb=None, scale=1.30),
    dict(name="Kilteeran", D=66.0, dest=(0.62, 0.28, 0.10), a_in=(3100, 3400, 6600), a_out=(1000, 2500, 8800),
         new=(320, 80), nb=None, scale=1.94),
]
MEMBERS = [h["name"] for h in HOSTS]
OPENS = {"S1": "Dunaveel", "S2": "Clonarra"}


# ------------------------------------------------------------------ the world
def band_matrix(p):
    """M[b, k-1]: chance that a worker with k office days a week is labelled and lands in band b."""
    M = np.zeros((NB, 5))
    for k in KS:
        n = WEEKS * k
        for j in range(THRESH, n + 1):
            pm = math.comb(n, j) * p ** j * (1.0 - p) ** (n - j)
            M[min((j - THRESH) // 4, NB - 1), k - 1] += pm
    return M


def kmix(base, D=None, tilt=0.0):
    b = np.asarray(base, float)
    lean = tilt + (GAMMA_D * (D - 45.0) / 20.0 if D is not None else 0.0)
    v = b * np.exp(-lean * (KS - 3.0))
    return v / v.sum()


def build_world(seed=SEED):
    rng = np.random.default_rng(seed)
    a_cls = [c for c in TYPES for _ in range(N_ANCHOR[c])]
    n_metro = len(a_cls)
    n_outer = len(HOSTS) + N_OUTER_OTHER
    a_cls = np.array(a_cls + ["town"] * n_outer)
    nA = len(a_cls)
    p_det = np.clip(np.array([P_DET[c] for c in a_cls]) + rng.normal(0, P_JIT, nA), 0.70, 0.985)
    tilt = rng.normal(0, TILT_SD, nA)
    a_mass = rng.uniform(0.6, 1.4, nA)

    nZ = N_SUBURB + n_outer
    D = np.concatenate([rng.uniform(10, 33, N_SUBURB), [h["D"] for h in HOSTS], rng.uniform(46, 100, N_OUTER_OTHER)])
    outer = np.arange(nZ) >= N_SUBURB
    s_share = np.round(rng.uniform(0.38, 0.50, nZ), 3)   # the operator's subscriber share, as its table files it
    u = np.exp(rng.normal(0, U_SD, nZ))
    dest = np.zeros((nZ, 3))
    for z in range(nZ):
        if z < N_SUBURB:
            dest[z] = rng.dirichlet(np.array([0.45, 0.33, 0.22]) * 30)
        elif z < N_SUBURB + len(HOSTS):
            dest[z] = HOSTS[z - N_SUBURB]["dest"]
        else:
            dest[z] = rng.dirichlet(np.array([0.50, 0.30, 0.20]) * 9)
    share = np.zeros((nZ, n_metro))
    for ci, c in enumerate(TYPES):
        idx = np.where(a_cls[:n_metro] == c)[0]
        for z in range(nZ):
            wts = a_mass[idx] * np.exp(rng.normal(0, 0.30, len(idx)))
            share[z, idx] = dest[z, ci] * wts / wts.sum()

    # address blocks: (district, class, addresses, member whose catchment holds it or -1, occupied in the window)
    blocks = []
    for z in range(N_SUBURB):
        blocks.append((z, 2, float(rng.integers(30000, 55000)), -1, True))
    nb_zone = {}
    zi = N_SUBURB + len(HOSTS)
    for m, h in enumerate(HOSTS):
        z = N_SUBURB + m
        sc = h["scale"]
        for c in range(3):
            blocks.append((z, c, round(sc * h["a_in"][c]), m, True))
            blocks.append((z, c, round(sc * h["a_out"][c]), -1, True))
        blocks.append((z, 0, round(sc * h["new"][0]), m, False))
        blocks.append((z, 0, round(sc * h["new"][1]), -1, False))
        if h["nb"] is not None:
            nb_zone[m] = zi
            zi += 1
    for z in range(N_SUBURB + len(HOSTS), nZ):
        tot = float(rng.integers(8000, 26000))
        fn, fj = rng.uniform(0.02, 0.30), rng.uniform(0.06, 0.28)
        cls_addr = [tot * fn, tot * fj, tot * (1 - fn - fj)]
        owner = [m for m, zz in nb_zone.items() if zz == z]
        for c in range(3):
            inside = float(round(HOSTS[owner[0]]["scale"] * HOSTS[owner[0]]["nb"][c])) if owner else 0.0
            if inside:
                blocks.append((z, c, inside, owner[0], True))
            blocks.append((z, c, max(round(cls_addr[c]) - inside, 200.0), -1, True))
        blocks.append((z, 0, float(rng.integers(20, 400)), -1, False))
    bz = np.array([b[0] for b in blocks])
    bc = np.array([b[1] for b in blocks])
    ba = np.array([float(b[2]) for b in blocks])
    bm = np.array([b[3] for b in blocks])
    bo = np.array([b[4] for b in blocks])
    occ_addr = np.array([ba[(bz == z) & bo].sum() for z in range(nZ)])

    # people in employment, by block, city anchor and office days
    kfar = np.zeros((nZ, n_metro, 5))
    knear = np.zeros((n_metro, 5))
    for a in range(n_metro):
        c = a_cls[a]
        knear[a] = kmix(BASE_NEAR[c], None, tilt[a])
        for z in range(nZ):
            kfar[z, a] = kmix(BASE_FAR[c], D[z], tilt[a])
    # every district draws from its own stream, so one town's size never moves another's records
    zr = [np.random.default_rng([seed, 1, z]) for z in range(nZ)]
    work = np.zeros((len(blocks), n_metro, 5))
    for b in range(len(blocks)):
        z = bz[b]
        if outer[z]:
            mean = ba[b] * BETA[bc[b]] * math.exp(-(D[z] - 45.0) / H_SCALE) * u[z]
            work[b] = zr[z].poisson(mean * share[z][:, None] * kfar[z])
        else:
            work[b] = zr[z].poisson(ba[b] * NEAR_RATE * share[z][:, None] * knear)
    local = np.zeros((nZ, 5))
    for z in range(nZ):
        if outer[z]:
            local[z] = zr[z].poisson(occ_addr[z] * LOCAL_RATE * kmix(BASE_TOWN, None, tilt[n_metro + z - N_SUBURB]))

    # the operator's devices: occupied blocks only; every worker a subscriber with the district's share
    wz = np.zeros((nZ, nA, 5))
    for b in range(len(blocks)):
        if bo[b]:
            wz[bz[b], :n_metro] += work[b]
    for z in range(nZ):
        if outer[z]:
            wz[z, n_metro + z - N_SUBURB] += local[z]
    dev_ed = np.zeros((EDITIONS, nZ, nA, NB), dtype=np.int64)   # the product: devices by edition, district, site, band
    kk = np.arange(1, 6)
    for z in range(nZ):
        dev = zr[z].binomial(wz[z].astype(np.int64), s_share[z])          # the operator's subscribers
        ai_, ki_ = np.nonzero(dev)
        cnt = dev[ai_, ki_]
        da = np.repeat(ai_, cnt)
        dk = np.repeat(kk[ki_], cnt)
        for e in range(EDITIONS):
            days = zr[z].binomial(WEEKS * dk, p_det[da])
            lab = days >= THRESH
            band = np.minimum((days - THRESH) // 4, NB - 1)
            np.add.at(dev_ed[e, z], (da[lab], band[lab]), 1)
    # persons by home district, work anchor and band: each edition's devices over the district's subscriber share,
    # the four editions averaged (what every route reads)
    T1 = dev_ed.sum(axis=0) / (EDITIONS * s_share[:, None, None])

    host_z = {m: N_SUBURB + m for m in range(len(HOSTS))}
    # Df: the district's road distance from the city as the district reference files it (one decimal); the
    # estimators read Df, the world's process runs on D
    W = dict(a_cls=a_cls, n_metro=n_metro, nA=nA, nZ=nZ, D=D, Df=np.round(D, 1), outer=outer, p_det=p_det, bz=bz, bc=bc, ba=ba, bm=bm,
             bo=bo, work=work, T1=T1, dev_ed=dev_ed, s_share=s_share, nb_zone=nb_zone, wz=wz,
             s_mean=float(s_share.mean()), host_z=host_z)
    W["units"] = {"type": [[a for a in range(n_metro) if a_cls[a] == c] for c in TYPES],
                  "all": [list(range(n_metro))]}
    # truth: desks in the operating year, every home in the catchment occupied
    W["truth"] = {name: RHO * float(sum((work[b] * AWAY[None, :]).sum() for b in np.where(bm == m)[0]))
                  for m, name in enumerate(MEMBERS)}
    zA = host_z[MEMBERS.index(OPENS["S1"])]
    mC = MEMBERS.index(OPENS["S2"])
    zC = host_z[mC]
    W["zA"], W["zC"], W["mC"] = zA, zC, mC
    W["truth_now"] = {name: RHO * float(sum((work[b] * AWAY[None, :]).sum() for b in np.where((bm == m) & bo)[0]))
                      for m, name in enumerate(MEMBERS)}
    W["truth_C1"] = float(sum(work[b, :, 0].sum() for b in np.where((bz == zA) & bo)[0]))
    num = sum(work[b, :, :4].sum() for b in np.where((bm == mC) & (bz == zC) & bo)[0])
    den = sum(work[b, :, :4].sum() for b in np.where((bz == zC) & bo)[0])
    W["truth_C2"] = float(num / den)
    return W


# ------------------------------------------------------------------ S1: the office-day mixture behind the bands
def em(B, M, iters=300, init=None):
    """Poisson maximum likelihood for N >= 0 in B ~ N M', rows of B at once (M one matrix or one per row)."""
    B = np.atleast_2d(B)
    N = np.tile(B.sum(axis=1, keepdims=True) / 5.0, (1, 5)) + 1e-9 if init is None else np.array(init, float) + 1e-9
    if M.ndim == 2:
        cs = M.sum(axis=0)
        for _ in range(iters):
            pred = N @ M.T
            ratio = np.divide(B, pred, out=np.zeros_like(B), where=pred > 0)
            N = N * (ratio @ M) / cs
    else:
        cs = M.sum(axis=1)
        for _ in range(iters):
            pred = np.einsum("zbk,zk->zb", M, N)
            ratio = np.divide(B, pred, out=np.zeros_like(B), where=pred > 0)
            N = N * np.einsum("zb,zbk->zk", ratio, M) / np.maximum(cs, 1e-12)
    return N


def deviance(B, pred):
    pred = np.maximum(pred, 1e-12)
    with np.errstate(divide="ignore", invalid="ignore"):
        t = np.where(B > 0, B * np.log(B / pred), 0.0)
    return 2.0 * float((t - B + pred).sum())


P_GRID = np.round(np.arange(0.70, 0.9851, 0.0025), 4)
_MCACHE = {}


def M_of(p):
    key = round(float(p), 4)
    if key not in _MCACHE:
        _MCACHE[key] = band_matrix(key)
    return _MCACHE[key]


def fit_p(Bw, s_mean):
    """The per-day chance of being seen at an anchor, by the profile deviance of the band mixture."""
    best = (None, 1e300)
    for p in P_GRID:
        M = M_of(p)
        N = em(Bw * s_mean, M, iters=200)
        dv = deviance(Bw * s_mean, (N @ M.T))
        if dv < best[1]:
            best = (float(p), dv)
    return best[0]


FACE_K = np.array([0, 1, 1, 2, 2, 3, 3, 4])   # band -> office days (index) when days seen are read as days worked
_S1 = {}


def s1(W, mode="gold", p_rule="zone", iters=300, grain="type", kappa=0.0, p_shift=0.0):
    """People by district, unit and office days (1..5), the anchor-level counts and the chance of being seen.
    p_shift moves every fitted chance of being seen by a fixed step (the forcing block's perturbation only)."""
    key = (mode, p_rule, iters, grain, kappa, p_shift)
    if key in _S1:
        return _S1[key]
    T1, a_cls, nA, nZ, nm = W["T1"], W["a_cls"], W["nA"], W["nZ"], W["n_metro"]
    units = W["units"][grain]
    Bw = T1.sum(axis=0)
    if "p_zone" not in _S1:
        _S1["p_zone"] = np.array([fit_p(Bw[a], W["s_mean"]) for a in range(nA)])
        _S1["p_class"] = {c: fit_p(Bw[a_cls == c].sum(axis=0), W["s_mean"]) for c in TYPES + ("town",)}
        _S1["p_all"] = fit_p(Bw[:nm].sum(axis=0), W["s_mean"])
    pz = _S1["p_zone"]
    pc = np.array([_S1["p_class"][c] for c in a_cls])
    p_all = _S1["p_all"]
    N = np.zeros((nZ, len(units), 5))
    if mode in ("face", "onefact", "cut"):
        Nw = np.zeros((nA, 5))
        for b in range(NB):
            Nw[:, FACE_K[b]] += Bw[:, b]
        for ui, anchors in enumerate(units):
            Bu = T1[:, anchors].sum(axis=1)
            for b in range(NB):
                N[:, ui, FACE_K[b]] += Bu[:, b]
            if mode == "onefact":       # the lowest band grossed up by the chance of eight days seen out of eight
                N[:, ui, 0] = Bu[:, 0] / p_all ** 8
            elif mode == "cut":         # the lowest band set aside as too thin to read
                N[:, ui, 0] = 0.0
        if mode == "onefact":
            Nw[:, 0] = Bw[:, 0] / p_all ** 8
        elif mode == "cut":
            Nw[:, 0] = 0.0
        p = np.ones(nA)
    else:
        if mode == "gold":
            p = {"zone": pz, "class": pc, "shrunk": 0.5 * (pz + pc)}[p_rule]
            if p_shift:
                p = np.clip(np.round(p + p_shift, 4), P_GRID[0], P_GRID[-1])
        elif mode == "pool":      # one chance of being seen for the whole product, the mixture inverted with it
            p = np.full(nA, p_all)
        elif mode == "over":      # the weakest type's chance of being seen carried to every anchor
            p = np.full(nA, min(_S1["p_class"][c] for c in TYPES))
        else:
            raise ValueError(mode)
        Nw = np.vstack([em(Bw[a], M_of(p[a]), iters=200)[0] for a in range(nA)])
        for ui, anchors in enumerate(units):
            Bu = T1[:, anchors].sum(axis=1)
            tot = T1[:, anchors].sum(axis=2)
            wgt = tot / np.maximum(tot.sum(axis=1, keepdims=True), 1e-9)
            Ms = np.stack([M_of(p[a]) for a in anchors], axis=0)
            Mz = np.einsum("za,abk->zbk", wgt, Ms)
            mix0 = Nw[anchors].sum(axis=0)
            start = Bu.sum(axis=1, keepdims=True) * mix0[None, :] / max(mix0.sum(), 1e-9)
            N[:, ui] = em(Bu, Mz, iters=iters, init=start)
            if kappa > 0:      # thin cells leaned on the outer districts' mix for the site type, by the devices
                outer = W["outer"]                                              # behind each cell
                mixn = N[outer, ui].sum(axis=0)
                mixn = mixn / max(mixn.sum(), 1e-9)
                seen = np.einsum("zbk,k->z", Mz, mixn)
                pooled = (Bu.sum(axis=1) / np.maximum(seen, 1e-9))[:, None] * mixn[None, :]
                lam = (kappa / (kappa + Bu.sum(axis=1) * W["s_mean"]))[:, None] * outer[:, None]
                N[:, ui] = (1.0 - lam) * N[:, ui] + lam * pooled
    out = (N, Nw, np.array([round(float(x), 4) for x in p]))
    _S1[key] = out
    return out


# ------------------------------------------------------------------ S2: placing a district's commuters
def class_addr(W):
    bz, bc, ba, bo, outer = W["bz"], W["bc"], W["ba"], W["bo"], W["outer"]
    zs = np.where(outer)[0]
    return zs, np.array([[ba[(bz == z) & bo & (bc == c)].sum() for c in range(3)] for z in zs])


def s2_fit(W, E, objective="wlog", dterm="lin", step=0.25, hosts=True):
    """Per-address intensity of long-distance hybrid commuting, new estate and junction against other."""
    zs, A = class_addr(W)
    if not hosts:          # fitted on the outer districts that hold no bidding town
        keep = np.array([z not in set(W["host_z"].values()) for z in zs])
        zs, A = zs[keep], A[keep]
    D = W["Df"]
    y = np.maximum(E[zs], 1.0)
    cols = [np.ones(len(zs))] + ([D[zs]] if dterm != "none" else []) + ([D[zs] ** 2] if dterm == "quad" else [])
    X = np.stack(cols, axis=1)
    best = (None, 1e300)
    for tn in np.arange(1.0, 14.01, step):
        for tj in np.arange(0.5, 8.01, step):
            x = A[:, 2] + tn * A[:, 0] + tj * A[:, 1]
            t = np.log(y / x)
            w = np.ones(len(y)) if objective == "log" else y
            b = np.linalg.lstsq(X * np.sqrt(w)[:, None], t * np.sqrt(w), rcond=None)[0]
            if objective == "pois":
                mu = x * np.exp(X @ b)
                loss = deviance(y, mu * y.sum() / mu.sum())
            else:
                res = t - X @ b
                loss = float((w * res ** 2).sum())
            if loss < best[1]:
                best = (np.array([tn, tj, 1.0]), loss)
    return best[0]


def s2_ols(W, E, distance=False, nnls=False, intercept=False):
    """The run record's reflex for a pool with sources (precedents.json R102): the districts' commuters regressed
    on their address counts by class across the outer districts, in levels, by plain or non-negative least squares,
    with or without distance shifting the per-address rate. Returns the class intensities relative to 'other'."""
    zs, A = class_addr(W)
    y = E[zs].astype(float)
    cols = [A[:, 0], A[:, 1], A[:, 2]]
    if distance:
        cols.append(A.sum(axis=1) * (W["Df"][zs] - W["Df"][zs].mean()))
    if intercept:
        cols.append(np.ones(len(zs)))
    X = np.stack(cols, axis=1)
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    if nnls and (b[:3] < 0).any():
        best = (None, 1e300)       # three class rates: the non-negative solution by its active sets
        for keep in ((0, 1, 2), (0, 1), (0, 2), (1, 2), (0,), (1,), (2,)):
            idx = list(keep) + list(range(3, X.shape[1]))
            bb = np.zeros(X.shape[1])
            bb[idx] = np.linalg.lstsq(X[:, idx], y, rcond=None)[0]
            if (bb[:3] >= 0).all():
                loss = float(((y - X @ bb) ** 2).sum())
                if loss < best[1]:
                    best = (bb, loss)
        b = best[0]
    ref = b[2] if b[2] > 1e-9 else 1e-9
    return np.array([b[0] / ref, b[1] / ref, 1.0])


OLS_MODE = {"ols": dict(), "olsd": dict(distance=True), "nnls": dict(nnls=True), "nnlsd": dict(distance=True, nnls=True),
            "olsi": dict(intercept=True), "olsdi": dict(distance=True, intercept=True)}
THETA_MODE = {"addr": np.array([1.0, 1.0, 1.0]), "addr0": np.array([1.0, 1.0, 1.0]),
              "pop": np.array([1.30, 1.05, 1.0]), "newonly": np.array([1.0, 0.0, 0.0]),
              "onefact": np.array([1.0, 1.0, 0.0])}


def omega(W, theta, mode):
    """Each member's catchment as a share of each district's eligible commuters: with the homes to come, and
    among the homes occupied now."""
    bz, bc, ba, bm, bo = W["bz"], W["bc"], W["ba"], W["bm"], W["bo"]
    om, now = {}, {}
    for m, name in enumerate(MEMBERS):
        zones = [W["host_z"][m]] + ([W["nb_zone"][m]] if m in W["nb_zone"] else [])
        om[name], now[name] = {}, {}
        for z in zones:
            inz = bz == z
            den = (theta[bc[inz & bo]] * ba[inz & bo]).sum()
            cur = inz & (bm == m) & bo
            sel = cur if mode == "addr0" else inz & (bm == m)
            om[name][z] = float((theta[bc[sel]] * ba[sel]).sum() / den)
            now[name][z] = float((theta[bc[cur]] * ba[cur]).sum() / den)
    return om, now


# ------------------------------------------------------------------ one route, end to end
_RUNS = {}


def run(W, m1="gold", m2="gold", o1=None, o2=None):
    o1, o2 = o1 or {}, o2 or {}
    key = (m1, m2, tuple(sorted(o1.items())), tuple(sorted(o2.items())))
    if key not in _RUNS:
        _RUNS[key] = _run(W, m1, m2, o1, o2)
    return _RUNS[key]


def _run(W, m1, m2, o1, o2):
    N, Nw, p = s1(W, m1, **o1)
    E = N[:, :, :4].sum(axis=(1, 2))
    o2 = dict(o2)
    yvar = o2.pop("yvar", "elig")     # the placing fitted on the eligible commuters, or on every long-distance one
    Efit = E if yvar == "elig" else N.sum(axis=(1, 2))
    tscale = o2.pop("tscale", None)   # the forcing block's perturbation of the fitted placing weights only
    if m2 == "gold":
        theta = s2_fit(W, Efit, **o2)
    elif m2 in OLS_MODE:
        theta = s2_ols(W, Efit, **OLS_MODE[m2])
    else:
        theta = THETA_MODE[m2]
    if tscale is not None:
        theta = theta * np.array([tscale[0], tscale[1], 1.0])
    om, now = omega(W, theta, m2)
    away = (N[:, :, :4] * AWAY[None, None, :4]).sum(axis=(1, 2))
    desks = {name: RHO * sum(sh * away[z] for z, sh in om[name].items()) for name in MEMBERS}
    # the same desks on the homes occupied in the records year alone (the return's second desk line)
    desks_now = {name: RHO * sum(sh * away[z] for z, sh in now[name].items()) for name in MEMBERS}
    out = dict(desks=desks, desks_now=desks_now, C1=float(N[W["zA"], :, 0].sum()), C2=now[OPENS["S2"]][W["zC"]],
               theta=theta, p=p)
    out["fal"] = falsify(W, N, Nw, p, theta, E)
    return out


def falsify(W, N, Nw, p, theta, E):
    """Three statistics of the shipped records that a route's own model has to reproduce; none observes the target.
    F1 the band shares at each city anchor implied by the route's office-day counts and chance of being seen;
    F2 across the outer districts, whether what the placing weights leave unexplained in the districts' eligible
       commuters per weighted address still follows the weighted new-estate and junction shares;
    F3 the one-day commuters counted twice, district by district and site by site: the two have to agree."""
    nm, T1, D = W["n_metro"], W["T1"], W["Df"]
    Bw = T1.sum(axis=0)[:nm]
    f1 = float(np.mean([np.abs(M_of(p[a]) @ Nw[a] - Bw[a]).sum() / Bw[a].sum() for a in range(nm)]))
    zs, Acl = class_addr(W)
    th = np.where(theta > 0, theta, 1e-6)
    y = np.maximum(E[zs], 1.0)
    x = (Acl * th[None, :]).sum(axis=1)
    t = np.log(y / x)
    X = np.stack([np.ones(len(zs)), D[zs]], axis=1)
    sw = np.sqrt(y)
    res = t - X @ np.linalg.lstsq(X * sw[:, None], t * sw, rcond=None)[0]

    def wcorr(a):
        a = a - np.average(a, weights=y)
        r = res - np.average(res, weights=y)
        return abs(float((y * a * r).sum() / math.sqrt((y * a * a).sum() * (y * r * r).sum())))

    f2 = wcorr(Acl[:, 0] * th[0] / x) + wcorr(Acl[:, 1] * th[1] / x)
    f3 = abs(float(N[:, :, 0].sum() - Nw[:nm, 0].sum())) / max(float(Nw[:nm, 0].sum()), 1e-9)
    return dict(F1=f1, F2=f2, F3=f3, index=f1 + f2 + f3)


HURRIED = {"S1": "face", "S2": "addr"}
VARIANTS = [
    dict(),
    dict(o1=dict(p_rule="class")),
    dict(o1=dict(p_rule="shrunk")),
    dict(o1=dict(iters=60)),
    dict(o1=dict(kappa=15.0)),
    dict(o1=dict(kappa=40.0)),
    dict(o2=dict(objective="pois")),
    dict(o2=dict(objective="log")),
    dict(o2=dict(dterm="quad")),
    dict(o2=dict(dterm="none")),
    dict(o2=dict(yvar="all")),
    dict(o2=dict(step=0.5)),
    dict(o2=dict(step=0.1)),
    dict(o2=dict(hosts=False)),
    dict(o1=dict(p_rule="class"), o2=dict(objective="pois")),
    dict(o1=dict(p_rule="shrunk"), o2=dict(objective="log")),
    dict(o1=dict(kappa=15.0), o2=dict(yvar="all")),
    dict(o1=dict(p_rule="class", kappa=40.0), o2=dict(objective="log", dterm="quad")),
    dict(o1=dict(p_rule="shrunk", iters=60), o2=dict(objective="pois", dterm="quad", step=0.5)),
    dict(o1=dict(kappa=40.0), o2=dict(dterm="quad", yvar="all")),
    dict(o1=dict(kappa=15.0), o2=dict(hosts=False, step=0.1)),
    dict(o1=dict(p_rule="class"), o2=dict(hosts=False, objective="log")),
    dict(o1=dict(p_rule="shrunk"), o2=dict(dterm="none", step=0.1)),
]


def build_spec(verbose=False):
    W = build_world()
    gold = run(W)
    fam = [run(W, **v) for v in VARIANTS[1:]]
    lat = {"S1": run(W, HURRIED["S1"], "gold"), "S2": run(W, "gold", HURRIED["S2"]),
           "S1+S2": run(W, HURRIED["S1"], HURRIED["S2"])}
    routes = {
        "direct": run(W, "face", "addr0"),
        "rigorous": run(W, "pool", "pop"),
        "generous": run(W, "over", "newonly"),
        "hedge": lat["S1+S2"],
        "cutoff": run(W, "cut", "onefact"),
    }
    over = {"S1": run(W, "over", "gold"), "S2": run(W, "gold", "newonly")}
    onef = {"S1": run(W, "onefact", "gold"), "S2": run(W, "gold", "onefact")}
    coarse = run(W, "gold", "gold", o1=dict(grain="all"))   # the district step pooled across site types: a rival
    comp_of = {"S1": "C1", "S2": "C2"}

    members = {}
    for name in MEMBERS:
        members[name] = {"lines": [LINE], "truth": W["truth"][name], "golden": gold["desks"][name],
                         "family": [f["desks"][name] for f in fam],
                         "routes": {"direct": routes["direct"]["desks"][name],
                                    "rigorous": routes["rigorous"]["desks"][name]}}
    said = {
        "S1": "the days-seen bands are not days worked: a day at the anchor is seen with a chance under one that "
              "differs by site, so most one-day commuters fall below the eight-day label and everyone else sits a "
              "band or two low",
        "S2": "the product stops at the district, and long-distance commuters sit in the new estates and by the "
              "junctions, not evenly over the district's addresses",
    }
    stumps = {
        "S1": {"axis": "what", "steps_left": 5, "precedents": ["L57", "L56", "L53"]},
        "S2": {"axis": "unit", "steps_left": 4, "precedents": ["N21", "N27"]},
    }
    for s in stumps:
        stumps[s]["opens"] = OPENS[s]
        stumps[s]["said_out_loud"] = said[s]
        stumps[s]["sides"] = {"over": dict(over[s]["desks"])}
        stumps[s]["one_fact_shortcut"] = {"members": dict(onef[s]["desks"]), "component": onef[s][comp_of[s]]}

    def fig(cid):
        return {"id": cid, "block": "component", "golden": gold[cid], "family": [f[cid] for f in fam],
                "lattice": {k: v[cid] for k, v in lat.items()},
                "routes": {r: routes[r][cid] for r in ("rigorous", "generous", "hedge", "cutoff")}}

    def now_fig(n):
        return {"id": "now_" + n, "block": "ask", "ecf": False, "golden": gold["desks_now"][n],
                "family": [f["desks_now"][n] for f in fam],
                "lattice": {k: v["desks_now"][n] for k, v in lat.items()},
                "routes": {r: routes[r]["desks_now"][n] for r in ("rigorous", "generous", "hedge", "cutoff")}}

    figures = ([fig("C1"), fig("C2")]
               + [{"id": "desks_" + n, "block": "ask", "member": n, "ecf": False} for n in MEMBERS]
               + [now_fig(n) for n in MEMBERS])
    rivals = {r: routes[r]["fal"]["index"] for r in routes}
    rivals.update({"S1 lost alone": lat["S1"]["fal"]["index"], "S2 lost alone": lat["S2"]["fal"]["index"],
                   "S1 one-fact": onef["S1"]["fal"]["index"], "S2 one-fact": onef["S2"]["fal"]["index"],
                   "district step pooled across site types": coarse["fal"]["index"]})
    spec = {
        "task": "task31", "v4_hardened": True,
        "members": members, "stumps": stumps,
        "lattice": {k: dict(v["desks"]) for k, v in lat.items()},
        "falsification": {
            "check": "three statistics of the shipped records that a route's own model has to reproduce: the band "
                     "shares at each city anchor, whether the outer districts' eligible commuters per weighted "
                     "address still follow the address classes once distance is taken out, and whether the "
                     "one-day commuters counted district by district add to those counted site by site",
            "observes_target": False, "truth": 0.0, "golden": gold["fal"]["index"], "rivals": rivals,
        },
        "run_routes": {
            "generous": dict(routes["generous"]["desks"]), "hedge": dict(routes["hedge"]["desks"]),
            "cutoff": dict(routes["cutoff"]["desks"]),
            "calibrated": {"none": "no shipped record observes the eligible commuters of any town, district or "
                                   "site, so there is no slice to calibrate the chain on"},
        },
        "figures": figures,
    }
    if verbose:
        np.set_printoptions(precision=3, suppress=True)
        g = gold["desks"]
        print("truth      ", {n: round(W["truth"][n], 1) for n in MEMBERS})
        print("golden     ", {n: round(g[n], 1) for n in MEMBERS})
        print("truth now  ", {n: round(W["truth_now"][n], 1) for n in MEMBERS})
        print("golden now ", {n: round(gold["desks_now"][n], 1) for n in MEMBERS})
        for k, v in list(lat.items()) + list(routes.items()):
            print("now %-9s" % k, {n: round(v["desks_now"][n], 1) for n in MEMBERS})
        for k, v in lat.items():
            print("lost %-6s" % k, {n: round(100 * (v["desks"][n] / g[n] - 1)) for n in MEMBERS},
                  {n: round(v["desks"][n], 1) for n in MEMBERS}, "C1 %.0f C2 %.3f" % (v["C1"], v["C2"]))
        for k, v in routes.items():
            print("route %-9s" % k, {n: round(v["desks"][n], 1) for n in MEMBERS},
                  "C1 %.0f C2 %.3f" % (v["C1"], v["C2"]), {a: round(b, 2) for a, b in v["fal"].items()})
        for s in over:
            print("over %s" % s, {n: round(over[s]["desks"][n], 1) for n in MEMBERS})
            print("one-fact %s" % s, {n: round(onef[s]["desks"][n], 1) for n in MEMBERS},
                  "comp %.3f" % onef[s][comp_of[s]], {a: round(b, 2) for a, b in onef[s]["fal"].items()})
        print("coarse rival", {n: round(100 * (coarse["desks"][n] / g[n] - 1), 1) for n in MEMBERS},
              "C1 %.0f" % coarse["C1"], {a: round(b, 3) for a, b in coarse["fal"].items()})
        for a_, b_ in (("pool", "gold"), ("gold", "pop")):
            v = run(W, a_, b_)
            print("single %s/%s" % (a_, b_), {n: round(100 * (v["desks"][n] / g[n] - 1)) for n in MEMBERS},
                  "C1 %.0f C2 %.3f" % (v["C1"], v["C2"]))
        sp = {n: max(abs(f["desks"][n] - g[n]) for f in fam) for n in MEMBERS}
        print("family spread %", {n: round(100 * sp[n] / g[n], 1) for n in MEMBERS})
        for v, f in zip(VARIANTS[1:], fam):
            print("  variant", {n[:4]: round(100 * (f["desks"][n] / g[n] - 1), 1) for n in MEMBERS},
                  "C1 %.0f C2 %.3f" % (f["C1"], f["C2"]), v)
        print("C1 gold %.0f truth %.0f fam %s" % (gold["C1"], W["truth_C1"], np.round([f["C1"] for f in fam])))
        print("C2 gold %.3f truth %.3f fam %s" % (gold["C2"], W["truth_C2"], np.round([f["C2"] for f in fam], 3)))
        print("theta", gold["theta"], "fal", {a: round(b, 3) for a, b in gold["fal"].items()})
        # the run record's reflex for S2 (R102): least squares of district commuters on address counts by class,
        # each version priced on corelib's two rubrics (its own scorers, called and never changed)
        sp_ = {n: max(abs(f["desks"][n] - g[n]) for f in fam) for n in MEMBERS}
        lat_ = {corelib._key(k.split("+")): v for k, v in spec["lattice"].items()}
        figs_, _ = corelib._figures(spec, lat_)
        gcall_ = corelib._calls(spec, {n: g[n] for n in MEMBERS})
        print("truth C1 %.0f C2 %.4f; structural share at the world's intensities %.4f" % (
            W["truth_C1"], W["truth_C2"], omega(W, BETA / BETA[2], "gold")[1][OPENS["S2"]][W["zC"]]))
        for m1_ in ("face", "gold"):
            for m2_ in ("ols", "olsd", "nnls", "nnlsd", "olsi", "olsdi"):
                v = run(W, m1_, m2_)
                val_ = {"C1": v["C1"], "C2": v["C2"]}
                val_.update({"desks_" + n: v["desks"][n] for n in MEMBERS})
                val_.update({"now_" + n: v["desks_now"][n] for n in MEMBERS})
                right_ = corelib._calls(spec, dict(v["desks"])) == gcall_
                landed_ = [f["id"] for f in figs_ if corelib._earned(f, val_[f["id"]])]
                print("R102 %-4s %-5s" % (m1_, m2_), "theta", np.round(v["theta"], 2),
                      {n: round(v["desks"][n], 2) for n in MEMBERS},
                      "call", tuple(int(v["desks"][n] >= LINE) for n in sorted(MEMBERS)), "right" if right_ else "wrong",
                      "C1 %.0f C2 %.4f" % (v["C1"], v["C2"]),
                      "house %.0f v4 %.0f" % (corelib._score(figs_, right_, lambda f: val_[f["id"]]),
                                              corelib._score_v4(figs_, right_, lambda f: val_[f["id"]])),
                      "figures landed %d of %d" % (len(landed_), len(figs_)),
                      "margin in spreads: Clonarra %.1f Rathmulkeen %.1f" % (
                          (LINE - v["desks"]["Clonarra"]) / sp_["Clonarra"],
                          (LINE - v["desks"]["Rathmulkeen"]) / sp_["Rathmulkeen"]),
                      {a: round(b, 3) for a, b in v["fal"].items()})
        # where the golden sits against the truth, district by district: the away-day total of the host district
        # (S1's part) and the catchment's share of it (S2's part), among the homes occupied in the records year
        N_g = s1(W, "gold")[0]
        away_g = (N_g[:, :, :4] * AWAY[None, None, :4]).sum(axis=(1, 2))
        om_g, now_g = omega(W, gold["theta"], "gold")
        for m, n in enumerate(MEMBERS):
            z = W["host_z"][m]
            inz = (W["bz"] == z) & W["bo"]
            t_aw = float(sum((W["work"][b] * AWAY[None, :]).sum() for b in np.where(inz)[0]))
            t_in = float(sum((W["work"][b] * AWAY[None, :]).sum() for b in np.where(inz & (W["bm"] == m))[0]))
            print("split %-11s district away-days golden %.0f truth %.0f (%+.1f%%); catchment share golden %.4f truth %.4f (%+.1f%%)"
                  % (n, away_g[z], t_aw, 100 * (away_g[z] / t_aw - 1), now_g[n][z], t_in / t_aw,
                     100 * (now_g[n][z] / (t_in / t_aw) - 1)))
        # forcing: each fitted input moved by its spread (the chance of being seen by the site-to-site jitter the
        # fit shows, 0.012; each placing weight by 20 per cent), the golden's other choices held
        for lab, kw in (("seen -0.012", dict(o1=dict(p_shift=-0.012))), ("seen +0.012", dict(o1=dict(p_shift=0.012))),
                        ("new estate weight x0.8", dict(o2=dict(tscale=(0.8, 1.0)))),
                        ("new estate weight x1.2", dict(o2=dict(tscale=(1.2, 1.0)))),
                        ("junction weight x0.8", dict(o2=dict(tscale=(1.0, 0.8)))),
                        ("junction weight x1.2", dict(o2=dict(tscale=(1.0, 1.2))))):
            v = run(W, **kw)
            print("forcing %-22s" % lab, {n: round(v["desks"][n], 1) for n in MEMBERS},
                  "call", tuple(int(v["desks"][n] >= LINE) for n in sorted(MEMBERS)),
                  "C1 %.0f C2 %.3f" % (v["C1"], v["C2"]))
        nm = W["n_metro"]
        # the sizes the build cuts the files to (counts for the Step-by-Step, never graded figures)
        print("sizes: districts %d (outer %d), work sites %d (city %d), product cells with devices %d, labelled "
              "devices per edition %s" % (W["nZ"], int(W["outer"].sum()), W["nA"], nm, int((W["dev_ed"] > 0).sum()),
                                          [int(W["dev_ed"][e].sum()) for e in range(EDITIONS)]))
        print("sizes: address blocks %d, addresses %d, of them not yet occupied %d" % (
            len(W["bz"]), int(W["ba"].sum()), int(W["ba"][~W["bo"]].sum())))
        for m, n in enumerate(MEMBERS):
            z = W["host_z"][m]
            inz, cat = W["bz"] == z, W["bm"] == m
            print("sizes: %-11s district %d (%.0f km, subscriber share %.3f), occupied addresses in the district %d, "
                  "in the catchment %d, homes to come in the catchment %d, neighbouring district %s" % (
                      n, z, W["D"][z], W["s_share"][z], int(W["ba"][inz & W["bo"]].sum()),
                      int(W["ba"][cat & W["bo"]].sum()), int(W["ba"][cat & ~W["bo"]].sum()), W["nb_zone"].get(m)))
        print("p fitted by type", {c: round(float(np.mean(gold["p"][:nm][W["a_cls"][:nm] == c])), 3) for c in TYPES},
              "true", {c: round(float(np.mean(W["p_det"][:nm][W["a_cls"][:nm] == c])), 3) for c in TYPES},
              "pooled", _S1["p_all"])
    return spec


if __name__ == "__main__":
    spec = build_spec(verbose="-v" in sys.argv)
    sys.exit(corelib.run(spec))
