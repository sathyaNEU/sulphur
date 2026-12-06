#!/usr/bin/env python3
"""task32 architecture 2, the core, second world. A payments bureau's South hub: six desks key payments in work
batches, a hashed half of every batch goes through a second check at the release bench, and a wrong payment that
leaves comes back as a reversal only when somebody notices. The call is the two desks that will let the most wrong
payments leave per 1,000 in 2027, under the filed 2027 roster (when in a watch each desk keys) and bench plan (how
fresh the approvers are).

Two judgments, each an estimator on its own records:
  S1  what leaves is not what is reversed: the share of wrong payments that ever surface and the bench's catch share
      are separated together, by kind, from three rates the hashed half creates (rejections and reversals on the
      checked half, reversals on the unchecked half), and the catch share is carried to the bench's 2027 hours.
  S2  a payment carries its batch's submit time, never its keying time: makers' error rate by hours on watch is
      rebuilt from the batch windows in one joint fit (one shape for the hub, a level and a strength per desk) and
      carried to the 2027 roster.

The second world's sizes (the author's ruling of 2026-12-05): the runner-up is nearly pure in slips and the desk S1
opens is mixed in kinds; every held desk keys a morning run and an afternoon run, each one batch, so a stamp says
which half of the watch and never which stint; the watch's curve is not monotone (settling in, the best stint, the
dip after the meal, recovered, overtime) and the 2027 roster re-times every held desk inside the halves, by 25 per
cent or more of its error rate; the steepest desk is not the desk S2 opens.

The hub's clocks (the round of 2026-12-06 before stage 4): every time is held in whole seconds from the maker's
clock-on. A run opens, is submitted and is released when its people get to it, never on a grid: the morning run
opens some minutes to two hours in, the break falls between the two runs, the afternoon run is submitted in the
last two hours of the watch; Same-day's makers key one small batch after another; the bench takes a wait and a
time per payment to check a batch, so release follows submit, and the release stint is the stint of the
approver's own watch when the batch is released.

Arithmetic on the world's own arrays; nothing here reads a prompt. Standard library and numpy only.
"""
import os
import sys

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills",
                                "stumping"))
import corelib  # noqa: E402

SEED = int(os.environ.get("CORE_SEED", "3207"))
DIAG = bool(os.environ.get("CORE_DIAG"))
DESKS = ["Suppliers", "Payroll", "Cross-border", "Tax and statutory", "Same-day", "Treasury"]
KINDS = ["slip", "warning", "judgement"]
ND, NK, NB = 6, 3, 5
EDGES = np.array([0.0, 2.0, 4.0, 6.0, 8.0, 10.0])          # two-hour bands of a watch
Q = 0.5                                                    # the hashed half
PACE = 120.0                                               # payments keyed per maker-hour
TILT = 0.0                                                 # keying inside a window runs evenly (the world)
STINT = 7200                                               # seconds in a stint of a watch

# ---- the world's dials (the process; every one is across all six desks) ----
VOL = np.array([float(x) for x in os.environ.get("CORE_VOL", "12.0,9.0,10.8,9.0,7.2,4.8").split(",")]) * 1e6
#                                                           payments keyed in 2024 to 2026
BASE = np.array([[7.740, 0.688, 0.172],                     # wrong payments made per 1,000 in the best stint, by kind
                 [5.840, 1.022, 0.438],                     # (slip, missed warning, judgement)
                 [2.788, 0.984, 4.428],
                 [5.166, 0.756, 0.378],
                 [2.380, 1.360, 3.060],
                 [0.780, 0.520, 1.300]])
GAM = np.array([2.0, 2.2, 2.8, 1.7, 0.2, 3.4])             # how hard a desk's work tires its makers
KAP = np.array([1.0, 1.0, 0.6])                            # slips and missed warnings tire; judgement less
RSH = np.array([0.20, 0.0, 0.45, 0.05, 1.0])               # the shape over a watch's five two-hour stints: settling
                                                           # in, the best stint, the dip after the meal, recovered,
                                                           # overtime
D0 = np.array([0.75, 0.55, 0.25])                          # a fresh approver's catch share, by kind
BB = np.array([1.0, 1.0, 0.97, 0.90, 0.68])                # the approver's own stint of the watch
S0 = np.array([0.70, 0.45, 0.20])                          # share of leaving wrong payments ever reversed, by kind
P10 = np.array([0.4, 0.4, 0.3, 0.5, 0.2, 0.3])             # share of 2024 to 2026 watches that ran ten hours
REG = "BBBBCB"                                             # B a maker keys a morning run and an afternoon run, each
                                                           # one batch; C single items submitted within the hour
H0MAX = np.array([2.0, 1.5, 2.0, 2.0, 0.0, 1.5])           # the morning run opens up to this many hours in
MIDLO = np.array([3.5, 3.0, 4.0, 3.5, 0.0, 3.5])           # it is submitted, and the afternoon run opened, between
MIDHI = np.array([5.0, 4.5, 5.5, 5.0, 0.0, 5.0])           # these hours of the watch
ENMAX = np.array([2.0, 2.0, 2.0, 2.0, 0.0, 2.0])           # the afternoon run is submitted up to this long before the end
# ---- the hub's clocks: how the times inside those ranges come about (hours unless said; every draw is a person's)
H0MIN = 0.05                                               # logging in: the morning run opens three minutes in or later
DOME = (1.5, 1.5)                                          # where in its range a run opens or is submitted: most near
                                                           # the middle, thinning to nothing at either end
MEAL = (0.633, 0.18)                                       # the break between the two runs: median, log spread
AFT = (0.42, 0.30)                                         # the least an afternoon run takes: median, log spread
PACE_SD = (0.08, 0.08)                                     # a maker's pace on the day and from batch to batch (log)
SD_FIRST = (0.025, 2.0, 0.05)                              # Same-day: the first batch opens 1.5 minutes and a tail in
SD_LEN = (2.0 / 60, 1.0, 2.0, 1.5)                         # a Same-day batch runs two minutes to the hour
SD_PAUSE = (15.0, 1.3, 230.0)                              # seconds from one batch's submit to the next one's opening
SD_MOST = 64                                               # more batches than a watch holds
CHK_WAIT = (20.0, 1.5, 160.0)                              # seconds a submitted batch waits for its approver
CHK_PER = (7.0, 0.30)                                      # seconds the second check takes per payment: median, log
EARLY = ((0, 540), (60, 300))                              # seconds: a maker clocks on up to nine minutes before the
                                                           # crew's start, its approver one to five minutes after it
W27K = np.array([[0.05, 0.35, 0.00, 0.60, 0.00],           # the 2027 roster: share of keying by stint of the watch
                 [0.05, 0.35, 0.05, 0.55, 0.00],
                 [0.10, 0.35, 0.05, 0.50, 0.00],
                 [0.30, 0.00, 0.55, 0.00, 0.15],
                 [0.00, 0.00, 0.20, 0.20, 0.60],
                 [0.25, 0.05, 0.50, 0.00, 0.20]])
P10_27 = np.array([0.4, 0.4, 0.3, 0.5, 1.0, 0.6])           # the 2027 roster: share of ten-hour watches
W27R = np.array([[0.35, 0.35, 0.20, 0.10, 0.00],           # the 2027 bench plan: share of release by approver stint
                 [0.35, 0.35, 0.20, 0.10, 0.00],
                 [0.25, 0.25, 0.20, 0.20, 0.10],
                 [0.35, 0.35, 0.20, 0.10, 0.00],
                 [0.35, 0.35, 0.20, 0.10, 0.00],
                 [0.25, 0.25, 0.20, 0.20, 0.10]])


def logit(p):
    return np.log(p / (1 - p))


def expit(z):
    return 1 / (1 + np.exp(-z))


def fracs(ho, L, tilt):
    """Share of a batch's keying in each band, the window [ho, ho+L], density 1 - tilt + 2 tilt t on t in [0, 1]."""
    hs = ho + L
    t0 = (np.clip(EDGES[:-1][None, :], ho[:, None], hs[:, None]) - ho[:, None]) / L[:, None]
    t1 = (np.clip(EDGES[1:][None, :], ho[:, None], hs[:, None]) - ho[:, None]) / L[:, None]
    g = lambda t: (1 - tilt) * t + tilt * t * t
    return g(t1) - g(t0)


def _sec(hours):
    return np.round(np.asarray(hours) * 3600.0).astype(np.int64)


