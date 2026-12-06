#!/usr/bin/env python3
"""task3 core: the election-day list-vote share of eight parties against the 5 per cent threshold, forecast for
the last polled week of a 231-week term from three weekly polling houses and one structure study.

The world's process, on arrays (standard library and numpy only, seeded):
  electors hold a 2022 list vote (or none) and a current preference that moves over the term; loyalty to the
  2022 party is high after the election and decays. Asked which party they would vote for, some name none: the
  odds of that are the product of a level for the elector's 2022 group that week (it swings with the news,
  group by group, and the swings die down over the last half year) and a multiple for the party leant to.
  Asked what they voted in 2022, a respondent who names another party today reports that party with a chance
  that depends on the party left (and is lower when the recall question comes first); those who name no party
  and those with no 2022 vote answer truthfully. Former voters of different parties also take part at
  different rates.
  Every week three houses (Q, R, S) interview a fresh sample and publish, to one decimal, each party's share
  among respondents who name a party, weighted on the recalled 2022 vote to the official 2022 result, with the
  share naming no party overall and inside each recalled-vote group. A structure study has interviewed 48,000
  a week since week 78 (through week 220) in two split-ballot arms (recall asked before or after vote
  intention) and files its raw weekly counts of recalled vote by party named today, "names no party" included.
  What no record holds: (a) the vote each respondent really cast in 2022; (b) the preference of anyone who
  names no party; (c) any election result since 2022.

Two judgments, each an estimator on its own records:
  S1 (what)  what the recalled-vote field holds. The arms' ratio of declared leavers gives every party's
             misreport chance up to the recall-first arm's factor; that factor is the value that holds every
             party's share of the vote really cast constant across arms and quarters, which also gives the
             response shares. The study's tables are rebuilt on the vote really cast, each house's own
             misreport scale is fitted from its quarterly releases, and the election-week releases inverted.
             Its own figure: the share of its 2022 vote LIB still holds (C1).
  S2 (who)   who the named shares leave out. Within a group, a cell's named share moves from block to block
             as its odds of naming none move with the group's level, and the group's level is tied to its
             undeclared share; the party multiples are fitted so the predicted movement accounts for the
             observed one, cross-fitted between the two arms; every group's leaning is rebuilt at the level
             its undeclared share gives, house by house at election week. Its own figure: LNK's election-day
             share (C2), which the misreport fit leaves inside its band.

Nothing here reads a prompt or solves a task: it is arithmetic on this world's arrays, checked by corelib.
The run prints the shipped seed's core, then the same verdict on eight other seeds of the same world.
"""
import os
import sys

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills",
                                "stumping"))
import corelib  # noqa: E402

SEED = 3122
SWEEP = [3120, 3121, 3123, 3124, 3125, 3126, 3127, 3128]

NAMES = ["KON", "SOZ", "NAT", "GRN", "ZEN", "LIB", "LNK", "FRW", "OTH"]
MEMBERS = NAMES[:8]              # OTH is the lumped remainder, never a member of the call
K = 9                            # party rows and columns
X = 9                            # row of electors with no 2022 list vote
UND = 9                          # column of respondents who name no party
IDX = np.arange(K)
LINE = 5.0                       # the threshold, per cent of the list vote
PI = np.array([24.5, 23.5, 10.0, 13.5, 9.5, 10.5, 4.6, 2.0, 1.9]) / 100.0     # the official 2022 result
RHO_X = 0.14                     # electors with no 2022 list vote
RHO = np.append(PI * (1 - RHO_X), RHO_X)
T = 231                          # weeks; week 230 is election week, the last polled
QW = 13                          # weeks in a study quarter
NQ = 17                          # complete quarters in the term (weeks 0 to 220)
QS = 6                           # the structure study starts in quarter 6 (week 78)
NQP = NQ - QS
M0, TAU = 6.0, 45.0              # loyalty to the 2022 party: the diagonal's multiple at week 0 and its decay
KNOT_W = [0, 50, 110, 160, 200, 222, 230]
KNOTS = {
    "KON": [24.8, 26.9, 29.3, 30.1, 29.6, 29.0, 27.6],
    "SOZ": [23.1, 20.4, 17.5, 16.0, 15.8, 16.0, 16.6],
    "NAT": [10.3, 13.0, 16.5, 19.0, 19.7, 19.6, 18.8],
    "GRN": [13.6, 14.2, 13.0, 12.6, 12.4, 12.4, 13.4],
    "ZEN": [9.3, 8.2, 7.0, 6.7, 6.5, 6.5, 6.4],
    "LIB": [10.2, 6.8, 5.6, 5.0, 4.6, 4.4, 4.2],
    "LNK": [4.6, 4.2, 4.0, 4.5, 5.0, 5.4, 6.1],
    "FRW": [2.1, 2.6, 3.3, 3.6, 3.7, 3.8, 3.8],
    "OTH": [2.0, 3.9, 4.0, 3.0, 3.0, 3.2, 3.1],
}
KAPPA = np.array([0.7, 1.3, 0.4, 0.8, 1.8, 2.2, 0.8, 0.7, 1.0])        # misreport by party left, relative
R_BASE = np.array([1.0, 1.0, 0.75, 1.25, 0.8, 1.70, 0.9, 1.0, 0.9])    # response by vote really cast
G_BASE = np.array([0.32, 0.38, 0.19, 0.25, 0.28, 0.28, 0.22, 0.18, 0.25, 0.38])   # odds of naming no party, by group
G_AMP = 0.35                     # how much each group's odds swing (sd of the log)
G_PHI = 0.85                     # week-to-week persistence of each group's swing
G_TIE = 26                       # weeks over which a swing runs out before election week
G_END = 0.9                      # the odds' common level in election week, against the term's
PHI_DEST = np.array([1.8, 0.6, 2.6, 0.75, 0.5, 0.9, 4.5, 2.8, 0.3])   # the odds' multiple by party leant to
THIN = 40.0                      # a cell enters the pooled reticence fit from this many named respondents a block
FLOOR_REPS = 24                  # fresh draws of the study's tables behind the sampling floor of the two record sets
EVAL_BLK = 6                     # the movement of the named shares is checked on blocks the fit did not use
BLK = 4                          # weeks in a block of the study's weekly tables, for the reticence fit
PSI = 0.75                       # the recall-first arm's misreport chance, as a share of the recall-after arm's
P_HOUSE = dict(n=48000, delta=0.35)
SD_R, SD_D, SD_G = 0.05, 0.04, 0.05      # each house's own departures: response, misreport, undeclared by group
SD_V = 0.03                       # weekly wander of the true shares, points
HOUSES = {
    "Q": dict(n=18000, delta=0.36, gam=1.05,
              tilt=dict(KON=1.35, NAT=1.30, ZEN=1.20, SOZ=0.85, LNK=0.80, X=0.80)),
    "R": dict(n=12000, delta=0.24, gam=0.90,
              tilt=dict(KON=0.70, ZEN=0.70, LIB=0.75, NAT=0.90, FRW=0.90, SOZ=1.25, LNK=1.20, X=1.25)),
    "S": dict(n=15000, delta=0.30, gam=1.00, tilt=dict()),
}


# ---------------------------------------------------------------------------------------------- the world
def affinity():
    A = np.full((K + 1, K), 1.0)
    i = {n: j for j, n in enumerate(NAMES)}

    def s(a, b, v):
        A[i[a], i[b]] = v
    s("LIB", "KON", 5.0); s("LIB", "FRW", 10.0); s("LIB", "NAT", 2.5); s("LIB", "GRN", 1.5)
    s("SOZ", "GRN", 3.0); s("SOZ", "LNK", 1.5); s("SOZ", "NAT", 2.5); s("SOZ", "KON", 2.0)
    s("ZEN", "KON", 3.0); s("ZEN", "FRW", 8.0); s("ZEN", "NAT", 2.0)
    s("KON", "NAT", 3.5)
    s("GRN", "LNK", 1.0); s("GRN", "SOZ", 2.0)
    s("LNK", "SOZ", 2.0); s("LNK", "NAT", 1.5)
    for p in range(K):
        A[p, p] = 14.0
    A[i["GRN"], i["GRN"]] = 30.0; A[i["FRW"], i["FRW"]] = 20.0; A[i["LIB"], i["LIB"]] = 22.0
    A[X] = [0.8, 0.7, 1.8, 1.0, 0.5, 0.4, 6.0, 0.3, 1.5]
    return A


def paths(rng):
    V = np.array([np.interp(np.arange(T), KNOT_W, KNOTS[n]) for n in NAMES]).T
    noise = np.cumsum(rng.normal(0, SD_V, (T, K)), axis=0)
    noise -= np.linspace(0, 1, T)[:, None] * noise[-1]
    V = np.clip(V + noise, 0.2, None)
    return V / V.sum(1, keepdims=True)


def cond(A, V):
    """each week's preference by 2022 vote: the affinities with the loyalty of the week, scaled so the electorate's
    preference is the week's true share."""
    Q = np.zeros((T, K + 1, K)); s = np.ones(K)
    for t in range(T):
        At = A.copy(); At[IDX, IDX] *= 1.0 + (M0 - 1.0) * np.exp(-t / TAU)
        for _ in range(120):
            q = At * s; q /= q.sum(1, keepdims=True)
            s = s * V[t] / (RHO @ q)
        q = At * s; Q[t] = q / q.sum(1, keepdims=True)
    return Q


def g_paths(rng):
    cyc = np.interp(np.arange(T), [0, 60, 221, 230], [0.5, 1.0, 1.0, G_END])
    sh = np.zeros((T, K + 1)); e = rng.normal(0, 1, (T, K + 1)); phi = G_PHI
    sh[0] = e[0]
    for t in range(1, T):
        sh[t] = phi * sh[t - 1] + np.sqrt(1 - phi ** 2) * e[t]
    if G_TIE:
        sh -= np.clip((np.arange(T) - (T - 1 - G_TIE)) / float(G_TIE), 0.0, 1.0)[:, None] * sh[-1]
    return G_BASE * cyc[:, None] * np.exp(G_AMP * sh)


def und_of(g, gam):
    """the chance of naming no party, by (2022 vote, party leant to): its odds are the group's level that week, the
    house's way with that group and the multiple of the party leant to."""
    k = (gam * g)[:, None] * PHI_DEST[None, :]
    return k / (1.0 + k)


def oscale(und, f):
    """a group's chances of naming no party moved together: every cell's odds times the group's factor."""
    u = np.clip(und, 0.0, 0.995)
    k = np.asarray(f)[:, None] * u / (1.0 - u)
    return k / (1.0 + k)


def table_probs(q, rho, r, d, und):
    """(recalled, stated) cell probabilities of one sample: rows the recalled 2022 vote (X last), columns the party
    named today and, last, no party named. A declared switcher reports the party named today with chance d of the
    party left; the undeclared and those with no 2022 vote report truthfully."""
    S = (rho * np.append(r, 1.0))[:, None] * q
    S = S / S.sum()
    dec = S * (1 - und)
    O = np.zeros((K + 1, K + 1))
    O[:, UND] = (S * und).sum(1)
    O[X, :K] = dec[X]
    off = dec[:K].copy(); off[IDX, IDX] = 0.0
    mv = off * d[:, None]
    O[:K, :K] = dec[:K] - mv
    O[IDX, IDX] += mv.sum(0)
    return O


def publish(O):
    """a house's release from a (recalled, stated) table: recalled voters weighted to the 2022 result, the rest
    kept at their sample share; the shares among those naming a party, the share naming none, and the share
    naming none inside each recalled-vote group."""
    O = O / O.sum()
    x = O[X].sum()
    w = np.append(PI * (1 - x) / np.maximum(O[:K].sum(1), 1e-12), 1.0)
    Wt = O * w[:, None]
    dcl = Wt[:, :K].sum(0)
    return dcl / dcl.sum(), Wt[:, UND].sum(), O[:, UND] / np.maximum(O.sum(1), 1e-12)


def norm_r(r):
    return r / ((PI * r).sum())


def build_world(seed=SEED):
    rng = np.random.default_rng(seed)
    hr = np.random.default_rng([seed, 11])
    A = affinity(); V = paths(rng); Q = cond(A, V); g = g_paths(rng)
    W = dict(seed=seed, V=V, Q=Q, g=g, houses={})
    rP = norm_r(R_BASE * np.exp(hr.normal(0, 0.05, K)))
    dB = np.minimum(0.85, P_HOUSE["delta"] * KAPPA * np.exp(hr.normal(0, 0.06, K)))
    dA = PSI * dB
    one = np.ones(K + 1)
    cA = np.zeros((NQP, K + 1, K + 1)); cB = np.zeros((NQP, K + 1, K + 1))
    eA = np.zeros((NQP, K + 1, K + 1)); eB = np.zeros((NQP, K + 1, K + 1))
    wA = np.zeros((NQP * QW, K + 1, K + 1)); wB = np.zeros((NQP * QW, K + 1, K + 1))
    ppA = np.zeros((NQP * QW, K + 1, K + 1)); ppB = np.zeros((NQP * QW, K + 1, K + 1))
    half = P_HOUSE["n"] // 2
    for t in range(QS * QW, NQ * QW):
        u = und_of(g[t], one); q = t // QW - QS
        pA = table_probs(Q[t], RHO, rP, dA, u); pB = table_probs(Q[t], RHO, rP, dB, u)
        eA[q] += half * pA; eB[q] += half * pB
        ppA[t - QS * QW] = pA; ppB[t - QS * QW] = pB
        wA[t - QS * QW] = rng.multinomial(half, pA.ravel()).reshape(K + 1, K + 1)
        wB[t - QS * QW] = rng.multinomial(half, pB.ravel()).reshape(K + 1, K + 1)
        cA[q] += wA[t - QS * QW]; cB[q] += wB[t - QS * QW]
    W["P"] = dict(cA=cA, cB=cB, wA=wA, wB=wB, eA=eA, eB=eB, ppA=ppA, ppB=ppB, r=rP, d=dB, dA=dA)
    for h, cfg in HOUSES.items():
        r = norm_r(R_BASE * np.exp(hr.normal(0, SD_R, K)))
        d = np.minimum(0.85, cfg["delta"] * KAPPA * np.exp(hr.normal(0, SD_D, K)))
        gam = cfg["gam"] * np.array([cfg["tilt"].get(n, 1.0) for n in NAMES + ["X"]]) * np.exp(hr.normal(0, SD_G, K + 1))
        st = np.zeros((T, K)); ud = np.zeros(T); ug = np.zeros((T, K + 1)); est = np.zeros((T, K))
        for t in range(T):
            pr = table_probs(Q[t], RHO, r, d, und_of(g[t], gam))
            est[t] = publish(pr)[0]
            st[t], ud[t], ug[t] = publish(rng.multinomial(cfg["n"], pr.ravel()).reshape(K + 1, K + 1).astype(float))
        W["houses"][h] = dict(st=np.round(1000 * st) / 10.0, ud=np.round(1000 * ud) / 10.0,
                              ug=np.round(1000 * ug) / 10.0, est=est, r=r, d=d, gam=gam, n=cfg["n"])
    return W


# ------------------------------------------------------------------------------------------- the estimators
def _mis(cnt):
    """per quarter: the matrix M and the recalled shares b with  c = b + M @ odds  (a party's share of the recalled
    voters by the vote really cast is its recalled share, plus its declared leavers times their odds, less the
    arrivals who took its name)."""
    M = []; b = []
    for q in range(cnt.shape[0]):
        O = cnt[q]; Nv = O[:K].sum()
        off = O[:K, :K].copy(); off[IDX, IDX] = 0.0
        M.append((np.diag(off.sum(1)) - off.T) / Nv); b.append(O[:K].sum(1) / Nv)
    return np.array(M), np.array(b)


def _recalled(cnt):
    return _mis(cnt)[1].ravel()


def _leavers(cnt):
    """declared leavers by recalled party, as a share of the arm's sample, pooled over the quarters given."""
    return (cnt[:, :K, :K].sum(2) - cnt[:, IDX, IDX]).sum(0) / cnt.sum()


def p_fit(cA, cB, psi_fixed=None, q0=0, c_fixed=False, pool=0.0, byq=False):
    """the misreport chance d[p] of the recall-after arm, the recall-first arm's common factor psi on it and the
    constant shares c[p] of the recalled voters by the vote really cast. The two arms are random halves of one
    sample, so the ratio of their declared leavers of party p is (1 - psi d) / (1 - d): d follows from the ratio
    for any psi, and psi is the value that holds every party's share c constant over arms and quarters.
    c_fixed reads c as the official result and solves each arm's odds from the level of its recalled shares (no
    differential response); pool carries d toward one common value (1.0: one rate for every party); byq takes
    the arm ratio as the median of the quarterly ratios."""
    A = cA[q0:]; B = cB[q0:]
    MA, bA = _mis(A); MB, bB = _mis(B)
    n = A.shape[0]
    if c_fixed:
        uA = np.clip(np.linalg.lstsq(np.vstack(MA), (PI - bA).ravel(), rcond=None)[0], 0.0, 19.0)
        uB = np.clip(np.linalg.lstsq(np.vstack(MB), (PI - bB).ravel(), rcond=None)[0], 0.0, 19.0)
        sse = float(((bA + MA @ uA - PI) ** 2).sum() + ((bB + MB @ uB - PI) ** 2).sum())
        return dict(uA=uA, uB=uB, d=uB / (1 + uB), c=PI * 1.0, psi=float("nan"), sse=sse, n=2 * n * K)
    if byq:
        rho = np.median(np.array([_leavers(A[q:q + 1]) / _leavers(B[q:q + 1]) for q in range(n)]), axis=0)
    else:
        rho = _leavers(A) / _leavers(B)
    rho_all = float(_leavers(A).sum() / _leavers(B).sum())
    best = None
    grid = [psi_fixed] if psi_fixed is not None else np.arange(0.0, 0.951, 0.01)
    for psi in grid:
        d = np.clip((rho - 1) / np.maximum(rho - psi, 1e-6), 0.0, 0.95)
        if pool > 0:
            d = (1 - pool) * d + pool * min(max((rho_all - 1) / max(rho_all - psi, 1e-6), 0.0), 0.95)
        uB = d / (1 - d); uA = psi * d / (1 - psi * d)
        rA = bA + MA @ uA; rB = bB + MB @ uB
        c = 0.5 * (rA.mean(0) + rB.mean(0))
        sse = float(((rA - c) ** 2).sum() + ((rB - c) ** 2).sum())
        if best is None or sse < best["sse"]:
            best = dict(uA=uA, uB=uB, d=d, c=c, psi=float(psi), sse=sse, n=2 * n * K)
    return best