def on_clock(W):
    """A batch's hours and stints from its whole seconds: ho_s and L_s from the maker's clock-on to the batch's
    opening and from opening to submit, ha_s from the approver's clock-on to release. The files hold these as
    stamps; this is the one place they become hours. A stint holds its first second."""
    W["ho"], W["L"] = W["ho_s"] / 3600.0, W["L_s"] / 3600.0
    W["sb"] = np.minimum(NB - 1, (W["ho_s"] + W["L_s"]) // STINT).astype(int)      # the maker's stint at submit
    W["rb"] = np.minimum(NB - 1, W["ha_s"] // STINT).astype(int)                   # the approver's stint at release
    W["fU"] = fracs(W["ho"], W["L"], 0.0)
    return W


def simulate():
    rng = np.random.default_rng(SEED)
    delta = rng.normal(0.0, 0.05, ND)                      # who a desk pays: its own lift on surfacing
    dome = lambda size: rng.beta(DOME[0], DOME[1], size)
    logn = lambda med, sd, size: med * np.exp(rng.normal(0.0, sd, size))
    cols, base = [], 0
    for d in range(ND):
        hbar = 8.0 + 2.0 * P10[d]
        if REG[d] == "B":          # two runs a maker-day: the morning file and the afternoon file, each one batch
            keyed = hbar - (H0MIN + H0MAX[d]) / 2 - ENMAX[d] / 2 - MEAL[0] * np.exp(MEAL[1] ** 2 / 2)
            nd_ = max(1, int(VOL[d] / (PACE * keyed)))
            Hs = np.where(rng.random(nd_) < P10[d], 10, 8) * 3600
            h0 = _sec(H0MIN + (H0MAX[d] - H0MIN) * dome(nd_))            # the morning run opens
            mid = _sec(MIDLO[d] + (MIDHI[d] - MIDLO[d]) * dome(nd_))     # and is submitted
            back = mid + _sec(logn(MEAL[0], MEAL[1], nd_))               # the break; the afternoon run opens
            need = _sec(logn(AFT[0], AFT[1], nd_))                       # the least the afternoon's file takes
            end = Hs - _sec(ENMAX[d] * dome(nd_))                        # it is submitted in the last hours
            short = end - back < need
            for _ in range(100000):                                      # a file not yet keyed is not submitted:
                if not short.any():                                      # the submit time is drawn again
                    break
                end[short] = Hs[short] - _sec(ENMAX[d] * dome(int(short.sum())))
                short = end - back < need
            assert not short.any(), "an afternoon run with no time to key it"
            pace = PACE * np.exp(rng.normal(0.0, PACE_SD[0], nd_) - PACE_SD[0] ** 2 / 2)
            H = np.concatenate([Hs, Hs]) / 3600.0
            ho_s, L_s = np.concatenate([h0, back]), np.concatenate([mid - h0, end - back])
            pace = np.concatenate([pace, pace])
            day = np.concatenate([np.arange(nd_), np.arange(nd_)])
            run = np.concatenate([np.zeros(nd_, int), np.ones(nd_, int)])
            n = np.maximum(1, np.round(pace * np.exp(rng.normal(0.0, PACE_SD[1], 2 * nd_) - PACE_SD[1] ** 2 / 2)
                                       * L_s / 3600.0)).astype(int)
        else:                      # single items and small files: a maker keys one batch after another
            most = int(VOL[d] / (PACE * 4.0)) + 1                        # more maker-days than the volume needs
            Hs = np.where(rng.random(most) < P10[d], 10, 8) * 3600
            first = _sec(SD_FIRST[0] + rng.gamma(SD_FIRST[1], SD_FIRST[2], most))
            Ls = _sec(SD_LEN[0] + (SD_LEN[1] - SD_LEN[0]) * rng.beta(SD_LEN[2], SD_LEN[3], (most, SD_MOST)))
            gap = np.round(SD_PAUSE[0] + rng.gamma(SD_PAUSE[1], SD_PAUSE[2], (most, SD_MOST))).astype(np.int64)
            opens = first[:, None] + np.cumsum(Ls + gap, 1) - (Ls + gap)
            keep = opens + Ls <= Hs[:, None]                             # a batch is submitted inside the watch
            assert not keep[:, -1].any(), "a Same-day watch holds more batches than SD_MOST"
            pace = PACE * np.exp(rng.normal(0.0, PACE_SD[0], most) - PACE_SD[0] ** 2 / 2)
            nn = np.maximum(1, np.round(pace[:, None] * np.exp(rng.normal(0.0, PACE_SD[1], (most, SD_MOST))
                                                               - PACE_SD[1] ** 2 / 2) * Ls / 3600.0)).astype(int)
            tot = np.cumsum((nn * keep).sum(1))
            nd_ = int(np.searchsorted(tot, VOL[d])) + 1                  # the maker-days that carry the desk's volume
            assert nd_ <= most, "Same-day needs more maker-days than drawn"
            keep[nd_:] = False
            day = np.nonzero(keep)[0]
            H, ho_s, L_s, n = Hs[day] / 3600.0, opens[keep], Ls[keep], nn[keep]
            run = np.full(len(day), 2)
        cols.append((np.full(len(L_s), d), H, ho_s, L_s, n, base + day, run))
        base += len(L_s)
    desk, H, ho_s, L_s, n, day, run = (np.concatenate([c[i] for c in cols]) for i in range(7))
    N = len(n)
    W = dict(desk=desk, H=H, ho_s=ho_s, L_s=L_s, n=n, day=day, run=run)
    # the bench: the approver clocks on after the maker; a batch waits, is checked payment by payment and released
    nc = rng.binomial(n, Q)
    off_s = (rng.integers(EARLY[0][0], EARLY[0][1] + 1, N) + rng.integers(EARLY[1][0], EARLY[1][1] + 1, N))[day]
    chk_s = np.round(CHK_WAIT[0] + rng.gamma(CHK_WAIT[1], CHK_WAIT[2], N)
                     + nc * logn(CHK_PER[0], CHK_PER[1], N)).astype(np.int64)
    W.update(nc=nc, nu=n - nc, off_s=off_s, chk_s=chk_s, ha_s=np.maximum(ho_s + L_s - off_s, 0) + chk_s)
    on_clock(W)
    L, ho, rb = W["L"], W["ho"], W["rb"]
    e = BASE[:, :, None] * (1 + GAM[:, None, None] * KAP[None, :, None] * RSH[None, None, :]) / 1000.0
    fT = fracs(ho, L, TILT)
    ebar = np.einsum("ib,ikb->ik", fT, e[desk])
    M = rng.poisson(n[:, None] * ebar)
    Mc = rng.binomial(M, (nc / n)[:, None])
    dcat = D0[None, :] * BB[rb][:, None]
    F = rng.binomial(Mc, dcat)
    s = expit(logit(S0)[None, :] + delta[desk][:, None])
    P = rng.binomial(Mc - F, s)
    U = rng.binomial(M - Mc, s)
    yr = rng.integers(0, 3, N)                             # 2024, 2025, 2026: the process does not drift
    half = (yr == 0) | ((yr == 1) & (rng.random(N) < 0.5))               # the first eighteen months
    yr, half = yr[day], half[day]                          # every batch of a maker-day falls on its one date
    W.update(F=F, P=P, U=U, half=half, yr=yr, e=e, delta=delta)
    # the world's own values (expected, from the process)
    c27 = W27R @ (D0[:, None] * BB[None, :]).T                           # desk x kind
    made27 = np.einsum("db,dkb->dk", W27K, e)
    T = {"leave": 1000 * (made27 * (1 - Q * c27)).sum(1), "made": 1000 * made27.sum(1),
         "leavek": 1000 * made27 * (1 - Q * c27),
         "left26": 1000 * (n[:, None] * ebar * (1 - Q * dcat)).sum() / n.sum(),
         "made26": 1000 * np.bincount(desk, weights=n * ebar.sum(1), minlength=ND) / np.bincount(desk, weights=n,
                                                                                               minlength=ND),
         "mult": made27[3, 0] / ((n * ebar[:, 0])[desk == 3].sum() / n[desk == 3].sum())}
    W["truth"] = T
    return W


# ---------------------------------------------------------------- S1: the three rates
def cells(W):
    idx = W["desk"] * NB + W["rb"]
    f = lambda a: np.bincount(idx, weights=a, minlength=ND * NB).reshape(ND, NB)
    fk = lambda A: np.stack([f(A[:, k]) for k in range(NK)], 2)          # desk x band x kind
    return f(W["nc"]), f(W["nu"]), fk(W["U"]), fk(W["P"]), fk(W["F"])


def _rat(nc, nu):
    return np.divide(nc, nu, out=np.zeros_like(nc, dtype=float), where=nu > 0)


def s_kind(C):
    nc, nu, U, P, F = C
    return ((U * _rat(nc, nu)[:, :, None] - P).sum((0, 1)) / F.sum((0, 1)))[None, :].repeat(ND, 0)


def s_cell(C):
    nc, nu, U, P, F = C
    return np.clip((U * _rat(nc, nu)[:, :, None] - P).sum(1) / F.sum(1), 0.03, 0.97)


def s_additive(C):
    """logit s = kind + desk, weighted least squares on the desk-kind moments."""
    y = logit(s_cell(C))
    w = np.sqrt(C[4].sum(1))
    X = np.zeros((ND * NK, NK + ND - 1))
    for d in range(ND):
        for k in range(NK):
            X[d * NK + k, k] = 1
            if d > 0:
                X[d * NK + k, NK + d - 1] = 1
    b = np.linalg.lstsq(X * w.reshape(-1, 1), y.reshape(-1) * w.reshape(-1), rcond=None)[0]
    return expit((X @ b).reshape(ND, NK))


def s_pooled_desk(C):
    nc, nu, U, P, F = C
    return ((U * _rat(nc, nu)[:, :, None] - P).sum((1, 2)) / F.sum((1, 2)))


def catch_cells(C):
    nc, nu, U, P, F = C
    return np.clip(1 - (P.sum(0) / nc.sum(0)[:, None]) / (U.sum(0) / nu.sum(0)[:, None]), 0.02, 0.98).T   # kind x band


def catch_mult(C):
    """catch = kind level x approver band, alternating weighted least squares on the by-kind checked-against-
    unchecked cells."""
    y = catch_cells(C)
    w = C[2].sum(0).T
    b = np.ones(NB)
    for _ in range(200):
        a = (w * y * b[None, :]).sum(1) / (w * b[None, :] ** 2).sum(1)
        b = (w * y * a[:, None]).sum(0) / (w * a[:, None] ** 2).sum(0)
        b = b / b[:2].mean()
    return np.clip(a[:, None] * b[None, :], 0.02, 0.98)


def catch_naive(C):
    nc, nu, U, P, F = C
    return (F.sum((0, 2)) / (F.sum((0, 2)) + P.sum((0, 2))))[None, :].repeat(NK, 0)


# ---------------------------------------------------------------- S2: the keying hours
def _wnnls(X, y, w):
    """Weighted least squares with every coefficient at zero or above (a small active set)."""
    act = list(range(X.shape[1]))
    b = np.zeros(X.shape[1])
    Xw = X * w[:, None]
    while act:
        sol = np.linalg.lstsq(Xw[:, act].T @ X[:, act], Xw[:, act].T @ y, rcond=None)[0]
        if sol.min() >= 0:
            b[act] = sol
            break
        act.pop(int(np.argmin(sol)))
    return b


def _over(mu):
    """One over a Poisson mean. A batch's expected count is a fraction of one reversal, so the floor is relative
    (a billionth of the largest mean) and only keeps a zero mean off the denominator: with a floor of half a count,
    which never bound on rows gathered by window, the fit on batch rows was no longer the Poisson fit."""
    return 1.0 / np.maximum(mu, 1e-9 * max(float(mu.max()), 1e-300))


def pois_id(X, y, off=None, it=200):
    """Poisson counts with mean off + X b, b at zero or above: Fisher scoring on the identity link."""
    off = np.zeros(len(y)) if off is None else off
    b = np.full(X.shape[1], max((y - off).sum(), 0.0) / max(X.sum(), 1e-300))
    for _ in range(it):
        nb = _wnnls(X, y - off, _over(off + X @ b))
        done = np.abs(nb - b).max() <= 1e-9 * max(np.abs(nb).max(), 1e-300)
        b = nb
        if done:
            break
    return b


def windows(W, tilt=0.0):
    """Every batch with its window: desk, the share of its keying in each stint, unchecked payments, reversals by
    kind on the unchecked half."""
    return (W["desk"], W["fU"] if tilt == 0.0 else fracs(W["ho"], W["L"], tilt), W["nu"].astype(float),
            W["U"].astype(float))


def ubar(W):
    nu = np.bincount(W["desk"], weights=W["nu"], minlength=ND)
    return np.stack([np.bincount(W["desk"], weights=W["U"][:, k], minlength=ND) for k in range(NK)], 1) / nu[:, None]


def curve_decon(W, tilt=0.0, pool=True):
    """Unchecked reversals per payment by the stint the payment was keyed in, desk by desk, from the windows alone."""
    dk, fr, nu, U = windows(W, tilt)
    th = np.zeros((ND, NK, NB))
    ub = ubar(W)
    for d in range(ND):
        m = dk == d
        X = nu[m][:, None] * fr[m]
        if pool:
            t12 = pois_id(X, U[m][:, 0] + U[m][:, 1])
            for k in (0, 1):
                th[d, k] = t12 * ub[d, k] / (ub[d, 0] + ub[d, 1])
            th[d, 2] = pois_id(X, U[m][:, 2])
        else:
            for k in range(NK):
                th[d, k] = pois_id(X, U[m][:, k])
    return th


def curve_assign(W, phi, keep=None, minexp=2000.0):
    """Every payment of a batch put at one point of its window (phi 1 is the submit stamp)."""
    b = np.minimum(NB - 1, ((W["ho_s"] + phi * W["L_s"]) // STINT).astype(int))
    keep = np.ones(len(b), bool) if keep is None else keep
    idx = (W["desk"] * NB + b)[keep]
    ex = np.bincount(idx, weights=W["nu"][keep], minlength=ND * NB).reshape(ND, NB)
    cn = np.stack([np.bincount(idx, weights=W["U"][keep][:, k], minlength=ND * NB).reshape(ND, NB)
                   for k in range(NK)], 1)                               # desk x kind x band
    return cn, ex


def curve_own(W, phi, keep=None, minexp=2000.0):
    cn, ex = curve_assign(W, phi, keep)
    ub = ubar(W)
    th = np.where(ex[:, None, :] >= minexp, cn / np.maximum(ex[:, None, :], 1.0), np.nan)
    lvl = cn.sum(2) / np.maximum(ex.sum(1)[:, None], 1.0)
    lvl = np.where(ex.sum(1)[:, None] >= minexp, lvl, ub)
    # a band the desk never stamps takes the nearest stamped band's rate
    for d in range(ND):
        for k in range(NK):
            v = th[d, k]
            ok = np.where(~np.isnan(v))[0]
            if len(ok) == 0:
                th[d, k] = lvl[d, k]
                continue
            for b in range(NB):
                if np.isnan(v[b]):
                    v[b] = v[ok[np.argmin(np.abs(ok - b))]]
    return th * (ub / np.maximum(lvl, 1e-12))[:, :, None] if keep is not None else th


def curve_pooled(W, phi, keep=None):
    """One band shape per kind across the desks, a level per desk (the two-way multiplicative fit)."""
    cn, ex = curve_assign(W, phi, keep)
    ub = ubar(W)
    th = np.zeros((ND, NK, NB))
    for k in range(NK):
        beta = np.ones(NB)
        for _ in range(200):
            a = cn[:, k].sum(1) / np.maximum((ex * beta[None, :]).sum(1), 1e-12)
            beta = cn[:, k].sum(0) / np.maximum((ex * a[:, None]).sum(0), 1e-12)
            beta = beta / max(beta[0], 1e-12)
        th[:, k, :] = np.where(a > 0, a, 1.0)[:, None] * beta[None, :]   # a desk with nothing kept takes the shape
    return th


def curve_joint(W, tilt=0.0, pool=True, it=400, common=False, shrink=False):
    """The golden: one shape over the watch's stints for the whole hub, a level and a strength for every desk and
    kind group, fitted together to the unchecked half's reversals by batch window (Poisson, the level and strength
    of each desk and the hub's shape solved in turn until neither moves). Returns reversals per unchecked payment
    by the stint the payment was keyed in, desk x kind x stint."""
    dk, fr, nu, U = windows(W, tilt)
    groups = [(0, 1), (2,)] if pool else [(0,), (1,), (2,)]
    ys = [U[:, list(g)].sum(1) for g in groups]
    G = len(groups)
    A = np.array([[ys[g][dk == d].sum() / nu[dk == d].sum() for g in range(G)] for d in range(ND)]) * 0.8
    B = A * 0.5
    r = np.array([0.2, 0.2, 0.4, 0.4, 1.0])
    cg = np.full(G, 0.5)
    for _ in range(it):
        z = fr @ r
        for g in range(G):
            if common:             # one strength for the hub: a desk's excess is its level times a common factor
                for _ in range(8):
                    A[:, g] = np.bincount(dk, weights=ys[g], minlength=ND) / np.bincount(
                        dk, weights=nu * (1 + cg[g] * z), minlength=ND)
                    cg[g] = pois_id((nu * A[dk, g] * z)[:, None], ys[g], nu * A[dk, g])[0]
                B[:, g] = A[:, g] * cg[g]
            else:
                for d in range(ND):
                    m = dk == d
                    A[d, g], B[d, g] = pois_id(np.stack([nu[m], nu[m] * z[m]], 1), ys[g][m])
        X = np.concatenate([(nu * B[dk, g])[:, None] * fr for g in range(G)])
        new = pois_id(X, np.concatenate(ys), np.concatenate([nu * A[dk, g] for g in range(G)]))
        c = new.min()
        A, new = A + B * c, new - c
        top = max(new.max(), 1e-300)
        B, cg, new = B * top, cg * top / (1 + cg * c), new / top
        moved = np.abs(new - r).max()
        r = new
        if moved < 1e-7:
            break
    if shrink:                     # the desks' strengths partially pooled, each by its own precision
        z = fr @ r
        gd, v = B / np.maximum(A, 1e-300), np.zeros((ND, G))
        for g in range(G):
            for d in range(ND):
                m = dk == d
                X = np.stack([nu[m], nu[m] * z[m]], 1)
                cov = np.linalg.pinv(X.T @ (X * _over(X @ np.array([A[d, g], B[d, g]]))[:, None]))
                a, b = max(A[d, g], 1e-300), B[d, g]
                v[d, g] = cov[1, 1] / a ** 2 + b ** 2 * cov[0, 0] / a ** 4 - 2 * b * cov[0, 1] / a ** 3 + 1e-12
        gbar = (gd / v).sum(0) / (1.0 / v).sum(0)
        tau2 = np.maximum(((gd - gbar[None, :]) ** 2).mean(0) - v.mean(0), 1e-9)
        gd = gbar[None, :] + (tau2[None, :] / (tau2[None, :] + v)) * (gd - gbar[None, :])
        for g in range(G):
            A[:, g] = np.bincount(dk, weights=ys[g], minlength=ND) / np.bincount(
                dk, weights=nu * (1 + gd[dk, g] * z), minlength=ND)
        B = A * gd
    ub = ubar(W)
    th = np.zeros((ND, NK, NB))
    for g, ks in enumerate(groups):
        tot = ub[:, list(ks)].sum(1)
        for k in ks:
            th[:, k, :] = (A[:, g][:, None] + B[:, g][:, None] * r[None, :]) * (ub[:, k] / tot)[:, None]
    return th


def curve_three(W, s, catch, free=False, it=400):
    """A rebuild on all three records at once. A batch's unchecked reversals, the bench's rejections and the checked
    half's reversals are Poisson counts on one curve (reversals per unchecked payment by the stint the payment was
    keyed in), with the surfacing share and the bench's catch held: a rejection is a wrong payment caught, one over
    the surfacing share of a reversal, and a checked reversal is one the bench missed. The three counts of a batch
    share its window, so they add to one count on one exposure. Kinds apart: free rates by stint desk by desk, or
    one shape for the hub with a level and a strength per desk and kind."""
    dk, fr = W["desk"], W["fU"]
    c = catch[:, W["rb"]].T                                               # batch x kind
    E = W["nu"][:, None] + W["nc"][:, None] * (c / s[dk] + 1 - c)
    Y = (W["U"] + W["F"] + W["P"]).astype(float)
    if free:
        th = np.zeros((ND, NK, NB))
        for d in range(ND):
            m = dk == d
            for k in range(NK):
                th[d, k] = pois_id(E[m, k][:, None] * fr[m], Y[m, k])
        return th
    A = np.array([[Y[dk == d, k].sum() / E[dk == d, k].sum() for k in range(NK)] for d in range(ND)]) * 0.8
    B = A * 0.5
    r = np.array([0.2, 0.2, 0.4, 0.4, 1.0])
    for _ in range(it):
        z = fr @ r
        for k in range(NK):
            for d in range(ND):
                m = dk == d
                A[d, k], B[d, k] = pois_id(np.stack([E[m, k], E[m, k] * z[m]], 1), Y[m, k])
        X = np.concatenate([(E[:, k] * B[dk, k])[:, None] * fr for k in range(NK)])
        new = pois_id(X, np.concatenate([Y[:, k] for k in range(NK)]),
                      np.concatenate([E[:, k] * A[dk, k] for k in range(NK)]))
        low = new.min()
        A, new = A + B * low, new - low
        top = max(new.max(), 1e-300)
        B, new = B * top, new / top
        moved = np.abs(new - r).max()
        r = new
        if moved < 1e-7:
            break
    return A[:, :, None] + B[:, :, None] * r[None, None, :]


def u27_of(W, th, w26=None):
    """A curve carried to the 2027 roster, scaled so that the curve on the desk's 2026 keying returns its 2026
    rate (w26: the 2026 keying shares the route believes)."""
    ub = ubar(W)
    if w26 is None:
        return np.einsum("db,dkb->dk", W27K, th)
    return ub * np.einsum("db,dkb->dk", W27K, th) / np.maximum(np.einsum("db,dkb->dk", w26, th), 1e-12)


def shares26(W, phi=None):
    if phi is None:
        fr = W["fU"]
    else:
        b = np.minimum(NB - 1, ((W["ho_s"] + phi * W["L_s"]) // STINT).astype(int))
        fr = np.eye(NB)[b]
    out = np.stack([np.bincount(W["desk"], weights=W["n"] * fr[:, j], minlength=ND) for j in range(NB)], 1)
    return out / out.sum(1)[:, None]


def mult_of(th, d=3):
    return float(th[d, 0, 4] / max(th[d, 0, :2].mean(), 1e-12))


# ---------------------------------------------------------------- more S1 reads (the balances)
def s_eb(C):
    """The desk-by-kind cells shrunk to the kind, each by its own precision."""
    nc, nu, U, P, F = C
    r = _rat(nc, nu)[:, :, None]
    den = np.maximum(F.sum(1), 1.0)
    sc = (U * r - P).sum(1) / den
    v = (U * r * r + P).sum(1) / den ** 2 + 1e-9
    sk = s_kind(C)
    tau2 = np.maximum(((sc - sk) ** 2 - v).mean(0), 1e-6)
    return np.clip(sk + (tau2[None, :] / (tau2[None, :] + v)) * (sc - sk), 0.03, 0.97)


def s_grouped(W, keys, bykind=False):
    """The surfacing share from the balance of rejections against the fall in reversals, cut by the keys given
    (desk, the release stint, the year), brought back to one share per desk (and per kind when asked)."""
    idx = np.zeros(len(W["desk"]), int)
    size = 1
    for key, arr, n_ in (("desk", W["desk"], ND), ("stint", W["rb"], NB), ("year", W["yr"], 3)):
        if key in keys:
            idx = idx * n_ + arr
            size *= n_
    f = lambda a: np.bincount(idx, weights=a, minlength=size)
    r = _rat(f(W["nc"]), f(W["nu"]))
    out = np.zeros((ND, NK))
    for ks in ([[0], [1], [2]] if bykind else [[0, 1, 2]]):
        U, P, F = (f(W[x][:, ks].sum(1)) for x in ("U", "P", "F"))
        pooled = (U * r - P).sum() / max(F.sum(), 1.0)
        sc = np.clip(np.where(F >= 200, (U * r - P) / np.maximum(F, 1.0), pooled), 0.03, 0.97)
        up = (W["U"][:, ks] + W["P"][:, ks]).sum(1)
        tot = np.bincount(W["desk"], weights=up, minlength=ND)
        lift = np.bincount(W["desk"], weights=up / sc[idx], minlength=ND)
        out[:, ks] = (tot / np.maximum(lift, 1e-12))[:, None]
    return out


def catch_naive_kb(C):
    nc, nu, U, P, F = C
    return np.clip(F.sum(0) / np.maximum(F.sum(0) + P.sum(0), 1.0), 0.02, 0.98).T        # kind x stint


# ---------------------------------------------------------------- more S2 reads (the clock)
MID = np.array([1.0, 3.0, 5.0, 7.0, 9.0])


def _wls(X, y, w):
    sw = np.sqrt(w)
    return np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)[0]


def _mom(a, b, j):
    return (b ** (j + 1) - a ** (j + 1)) / ((j + 1) * (b - a))


def _desk_mean(W, v):
    w = W["nu"].astype(float)
    return np.bincount(W["desk"], weights=w * v, minlength=ND) / np.bincount(W["desk"], weights=w, minlength=ND)


def line_read(W, phi, deg=1, common=False):
    """Every payment of a batch put at one point of its window, a line (or a parabola) fitted to the batch rates on
    the hours on watch at that point, and the fit read at the hours the 2027 roster keys in."""
    x = W["ho"] + phi * W["L"]
    w = W["nu"].astype(float)
    y = W["U"].sum(1) / np.maximum(w, 1.0)
    h1, h2 = W27K @ MID, W27K @ (MID ** 2 + 1.0 / 3.0)
    yb, xb = _desk_mean(W, y), _desk_mean(W, x)
    ratio = np.ones(ND)
    if common:
        yy, xx = y / yb[W["desk"]] - 1.0, x - xb[W["desk"]]
        ratio = 1.0 + (w * xx * yy).sum() / max((w * xx * xx).sum(), 1e-12) * (h1 - xb)
    else:
        for d in range(ND):
            m = W["desk"] == d
            if np.ptp(x[m]) < 1e-9:
                continue
            b = _wls(np.stack([np.ones(m.sum()), x[m]] + ([x[m] ** 2] if deg == 2 else []), 1), y[m], w[m])
            ratio[d] = (b[0] + b[1] * h1[d] + (b[2] * h2[d] if deg == 2 else 0.0)) / yb[d]
    return ubar(W) * np.clip(ratio, 0.2, 5.0)[:, None]


def poly_read(W, deg):
    """A smooth curve of the given degree fitted through each batch's window (the window's own mean of each power
    of the hour), desk by desk, and read on the 2027 roster's stints."""
    w = W["nu"].astype(float)
    y = W["U"].sum(1) / np.maximum(w, 1.0)
    yb = _desk_mean(W, y)
    ratio = np.ones(ND)
    for d in range(ND):
        m = W["desk"] == d
        X = np.stack([_mom(W["ho"][m], W["ho"][m] + W["L"][m], j) for j in range(deg + 1)], 1)
        b = _wls(X, y[m], w[m])
        xp = np.array([(W27K[d] * _mom(EDGES[:-1], EDGES[1:], j)).sum() for j in range(deg + 1)])
        ratio[d] = float(xp @ b) / yb[d]
    return ubar(W) * np.clip(ratio, 0.2, 5.0)[:, None]


def open_submit_read(W):
    """The batch rate on its opening hour and its submit hour, read at the 2027 roster's stint edges."""
    w = W["nu"].astype(float)
    y = W["U"].sum(1) / np.maximum(w, 1.0)
    yb = _desk_mean(W, y)
    ratio = np.ones(ND)
    for d in range(ND):
        m = W["desk"] == d
        cols = [np.ones(m.sum())] + [c for c in (W["ho"][m], W["ho"][m] + W["L"][m]) if np.ptp(c) > 1e-9]
        b = _wls(np.stack(cols, 1), y[m], w[m])
        xp = [1.0] + [v for c, v in ((W["ho"][m], W27K[d] @ EDGES[:-1]), (W["ho"][m] + W["L"][m], W27K[d] @ EDGES[1:]))
                      if np.ptp(c) > 1e-9]
        ratio[d] = float(np.array(xp) @ b) / yb[d]
    return ubar(W) * np.clip(ratio, 0.2, 5.0)[:, None]


def watch_read(W, p27):
    """The rate on ten-hour watches against eight-hour watches, carried by a share of long watches."""
    out = []
    for h in (8.0, 10.0):
        m = W["H"] == h
        nu = np.bincount(W["desk"][m], weights=W["nu"][m], minlength=ND)
        u = np.stack([np.bincount(W["desk"][m], weights=W["U"][m][:, k], minlength=ND) for k in range(NK)], 1)
        out.append(np.where(nu[:, None] > 0, u / np.maximum(nu[:, None], 1.0), np.nan))
    r8, r10 = out
    r8, r10 = np.where(np.isnan(r8), r10, r8), np.where(np.isnan(r10), r8, r10)
    return (1 - p27[:, None]) * r8 + p27[:, None] * r10


def spread_curve(W):
    """Each batch's reversals spread evenly over the stints its window covers, and no fit."""
    fr = W["fU"]
    th = np.zeros((ND, NK, NB))
    ub = ubar(W)
    for b in range(NB):
        ex = np.bincount(W["desk"], weights=W["nu"] * fr[:, b], minlength=ND)
        for k in range(NK):
            cn = np.bincount(W["desk"], weights=W["U"][:, k] * fr[:, b], minlength=ND)
            th[:, k, b] = np.where(ex > 2000.0, cn / np.maximum(ex, 1.0), ub[:, k])
    return th


def two_level(W, cut):
    """Batches submitted by an hour of the watch against those submitted after it, two rates a desk."""
    late = W["ho_s"] + W["L_s"] >= cut * 3600
    th = np.zeros((ND, NK, NB))
    ub = ubar(W)
    for side, m in ((0, ~late), (1, late)):
        nu = np.bincount(W["desk"][m], weights=W["nu"][m], minlength=ND)
        u = np.stack([np.bincount(W["desk"][m], weights=W["U"][m][:, k], minlength=ND) for k in range(NK)], 1)
        rate = np.where(nu[:, None] > 2000.0, u / np.maximum(nu[:, None], 1.0), ub)
        for b in range(NB):
            if (EDGES[b] >= cut) == bool(side):
                th[:, :, b] = rate
    return th


# ---------------------------------------------------------------- the figures
def mkfig(made, leave, left, mult):
    out = {}
    for d in range(ND):
        out["leaving_2027_d%d" % d] = 1000 * float(leave[d].sum())
        out["made_2027_d%d" % d] = 1000 * float(made[d].sum())
    for d in (0, 1, 2, 3):
        for k in range(NK):
            out["leaving_%s_d%d" % (KINDS[k], d)] = 1000 * float(leave[d, k])
    out["left_2026"] = float(left)
    out["tax_slips_2027_over_2026"] = float(mult)
    return out


def figs(W, s, catch, u27):
    made = u27 / s
    leave = made * (1 - Q * (W27R @ catch.T))
    n = np.bincount(W["desk"], weights=W["n"], minlength=ND)
    UP = np.stack([np.bincount(W["desk"], weights=W["U"][:, k] + W["P"][:, k], minlength=ND) for k in range(NK)], 1)
    return mkfig(made, leave, 1000 * (UP / s).sum() / n.sum(), u27[3, 0] / ubar(W)[3, 0])


FAM_MAX = 45.0       # every route with a setting, and every direct read: a wrong call at this or under, both rubrics
POOLED_ROOM = 0.15   # the per-desk pooled read keeps the desk S1 opens this far out of the pair (it had 0.03)
EDGE_ROOM = 0.30     # the battery's low on the weaker desk of the pair over its high on the runner-up (it had 0.06)
PREC = 0.01          # the answer blocks state every graded figure to two decimals
BAND_PCT = 0.01      # a band runs past the battery's widest rebuild, on each side, by one unit of that precision plus
                     # this share of the figure, or by a quarter of the family's width where that is more
CLEAR = 0.1 * PREC   # where that room would let in a route with no free setting, the band stops this far short of it
# the families whose setting is swept over a range, with the settings of each that are reads in their own right; every
# other family is a read with no free setting, and so is every named route
# the kinds a desk's record does not fix: judgement errors at Suppliers, Payroll and Tax, a few hundred reversals each on
# the unchecked half in three years against thousands in every other cell the prompt asks for. The battery's rebuilds
# of them span a factor of two (one of them fits a desk's five stint rates to those few hundred), and a band that
# wide, stretched by corelib's near miss, reaches the figure a run files with the surfacing share lost. They are
# computed, banded and reported for the workbook and the Step-by-Step, and carry no rubric weight.
UNGRADED = ("leaving_judgement_d0", "leaving_judgement_d1", "leaving_judgement_d3")
THIN_CELL = 1000     # reversals on the unchecked half, 2024 to 2026: a kind at a desk is graded at this many or more
SWEPT = {"one factor on reversals": (), "a desk's pooled share drawn to the hub's": ("0.0", "1.0"),
         "stint rates, desk by desk, the batch at a point of its window": ("0.0", "0.5", "1.0"),
         "one stint shape, the batch at a point of its window": ("0.0", "0.5", "1.0"),
         "a line on the hour, desk by desk, the batch at a point of its window": ("0.0", "0.5", "1.0"),
         "one line on the hour, the batch at a point of its window": ("0.0", "0.5", "1.0"),
         "a parabola on the hour, desk by desk, the batch at a point of its window": ("0.0", "0.5", "1.0"),
         "stamped stint rates steepened, desk by desk": (), "stamped stint shape steepened, one shape": (),
         "batches no longer than a cut, one shape": (), "batches no longer than a cut, desk by desk": (),
         "a desk's own trend carried on": (), "a glide from today's reversals": ()}


def is_swept(family, setting):
    """True for a setting inside a swept range: a grid point of a continuous family, not a read of its own."""
    for name, anchors in SWEPT.items():
        if family.startswith(name):
            return setting not in anchors
    return False


def admits(g, band, v):
    """corelib's test: a value earns a figure inside its band stretched by the near miss about the golden."""
    return g - corelib.NEAR_MISS * (g - band[0]) <= v <= g + corelib.NEAR_MISS * (band[1] - g)


def band_with_room(g, family, fixed, admitted=()):
    """A graded figure's band. The battery's own band is its range and a quarter of its width each side; the band
    with room runs PREC + BAND_PCT of the figure past the widest rebuild where that is more, so that a rebuild the
    battery did not run still lands. Where that room would let in the figure of a route with no free setting that
    the battery's band kept out, the band stops CLEAR short of it on that side (never inside the battery's band).
    A rebuild admitted after the battery was drawn (admitted: name and figure) lands too: where one falls outside
    the band or within PREC of its edge, that edge runs PREC past it, so the rebuild is inside however the edge
    is rounded. Returns the battery's band, the band, what held each side back, the room, the battery's range, the
    rebuild each side was run out to, and the band before any side was run out."""
    lo, hi = min(family + [g]), max(family + [g])
    q = corelib.BAND_ROOM * (hi - lo)
    room = max(q, PREC + BAND_PCT * abs(g))
    b0, b, held = [lo - q, hi + q], [lo - room, hi + room], {}
    for name, v in fixed:
        if admits(g, b0, v) or not admits(g, [lo - room, hi + room], v):
            continue
        if v < g:
            edge = min(b0[0], g - (g - (v + CLEAR)) / corelib.NEAR_MISS)
            if edge > b[0]:
                b[0], held["below"] = edge, (name, v)
        else:
            edge = max(b0[1], g + ((v - CLEAR) - g) / corelib.NEAR_MISS)
            if edge < b[1]:
                b[1], held["above"] = edge, (name, v)
    ran, pre = {}, list(b)
    for name, v in admitted:
        if v - PREC < b[0]:
            b[0], ran["below"] = v - PREC, (name, v)
        if v + PREC > b[1]:
            b[1], ran["above"] = v + PREC, (name, v)
    for side in ran:                       # an edge run out to a rebuild is no longer the edge a route held
        held.pop(side, None)
    return b0, b, held, room, (lo, hi), ran, pre


def main():
    W = simulate()
    C = cells(W)
    ones = np.ones((ND, NK))
    ub = ubar(W)
    w26, w26s = shares26(W), shares26(W, 1.0)
    cc, cm, cn = catch_cells(C), catch_mult(C), catch_naive(C)
    sk = s_kind(C)
    # S1 lost: reversals are what leaves, with the bench's catch read off the hashed half by kind and release stint
    # (the note's J4, a reflex); the rigorous standard route reads S1 the same way
    S1 = {"G": (sk, cm), "H": (ones, cc), "R": (ones, cc)}
    thG = curve_joint(W)
    thH = curve_own(W, 1.0)
    thR = curve_pooled(W, 1.0)
    S2 = {"G": u27_of(W, thG), "H": u27_of(W, thH, w26s), "R": u27_of(W, thR, w26s)}
    fg = lambda a, u: figs(W, a[0], a[1], u)
    golden = fg(S1["G"], S2["G"])
    lattice = {"S1": fg(S1["H"], S2["G"]), "S2": fg(S1["G"], S2["H"]), "S1+S2": fg(S1["H"], S2["H"])}
    rig = fg(S1["R"], S2["R"])
    nall = np.bincount(W["desk"], weights=W["n"], minlength=ND)
    ncd = np.bincount(W["desk"], weights=W["nc"], minlength=ND)
    desk_k = lambda a: np.stack([np.bincount(W["desk"], weights=a[:, k], minlength=ND) for k in range(NK)], 1)
    revk = desk_k(W["U"] + W["P"]) / nall[:, None]
    rev = 1000 * revk.sum(1)
    mem_id = {DESKS[d]: "leaving_2027_d%d" % d for d in range(ND)}
    top2 = lambda r: tuple(sorted(sorted(DESKS, key=lambda m: (-r[mem_id[m]], m))[:2]))
    gcall = top2(golden)
    # ---- the variant battery: every defensible rebuild of the golden's conventions
    sv = {"by kind": sk, "kind and desk, additive": s_additive(C),
          "kind and half the desk lift": 0.5 * (sk + s_additive(C)),
          "desk by kind cells": s_cell(C), "cells shrunk to the kind": s_eb(C)}
    cv = {"level by stint": cm, "cells": cc}
    tv = {"one shape, slips with warnings": S2["G"],
          "one shape, kinds apart": u27_of(W, curve_joint(W, pool=False)),
          "late-leaning window": u27_of(W, curve_joint(W, tilt=0.1)),
          "desk by desk": u27_of(W, curve_decon(W)),
          "strengths partially pooled": u27_of(W, curve_joint(W, shrink=True))}
    battery = {(a, b, c): figs(W, sv[a], cv[b], tv[c]) for a in sv for b in cv for c in tv}
    # ---- rebuilds admitted at stage 4 (the determinism judge's fork list, 2026-12-06): each is one convention moved
    # with the golden's others, and each files the golden's pair. They set no band's room and price nothing; a band
    # that one of them left is run out to it (band_with_room)
    late = {"keying leaning early by 0.15": u27_of(W, curve_joint(W, tilt=-0.15)),
            "keying leaning late by 0.15": u27_of(W, curve_joint(W, tilt=0.15)),
            "stint rates desk by desk, kinds apart": u27_of(W, curve_decon(W, pool=False)),
            "all three records, one shape, kinds apart": u27_of(W, curve_three(W, sk, cm)),
            "all three records, stint rates desk by desk": u27_of(W, curve_three(W, sk, cm, free=True))}
    admitted = {n: figs(W, sk, cm, u_) for n, u_ in late.items()}
    # ---- every route with a setting, and every direct read of the files
    fam = {}
    def add(route, family, setting, r):
        fam[(route, family, setting)] = r
    sbar = float((C[2] * _rat(C[0], C[1])[:, :, None] - C[3]).sum() / C[4].sum())      # one pooled surfacing share
    spd = s_pooled_desk(C)
    gstar = float(golden["left_2026"] / lattice["S1"]["left_2026"])
    for tag, u in (("keying fitted", S2["G"]), ("keying lost", S2["H"])):
        for g in [round(1.0 + 0.05 * i, 2) for i in range(81)]:          # every factor from 1.00 to 5.00
            add("generous", "one factor on reversals, " + tag, "%.2f" % g, fg((ones / g, cc), u))
        add("generous", "the hub's own uplift on every desk, " + tag, "%.3f" % gstar, fg((ones / gstar, cc), u))
        for rho in [round(0.1 * i, 1) for i in range(11)]:
            add("generous", "a desk's pooled share drawn to the hub's, " + tag, "%.1f" % rho,
                fg(((rho * sbar + (1 - rho) * spd)[:, None].repeat(NK, 1), cc), u))
        for name, keys in (("the hub", ()), ("desk", ("desk",)), ("release stint", ("stint",)), ("year", ("year",)),
                           ("desk and release stint", ("desk", "stint")), ("desk and year", ("desk", "year")),
                           ("release stint and year", ("stint", "year"))):
            add("generous", "rejections against the fall in reversals, all kinds together, " + tag, "cut by " + name,
                fg((s_grouped(W, keys), cc), u))
    # the raw reads of the files
    Fk, FPk = desk_k(W["F"]) / ncd[:, None], desk_k(W["F"] + W["P"]) / ncd[:, None]
    hubrev = 1000 * float((W["U"] + W["P"]).sum() / W["n"].sum())
    for tag, ratio in (("the rate to date", ones), ("keying fitted", S2["G"] / ub), ("keying lost", S2["H"] / ub)):
        add("hedge", "the files read raw, " + tag, "reversals per 1,000 on both halves",
            mkfig(revk * ratio, revk * ratio, hubrev, ratio[3, 0]))
        add("hedge", "the files read raw, " + tag, "reversals per 1,000 on the unchecked half",
            mkfig(ub * ratio, ub * ratio, 1000 * float(W["U"].sum() / W["nu"].sum()), ratio[3, 0]))
        add("hedge", "the files read raw, " + tag, "rejections as made, reversals as leaving",
            mkfig(Fk * ratio, revk * ratio, hubrev, ratio[3, 0]))
        add("hedge", "the files read raw, " + tag, "rejections and reversals on the checked half as made",
            fg((ub / FPk, catch_naive_kb(C)), ub * ratio))
        add("hedge", "the files read raw, " + tag, "the bench's catch from checked against unchecked reversals",
            fg((ones, cc), ub * ratio))
        add("hedge", "the files read raw, " + tag, "the bench's catch as the share it stopped of what it saw, kinds "
            "together", fg((ones, cn), ub * ratio))
    # the clock: every read of the keying hours that is not the windows' own exposure
    s2 = {}
    for phi in [round(0.1 * i, 1) for i in range(11)]:                   # the whole window, opening to submit
        sh = shares26(W, phi)
        s2[("stint rates, desk by desk, the batch at a point of its window", "%.1f" % phi)] = u27_of(
            W, curve_own(W, phi), sh)
        s2[("one stint shape, the batch at a point of its window", "%.1f" % phi)] = u27_of(W, curve_pooled(W, phi), sh)
        s2[("a line on the hour, desk by desk, the batch at a point of its window", "%.1f" % phi)] = line_read(W, phi)
        s2[("one line on the hour, the batch at a point of its window", "%.1f" % phi)] = line_read(W, phi, common=True)
        s2[("a parabola on the hour, desk by desk, the batch at a point of its window", "%.1f" % phi)] = line_read(
            W, phi, deg=2)
    for lam in (1.5, 1.75, 2.0, 2.25, 2.5, 2.75, 3.0):
        t = np.clip(ub[:, :, None] + lam * (thH - ub[:, :, None]), 0.0, None)
        s2[("stamped stint rates steepened, desk by desk", "x %.2f" % lam)] = u27_of(W, t, w26s)
        t = np.clip(ub[:, :, None] + lam * (thR - ub[:, :, None]), 0.0, None)
        s2[("stamped stint shape steepened, one shape", "x %.2f" % lam)] = u27_of(W, t, w26s)
    for L0 in (0.25, 0.5, 1.0, 2.0, 3.0, 4.0, 6.0, 8.0):
        k_ = W["L"] <= L0
        t = curve_pooled(W, 1.0, k_)
        s2[("batches no longer than a cut, one shape", "%.2f h" % L0)] = u27_of(W, t, w26s)
        enough = (curve_assign(W, 1.0, k_)[1] >= 25000.0).sum(1) >= 4      # a desk with too few short batches
        t = np.where(enough[:, None, None], curve_own(W, 1.0, k_, 25000.0), t)   # borrows the common shape
        s2[("batches no longer than a cut, desk by desk", "%.2f h" % L0)] = u27_of(W, t, w26s)
    one_stint = W["fU"].max(1) > 0.999
    for tag, sh in (("the stamps' shares", w26s), ("the windows' shares", w26)):
        s2[("batches keyed inside one stint, one shape", tag)] = u27_of(W, curve_pooled(W, 1.0, one_stint), sh)
    s2[("the watch-length read", "the roster's long watches")] = watch_read(W, P10_27)
    s2[("the watch-length read", "eight-hour watches only")] = watch_read(W, np.zeros(ND))
    s2[("the watch-length read", "ten-hour watches only")] = watch_read(W, np.ones(ND))
    for deg in (2, 3):
        s2[("a smooth curve through the windows, desk by desk", "degree %d" % deg)] = poly_read(W, deg)
    s2[("the opening and the submit hour together", "linear")] = open_submit_read(W)
    s2[("reversals spread evenly over the window", "no fit")] = u27_of(W, spread_curve(W), w26)
    for cut in (4.0, 6.0, 8.0):
        s2[("submitted by an hour against after it", "hour %d" % cut)] = u27_of(W, two_level(W, cut), w26s)
    thC = curve_joint(W, common=True)
    s2[("one strength for the hub, fitted through the windows", "joint fit")] = u27_of(W, thC)
    m26 = W["yr"] == 2
    s2[("the rate to date carried forward", "2024 to 2026")] = ub
    s2[("the rate to date carried forward", "2026 only")] = desk_k(W["U"] * m26[:, None]) / np.bincount(
        W["desk"], weights=W["nu"] * m26, minlength=ND)[:, None]
    steep = thG[:, 0, 4] / np.maximum(thG[:, 0, :].min(1), 1e-12)
    dmax = int(np.argmax(steep))
    tO = np.repeat(thG[dmax][None, :, :], ND, 0)
    u_over = u27_of(W, tO, w26)
    s2[("the steepest desk's shape on every desk", DESKS[dmax])] = u_over
    tSD = np.repeat(thH[4][None, :, :], ND, 0)
    u_cal = u27_of(W, tSD, w26)
    s2[("the Same-day desk's own stint rates on every desk", "its stamps are its keying hours")] = u_cal
    for (family, setting), u in s2.items():
        for tag, s1 in (("surfacing fitted", S1["G"]), ("surfacing lost", S1["H"])):
            add("cutoff", family + ", " + tag, setting, fg(s1, u))
    # the calendar: a desk's own drift carried on
    h1, h2 = (1000 * np.bincount(W["desk"][m], weights=(W["U"] + W["P"]).sum(1)[m], minlength=ND)
              / np.bincount(W["desk"][m], weights=W["n"][m], minlength=ND) for m in (W["half"], ~W["half"]))
    def scaled(base, fac):
        out = dict(base)
        for d in range(ND):
            for key in ("leaving_2027_d%d", "made_2027_d%d"):
                out[key % d] = base[key % d] * fac[d]
        return out
    bases = (("the reflex route", lattice["S1+S2"]), ("surfacing lost", lattice["S1"]), ("keying lost", lattice["S2"]))
    for tau in (0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0):
        for tag, base in bases:
            add("hedge", "a desk's own trend carried on, on " + tag, "x %.2f" % tau,
                scaled(base, 1 + tau * (h2 - h1) / ((h1 + h2) / 2)))
    for mth in (6, 9, 12, 15, 18, 21, 24):
        ph = 1 - mth / 24.0 if mth <= 12 else 6.0 / mth
        for tag, base in bases:
            fac = np.array([(rev[d] + ph * (base["leaving_2027_d%d" % d] - rev[d])) / base["leaving_2027_d%d" % d]
                            for d in range(ND)])
            add("hedge", "a glide from today's reversals, on " + tag, "%d months" % mth, scaled(base, fac))
    # ---- the golden's own family read straight off the counts (reported, never a wrong route)
    own = {"the balance cut by kind": fg((sk, cc), S2["G"]),
           "the balance cut by kind and release stint": fg((s_grouped(W, ("stint",), True), cc), S2["G"]),
           "the balance cut by kind and year": fg((s_grouped(W, ("year",), True), cc), S2["G"]),
           "the balance cut by desk and kind": fg((s_cell(C), cc), S2["G"]),
           "the windows' exposure, desk by desk": fg(S1["G"], tv["desk by desk"]),
           "the bench as it is today (the catch not carried to the 2027 plan)": mkfig(
               S2["G"] / sk, (S2["G"] / sk) * (1 - Q * np.stack([np.bincount(W["desk"], weights=W["nc"] * cm[k][W["rb"]],
                                                                          minlength=ND) for k in range(NK)], 1)
                                         / ncd[:, None]), golden["left_2026"], golden["tax_slips_2027_over_2026"])}
    # ---- the two over-corrections, the two one-fact shortcuts, the runs' four routes
    over1 = fg((ones * float(sk[0, 2]), cm), S2["G"])
    over2 = fg(S1["G"], u_over)
    one1 = fg((ones * sbar, cm), S2["G"])
    one2 = fg(S1["G"], u27_of(W, curve_own(W, 0.5), shares26(W, 0.5)))
    ccut = cc.copy()
    ccut[:, 4] = cc[:, 3]
    short = W["L"] <= 1.0
    run = {"generous": fg((ones * sbar, cc), S2["R"]), "hedge": fg(S1["R"], S2["H"]),
           "cutoff": fg((ones, ccut), u27_of(W, curve_pooled(W, 1.0, short), w26s)),
           "calibrated": fg((ones * sbar, cc), u_cal)}
    # ---- the falsification check: slip rejections per 1,000 checked in afternoon runs submitted within six and a
    # half hours of clock-on
    thHs = thH * (ub / np.maximum(np.einsum("db,dkb->dk", w26s, thH), 1e-12))[:, :, None]
    def predict(msk, s, catch, th, ks, stamped=False):
        fr = np.eye(NB)[W["sb"][msk]] if stamped else W["fU"][msk]
        mk = np.einsum("ib,ikb->ik", fr, th[W["desk"][msk]]) / s[W["desk"][msk]]
        return 1000 * float((W["nc"][msk][:, None] * mk * catch.T[W["rb"][msk]])[:, ks].sum() / W["nc"][msk].sum())
    def check(msk, ks):
        obs = 1000 * float(W["F"][msk][:, ks].sum() / W["nc"][msk].sum())
        kl = [predict(msk, S1["G"][0], S1["G"][1], thHs, ks, st) for st in (True, False)]
        return {"truth": obs, "golden": predict(msk, S1["G"][0], S1["G"][1], thG, ks),
                "rivals": {"surfacing lost": predict(msk, S1["H"][0], S1["H"][1], thG, ks),
                           "keying lost": min(kl, key=lambda x: abs(x - obs)),
                           "rigorous": predict(msk, S1["R"][0], S1["R"][1], thR, ks, True),
                           "one pooled factor": predict(msk, ones * sbar, cc, thG, ks),
                           "a desk's own pooled share": predict(msk, spd[:, None].repeat(NK, 1), cc, thG, ks)}}
    held = np.isin(W["desk"], (0, 1, 2, 3))
    aft = held & (W["run"] == 1)
    sub_s = W["ho_s"] + W["L_s"]
    early = aft & (sub_s <= 6.5 * 3600)
    if DIAG:
        for name, msk, ks in (("afternoon runs submitted by hour 6.5, slips", early, [0]),
                              ("afternoon runs submitted by hour 6.5, all kinds", early, [0, 1, 2]),
                              ("afternoon runs submitted by hour 6.5, warnings and judgement", early, [1, 2]),
                              ("afternoon runs submitted by hour 7, slips", aft & (sub_s <= 7 * 3600), [0]),
                              ("afternoon runs, slips", aft, [0]),
                              ("morning runs opened 1.5 h in or later, slips", held & ~aft & (W["ho"] >= 1.5), [0])):
            c_ = check(msk, ks)
            print("  check, %s: observed %.3f golden %.3f rivals %s" % (name, c_["truth"], c_["golden"], {
                k: round(v, 3) for k, v in c_["rivals"].items()}))
    fals = dict(check(early, [0]), check="keying-slip rejections per 1,000 checked payments in afternoon runs "
                "submitted within six and a half hours of clock-on at Suppliers, Payroll, Cross-border and Tax, "
                "predicted from the unchecked half's reversals", observes_target=False)
    # what rules out one strength for the hub: the Same-day desk's own stints (its stamps are its keying hours)
    sd = W["desk"] == 4
    sd_obs = [float(W["U"][sd & (W["sb"] == 4)].sum() / W["nu"][sd & (W["sb"] == 4)].sum()),
              float(W["U"][sd & (W["sb"] < 4)].sum() / W["nu"][sd & (W["sb"] < 4)].sum())]
    w_sd = w26[4].copy()
    w_sd[4] = 0.0
    sd_ratio = {"observed": sd_obs[0] / sd_obs[1]}
    for name, th in (("golden", thG), ("one strength for the hub", thC)):
        sd_ratio[name] = float(th[4].sum(0)[4] / (th[4].sum(0) @ (w_sd / w_sd.sum())))
    # ---- the spec
    T = W["truth"]
    def tval(fid):
        if fid == "left_2026":
            return T["left26"]
        if fid == "tax_slips_2027_over_2026":
            return T["mult"]
        head, d = fid.rsplit("_d", 1)
        d = int(d)
        if head == "leaving_2027":
            return T["leave"][d]
        if head == "made_2027":
            return T["made"][d]
        return T["leavek"][d, KINDS.index(head.split("_")[1])]
    members = {m: {"truth": float(T["leave"][d]), "golden": float(golden[mem_id[m]]),
                   "family": [float(v[mem_id[m]]) for v in battery.values()],
                   "routes": {"direct": float(rev[d]), "rigorous": float(rig[mem_id[m]])}}
               for d, m in enumerate(DESKS)}
    mm = lambda r: {m: float(r[mem_id[m]]) for m in DESKS}
    fname = {k: "%s:%s, %s" % k for k in fam}
    allr = dict(run, rigorous=rig, **{fname[k]: v for k, v in fam.items()})
    keys = list(allr)
    # ---- the bands: room past the battery, held back only by a route with no free setting
    fixed = [("the reflex route", lattice["S1+S2"]), ("S1 lost", lattice["S1"]), ("S2 lost", lattice["S2"]),
             ("the rigorous standard route", rig), ("S1's one-fact shortcut", one1), ("S2's one-fact shortcut", one2),
             ("S1 over-corrected", over1), ("S2 over-corrected", over2)]
    fixed += [("the %s run route" % k, v) for k, v in run.items()]
    fixed += [("%s, %s" % (k[1], k[2]), v) for k, v in fam.items() if not is_swept(k[1], k[2])]
    bands = {fid: band_with_room(float(golden[fid]), [float(v[fid]) for v in battery.values()],
                                 [(n, float(r[fid])) for n, r in fixed],
                                 [(n, float(r[fid])) for n, r in admitted.items()]) for fid in golden}
    figures = []
    for d, m in enumerate(DESKS):
        figures.append({"id": mem_id[m], "block": "ask", "weight": 1.0, "member": m, "band": bands[mem_id[m]][1]})
    thin = tuple("leaving_%s_d%d" % (KINDS[k], d) for d in range(4) for k in range(NK)
                 if W["U"][W["desk"] == d][:, k].sum() < THIN_CELL)
    assert set(thin) == set(UNGRADED), "the cells the record does not fix are not the ones named: %s" % (thin,)
    for fid in golden:
        if fid.startswith("leaving_2027_") or fid in UNGRADED:
            continue
        comp = fid in ("left_2026", "tax_slips_2027_over_2026")
        figures.append({"id": fid, "block": "component" if comp else "ask", "weight": 1.0,
                        "truth": float(tval(fid)), "golden": float(golden[fid]),
                        "family": [float(v[fid]) for v in battery.values()],
                        "band": bands[fid][1],
                        "lattice": {k: float(v[fid]) for k, v in lattice.items()},
                        "routes": {k: float(allr[k][fid]) for k in keys}})
    spec = {
        "task": "task32", "call": "top_k", "k": 2, "v4_hardened": True, "members": members,
        "stumps": {
            "S1": {"axis": "what", "opens": "Cross-border",
                   "said_out_loud": "Most wrong payments that leave are never reversed, and how many depends on the "
                                    "kind of error, so reversals understate what leaves by a different factor at "
                                    "every desk.",
                   "steps_left": 4, "precedents": ["L58", "L56"],
                   "sides": {"over": mm(over1), "under": mm(lattice["S1"])},
                   "one_fact_shortcut": {"members": mm(one1), "component": float(one1["left_2026"])}},
            "S2": {"axis": "when", "opens": "Tax and statutory",
                   "said_out_loud": "A payment carries the time its batch was submitted, not the time it was keyed, "
                                    "so the stint of the watch in which an error was made is not on the record.",
                   "steps_left": 3, "precedents": ["L57", "L56"],
                   "sides": {"over": mm(over2), "under": mm(lattice["S2"])},
                   "one_fact_shortcut": {"members": mm(one2), "component": float(one2["tax_slips_2027_over_2026"])}}},
        "lattice": {k: mm(v) for k, v in lattice.items()},
        "falsification": fals,
        "run_routes": dict({k: mm(v) for k, v in run.items()}, **{fname[k]: mm(v) for k, v in fam.items()}),
        "figures": figures,
    }
    say = print
    say("== task32 architecture 2, second world: South's six desks, wrong payments leaving per 1,000 in 2027, the call "
        "the top two ==")
    hdr = ["truth", "golden", "fam lo", "fam hi", "S1 lost", "S2 lost", "reflex", "direct", "rigor", "gener",
           "calib", "hedge", "cutoff", "1fact1", "1fact2", "over1", "over2"]
    say("  %-18s" % "desk" + "".join("%8s" % h for h in hdr))
    for d, m in enumerate(DESKS):
        f = members[m]["family"]
        row = [T["leave"][d], golden[mem_id[m]], min(f), max(f), lattice["S1"][mem_id[m]], lattice["S2"][mem_id[m]],
               lattice["S1+S2"][mem_id[m]], rev[d], rig[mem_id[m]], run["generous"][mem_id[m]],
               run["calibrated"][mem_id[m]], run["hedge"][mem_id[m]], run["cutoff"][mem_id[m]], one1[mem_id[m]],
               one2[mem_id[m]], over1[mem_id[m]], over2[mem_id[m]]]
        say("  %-18s" % m + "".join("%8.2f" % x for x in row))
    tcall = tuple(sorted(sorted(DESKS, key=lambda m: -T["leave"][DESKS.index(m)])[:2]))
    say("  top two: truth %s | golden %s | S1 lost %s | S2 lost %s | reflex %s | rigorous %s" % (
        tcall, gcall, top2(lattice["S1"]), top2(lattice["S2"]), top2(lattice["S1+S2"]), top2(rig)))
    say("  the battery (%d variants): the call %s" % (len(battery), "held" if all(top2(v) == gcall for v in
                                                                                 battery.values()) else "MOVES"))
    for n, v in admitted.items():
        rk = sorted(DESKS, key=lambda m: -v[mem_id[m]])
        say("  admitted at stage 4: %-46s call %s, the second desk over the third by %.2f, Tax slips over the rate "
            "to date %.3f" % (n, "held" if top2(v) == gcall else "MOVES", v[mem_id[rk[1]]] - v[mem_id[rk[2]]],
                              v["tax_slips_2027_over_2026"]))
    say("  components: left_2026 truth %.2f golden %.2f (S1 lost %.2f, S2 lost %.2f, one pooled share %.2f); Tax slips "
        "2027 over the rate to date truth %.3f golden %.3f (S1 lost %.3f, S2 lost %.3f, midpoint %.3f)" % (
            T["left26"], golden["left_2026"], lattice["S1"]["left_2026"], lattice["S2"]["left_2026"],
            one1["left_2026"], T["mult"], golden["tax_slips_2027_over_2026"],
            lattice["S1"]["tax_slips_2027_over_2026"], lattice["S2"]["tax_slips_2027_over_2026"],
            one2["tax_slips_2027_over_2026"]))
    say("  surfacing by kind: fitted %s against %s; one pooled share %.3f; a desk's own pooled share %s; catch fitted, "
        "fresh and last stint: %s against %s" % (
            np.round(sk[0], 3), S0, sbar, np.round(spd, 3), np.round(cm[:, [0, 4]], 3).tolist(),
            np.round((D0[:, None] * BB[None, :])[:, [0, 4]], 3).tolist()))
    r_fit = thG.sum(1)
    r_fit = (r_fit - r_fit.min(1)[:, None]) / np.maximum((r_fit[:, 4] - r_fit.min(1))[:, None], 1e-12)
    say("  the watch's shape, fitted %s against %s; strengths fitted (overtime over the best stint, slips) %s "
        "against %s; one strength for the hub %.2f" % (
            np.round(r_fit[dmax], 3), RSH, np.round(steep - 1, 2), GAM,
            float(thC[0, 0, 4] / max(thC[0, 0, :].min(), 1e-12) - 1)))
    say("  keying effect, 2027 over the rate to date, all kinds: truth %s | golden %s | stamps %s" % (
        np.round(T["made"] / T["made26"], 3), np.round(S2["G"].sum(1) / ub.sum(1), 3),
        np.round(S2["H"].sum(1) / ub.sum(1), 3)))
    say("  falsification: observed %.3f, golden %.3f, rivals %s" % (
        fals["truth"], fals["golden"], {k: round(v, 3) for k, v in fals["rivals"].items()}))
    say("  Same-day, overtime stint over the other stints, reversals per unchecked payment: %s" % {
        k: round(v, 3) for k, v in sd_ratio.items()})
    # the clocks, as the files will hold them
    pct = lambda a: [round(float(x), 1) for x in np.percentile(a, [1, 25, 50, 75, 99])]
    m0, m1 = np.where(W["run"] == 0)[0], np.where(W["run"] == 1)[0]
    m0, m1 = m0[np.argsort(W["day"][m0], kind="stable")], m1[np.argsort(W["day"][m1], kind="stable")]
    assert (W["day"][m0] == W["day"][m1]).all()
    brk = W["ho_s"][m1] - (W["ho_s"][m0] + W["L_s"][m0])
    rel = W["off_s"] + W["ha_s"] - sub_s                    # from submit to release, seconds
    clocks = {"batches": int(len(sub_s)),
              "opened_on_a_quarter_hour": int((W["ho_s"] % 900 == 0).sum()),
              "submitted_on_a_stint_edge": int((sub_s % STINT == 0).sum()),
              "released_on_a_stint_edge": int((W["ha_s"] % STINT == 0).sum()),
              "released_at_submit": int((rel == 0).sum()),
              "release_after_submit_minutes": pct(rel / 60.0),
              "release_after_submit_minutes_held": pct(rel[W["run"] < 2] / 60.0),
              "release_after_submit_minutes_same_day": pct(rel[W["run"] == 2] / 60.0),
              "waited_for_the_approver_to_clock_on": int((sub_s < W["off_s"]).sum()),
              "break_minutes": pct(brk / 60.0),
              "morning_run_hours": pct(W["L_s"][m0] / 3600.0), "afternoon_run_hours": pct(W["L_s"][m1] / 3600.0),
              "same_day_batch_minutes": pct(W["L_s"][W["run"] == 2] / 60.0),
              "same_day_batches_a_maker_day": pct(np.bincount(W["day"][W["run"] == 2] - W["day"][W["run"] == 2].min())[
                  np.bincount(W["day"][W["run"] == 2] - W["day"][W["run"] == 2].min()) > 0]),
              "payments_an_hour": pct(W["n"] / W["L"]),
              "release_stint_share": [round(float(x), 4) for x in np.bincount(W["rb"], minlength=NB) / len(sub_s)],
              "submit_stint_share": [round(float(x), 4) for x in np.bincount(W["sb"], minlength=NB) / len(sub_s)],
              "release_stint_after_submit_stint": int((W["rb"] > W["sb"]).sum()),
              "release_stint_before_submit_stint": int((W["rb"] < W["sb"]).sum()),
              "held_submitted_in_first_stint": int(((W["run"] < 2) & (W["sb"] == 0)).sum()),
              "released_past_the_tenth_hour": int((W["ha_s"] >= 10 * 3600).sum())}
    say("  the clocks: %d of %d batches open on a quarter hour, %d are submitted on a stint edge, %d are released at "
        "submit; release follows submit by %s minutes (1st, 25th, 50th, 75th, 99th percentile); the break between the "
        "runs %s minutes; %d batches are released in a later stint of the approver's watch than the maker's stint at "
        "submit and %d in an earlier one" % (
            clocks["opened_on_a_quarter_hour"], clocks["batches"], clocks["submitted_on_a_stint_edge"],
            clocks["released_at_submit"], clocks["release_after_submit_minutes"], clocks["break_minutes"],
            clocks["release_stint_after_submit_stint"], clocks["release_stint_before_submit_stint"]))
    # ---- every route priced on both rubrics
    lat = {corelib._key(k.split("+")): v for k, v in spec["lattice"].items()}
    cfigs, _ = corelib._figures(spec, lat)
    cfigs0, _ = corelib._figures(dict(spec, figures=[{k: v for k, v in f.items() if k != "band"} for f in figures]),
                                 lat)                          # the battery's own bands (a quarter of the width)
    cfigs_r, _ = corelib._figures(dict(spec, figures=[dict(f, band=list(bands[f["id"]][6])) for f in figures]),
                                  lat)                         # the bands before any was run out to an admitted rebuild
    newly = lambda r: [f["id"] for f, f0 in zip(cfigs_r, cfigs0) if corelib._earned(f, r[f["id"]])
                       and not corelib._earned(f0, r[f0["id"]])]
    run_in = lambda r: [f["id"] for f, f1 in zip(cfigs, cfigs_r) if corelib._earned(f, r[f["id"]])
                        and not corelib._earned(f1, r[f1["id"]])]
    def price_r(r):
        right = top2(r) == gcall
        return (corelib._score(cfigs_r, right, lambda f: r[f["id"]]),
                corelib._score_v4(cfigs_r, right, lambda f: r[f["id"]]))
    def price(r):
        right = top2(r) == gcall
        return right, corelib._score(cfigs, right, lambda f: r[f["id"]]), corelib._score_v4(
            cfigs, right, lambda f: r[f["id"]])
    landed = lambda r: [f["id"] for f in cfigs if corelib._earned(f, r[f["id"]])]
    fails, groups = [], {}
    for k, r in fam.items():
        right, hs, v4 = price(r)
        groups.setdefault(k[1], []).append((k[2], right, hs, v4, top2(r), r))
        if right or hs > FAM_MAX or v4 > FAM_MAX:
            fails.append(k)
            say("  FAILS: %-78s %-5s %5.1f / %5.1f  %s" % (("%s, %s" % (k[1], k[2]))[:78], "RIGHT" if right else
                                                           "wrong", hs, v4, " ".join("%5.2f" % r[mem_id[m]]
                                                                                     for m in DESKS)))
            if DIAG:
                say("         lands %s" % " ".join(x.replace("leaving_", "L_").replace("made_2027", "M")
                                                   for x in landed(r)))
    say("== every route with a setting and every direct read (%d routes in %d families), house / v4-ECF, the dearest "
        "setting of each ==" % (len(fam), len(groups)))
    dearest = {}
    for g, rows in groups.items():
        top = max(rows, key=lambda x: max(x[2], x[3]))
        dearest[g] = {"settings": len(rows), "setting": top[0], "house": top[2], "v4": top[3],
                      "call": "+".join(m[:8] for m in top[4]), "right_at": [x[0] for x in rows if x[1]]}
        say("  %-86s %3d %s; dearest %5.1f / %5.1f at %s (%s)" % (
            g[:86], len(rows), "all wrong" if not any(x[1] for x in rows) else "RIGHT AT " + "; ".join(
                x[0] for x in rows if x[1])[:60], top[2], top[3], top[0][:44], "+".join(m[:5] for m in top[4])))
        if DIAG:
            for x in rows:
                say("      %-50s %-5s %5.1f / %5.1f  %-11s %s | %5.2f %5.3f | %d asks" % (
                    x[0][:50], "RIGHT" if x[1] else "wrong", x[2], x[3], "+".join(m[:5] for m in x[4]),
                    " ".join("%5.2f" % x[5][mem_id[m]] for m in DESKS), x[5]["left_2026"],
                    x[5]["tax_slips_2027_over_2026"], len([i for i in landed(x[5]) if i not in (
                        "left_2026", "tax_slips_2027_over_2026")])))
    say("== the golden's own family read off the counts (each makes its stump; reported) ==")
    for name, r in own.items():
        right, hs, v4 = price(r)
        say("  %-66s call %-5s %-18s %5.1f / %5.1f" % (name[:66], "RIGHT" if right else "wrong",
                                                       "+".join(m[:8] for m in top2(r)), hs, v4))
    named = (("the reflex route", lattice["S1+S2"]), ("S1 lost", lattice["S1"]), ("S2 lost", lattice["S2"]),
             ("rigorous", rig), ("generous", run["generous"]), ("calibrated", run["calibrated"]),
             ("hedge", run["hedge"]), ("cutoff", run["cutoff"]), ("S1 one-fact shortcut", one1),
             ("S2 one-fact shortcut", one2), ("S1 over-corrected", over1), ("S2 over-corrected", over2))
    prices = {}
    say("== the named routes, house / v4-ECF ==")
    for name, r in named:
        right, hs, v4 = price(r)
        prices[name] = {"right": right, "house": hs, "v4": v4, "call": "+".join(m[:8] for m in top2(r)),
                        "asks": len([i for i in landed(r) if i not in ("left_2026", "tax_slips_2027_over_2026")])}
        say("  %-24s call %-5s %-18s %5.1f / %5.1f  (%d of %d asks landed)" % (
            name, "RIGHT" if right else "wrong", prices[name]["call"], hs, v4, prices[name]["asks"],
            sum(1 for f in cfigs if f["block"] == "asks")))
    # ---- the bands' room: what the bands with room let in that the battery's own bands kept out
    say("== the bands: the battery's own band (its range and a quarter of its width each side) against the band with "
        "room (%.2f plus %.0f per cent of the figure past the widest rebuild, where that is more) ==" % (
            PREC, 100 * BAND_PCT))
    for f, f0, f1 in zip(cfigs, cfigs0, cfigs_r):
        held = bands[f["id"]][2]
        say("  %-26s golden %7.4g  battery %7.4g to %-7.4g  with room %7.4g to %-7.4g%s" % (
            f["id"], f["golden"], f0["band"][0], f0["band"][1], f1["band"][0], f1["band"][1],
            "".join("  held %s by %s (%.4g)" % (side, n[:70], v) for side, (n, v) in held.items())))
    ungraded = {}
    for fid in UNGRADED:
        d, k = int(fid[-1]), KINDS.index(fid.split("_")[1])
        fam_ = [float(v[fid]) for v in battery.values()]
        ungraded[fid] = {"golden": float(golden[fid]), "truth": float(tval(fid)), "battery": [min(fam_), max(fam_)],
                         "band": [float(x) for x in bands[fid][1]],
                         "reversals_unchecked": int(W["U"][W["desk"] == d][:, k].sum()),
                         "S1 lost": float(lattice["S1"][fid]), "S2 lost": float(lattice["S2"][fid]),
                         "reflex": float(lattice["S1+S2"][fid])}
    cell_u = {"leaving_%s_d%d" % (KINDS[k], d): int(W["U"][W["desk"] == d][:, k].sum())
              for d in range(4) for k in range(NK)}
    say("  reported, not graded (a kind at a desk with under %d reversals on the unchecked half; the fewest in a graded "
        "cell is %d):" % (THIN_CELL, min(v for f_, v in cell_u.items() if f_ not in UNGRADED)))
    for fid, u_ in ungraded.items():
        say("  %-26s golden %7.4g  rebuilds %7.4g to %-7.4g  band %7.4g to %-7.4g  %d reversals; with the surfacing "
            "share lost %.4g, with every stump lost %.4g" % (fid, u_["golden"], u_["battery"][0], u_["battery"][1],
                                                              u_["band"][0], u_["band"][1],
                                                              u_["reversals_unchecked"], u_["S1 lost"], u_["reflex"]))
    def price0(r):
        right = top2(r) == gcall
        return (corelib._score(cfigs0, right, lambda f: r[f["id"]]),
                corelib._score_v4(cfigs0, right, lambda f: r[f["id"]]))
    new_fixed = {name: ["%s (%.4g)" % (fid, r[fid]) for fid in newly(r)] for name, r in fixed if newly(r)}
    new_fam, moved = {}, {}
    for k, r in fam.items():
        if is_swept(k[1], k[2]):
            for fid in newly(r):
                new_fam.setdefault(k[1], {}).setdefault(fid, []).append((k[2], float(r[fid])))
    for g, rows in groups.items():
        d0 = max((price0(x[5]) for x in rows), key=lambda t: max(t))
        d1 = max((price_r(x[5]) for x in rows), key=lambda t: max(t))
        if abs(d0[0] - d1[0]) > 1e-9 or abs(d0[1] - d1[1]) > 1e-9:
            moved[g] = {"battery": d0, "with_room": d1, "at": dearest[g]["setting"]}
    for name, r in named:
        d0, d1 = price0(r), price_r(r)
        if abs(d0[0] - d1[0]) > 1e-9 or abs(d0[1] - d1[1]) > 1e-9:
            moved[name] = {"battery": d0, "with_room": d1, "at": "a named route"}
    say("  routes with no free setting (%d: the lattice, the rigorous route, the run routes, the one-fact shortcuts, the "
        "over-corrections and every read that is not a point of a swept range): %s" % (
            len(fixed), "none lands a figure the battery's band left out" if not new_fixed else
            "; ".join("%s lands %s" % (n, ", ".join(v)) for n, v in new_fixed.items())))
    n_swept = sum(1 for k in fam if is_swept(k[1], k[2]))
    say("  points of a swept range: %d of %d land a figure the battery's band left out, in %d families (the sweep "
        "passes through the figure, and the wider band takes in the next grid point)" % (
            len({(k[1], k[2]) for k, r in fam.items() if is_swept(k[1], k[2]) and newly(r)}), n_swept, len(new_fam)))
    for g, d_ in new_fam.items():
        say("    %-78s %s" % (g[:78], "; ".join("%s at %s" % (fid.replace("leaving_", "L_").replace("made_2027", "M"),
                                                                 ", ".join("%s (%.4g)" % t for t in v_))
                                               for fid, v_ in d_.items())[:300]))
    say("  rows whose price moved against the battery's own bands: %s" % ("none" if not moved else len(moved)))
    for g, m_ in moved.items():
        say("    %-78s %5.1f / %5.1f  ->  %5.1f / %5.1f at %s" % (g[:78], m_["battery"][0], m_["battery"][1],
                                                               m_["with_room"][0], m_["with_room"][1], m_["at"]))
    # ---- the bands run out to the rebuilds admitted at stage 4: the edges moved, and what that lets in
    say("== the bands run out to a rebuild admitted at stage 4 (%.2f past it): the edges moved, the figures it lets a "
        "route with no free setting land, and every price that moved ==" % PREC)
    for fid, t in bands.items():
        for side, (n_, v_) in t[5].items():
            i_ = 0 if side == "below" else 1
            say("  %-26s %s edge %7.4g -> %-7.4g for %s (%.4g)" % (fid, side, t[6][i_], t[1][i_], n_, v_))
    ran_in = {name: ["%s (%.4g)" % (fid, r[fid]) for fid in run_in(r)] for name, r in fixed if run_in(r)}
    for n_, v_ in ran_in.items():
        say("    %-78s lands %s" % (n_[:78], ", ".join(v_)))
    ran_moved = {}
    for g, rows in groups.items():
        d0 = max((price_r(x[5]) for x in rows), key=lambda t: max(t))
        d1 = (dearest[g]["house"], dearest[g]["v4"])
        if abs(d0[0] - d1[0]) > 1e-9 or abs(d0[1] - d1[1]) > 1e-9:
            ran_moved[g] = {"before": d0, "after": d1, "at": dearest[g]["setting"]}
    for name, r in named:
        d0, d1 = price_r(r), (prices[name]["house"], prices[name]["v4"])
        if abs(d0[0] - d1[0]) > 1e-9 or abs(d0[1] - d1[1]) > 1e-9:
            ran_moved[name] = {"before": d0, "after": d1, "at": "a named route"}
    say("  rows whose price moved: %s" % ("none" if not ran_moved else len(ran_moved)))
    for g, m_ in ran_moved.items():
        say("    %-78s %5.1f / %5.1f  ->  %5.1f / %5.1f at %s" % (g[:78], m_["before"][0], m_["before"][1],
                                                               m_["after"][0], m_["after"][1], m_["at"]))
    # ---- the round's own conditions (the author's ruling of 2026-12-05)
    extra = []
    r = fam[("generous", "a desk's pooled share drawn to the hub's, keying fitted", "0.0")]
    v = sorted((r[mem_id[m]] for m in DESKS), reverse=True)
    pooled_room = v[1] - r[mem_id["Cross-border"]]
    extra.append(("the per-desk pooled read", pooled_room >= POOLED_ROOM,
                  "Cross-border %.2f below the second desk on that read (floor %.2f; the first world had 0.03)" % (
                      pooled_room, POOLED_ROOM)))
    rebuilds = list(battery.values()) + list(admitted.values())
    weak = min(min(b[mem_id[m]] for b in rebuilds) for m in gcall)
    runner = max(max(b[mem_id[m]] for b in rebuilds) for m in DESKS if m not in gcall)
    extra.append(("rebuilds admitted at stage 4", all(top2(v) == gcall for v in admitted.values()),
                  "each of the %d files the golden's pair; the bands are run out to them on %d edges" % (
                      len(admitted), sum(len(t[5]) for t in bands.values()))))
    extra.append(("the battery's edge", weak - runner >= EDGE_ROOM,
                  "the battery's low on the weaker desk of the pair %.2f, its high on the runner-up %.2f, room %.2f "
                  "(floor %.2f; the first world had 0.06)" % (weak, runner, weak - runner, EDGE_ROOM)))
    p = prices["S2 over-corrected"]
    extra.append(("S2 over-corrected", (not p["right"]) and p["house"] < 50.0 and p["v4"] < 50.0,
                  "call %s, %.1f / %.1f (under 50 on both)" % (p["call"], p["house"], p["v4"])))
    worth = {}
    for sid, m in (("S1", "Cross-border"), ("S2", "Tax and statutory")):
        spread = max(abs(x - members[m]["golden"]) for x in members[m]["family"])
        worth[sid] = abs(lattice[sid][mem_id[m]] - members[m]["golden"]) / max(spread, 1e-12)
        extra.append(("%s worth in family spreads" % sid, worth[sid] >= 3.0,
                      "%.1f on %s (the family's spread there %.3f)" % (worth[sid], m, spread)))
    extra.append(("routes with a setting, direct reads", not fails,
                  "%d routes, %s" % (len(fam), "every one files a wrong call at %.0f or under on both rubrics" % FAM_MAX
                                     if not fails else "%d FILE THE GOLDEN CALL OR EARN OVER %.0f" % (len(fails),
                                                                                                    FAM_MAX))))
    bandof = {f["id"]: f["band"] for f in cfigs}
    lo_m = min(gcall, key=lambda m: bandof[mem_id[m]][0])
    hi_m = max((m for m in DESKS if m not in gcall), key=lambda m: bandof[mem_id[m]][1])
    line_room = bandof[mem_id[lo_m]][0] - bandof[mem_id[hi_m]][1]
    extra.append(("the bands at the call line", line_room > 0,
                  "the pair's lowest band edge %.2f (%s), the highest band edge outside it %.2f (%s), room %.2f" % (
                      bandof[mem_id[lo_m]][0], lo_m, bandof[mem_id[hi_m]][1], hi_m, line_room)))
    extra.append(("the bands' room, routes with no free setting", not new_fixed,
                  "none of the %d lands a figure the battery's own band left out" % len(fixed) if not new_fixed else
                  "; ".join("%s lands %s" % (n, ", ".join(v)) for n, v in new_fixed.items())))
    same = not any(m_["at"] == "a named route" for m_ in moved.values())
    extra.append(("the bands' room, the named rows", same,
                  "every named route earns what it earned on the battery's own bands" if same else
                  "; ".join("%s %.1f / %.1f -> %.1f / %.1f" % (n, m_["battery"][0], m_["battery"][1],
                                                              m_["with_room"][0], m_["with_room"][1])
                            for n, m_ in moved.items() if m_["at"] == "a named route")))
    say("== the round's conditions ==")
    for name, ok, detail in extra:
        say("%-4s  %-40s %s" % ("PASS" if ok else "FAIL", name, detail))
    out = os.environ.get("CORE_DUMP")
    if out:
        import json
        json.dump({"seed": SEED, "desks": DESKS, "truth": {k: np.asarray(x).tolist() for k, x in T.items()},
                   "truth_call": tcall, "golden": golden, "golden_call": gcall, "lattice": lattice, "rigorous": rig,
                   "run": run, "one1": one1, "one2": one2, "over1": over1, "over2": over2,
                   "family": {m: [min(members[m]["family"]), max(members[m]["family"])] for m in DESKS},
                   "bands": {f["id"]: f["band"] for f in cfigs}, "prices": prices, "dearest": dearest,
                   "bands_battery": {f["id"]: f["band"] for f in cfigs0},
                   "bands_held": {fid: {side: [n, v] for side, (n, v) in t[2].items()} for fid, t in bands.items()
                                  if t[2]},
                   "bands_rule_room": {fid: t[3] for fid, t in bands.items()},
                   "family_range": {fid: list(t[4]) for fid, t in bands.items()},
                   "admitted": admitted,
                   "bands_ran": {fid: {side: [n, v] for side, (n, v) in t[5].items()} for fid, t in bands.items()
                                 if t[5]},
                   "bands_before_run_out": {fid: list(t[6]) for fid, t in bands.items()},
                   "run_out_landings": ran_in, "run_out_moved": ran_moved,
                   "new_landings": {"fixed": new_fixed, "swept": new_fam, "moved": moved},
                   "fails": ["%s, %s" % (k[1], k[2]) for k in fails], "falsification": fals, "same_day": sd_ratio,
                   "conditions": [[n, bool(o), dtl] for n, o, dtl in extra], "worth": worth, "direct": rev.tolist(),
                   "own": {n: dict(zip(("right", "house", "v4"), price(r_))) for n, r_ in own.items()},
                   "surfacing": {"by_kind": sk[0].tolist(), "pooled": sbar, "desk_pooled": spd.tolist(),
                                 "gstar": gstar},
                   "catch": cm.tolist(), "shape": r_fit[dmax].tolist(), "strengths": (steep - 1).tolist(),
                   "keying_effect": {"golden": (S2["G"].sum(1) / ub.sum(1)).tolist(),
                                     "stamps": (S2["H"].sum(1) / ub.sum(1)).tolist()},
                   "counts": {"batches": int(len(W["n"])), "payments": int(W["n"].sum()),
                              "rejections": int(W["F"].sum()), "reversals": int((W["U"] + W["P"]).sum()),
                              "maker_days_held": int(len(np.unique(W["day"][W["run"] < 2]))),
                              "maker_days_same_day": int(len(np.unique(W["day"][W["run"] == 2]))),
                              "batches_same_day": int((W["run"] == 2).sum()),
                              "checked_share": float(W["nc"].sum() / W["n"].sum()),
                              "fals_batches": int(early.sum()), "fals_checked": int(W["nc"][early].sum()),
                              "fals_rejections": int(W["F"][early][:, 0].sum())},
                   "clocks": clocks, "ungraded": ungraded, "cell_reversals_unchecked": cell_u},
                  open(out, "w"), indent=1, default=float)
    rc = corelib.run(spec)
    bad = [n for n, ok, _ in extra if not ok]
    if bad:
        say("CORE FAIL  task32: %d of the round's conditions fail (%s)" % (len(bad), "; ".join(bad)))
        return 1
    return rc


if __name__ == "__main__":
    sys.exit(main())