def p_correct(O, u):
    """a study table put back on the vote really cast: each declared switcher cell grossed by the odds of the party
    left, the same people taken off the diagonal of the party named."""
    Tm = O.astype(float).copy()
    off = O[:K, :K].astype(float).copy(); off[IDX, IDX] = 0.0
    mv = off * u[:, None]
    Tm[:K, :K] += mv
    Tm[IDX, IDX] -= mv.sum(0)
    return np.clip(Tm, 1e-9, None)


def _rdiff(a):
    """block-to-block change of a share as a fraction of its mid level (the change of its log, safe at zero)."""
    m = 0.5 * (a[1:] + a[:-1])
    return np.where(m > 0, (a[1:] - a[:-1]) / np.maximum(m, 1e-12), 0.0)


def theta_fit(halves, nq, lam=1.0, own_term=False, rounds=14):
    """the chance of naming no party for every (former vote, party) cell. The odds are taken as a product, a factor
    of the group that moves from block to block and a factor B of the party leant to, so within a block a group's
    undeclared are its named respondents times those odds, cell by cell: the group's factor in a block is its
    undeclared share over its named shares weighted by B. A cell's named share then moves, block to block, as
    1 / (1 + factor x B), and B is right for a party when that predicted movement accounts for the whole of the
    observed one, over every group at once (the ratio gam of the two, pooled by named counts, is 1). The study's
    two arms are independent halves of each week's sample: one half's predicted movement is set against the other
    half's observed shares, so their sampling errors do not meet in the ratio. lam mixes the product with each
    cell's own ratio; own_term gives those still with their 2022 party one common multiple of their own."""
    G = K + 1
    eye = np.zeros((G, K), bool); eye[IDX, IDX] = True
    ys = [_rdiff(sq) for sq, _ in halves]
    ys = [y - y.mean(0) for y in ys]
    w = np.mean([sq.mean(0) for sq, _ in halves], axis=0) * np.asarray(nq)[:, None]
    B = np.ones(K); om = 1.0
    for it in range(rounds + 1):
        Bm = np.where(eye, om, 1.0) * B[None, :]
        zs = []; Abar = np.zeros(G)
        for sq, Uq in halves:
            A = Uq / np.maximum((sq * Bm[None]).sum(2), 1e-12)                  # blocks x groups
            dz = np.diff(np.log1p(A[:, :, None] * Bm[None]), axis=0)
            zs.append(dz - dz.mean(0)); Abar += A.mean(0) / len(halves)
        if len(halves) == 2:
            num = -0.5 * ((zs[0] * ys[1]).sum(0) + (zs[1] * ys[0]).sum(0)); den = (zs[0] * zs[1]).sum(0)
            ok = den > 0.25 * np.sqrt((zs[0] ** 2).sum(0) * (zs[1] ** 2).sum(0))
        else:
            num = -(zs[0] * ys[0]).sum(0); den = (zs[0] ** 2).sum(0); ok = den > 0
        k = Abar[:, None] * Bm
        und = k / (1 + k)
        if it == rounds:
            break
        use = ok & (w >= THIN) & (~eye if own_term else True)
        gam = (w * use * num).sum(0) / np.maximum((w * use * den).sum(0), 1e-12)
        ub = (w * use * den * und).sum(0) / np.maximum((w * use * den).sum(0), 1e-12)
        B = B * np.clip(gam, 0.25, 4.0) ** (0.7 / (1 - ub))
        B = B / B[0]
        if own_term:
            u2 = ok & eye & (w >= THIN)
            g1 = (w * u2 * num).sum() / max((w * u2 * den).sum(), 1e-12)
            u1 = (w * u2 * den * und).sum() / max((w * u2 * den).sum(), 1e-12)
            om = om * float(np.clip(g1, 0.25, 4.0)) ** (0.7 / (1 - u1))
    out = und
    if lam < 1.0:
        gcell = np.where(ok, num / np.where(ok, den, 1.0), 1.0)
        kown = k * np.clip(gcell, 0.25, 4.0) ** (1.0 / (1 - und))
        out = lam * und + (1 - lam) * kown / (1 + kown)
    return np.clip(out, 1e-4, 0.995)


def move_gap(halves, nq, kind, M):
    """how far the block-to-block movement of the named shares sits from what an account's split of the undeclared
    predicts: for every party, the observed movement of its cells as a multiple of the predicted one, pooled over
    the groups by named counts (1 when the account is right); returned as the root mean square departure from 1
    over the parties, weighted by their named counts, per cent. kind "odds": the account holds a chance of naming
    none for every cell (M), each group's factor set block by block; kind "alloc": the account splits each
    group's undeclared by fixed shares (M)."""
    num = np.zeros(K); den = np.zeros(K); wc = np.zeros(K)
    for sq, Uq in halves:
        obs = _rdiff(sq)
        if kind == "odds":
            k0 = M / (1.0 - M)
            f = Uq / np.maximum((sq * k0[None]).sum(2), 1e-12)
            pred = -np.diff(np.log1p(f[:, :, None] * k0[None]), axis=0)
        else:
            mid = 0.5 * (sq[1:] + sq[:-1])
            pred = -M[None] * np.diff(Uq, axis=0)[:, :, None] / np.maximum(mid, 1e-9)
        obs = obs - obs.mean(0); pred = pred - pred.mean(0)
        w = sq.mean(0) * np.asarray(nq)[:, None] / len(halves)
        w = w * (w >= THIN / 2.0)
        num += (w * (pred * obs).sum(0)).sum(0); den += (w * (pred ** 2).sum(0)).sum(0); wc += w.sum(0)
    gam = num / np.maximum(den, 1e-12)
    return 100.0 * float(np.sqrt((wc * (gam - 1.0) ** 2).sum() / wc.sum()))


def base_of(s, U, TH):
    """the leaning of every group in one quarter: within a group the undeclared are the named times the cell's odds
    of naming none, so one factor per group on those odds meets the group's undeclared share exactly."""
    k0 = TH / (1.0 - TH)
    f = U / np.maximum((s * k0).sum(1), 1e-12)
    k = f[:, None] * k0
    q = s * (1.0 + k)
    return q / q.sum(1, keepdims=True), k / (1.0 + k)


def endpoint(y, Lw, deg=1):
    """the level of a weekly series in its last week: a straight line through the last Lw weeks (deg 0: their mean)."""
    t = np.arange(-Lw + 1, 1.0)
    if deg == 0:
        return y[-Lw:].mean(0)
    return np.polyval(np.polyfit(t, y[-Lw:], deg), 0.0)


def _odds(u):
    u = np.clip(u, 1e-6, 0.995)
    return u / (1.0 - u)


def model(q, rho, r, d, und, Ug_obs=None, it=3):
    """a house's release as an account predicts it; each former-vote group's undeclared structure scaled by one
    factor to the group's published undeclared share."""
    f = np.ones(K + 1)
    for _ in range(it if Ug_obs is not None else 0):
        st, U, Ug = publish(table_probs(q, rho, r, d, oscale(und, f)))
        f = f * _odds(Ug_obs) / _odds(Ug)
    st, U, Ug = publish(table_probs(q, rho, r, d, oscale(und, f)))
    return st, U, f


def invert(e_st, e_ug, qb, undb, rho, r, d, s2, iters=60):
    """the preference by 2022 vote that makes the account reproduce a house's election-week release: the base
    quarter's columns scaled, each group's undeclared factor matched."""
    s = np.ones(K); f = np.ones(K + 1)
    for _ in range(iters):
        q = qb * s; q = q / q.sum(1, keepdims=True)
        st, U, Ug = publish(table_probs(q, rho, r, d, oscale(undb, f)))
        s = s * e_st / np.maximum(st, 1e-9)
        if s2:
            f = f * _odds(e_ug) / _odds(Ug)
    q = qb * s; q = q / q.sum(1, keepdims=True)
    return rho @ q, q, f


def structure(W, s1=True, s2=True, psi_fixed=None, arm="both", hfull=None, pool=0.0, q0=0, lq0=0, lam=1.0,
              c_fixed=False, xq=4, byq=False, blk=BLK, own_term=False, fit=None, TH0=None):
    """the structure study read by one account: misreport chances, tables on the vote really cast, the leaning and
    the undeclared chances of every group in every study quarter."""
    cA, cB = W["P"]["cA"], W["P"]["cB"]
    if fit is not None:                                    # diagnostics only: a misreport fit handed in
        f = dict(fit)
    elif s1:
        f = p_fit(cA, cB, psi_fixed, q0, c_fixed, pool, byq)
        if q0:                                             # the gap is read on every quarter, whatever the fit used
            MA, bA = _mis(cA); MB, bB = _mis(cB)
            f["sse"] = float(((bA + MA @ f["uA"] - f["c"]) ** 2).sum() + ((bB + MB @ f["uB"] - f["c"]) ** 2).sum())
            f["n"] = 2 * NQP * K
    else:                                                  # recall taken as filed: response alone sets its shares
        bA = _mis(cA)[1]; bB = _mis(cB)[1]; cbar = 0.5 * (bA.mean(0) + bB.mean(0))
        f = dict(uA=np.zeros(K), uB=np.zeros(K), d=np.zeros(K), c=PI * 1.0, psi=float("nan"),
                 sse=float(((bA - cbar) ** 2).sum() + ((bB - cbar) ** 2).sum()), n=2 * NQP * K)
    if arm == "A":
        Tq = np.array([p_correct(cA[q], f["uA"]) for q in range(NQP)])
    else:
        Tq = np.array([p_correct(cA[q], f["uA"]) + p_correct(cB[q], f["uB"]) for q in range(NQP)])
    tot = Tq.sum(2)
    sq = Tq[:, :, :K] / tot[:, :, None]; Uq = Tq[:, :, UND] / tot
    TH = None
    wA, wB = W["P"]["wA"], W["P"]["wB"]

    def halves_of(b, skip=0):                              # whole blocks, counted back from the study's last week
        nb = (wA.shape[0] - skip * QW) // b
        w0 = wA.shape[0] - nb * b
        parts = [np.array([p_correct(w[w0 + j * b:w0 + (j + 1) * b].sum(0), u) for j in range(nb)])
                 for w, u in ((wA, f["uA"]), (wB, f["uB"]))][:1 if arm == "A" else 2]
        tots = [P.sum(2) for P in parts]
        return [(P[:, :, :K] / t[:, :, None], P[:, :, UND] / t) for P, t in zip(parts, tots)], sum(t.mean(0) for t in tots)
    dec = sq[-1] / sq[-1].sum(1, keepdims=True)
    if s2 and hfull is None:
        hv, nq = halves_of(blk, lq0)
        TH = theta_fit(hv, nq, lam, own_term) if TH0 is None else TH0     # TH0: the world's own account only
        bq = [base_of(sq[q], Uq[q], TH) for q in range(NQP)]
        qq = np.array([b[0] for b in bq]); und = np.array([b[1] for b in bq])
        kind, M = "odds", TH
    elif s2:
        L = dec.copy()
        if isinstance(hfull, np.ndarray):                  # a split of every group's undeclared handed in
            L = hfull
        elif hfull == "leavers":                           # split like the group's named who left the 2022 party
            L[IDX, IDX] = 0.0; L = L / L.sum(1, keepdims=True)
        else:
            L[:K] = hfull * np.eye(K) + (1 - hfull) * dec[:K]
        qq = sq + L[None] * Uq[:, :, None]
        und = np.where(qq > 1e-9, L[None] * Uq[:, :, None] / np.maximum(qq, 1e-9), 0.0)
        kind, M = "alloc", L
    else:
        qq = sq / sq.sum(2, keepdims=True); und = np.zeros_like(qq)
        kind, M = "alloc", dec
    hv0, nq0 = halves_of(EVAL_BLK)
    mgap = move_gap(hv0, nq0, kind, M)
    d = f["d"]
    kap = d / d.mean() if d.mean() > 0 else np.ones(K)
    r = norm_r(f["c"] / PI)
    cnt = cA + cB
    xs = float(np.mean([cnt[q][X].sum() / cnt[q].sum() for q in range(NQP)][-xq:]))
    rho = np.append(PI * (1 - xs), xs)
    i_lib, i_lnk = NAMES.index("LIB"), NAMES.index("LNK")
    kept = 100.0 * float(Tq[-1][i_lib, i_lib] / Tq[-1][i_lib, :K].sum())
    lean = (qq[-1] - sq[-1]) * tot[-1][:, None]
    lean_lnk = 100.0 * float(lean[:, i_lnk].sum() / max(lean.sum(), 1e-12)) if s2 else None
    if lean_lnk is None:                                   # the undeclared read as their group's declared
        lean_lnk = 100.0 * float((dec[:, i_lnk] * Uq[-1] * tot[-1]).sum() / (Uq[-1] * tot[-1]).sum())
    return dict(psi=f["psi"], c=f["c"], d=d, kap=kap, r=r, rho=rho, qq=qq, und=und, TH=TH, sq=sq, Uq=Uq, s1=s1,
                s2=s2, kept=kept, lean=lean_lnk, gap=(f["sse"], f["n"]), mgap=mgap)


def house_quarters(o):
    st = o["st"] / 100.0; ug = o["ug"] / 100.0
    return (np.array([st[q * QW:(q + 1) * QW].mean(0) for q in range(QS, NQ)]),
            np.array([ug[q * QW:(q + 1) * QW].mean(0) for q in range(QS, NQ)]))


def account_sse(S, st_q, ug_q, dl, q1=0):
    d = np.minimum(0.9, dl * S["kap"]); e = 0.0
    for q in range(q1, NQP):
        st, U, f = model(S["qq"][q], S["rho"], S["r"], d, S["und"][q], ug_q[q] if S["s2"] else None)
        e += float(((st - st_q[q]) ** 2).sum())
    return e


def fit_delta(st_q, ug_q, S, q1=0):
    """one misreport scale per house: the house's quarterly releases against the account's, on a refined grid."""
    if not S["s1"]:
        return 0.0, account_sse(S, st_q, ug_q, 0.0, q1)
    grid = np.arange(0.0, 0.81, 0.08); v = [account_sse(S, st_q, ug_q, x, q1) for x in grid]
    c = grid[int(np.argmin(v))]
    for step in (0.02, 0.005):
        grid = np.clip(np.arange(c - 4 * step, c + 4.01 * step, step), 0, 0.9)
        v = [account_sse(S, st_q, ug_q, x, q1) for x in grid]
        c = grid[int(np.argmin(v))]
    return float(c), float(min(v))


def forecast(W, Lw=8, deg=1, base="last", wts="n", dq1=0, anchor=False, houses=None, override=None, detail=False,
             S=None, **kw):
    """the election-week share of every party under one account: the study read (structure), each house's scale
    fitted, each house's election-week release inverted, the houses pooled by sample size."""
    if S is None:
        S = structure(W, **kw)
    qb = S["qq"][-1] if base == "last" else (S["qq"][-1] + S["qq"][-2]) / 2
    ub = S["und"][-1] if base == "last" else (S["und"][-1] + S["und"][-2]) / 2
    est = []; wt = []; out = {}; sse = 0.0
    for h, o in W["houses"].items():
        if houses is not None and h not in houses:
            continue
        st = o["st"] / 100.0; ug = o["ug"] / 100.0
        st_q, ug_q = house_quarters(o)
        dl, e = fit_delta(st_q, ug_q, S, dq1)
        sse += e
        d = np.minimum(0.9, dl * S["kap"])
        s2 = S["s2"] and override is None
        if override is not None:
            e_st = override[h]
        else:
            e_st = np.clip(endpoint(st, Lw, deg), 1e-4, None)
        e_st = e_st / e_st.sum()
        e_ug = np.clip(endpoint(ug, Lw, deg), 1e-4, 0.95)
        und = ub if s2 else np.zeros_like(ub)
        v, qT, f = invert(e_st, e_ug, qb, und, S["rho"], S["r"], d, s2)
        if anchor:                # the study's own last quarter, moved by the house's change on the same account
            v0 = invert(st_q[-1] / st_q[-1].sum(), np.clip(ug_q[-1], 1e-4, 0.95), S["qq"][-1], S["und"][-1] if s2 else und,
                        S["rho"], S["r"], d, s2)[0]
            v = S["rho"] @ S["qq"][-1] + (v - v0)
        out[h] = dict(delta=dl, v=v, q=qT)
        est.append(v); wt.append(o["n"] if wts == "n" else 1.0)
    wt = np.array(wt, float) / np.sum(wt)
    v = (np.array(est) * wt[:, None]).sum(0)
    if detail:
        nobs = len(est) * (NQP - dq1) * K
        return v, dict(S=S, houses=out, rms_h=100.0 * float(np.sqrt(sse / nobs)), rms_m=S["mgap"],
                       rms_s=100.0 * float(np.sqrt(S["gap"][0] / S["gap"][1])),
                       rms=100.0 * float(np.sqrt((sse + S["gap"][0]) / (nobs + S["gap"][1]))))
    return v


# ------------------------------------------------------------------- the routes a run builds from the same files
def pooled(W, f, wts="n"):
    v = np.array([f(o) for o in W["houses"].values()])
    n = np.array([o["n"] if wts == "n" else 1.0 for o in W["houses"].values()], float)
    return (v * (n / n.sum())[:, None]).sum(0)


def face_value(W, Lw=8, deg=1, wts="n"):
    return pooled(W, lambda o: endpoint(o["st"] / 100.0, Lw, deg), wts)


def movement(W, Lw=8):
    """the houses' change from the study's last quarter to election week, as published."""
    return pooled(W, lambda o: endpoint(o["st"] / 100.0, Lw, 1) - (o["st"][(NQ - 1) * QW:NQ * QW] / 100.0).mean(0))


def _colshare(O, w):
    v = (O[:, :K] * w[:, None]).sum(0)
    return v / v.sum()


def _pi_weights(O):
    x = O[X].sum() / O.sum()
    return np.append(PI * (1 - x) / (O[:K].sum(1) / O.sum()), 1.0)


def study_level(W, how, alloc=None):
    """the study's last quarter read directly and carried to election week by the houses' published change.
    how: weighted (both arms, to the 2022 result), armA (the recall-first arm, weighted), raw (no weights),
    first (response weights taken from the study's first quarter and held). alloc: a leaning matrix by recalled
    group for the undeclared (None: left out, the named shares as they stand)."""
    cA, cB = W["P"]["cA"], W["P"]["cB"]
    O = (cA[-1] if how == "armA" else cA[-1] + cB[-1]).astype(float)
    if alloc is not None:
        O = O.copy(); O[:, :K] += alloc * O[:, UND][:, None]
    if how == "raw":
        w = np.ones(K + 1)
    elif how == "first":
        w = _pi_weights((cA[0] + cB[0]).astype(float)) * (1.0)
    else:
        w = _pi_weights(O)
    return _colshare(O, w) + movement(W)


def house_effects(W, L=26):
    """the standard aggregation: every house's last 26 weeks on a common quadratic path with a house effect, the
    effects anchored on the structure study's own weighted reading of its last quarter."""
    t = np.arange(-L + 1, 1.0)
    hs = list(W["houses"])
    Xd = []; Y = []
    for j, h in enumerate(hs):
        st = W["houses"][h]["st"][-L:] / 100.0
        D = np.zeros((L, 3 + len(hs))); D[:, 0] = 1; D[:, 1] = t; D[:, 2] = t ** 2; D[:, 3 + j] = 1
        Xd.append(D); Y.append(st)
    Xd = np.vstack(Xd); Y = np.vstack(Y)
    Xd = np.vstack([Xd, np.concatenate([[0, 0, 0], np.ones(len(hs))])[None] * 1e3])       # effects sum to zero
    Y = np.vstack([Y, np.zeros((1, K))])
    b = np.linalg.lstsq(Xd, Y, rcond=None)[0]
    level = b[0]
    cA, cB = W["P"]["cA"], W["P"]["cB"]
    O = (cA[-1] + cB[-1]).astype(float)
    bench = _colshare(O, _pi_weights(O))
    housemean = pooled(W, lambda o: (o["st"][(NQ - 1) * QW:NQ * QW] / 100.0).mean(0), wts="eq")
    v = level + (bench - housemean)
    return v / v.sum(), level / level.sum()


def weighted_all(o):
    """a house's weighted shares among all respondents, its undeclared by group as shares of all, weekly."""
    st = o["st"] / 100.0; ud = o["ud"] / 100.0; ug = o["ug"] / 100.0
    a = (ug[:, :K] * PI).sum(1)
    x = float(np.median((ud - a) / np.maximum(ug[:, X] - a, 1e-6)))
    x = min(max(x, 0.02), 0.4)
    size = np.append(PI * (1 - x), x)
    return st * (1 - ud)[:, None], ug * size, ud


def total_regression(W, window, Lw=8, trend=1):
    """every party's weighted share among all respondents regressed on the house's undeclared share over a window
    (with a time trend of the given degree), carried to no one undeclared. Returns each house's shares and the
    split of the undeclared it implies for LNK."""
    out = {}; sp = []
    for h, o in W["houses"].items():
        N, UG, ud = weighted_all(o)
        t = np.arange(-window + 1, 1.0) / float(window)
        D = np.column_stack([ud[-window:], np.ones(window)] + [t ** k for k in range(1, trend + 1)])
        b = np.linalg.lstsq(D, N[-window:], rcond=None)[0][0]
        a = np.clip(endpoint(N, Lw) - b * endpoint(ud, Lw), 1e-4, None)
        out[h] = a / a.sum(); sp.append(-b[NAMES.index("LNK")] / (-b).sum())
    return out, 100.0 * float(np.mean(sp))


def group_regression(W, start=QS * QW, Lw=8):
    """the same on the ten group undeclared shares together: each party's share among all respondents regressed
    on them over the study's span, every group carried to none undeclared. Returns each house's shares, the split
    of the undeclared it implies for LNK, and the split of every group's undeclared (the houses' mean)."""
    out = {}; sp = []; Ls = []
    for h, o in W["houses"].items():
        N, UG, ud = weighted_all(o)
        n = T - start; t = np.linspace(-1, 1, n)
        D = np.column_stack([UG[start:], np.ones(n), t, t ** 2, t ** 3])
        b = np.linalg.lstsq(D, N[start:], rcond=None)[0][:K + 1]
        add = -(endpoint(UG, Lw) @ b)
        a = np.clip(endpoint(N, Lw) + add, 1e-4, None)
        out[h] = a / a.sum(); sp.append(add[NAMES.index("LNK")] / add.sum()); Ls.append(-b)
    L = np.clip(np.mean(Ls, axis=0), 0.0, None)
    return out, 100.0 * float(np.mean(sp)), L / np.maximum(L.sum(1, keepdims=True), 1e-9)


def _study_blocks(W, f, b):
    """the study's weekly tables in whole blocks of b weeks counted back from its last week, recall put back with the
    misreport odds f (zeros: recall as filed), by arm: named shares and undeclared share inside each recalled group."""
    out = []
    for w, u in ((W["P"]["wA"], f["uA"]), (W["P"]["wB"], f["uB"])):
        nb = w.shape[0] // b; w0 = w.shape[0] - nb * b
        P = np.array([p_correct(w[w0 + j * b:w0 + (j + 1) * b].sum(0), u) for j in range(nb)])
        out.append(P)
    return out


def study_regression(W, f, b=4, mode="diff", trend=2, cross=False):
    """the split of the undeclared a regression on the study's own tables gives: inside each recalled group, each
    party's named share on the group's undeclared share (block-to-block changes, or levels with a polynomial trend),
    plain on the two arms together or one arm's shares on the undeclared share instrumented by the other arm's. The
    slopes, signed and scaled to one, are the shares of the group's undeclared sent to each party."""
    PA, PB = _study_blocks(W, f, b)
    sh = lambda P: (P[:, :, :K] / P.sum(2)[:, :, None], P[:, :, UND] / P.sum(2))
    L = np.zeros((K + 1, K))
    for g in range(K + 1):
        def prep(s, U):
            if mode == "diff":
                x, y = np.diff(U[:, g]), np.diff(s[:, g, :], axis=0)
            else:
                n = U.shape[0]; t = np.linspace(-1, 1, n)
                D = np.column_stack([np.ones(n)] + [t ** k for k in range(1, trend + 1)])
                res = lambda v: v - D @ np.linalg.lstsq(D, v, rcond=None)[0]
                x, y = res(U[:, g]), res(s[:, g, :])
            return x - x.mean(), y - y.mean(0)
        if cross:
            (xa, ya), (xb, yb) = prep(*sh(PA)), prep(*sh(PB))
            den = (xa * xb).sum()
            bb = 0.5 * ((xb[:, None] * ya).sum(0) + (xa[:, None] * yb).sum(0)) / den if den > 0 else np.zeros(K)
        else:
            x, y = prep(*sh(PA + PB))
            bb = (x[:, None] * y).sum(0) / (x * x).sum()
        L[g] = -bb
    L = np.clip(L, 0, None)
    return L / np.maximum(L.sum(1, keepdims=True), 1e-9)


STUDY_REG = [(mode, trend, b, cross) for mode, trend in (("diff", 0), ("level", 2), ("level", 3)) for b in (2, 4, 6)
             for cross in (False, True)]


def cross_house(W, Lw=8, span=52):
    """the houses set against each other: every party's published share against the house's undeclared share over
    the last year, the line carried to no one undeclared."""
    hs = list(W["houses"].values())
    xs = np.array([o["ud"][-span:].mean() / 100.0 for o in hs])
    ys = np.array([o["st"][-span:].mean(0) / 100.0 for o in hs])
    xc = xs - xs.mean()
    slope = (xc[:, None] * (ys - ys.mean(0))).sum(0) / (xc * xc).sum()
    v = face_value(W, Lw) - slope * pooled(W, lambda o: np.array([endpoint(o["ud"] / 100.0, Lw)]))[0]
    v = np.clip(v, 1e-4, None)
    gain = np.clip(-slope, 0, None)
    return v / v.sum(), 100.0 * float(gain[NAMES.index("LNK")] / max(gain.sum(), 1e-9))


def lowest_house(W, Lw=8):
    """the house with the fewest undeclared in the last quarter, alone."""
    h = min(W["houses"], key=lambda k: W["houses"][k]["ud"][-QW:].mean())
    return endpoint(W["houses"][h]["st"] / 100.0, Lw), h


def world_gap(W):
    """what the world's own account leaves on three record sets: the houses' quarterly published shares against
    their expectation; the study's recalled-vote shares by arm and quarter, put back on the vote really cast with
    the study's own misreport chances, against their mean; and the block-to-block movement of the study's named
    shares against the movement the world's own chances of naming no party predict."""
    e = 0.0; n = 0
    for o in W["houses"].values():
        st = o["st"] / 100.0
        a = np.array([st[q * QW:(q + 1) * QW].mean(0) for q in range(QS, NQ)])
        b = np.array([o["est"][q * QW:(q + 1) * QW].mean(0) for q in range(QS, NQ)])
        e += float(((a - b) ** 2).sum()); n += a.size
    ps, pm = _own_study_gap(W)
    return 100.0 * float(np.sqrt(e / n)), ps, pm


def _own_study_gap(W):
    P = W["P"]
    uA = P["dA"] / (1 - P["dA"]); uB = P["d"] / (1 - P["d"])
    MA, bA = _mis(P["cA"]); MB, bB = _mis(P["cB"])
    rA = bA + MA @ uA; rB = bB + MB @ uB
    c = 0.5 * (rA.mean(0) + rB.mean(0))
    es = float(((rA - c) ** 2).sum() + ((rB - c) ** 2).sum()); ns = rA.size + rB.size
    k = W["g"][QS * QW:NQ * QW].mean(0)[:, None] * PHI_DEST[None, :]
    S = structure(W, fit=dict(uA=uA, uB=uB, d=P["d"], c=c, psi=PSI, sse=es, n=ns), TH0=k / (1 + k))
    return 100.0 * float(np.sqrt(es / ns)), S["mgap"]


def sampling_floor(W, reps=FLOOR_REPS):
    """what sampling alone leaves on the study's two record sets: the study's weekly tables drawn afresh from the
    world's own cell chances, the world's own account read on each draw. Returns the mean and the standard
    deviation of the two gaps over the draws."""
    rng = np.random.default_rng([W["seed"], 77])
    P = W["P"]; half = P_HOUSE["n"] // 2; out = []
    for _ in range(reps):
        wA = np.array([rng.multinomial(half, p.ravel()).reshape(K + 1, K + 1) for p in P["ppA"]], float)
        wB = np.array([rng.multinomial(half, p.ravel()).reshape(K + 1, K + 1) for p in P["ppB"]], float)
        cA = wA.reshape(NQP, QW, K + 1, K + 1).sum(1); cB = wB.reshape(NQP, QW, K + 1, K + 1).sum(1)
        W2 = dict(W); W2["P"] = dict(P, wA=wA, wB=wB, cA=cA, cB=cB)
        out.append(_own_study_gap(W2))
    out = np.array(out)
    return out.mean(0), out.std(0, ddof=1)


# ----------------------------------------------------------------------------------------------- the core
BATTERY = [
    ("window 6 weeks", dict(Lw=6)),
    ("window 10 weeks", dict(Lw=10)),
    ("window 12 weeks", dict(Lw=12)),
    ("mean of the last 3 weeks", dict(Lw=3, deg=0)),
    ("base: mean of the last two quarters", dict(base="mean2")),
    ("reticence half pooled", dict(lam=0.5)),
    ("reticence, a multiple of their own for 2022 loyalists", dict(own_term=True)),
    ("reticence from 2-week blocks", dict(blk=2)),
    ("reticence from 3-week blocks", dict(blk=3)),
    ("reticence from 5-week blocks", dict(blk=5)),
    ("reticence from 6-week blocks", dict(blk=6)),
    ("reticence from the study's second quarter on", dict(lq0=1)),
    ("house scale from the third quarter on", dict(dq1=2)),
    ("houses pooled equally", dict(wts="eq")),
    ("misreport fit from the second quarter on", dict(q0=1)),
    ("non-voter share from two quarters", dict(xq=2)),
    ("study level, each house's modelled change", dict(anchor=True)),
    ("arm ratio as the median of the quarterly ratios", dict(byq=True)),
]
REG_WINDOWS = (26, 39, 52, 78, 104, 130, T - QS * QW)      # weeks of the houses' series a regression is run on
FIG = ["KEPT", "LEAN"]            # the two study-level figures: LIB's kept 2022 vote, LNK's share of the undeclared


def pct(v):
    return {m: float(100.0 * v[j]) for j, m in enumerate(MEMBERS)}


def call_of(mm):
    return tuple(int(mm[m] >= LINE) for m in MEMBERS)


def world_figures(W):
    """the two study-level figures as the world holds them, in the study's last quarter."""
    i_lib, i_lnk = NAMES.index("LIB"), NAMES.index("LNK")
    one = np.ones(K + 1); num = den = ln = lt = 0.0
    for t in range((NQ - 1) * QW, NQ * QW):
        S = (RHO * np.append(W["P"]["r"], 1.0))[:, None] * W["Q"][t]
        S = S / S.sum(); u = und_of(W["g"][t], one)
        dec = S * (1 - u)
        num += dec[i_lib, i_lib]; den += dec[i_lib].sum()
        ln += (S * u)[:, i_lnk].sum(); lt += (S * u).sum()
    return 100.0 * num / den, 100.0 * ln / lt


def build(seed=SEED):
    W = build_world(seed)
    truth = pct(W["V"][-1])
    kept_true, lean_true = world_figures(W)

    own = world_gap(W)
    fmean, fsd = sampling_floor(W)

    def zgap(ps, pm):                 # distance from what sampling alone leaves, in its standard deviations
        return float(np.sqrt(((ps - fmean[0]) / fsd[0]) ** 2 + ((pm - fmean[1]) / fsd[1]) ** 2))

    def acc(override=None, lean=None, **kw):
        v, d = forecast(W, detail=True, override=override, **kw)
        return dict(m=pct(v), v=v, KEPT=d["S"]["kept"], LEAN=d["S"]["lean"] if lean is None else lean, d=d,
                    gap=zgap(d["rms_s"], d["rms_m"]))

    def plain(v, src, lean=None, kept=None):
        return dict(m=pct(v), v=v, KEPT=src["KEPT"] if kept is None else kept, LEAN=src["LEAN"] if lean is None else lean)

    G = acc(); L1 = acc(s1=False); L2 = acc(s2=False); L12 = acc(s1=False, s2=False)
    fam = [(lab, acc(**kw)) for lab, kw in BATTERY]
    kept_A = structure(W, s1=False, s2=False, arm="A")["kept"]

    over1 = acc(c_fixed=True)                 # the whole recall gap read as misreport
    over2 = acc(hfull=1.0)                    # every undeclared sent back to the 2022 party
    psi0 = acc(psi_fixed=0.0)                 # the recall-first arm taken as clean
    flat = acc(pool=1.0)                      # one misreport rate for every party, fitted on the study and by house

    direct = plain(pooled(W, lambda o: o["st"][-1] / 100.0), L12)
    rig_v, rig0_v = house_effects(W)
    rig = plain(rig_v, L12)

    # the leaning the golden fits, by recalled group as the study files it (for the study-level shortcuts)
    S_rep = structure(W, s1=False)
    O_last = (W["P"]["cA"][-1] + W["P"]["cB"][-1]).astype(float)
    lean_m = S_rep["qq"][-1] - O_last[:, :K] / O_last.sum(1, keepdims=True)
    alloc_g = lean_m / np.maximum(lean_m.sum(1, keepdims=True), 1e-9)

    # one-fact shortcuts, the other stump at the golden
    short1 = {"misreport set so the recalled shares meet the 2022 result": over1,
              "the study's unweighted table": plain(study_level(W, "raw", alloc_g), G, kept=L12["KEPT"]),
              "the recall-first arm, weighted": plain(study_level(W, "armA", alloc_g), G, kept=kept_A),
              "response weights of the study's first quarter": plain(study_level(W, "first", alloc_g), G, kept=L12["KEPT"])}
    tr_all, sp_all = total_regression(W, T - QS * QW)
    ch_v, ch_sp = cross_house(W)
    lo, lo_h = lowest_house(W)
    short2 = {"every undeclared to the 2022 party": over2,
              "three in four undeclared to the 2022 party": acc(hfull=0.75),
              "half the undeclared to the 2022 party": acc(hfull=0.5),
              "one in four undeclared to the 2022 party": acc(hfull=0.25),
              "the undeclared split like their group's named": acc(hfull=0.0),
              "the undeclared split like their group's leavers": acc(hfull="leavers"),
              "the houses set against each other": acc(s2=False, override={h: ch_v for h in W["houses"]}, lean=ch_sp),
              "the house with the fewest undeclared, alone": acc(s2=False, override={h: lo for h in W["houses"]})}
    gr_all, gr_sp, gr_L = group_regression(W)
    reg_split = acc(hfull=gr_L)              # the group regression's split of the undeclared, read on the study's tables
    # S2 fitted at a coarser grain on the houses' own series (S1 at the golden): estimators, not one-step fixes
    coarse = {"shares on the ten group undeclared shares": acc(s2=False, override=gr_all, lean=gr_sp)}
    for wdw in REG_WINDOWS:
        for tr in (0, 1, 2):
            ov, sp = total_regression(W, wdw, trend=tr)
            coarse["shares on the undeclared share, %d weeks, trend %d" % (wdw, tr)] = acc(s2=False, override=ov, lean=sp)

    # the split a regression on the study's own tables gives (the reflex for an unlabelled pool), S1 at the golden
    f_g = p_fit(W["P"]["cA"], W["P"]["cB"]); f_0 = dict(uA=np.zeros(K), uB=np.zeros(K))
    sreg = {}; sreg0 = {}
    for mode, trend, b, cross in STUDY_REG:
        lab = "%s%s, %d-week blocks%s" % ("changes" if mode == "diff" else "levels, trend %d" % trend, "", b,
                                         ", across arms" if cross else "")
        sreg[lab] = acc(hfull=study_regression(W, f_g, b, mode, trend, cross))
        sreg0[lab] = acc(s1=False, hfull=study_regression(W, f_0, b, mode, trend, cross))
    sreg_near = min(sreg, key=lambda k: abs(sreg[k]["gap"] - zgap(own[1], own[2])))

    runs = {}
    runs["generous"] = acc(c_fixed=True, hfull=1.0)
    runs["generous:arm gap and homing"] = acc(psi_fixed=0.0, hfull=1.0)
    runs["generous:one rate and homing"] = acc(pool=1.0, hfull=1.0)
    runs["hedge"] = L12
    for lab, v in (("window 4", face_value(W, 4)), ("window 13", face_value(W, 13)), ("window 26", face_value(W, 26)),
                   ("mean of 4 weeks", face_value(W, 4, 0)), ("houses equal", face_value(W, 8, 1, "eq")),
                   ("house effects", rig0_v), ("anchored on the study", rig_v),
                   ("study weighted", study_level(W, "weighted")), ("study unweighted", study_level(W, "raw")),
                   ("study first-quarter weights", study_level(W, "first"))):
        runs["hedge:" + lab] = plain(v, L12)
    runs["hedge:study recall-first arm"] = plain(study_level(W, "armA"), L12, kept=kept_A)
    for h, o in W["houses"].items():
        runs["hedge:house " + h] = plain(endpoint(o["st"] / 100.0, 8), L12)
    runs["cutoff"] = plain(lo, L12)
    runs["cutoff:houses set against each other"] = plain(ch_v, L12, lean=ch_sp)
    hs = list(W["houses"])
    n = np.array([W["houses"][h]["n"] for h in hs], float)
    for wdw in REG_WINDOWS:
        for tr in (0, 1, 2):
            ov, sp = total_regression(W, wdw, trend=tr)
            runs["cutoff:regression %d weeks, trend %d" % (wdw, tr)] = plain(
                (np.array([ov[h] for h in hs]) * (n / n.sum())[:, None]).sum(0), L12, lean=sp)
    for hf in (0.25, 0.5, 0.75, 1.0):
        runs["cutoff:homing %.2f" % hf] = acc(s1=False, hfull=hf)
    runs["cutoff:undeclared split like their group's leavers"] = acc(s1=False, hfull="leavers")
    for pl in (1.0, 0.75, 0.5, 0.25):
        runs["cutoff:odds pooled %.2f, named shares" % pl] = acc(pool=pl, s2=False)
    n_h = np.array([W["houses"][h]["n"] for h in hs], float)
    runs["cutoff:regression on group shares, recall as filed"] = plain(
        (np.array([gr_all[h] for h in hs]) * (n_h / n_h.sum())[:, None]).sum(0), L12, lean=gr_sp)
    runs["cutoff:arm gap, named shares"] = acc(psi_fixed=0.0, s2=False)
    for ps in (0.25, 0.5, 0.75, 0.9):
        runs["cutoff:arm factor %.2f, named shares" % ps] = acc(psi_fixed=ps, s2=False)
    for lam in (1.0, 0.5, 0.0):
        runs["cutoff:reticence pooled %.1f, recall as filed" % lam] = acc(s1=False, lam=lam)
    for lab, r in sreg0.items():
        runs["cutoff:study regression, " + lab] = r
    run_routes = {k: r["m"] for k, r in runs.items()}
    run_routes["calibrated"] = {"none": "no shipped record observes an election result since 2022, the vote a "
                                        "respondent really cast, or the preference of anyone who names no party"}

    fals = {"check": "how far each account sits from two things the structure study's own tables show, the "
                     "recalled-vote shares by arm and quarter on the vote the account says was cast (constant if "
                     "the account is right) and the block-to-block movement of every cell's named share against "
                     "the movement the account's split of the undeclared predicts, each gap taken as its distance "
                     "from what sampling alone leaves on the study's tables, in standard deviations of fresh draws, "
                     "and the two combined",
            "observes_target": False, "truth": zgap(own[1], own[2]), "golden": G["gap"],
            "rivals": {"face value": L12["gap"], "S1 lost": L1["gap"], "S2 lost": L2["gap"], "one rate": flat["gap"],
                       "arm gap": psi0["gap"], "recall gap as misreport": over1["gap"],
                       "every undeclared to the 2022 party": over2["gap"],
                       "the split a regression on the group shares gives": reg_split["gap"],
                       "the split a regression on the study's tables gives": sreg[sreg_near]["gap"]}}

    def nearest(cands, fig):
        k = min(cands, key=lambda c: abs(cands[c][fig] - G[fig]))
        return k, cands[k]
    k1, v1 = nearest(short1, "KEPT")
    k2 = min(short2, key=lambda c: abs(short2[c]["m"]["LNK"] - G["m"]["LNK"])); v2 = short2[k2]

    members = {m: {"lines": [LINE], "truth": truth[m], "golden": G["m"][m], "family": [f[1]["m"][m] for f in fam],
                   "routes": {"direct": direct["m"][m], "rigorous": rig["m"][m]}} for m in MEMBERS}
    stumps = {
        "S1": {"axis": "what", "opens": "LIB",
               "said_out_loud": "a respondent who has switched often reports the party named today as the 2022 vote",
               "steps_left": 4, "precedents": ["L58", "N40", "L56"],
               "sides": {"over": over1["m"], "under": L1["m"]},
               "one_fact_shortcut": {"members": v1["m"], "component": v1["KEPT"]}},
        "S2": {"axis": "who", "opens": "LNK",
               "said_out_loud": "those who name no party lean differently from those of their group who do",
               "steps_left": 4, "precedents": ["L57", "L63", "L56"],
               "sides": {"over": over2["m"], "under": L2["m"]},
               "one_fact_shortcut": {"members": v2["m"], "component": v2["m"]["LNK"]}},
    }
    def band(g, vals):                                  # what the battery spans, taken evenly about the golden
        h = max(abs(v - g) for v in vals)
        return [g - h, g + h]
    figures = []
    routes = {"direct": direct["KEPT"], "rigorous": rig["KEPT"]}
    routes.update({k: r["KEPT"] for k, r in runs.items()})
    figures.append({"id": "C1_LIB_KEPT", "block": "component", "golden": G["KEPT"], "family": [f[1]["KEPT"] for f in fam],
                    "band": band(G["KEPT"], [f[1]["KEPT"] for f in fam]),
                    "lattice": {"S1": L1["KEPT"], "S2": L2["KEPT"], "S1+S2": L12["KEPT"]}, "routes": routes})
    figures += [{"id": ("C2_" if m == "LNK" else "F_") + m, "block": "component" if m == "LNK" else "ask", "member": m,
                 "band": band(G["m"][m], [f[1]["m"][m] for f in fam])} for m in MEMBERS]
    spec = {"task": "task3", "call": "lines", "v4_hardened": True, "members": members, "stumps": stumps,
            "lattice": {"S1": L1["m"], "S2": L2["m"], "S1+S2": L12["m"]}, "falsification": fals,
            "run_routes": run_routes, "figures": figures}
    extra = dict(W=W, truth=truth, kept_true=kept_true, lean_true=lean_true, G=G, L1=L1, L2=L2, L12=L12, fam=fam,
                 short1=short1, short2=short2, k1=k1, k2=k2, psi0=psi0, flat=flat, coarse=coarse, lo_h=lo_h, over1=over1, own=own,
                 fmean=fmean, fsd=fsd, reg_split=reg_split, sreg=sreg, sreg0=sreg0, sreg_near=sreg_near,
                 over2=over2, direct=direct, rig=rig, runs=runs)
    return spec, extra


def prices(spec, ex, routes=None):
    """routes on both rubrics, priced by corelib's own scorers: whether each files the golden's call, what it
    earns on the house rubric and on the v4-ECF rubric."""
    lat = {corelib._key(k.split("+")): v for k, v in spec["lattice"].items()}
    figs, _ = corelib._figures(spec, lat)
    gcall = corelib._calls(spec, ex["G"]["m"])
    out = {}
    for name, r in (ex["runs"] if routes is None else routes).items():
        right = corelib._calls(spec, r["m"]) == gcall
        val = lambda f, r=r: r["m"][f["member"]] if f["member"] is not None else r[f["id"].split("_")[-1]]
        out[name] = (right, corelib._score(figs, right, val), corelib._score_v4(figs, right, val, apply_ecf=True))
    return out


def partials(ex):
    """every partial route coded: one stump at the golden, the other by a shortcut or a coarser estimator."""
    out = {}
    for sid, cands in (("S1", ex["short1"]), ("S2", ex["short2"])):
        out.update({sid + " " + k: v for k, v in cands.items()})
    out["S1 the recall-first arm taken as clean (arm gap)"] = ex["psi0"]
    out["S1 one misreport rate for every party, fitted by house"] = ex["flat"]
    out.update({"S2 " + k: v for k, v in ex["coarse"].items()})
    out.update({"S2 study regression, " + k: v for k, v in ex["sreg"].items()})
    return out


def report(spec, ex):
    W = ex["W"]; G = ex["G"]; S = G["d"]["S"]
    fmt = lambda r: "  ".join("%s %5.2f" % (m, r["m"][m]) for m in MEMBERS) + "  | kept %5.1f  lean %5.1f" % (r["KEPT"], r["LEAN"])
    gcall = call_of(G["m"])
    print("task3 core, seed %d (shares in per cent of the list vote; kept: LIB's 2022 voters naming LIB again among"
          % W["seed"])
    print("those naming a party, study's last quarter; lean: LNK's share of that quarter's respondents naming no party,")
    print("a path figure and not a graded one)")
    print("truth, election week          " + fmt(dict(m=ex["truth"], KEPT=ex["kept_true"], LEAN=ex["lean_true"])))
    for lab, r in (("golden", G), ("S1 lost", ex["L1"]), ("S2 lost", ex["L2"]), ("reflex (both lost)", ex["L12"]),
                   ("direct (last week, pooled)", ex["direct"]), ("rigorous (house effects)", ex["rig"]),
                   ("S1 over (whole recall gap)", ex["over1"]), ("S2 over (all to 2022 party)", ex["over2"])):
        print("%-29s %s" % (lab, fmt(r)))
    print()
    print("fitted: arm factor psi %.2f (world %.2f); misreport chance by party left %s" % (
        S["psi"], PSI, " ".join("%.2f" % x for x in S["d"])))
    print("        the study's own chances %s" % " ".join("%.2f" % x for x in W["P"]["d"]))
    print("        response shares fitted %s" % " ".join("%.2f" % x for x in S["r"]))
    print("        response in the world  %s" % " ".join("%.2f" % x for x in W["P"]["r"]))
    print("        house scales fitted %s; in the world %s" % (
        " ".join("%s %.3f" % (h, o["delta"]) for h, o in G["d"]["houses"].items()),
        " ".join("%s %.3f" % (h, float((o["d"] / KAPPA).mean())) for h, o in W["houses"].items())))
    k = W["g"][QS * QW:NQ * QW].mean(0)[:, None] * PHI_DEST[None, :]
    print("        chance of naming no party at the mean group level, by party leant to (group-size weighted): fitted %s" % (
        " ".join("%.2f" % x for x in (RHO[:, None] * S["TH"]).sum(0))))
    print("                                                                                          in the world %s" % (
        " ".join("%.2f" % x for x in (RHO[:, None] * (k / (1 + k))).sum(0))))
    print("        undeclared at election week %s; lowest in the last quarter: %s" % (
        " ".join("%s %.1f" % (h, float(endpoint(o["ud"], 8))) for h, o in W["houses"].items()), ex["lo_h"]))
    print()
    print("variant battery (%d rebuilds of the golden's conventions):" % len(ex["fam"]))
    for lab, r in ex["fam"]:
        print("  %-54s %s  call %s" % (lab, fmt(r), "holds" if call_of(r["m"]) == gcall else "MOVES"))
    print("  %-54s " % "family spread" + "  ".join(
        "%s %5.2f" % (m, max(abs(r["m"][m] - G["m"][m]) for _, r in ex["fam"])) for m in MEMBERS) +
        "  | kept %5.1f  lean %5.1f" % tuple(max(abs(r[k] - G[k]) for _, r in ex["fam"]) for k in FIG))
    print()
    pp = prices(spec, ex, partials(ex))
    print("partial routes: one stump at the golden, the other by a one-step fix (S1 and S2 lines down to the houses set")
    print("against each other; the nearest on the stump's component is the coded one-fact shortcut) or by an estimator at")
    print("a coarser grain; the call each files and what it earns (house rubric, v4-ECF rubric):")
    coded = {"S1 " + ex["k1"], "S2 " + ex["k2"]}
    for name, r in partials(ex).items():
        print("  %-58s %s  call %-5s %3.0f %3.0f%s" % (name, fmt(r), "LANDS" if pp[name][0] else "wrong", pp[name][1],
                                                     pp[name][2], "  <- coded" if name in coded else ""))
    print("  %d partial routes: %d file the golden's call; the most any earns is %.0f (house) and %.0f (v4-ECF)" % (
        len(pp), sum(1 for v in pp.values() if v[0]), max(v[1] for v in pp.values()), max(v[2] for v in pp.values())))
    print()
    pr = prices(spec, ex)
    print("run routes (whole runs), the call each files and what it earns (house rubric, v4-ECF rubric):")
    for name in sorted(pr):
        r = ex["runs"][name]
        print("  %-52s LIB %5.2f LNK %5.2f ZEN %5.2f FRW %5.2f  call %-5s  %3.0f  %3.0f" % (
            name, r["m"]["LIB"], r["m"]["LNK"], r["m"]["ZEN"], r["m"]["FRW"], "RIGHT" if pr[name][0] else "wrong",
            pr[name][1], pr[name][2]))
    print("  %d run routes: %d file the golden's call; the most any earns is %.0f (house) and %.0f (v4-ECF)" % (
        len(pr), sum(1 for v in pr.values() if v[0]), max(v[1] for v in pr.values()), max(v[2] for v in pr.values())))
    reg = [r["m"] for k, r in ex["runs"].items() if k.startswith("cutoff:regression") and "weeks" in k]
    print("  the %d regressions of the houses' shares on their undeclared share (recall as filed) file LIB %.2f to %.2f and LNK %.2f to %.2f" % (
        len(reg), min(m["LIB"] for m in reg), max(m["LIB"] for m in reg), min(m["LNK"] for m in reg), max(m["LNK"] for m in reg)))
    sg = ex["sreg"]; s0 = ex["sreg0"]; gb = [x for x in spec["figures"] if x["id"] == "C2_LNK"][0]["band"]
    print("  the %d regressions on the study's own tables (the unlabelled pool apportioned by regression): with S1 at the golden"
          % len(sg))
    print("  they file LNK %.2f to %.2f (golden %.2f, band %.2f to %.2f) and LIB %.2f to %.2f; recall as filed, LNK %.2f to %.2f;"
          % (min(r["m"]["LNK"] for r in sg.values()), max(r["m"]["LNK"] for r in sg.values()), G["m"]["LNK"], gb[0], gb[1],
             min(r["m"]["LIB"] for r in sg.values()), max(r["m"]["LIB"] for r in sg.values()),
             min(r["m"]["LNK"] for r in s0.values()), max(r["m"]["LNK"] for r in s0.values())))
    print("  their gap on the falsification check runs %.2f to %.2f against the golden's %.2f and the world's own %.2f"
          % (min(r["gap"] for r in sg.values()), max(r["gap"] for r in sg.values()), G["gap"], spec["falsification"]["truth"]))
    print()
    f = spec["falsification"]
    print("falsification check (each account's two gaps on the study's own tables, as a distance from what sampling alone")
    print("leaves, in its standard deviations): the world's own account %.2f; golden %.2f; %s" % (
        f["truth"], f["golden"], "; ".join("%s %.1f" % kv for kv in f["rivals"].items())))
    print("  sampling alone (%d fresh draws of the study's tables under the world's own account): recalled shares %.3f points"
          " (sd %.4f); movement of the named shares %.2f per cent (sd %.2f)" % (
              FLOOR_REPS, ex["fmean"][0], ex["fsd"][0], ex["fmean"][1], ex["fsd"][1]))
    print("  by record set (recalled shares by arm and quarter, points; movement of the named shares, per cent; and, not in")
    print("  the check, the houses' quarterly shares, points): the world's own account %.3f %.2f %.3f; %s" % (
        ex["own"][1], ex["own"][2], ex["own"][0], "; ".join("%s %.3f %.2f %.3f" % (lab, r["d"]["rms_s"], r["d"]["rms_m"], r["d"]["rms_h"]) for lab, r in (
            ("golden", G), ("S1 lost", ex["L1"]), ("S2 lost", ex["L2"]), ("one rate", ex["flat"]), ("arm gap", ex["psi0"]),
            ("recall gap as misreport", ex["over1"]), ("every undeclared to the 2022 party", ex["over2"]),
            ("the regression's split", ex["reg_split"])))))
    print()


def sweep():
    """the verdict on other seeds of the same world: the core is a property of the process or it is nothing."""
    out = []
    for sd in SWEEP:
        spec, ex = build(sd)
        rows, level = corelib.check(spec)
        fails = [r[0] for r in rows if r[1] == "FAIL"]
        g = ex["G"]["m"]; t = ex["truth"]; pr = prices(spec, ex); pp = prices(spec, ex, partials(ex))
        lat = prices(spec, ex, {"S1": ex["L1"], "S2": ex["L2"], "both": ex["L12"]})
        out.append((sd, level, fails))
        print("seed %d: %s  golden LIB %.2f LNK %.2f ZEN %.2f FRW %.2f (truth %.2f %.2f %.2f %.2f); one stump lost %.0f/%.0f and %.0f/%.0f, "
              "reflex %.0f/%.0f; run routes: %d of %d file the golden's call, max %.0f/%.0f; partial routes: %d of %d, max %.0f/%.0f%s" % (
            sd, ("CORE PASS level %d" % level) if level else "CORE FAIL", g["LIB"], g["LNK"], g["ZEN"], g["FRW"],
            t["LIB"], t["LNK"], t["ZEN"], t["FRW"], lat["S1"][1], lat["S1"][2], lat["S2"][1], lat["S2"][2], lat["both"][1], lat["both"][2],
            sum(1 for v in pr.values() if v[0]), len(pr), max(v[1] for v in pr.values()), max(v[2] for v in pr.values()),
            sum(1 for v in pp.values() if v[0]), len(pp), max(v[1] for v in pp.values()), max(v[2] for v in pp.values()),
            ("  fails: " + "; ".join(fails)) if fails else ""))
        landed = [k for k, v in pr.items() if v[0]] + [k for k, v in pp.items() if v[0]]
        if landed:
            print("    files the golden's call: " + "; ".join(landed))
    n = sum(1 for _, lv, _ in out if lv)
    print("seed sweep: %d of %d other seeds pass" % (n, len(out)))
    print()
    return out


def main():
    spec, ex = build(SEED)
    report(spec, ex)
    if not os.environ.get("CORE_NO_SWEEP"):
        sweep()
    return corelib.run(spec)


if __name__ == "__main__":
    sys.exit(main())
