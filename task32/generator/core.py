#!/usr/bin/env python3
"""task32 architecture 2, the core. A payments bureau's South hub: six desks key payments in work batches, a hashed
half of every batch goes through a second check at the release bench, and a wrong payment that leaves comes back as a
reversal only when somebody notices. The call is the two desks that will let the most wrong payments leave per 1,000
in 2027, under the filed 2027 roster (when in a watch each desk keys) and bench plan (how fresh the approvers are).

Two judgments, each an estimator on its own records:
  S1  what leaves is not what is reversed: the share of wrong payments that ever surface and the bench's catch share
      are fitted together, by kind, from three rates the hashed half creates (rejections and reversals on the checked
      half, reversals on the unchecked half), and the catch share is carried to the bench's 2027 hours on watch.
  S2  a payment carries its batch's submit time, never its keying time: makers' error rate by hours on watch is
      recovered per desk from the batch windows (an exposure deconvolution) and carried to the 2027 roster.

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
TILT = 0.0                                                 # keying inside a window runs a little late (the world)

# ---- the world's dials (the process; every one is across all six desks) ----
VOL = np.array([4.5, 3.6, 2.4, 2.7, 3.0, 1.8]) * 1e6       # payments keyed in 2024 to 2026
BASE = np.array([[6.1, 1.85, 0.9],                          # wrong payments made per 1,000 in a fresh hour, by kind
                 [4.4, 1.6, 1.15],
                 [1.3, 1.5, 5.3],
                 [2.45, 1.45, 1.45],
                 [3.8, 2.1, 1.5],
                 [1.5, 1.0, 1.2]])
GAM = np.array([1.2, 2.0, 0.5, 2.4, 0.2, 1.5])             # how hard a desk's work tires its makers
KAP = np.array([1.0, 1.0, 0.4])                            # slips and missed warnings tire; judgement less
RSH = np.array([0.0, 0.0, 0.10, 0.40, 1.0])                # the shape over a watch's five bands
D0 = np.array([0.90, 0.60, 0.40])                          # a fresh approver's catch share, by kind
BB = np.array([1.0, 1.0, 0.97, 0.90, 0.68])                # the approver's own hours on watch
S0 = np.array([0.85, 0.50, 0.30])                          # share of leaving wrong payments ever reversed, by kind
P10 = np.array([0.25, 0.35, 0.15, 0.20, 0.15, 0.15])       # share of 2026 watches that ran ten hours
HOLD = np.array([0.90, 1.00, 0.15, 1.00, 0.05, 0.90])      # share of payments keyed in long held batches
W27K = np.array([[0.34, 0.32, 0.22, 0.12, 0.00],           # the 2027 roster: share of keying by band of the watch
                 [0.30, 0.30, 0.25, 0.15, 0.00],
                 [0.24, 0.24, 0.24, 0.24, 0.04],
                 [0.08, 0.12, 0.20, 0.35, 0.25],
                 [0.08, 0.12, 0.20, 0.35, 0.25],
                 [0.15, 0.20, 0.20, 0.25, 0.20]])
P10_27 = np.array([0.0, 0.0, 0.15, 0.40, 0.40, 0.35])       # the 2027 roster: share of ten-hour watches
W27R = np.array([[0.35, 0.35, 0.20, 0.10, 0.00],           # the 2027 bench plan: share of release by approver band
                 [0.35, 0.35, 0.20, 0.10, 0.00],
                 [0.25, 0.25, 0.20, 0.20, 0.10],
                 [0.35, 0.35, 0.20, 0.10, 0.00],
                 [0.35, 0.35, 0.20, 0.10, 0.00],
                 [0.25, 0.25, 0.20, 0.20, 0.10]])
for k_, v_ in (("VOL", VOL), ("GAM", GAM), ("HOLD", HOLD)):
    if os.environ.get("CORE_" + k_):
        v_[:] = [float(x) for x in os.environ["CORE_" + k_].split(",")]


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


def simulate():
    rng = np.random.default_rng(SEED)
    delta = rng.normal(0.0, 0.05, ND)                      # who a desk pays: its own lift on surfacing
    cols = []
    for d in range(ND):
        for held in (0, 1):
            share = HOLD[d] if held else 1 - HOLD[d]
            # a held batch is the day's run: opened in the first two hours, submitted in the last two
            nb = max(1, int(VOL[d] * share / (PACE * (6.4 if held else 0.5833))))
            H = np.where(rng.random(nb) < P10[d], 10.0, 8.0)
            if held:
                ho = rng.integers(0, 5, nb) * 0.5
                L = H - ho - rng.integers(0, 5, nb) * 0.5
            else:
                L = rng.choice(np.array([0.25, 0.5, 1.0]), nb)
                ho = np.floor(rng.random(nb) * ((H - L) / 0.25 + 1)) * 0.25
            n = np.maximum(1, np.round(PACE * L * rng.uniform(0.8, 1.2, nb))).astype(int)
            cols.append((np.full(nb, d), L, H, ho, n))
    desk, L, H, ho, n = (np.concatenate([c[i] for c in cols]) for i in range(5))
    e = BASE[:, :, None] * (1 + GAM[:, None, None] * KAP[None, :, None] * RSH[None, None, :]) / 1000.0
    fT = fracs(ho, L, TILT)
    ebar = np.einsum("ib,ikb->ik", fT, e[desk])
    M = rng.poisson(n[:, None] * ebar)
    nc = rng.binomial(n, Q)
    Mc = rng.binomial(M, (nc / n)[:, None])
    rb = np.minimum(NB - 1, ((ho + L - 1e-9) // 2).astype(int))
    dcat = D0[None, :] * BB[rb][:, None]
    F = rng.binomial(Mc, dcat)
    s = expit(logit(S0)[None, :] + delta[desk][:, None])
    P = rng.binomial(Mc - F, s)
    U = rng.binomial(M - Mc, s)
    half = rng.random(len(n)) < 0.5
    W = dict(desk=desk, L=L, H=H, ho=ho, n=n, nc=nc, nu=n - nc, rb=rb, F=F, P=P, U=U, half=half, e=e, delta=delta,
             fU=fracs(ho, L, 0.0))
    # the world's own values (expected, from the process)
    c27 = W27R @ (D0[:, None] * BB[None, :]).T                           # desk x kind
    made27 = np.einsum("db,dkb->dk", W27K, e)
    T = {"leave": 1000 * (made27 * (1 - Q * c27)).sum(1), "made": 1000 * made27.sum(1),
         "leavek": 1000 * made27 * (1 - Q * c27),
         "left26": 1000 * (n[:, None] * ebar * (1 - Q * dcat)).sum() / n.sum(),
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
def rl(X, y, it=600):
    th = np.full(X.shape[1], y.sum() / max(X.sum(), 1e-12))
    xs = np.maximum(X.sum(0), 1e-12)
    for _ in range(it):
        th = th * (X.T @ (y / np.maximum(X @ th, 1e-12))) / xs
    return th


def ubar(W):
    nu = np.bincount(W["desk"], weights=W["nu"], minlength=ND)
    return np.stack([np.bincount(W["desk"], weights=W["U"][:, k], minlength=ND) for k in range(NK)], 1) / nu[:, None]


def curve_decon(W, tilt=0.0, pool=True):
    """Unchecked reversals per payment by the band the payment was keyed in, per desk and kind."""
    fr = W["fU"] if tilt == 0.0 else fracs(W["ho"], W["L"], tilt)
    th = np.zeros((ND, NK, NB))
    ub = ubar(W)
    for d in range(ND):
        m = W["desk"] == d
        X = W["nu"][m][:, None] * fr[m]
        if pool:
            t12 = rl(X, W["U"][m][:, 0] + W["U"][m][:, 1])
            for k in (0, 1):
                th[d, k] = t12 * ub[d, k] / (ub[d, 0] + ub[d, 1])
            th[d, 2] = rl(X, W["U"][m][:, 2])
        else:
            for k in range(NK):
                th[d, k] = rl(X, W["U"][m][:, k])
    return th


def curve_assign(W, phi, keep=None, minexp=2000.0):
    """Every payment of a batch put at one point of its window (phi 1 is the submit stamp)."""
    b = np.minimum(NB - 1, ((W["ho"] + phi * W["L"] - 1e-9).clip(0) // 2).astype(int))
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


def curve_joint(W, tilt=0.0, pool=True, it=400):
    """The golden: one shape over the watch for the whole hub, a level and a strength for every desk and kind
    group, fitted together to the unchecked half's reversals by batch window (Poisson, expectation-maximisation).
    Returns reversals per unchecked payment by the band the payment was keyed in, desk x kind x band."""
    key = (W["desk"] * 100000 + np.round(W["ho"] * 4) * 100 + np.round(W["L"] * 4)).astype(np.int64)
    uq, inv = np.unique(key, return_inverse=True)
    first = np.zeros(len(uq), int)
    first[inv] = np.arange(len(inv))
    dk = W["desk"][first]
    fr = fracs(W["ho"][first], W["L"][first], tilt)
    nu = np.bincount(inv, weights=W["nu"], minlength=len(uq))
    groups = [(0, 1), (2,)] if pool else [(0,), (1,), (2,)]
    ys = [np.bincount(inv, weights=W["U"][:, list(g)].sum(1), minlength=len(uq)) for g in groups]
    G = len(groups)
    A = np.array([[ys[g][dk == d].sum() / nu[dk == d].sum() for g in range(G)] for d in range(ND)]) * 0.8
    B = A * 0.5
    r = np.array([0.0, 0.1, 0.3, 0.6, 1.0])
    E = np.stack([np.bincount(dk, weights=nu * fr[:, b], minlength=ND) for b in range(NB)], 1)      # desk x band
    N = np.bincount(dk, weights=nu, minlength=ND)
    for _ in range(it):
        cb = np.zeros((ND, G, NB))
        ca = np.zeros((ND, G))
        for g in range(G):
            base = nu * A[dk, g]
            exc = nu[:, None] * B[dk, g][:, None] * fr * r[None, :]
            w = ys[g] / np.maximum(base + exc.sum(1), 1e-300)
            ca[:, g] = np.bincount(dk, weights=base * w, minlength=ND)
            for b in range(NB):
                cb[:, g, b] = np.bincount(dk, weights=exc[:, b] * w, minlength=ND)
        A = ca / N[:, None]
        B = cb.sum(2) / np.maximum((E * r[None, :]).sum(1)[:, None], 1e-300)
        r = cb.sum((0, 1)) / np.maximum((B.sum(1)[:, None] * E).sum(0), 1e-300)
        c = r.min()
        A, r = A + B * c, r - c
        B, r = B * r[4], r / max(r[4], 1e-300)
    ub = ubar(W)
    th = np.zeros((ND, NK, NB))
    for g, ks in enumerate(groups):
        tot = ub[:, list(ks)].sum(1)
        for k in ks:
            th[:, k, :] = (A[:, g][:, None] + B[:, g][:, None] * r[None, :]) * (ub[:, k] / tot)[:, None]
    return th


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
        b = np.minimum(NB - 1, ((W["ho"] + phi * W["L"] - 1e-9).clip(0) // 2).astype(int))
        fr = np.eye(NB)[b]
    out = np.stack([np.bincount(W["desk"], weights=W["n"] * fr[:, j], minlength=ND) for j in range(NB)], 1)
    return out / out.sum(1)[:, None]


def mult_of(th, d=3):
    return float(th[d, 0, 4] / max(th[d, 0, :2].mean(), 1e-12))


# ---------------------------------------------------------------- the figures
def figs(W, s, catch, u27, mult):
    made = u27 / s
    c27 = W27R @ catch.T
    leave = made * (1 - Q * c27)
    nu = np.bincount(W["desk"], weights=W["nu"], minlength=ND)
    nc = np.bincount(W["desk"], weights=W["nc"], minlength=ND)
    UP = np.stack([np.bincount(W["desk"], weights=W["U"][:, k] + W["P"][:, k], minlength=ND) for k in range(NK)], 1)
    out = {}
    for d in range(ND):
        out["leaving_2027_d%d" % d] = 1000 * leave[d].sum()
        out["made_2027_d%d" % d] = 1000 * made[d].sum()
    for d in (0, 1, 2, 3):
        for k in range(NK):
            out["leaving_%s_d%d" % (KINDS[k], d)] = 1000 * leave[d, k]
    out["left_2026"] = 1000 * (UP / s).sum() / (nu + nc).sum()
    out["tax_slips_2027_over_2026"] = float(u27[3, 0] / ubar(W)[3, 0])
    return out


def main():
    W = simulate()
    C = cells(W)
    ones = np.ones((ND, NK))
    ub = ubar(W)
    S1 = {"G": (s_kind(C), catch_mult(C)), "H": (ones, catch_naive(C)), "R": (ones, catch_cells(C))}
    thG = curve_joint(W)
    thH = curve_own(W, 1.0)
    thR = curve_pooled(W, 1.0)
    w26s = shares26(W, 1.0)
    S2 = {"G": (u27_of(W, thG), mult_of(thG)), "H": (u27_of(W, thH, w26s), mult_of(thH)),
          "R": (u27_of(W, thR, w26s), mult_of(thR))}
    fg = lambda a, b: figs(W, a[0], a[1], b[0], b[1])
    golden = fg(S1["G"], S2["G"])
    lattice = {"S1": fg(S1["H"], S2["G"]), "S2": fg(S1["G"], S2["H"]), "S1+S2": fg(S1["H"], S2["H"])}
    rig = fg(S1["R"], S2["R"])
    nall = np.bincount(W["desk"], weights=W["n"], minlength=ND)
    rev = 1000 * np.stack([np.bincount(W["desk"], weights=W["U"][:, k] + W["P"][:, k], minlength=ND)
                           for k in range(NK)], 1).sum(1) / nall
    # ---- the variant battery
    sv = {"kind": s_kind(C), "additive": s_additive(C), "kind and half the desk lift": 0.5 * (s_kind(C) + s_additive(C))}
    cv = {"level x band": catch_mult(C), "cells": catch_cells(C)}
    thS, thT = curve_joint(W, pool=False), curve_joint(W, tilt=0.1)
    tv = {"uniform, slips with warnings": (u27_of(W, thG), mult_of(thG)),
          "uniform, kinds apart": (u27_of(W, thS), mult_of(thS)),
          "late-leaning window": (u27_of(W, thT), mult_of(thT))}
    battery = {(a, b, c): figs(W, sv[a], cv[b], tv[c][0], tv[c][1]) for a in sv for b in cv for c in tv}
    # ---- routes with a setting, each against one stump's own mechanism
    sbar = float((C[2] * _rat(C[0], C[1])[:, :, None] - C[3]).sum() / C[4].sum())      # one pooled surfacing share
    spd = s_pooled_desk(C)
    cc = catch_cells(C)
    ccut = cc.copy()
    ccut[:, 4] = cc[:, 3]
    short = W["L"] <= 1.0
    thC = curve_pooled(W, 1.0, short)
    run = {"generous": fg((ones * sbar, cc), S2["R"]), "hedge": fg(S1["R"], S2["H"]),
           "cutoff": fg((ones, ccut), (u27_of(W, thC, shares26(W, 1.0)), mult_of(thC)))}
    fam = {}
    for g in [round(1.0 + 0.05 * i, 2) for i in range(41)]:       # every factor from 1.00 to 3.00 in steps of 0.05
        for tag, s2 in (("fitted", S2["G"]), ("lost", S2["H"])):
            fam["generous:one factor %.2f, keying %s" % (g, tag)] = fg((ones / g, cc), s2)
    # the dearest uniform factor: surfacing fitted for the hub (so S1's own figure is landed) and laid on every desk
    gstar = float(golden["left_2026"] / lattice["S1"]["left_2026"])
    for tag, s2 in (("fitted", S2["G"]), ("lost", S2["H"])):
        fam["generous:one factor %.3f (the hub's own uplift), keying %s" % (gstar, tag)] = fg((ones / gstar, cc), s2)
    for rho in [round(0.1 * i, 1) for i in range(11)]:
        sd = (rho * sbar + (1 - rho) * spd)[:, None].repeat(NK, 1)
        for tag, s2 in (("fitted", S2["G"]), ("lost", S2["H"])):
            fam["generous:desk share pooled %.1f, keying %s" % (rho, tag)] = fg((sd, cc), s2)
    s2routes = {}
    for phi in [round(0.1 * i, 1) for i in range(10)]:
        t = curve_own(W, phi)
        s2routes["own slopes at %.1f of the window" % phi] = (u27_of(W, t, shares26(W, phi)), mult_of(t))
        t = curve_pooled(W, phi)
        s2routes["common slopes at %.1f of the window" % phi] = (u27_of(W, t, shares26(W, phi)), mult_of(t))
    for lam in (1.5, 1.75, 2.0, 2.25, 2.5, 2.75, 3.0):
        t = np.clip(ub[:, :, None] + lam * (thH - ub[:, :, None]), 0.0, None)
        s2routes["own stamped slopes x %.2f" % lam] = (u27_of(W, t, w26s), mult_of(t))
        t = np.clip(ub[:, :, None] + lam * (thR - ub[:, :, None]), 0.0, None)
        s2routes["common stamped slopes x %.2f" % lam] = (u27_of(W, t, w26s), mult_of(t))
    for L0 in (0.25, 0.5, 1.0, 2.0, 3.0, 4.0, 6.0, 8.0):
        k_ = W["L"] <= L0
        t = curve_pooled(W, 1.0, k_)
        s2routes["batches of %.2f h or less, common" % L0] = (u27_of(W, t, w26s), mult_of(t))
        enough = (curve_assign(W, 1.0, k_)[1] >= 25000.0).sum(1) >= 4      # a desk with too few short batches
        t = np.where(enough[:, None, None], curve_own(W, 1.0, k_, 25000.0), t)   # borrows the common shape
        s2routes["batches of %.2f h or less, own" % L0] = (u27_of(W, t, w26s), mult_of(t))
    # the watch-length read: the rate on ten-hour days against eight-hour days, carried by the roster's long share
    r8, r10 = (np.stack([np.bincount(W["desk"][W["H"] == h], weights=W["U"][W["H"] == h][:, k], minlength=ND)
                         for k in range(NK)], 1) / np.bincount(W["desk"][W["H"] == h], weights=W["nu"][W["H"] == h],
                                                               minlength=ND)[:, None] for h in (8.0, 10.0))
    p27 = P10_27[:, None]
    s2routes["the watch-length read"] = ((1 - p27) * r8 + p27 * r10, float(r10[3, 0] / r8[3, 0]))
    for name, s2 in s2routes.items():
        for tag, s1 in (("fitted", S1["G"]), ("lost", S1["H"])):
            fam["cutoff:%s, surfacing %s" % (name, tag)] = fg(s1, s2)
    h1, h2 = (1000 * np.bincount(W["desk"][m], weights=(W["U"] + W["P"]).sum(1)[m], minlength=ND)
              / np.bincount(W["desk"][m], weights=W["n"][m], minlength=ND) for m in (W["half"], ~W["half"]))
    def scaled(base, fac):
        out = dict(base)
        for d in range(ND):
            for key in ("leaving_2027_d%d", "made_2027_d%d"):
                out[key % d] = base[key % d] * fac[d]
        return out
    for tau in (0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0):
        for tag, base in (("reflex", lattice["S1+S2"]), ("surfacing lost", lattice["S1"]),
                          ("keying lost", lattice["S2"])):
            fam["hedge:own trend x %.2f on %s" % (tau, tag)] = scaled(base, 1 + tau * (h2 - h1) / ((h1 + h2) / 2))
    for mth in (6, 9, 12, 15, 18, 21, 24):
        ph = 1 - mth / 24.0 if mth <= 12 else 6.0 / mth
        for tag, base in (("reflex", lattice["S1+S2"]), ("surfacing lost", lattice["S1"]),
                          ("keying lost", lattice["S2"])):
            fac = np.array([(rev[d] + ph * (base["leaving_2027_d%d" % d] - rev[d])) / base["leaving_2027_d%d" % d]
                            for d in range(ND)])
            fam["hedge:glide of %d months on %s" % (mth, tag)] = scaled(base, fac)
    # ---- the two over-corrections and the two one-fact shortcuts
    over1 = fg((ones * float(s_kind(C)[0, 2]), catch_mult(C)), S2["G"])
    relD = thG[3] / np.maximum(np.einsum("b,kb->k", shares26(W)[3], thG[3]), 1e-12)[:, None]
    tO = ub[:, :, None] * relD[None, :, :]
    over2 = fg(S1["G"], (u27_of(W, tO, shares26(W)), mult_of(tO)))
    one1 = fg((ones * sbar, catch_mult(C)), S2["G"])
    tM = curve_own(W, 0.5)
    one2 = fg(S1["G"], (u27_of(W, tM, shares26(W, 0.5)), mult_of(tM)))
    # ---- the falsification check: rejections per 1,000 checked in late-keyed held batches at the two held desks
    msk = ((W["desk"] == 0) | (W["desk"] == 5)) & (W["L"] <= 1.0) & (W["rb"] >= 3)
    def predict(s, catch, th, ks):
        fr = W["fU"][msk]
        mk = np.einsum("ib,ikb->ik", fr, th[W["desk"][msk]]) / s[W["desk"][msk]]
        return 1000 * float((W["nc"][msk][:, None] * mk * catch.T[W["rb"][msk]])[:, ks].sum() / W["nc"][msk].sum())
    thHs = thH * (ub / np.maximum(np.einsum("db,dkb->dk", w26s, thH), 1e-12))[:, :, None]
    def check(ks):
        return {"truth": 1000 * W["F"][msk][:, ks].sum() / W["nc"][msk].sum(),
                "golden": predict(S1["G"][0], S1["G"][1], thG, ks),
                "rivals": {"surfacing lost": predict(S1["H"][0], S1["H"][1], thG, ks),
                           "keying lost": predict(S1["G"][0], S1["G"][1], thHs, ks),
                           "rigorous": predict(S1["R"][0], S1["R"][1], thR, ks),
                           "one pooled factor": predict(ones * sbar, cc, thG, ks)}}
    if DIAG:
        for ks in ([0, 1, 2], [1, 2], [1], [0, 1]):
            c_ = check(ks)
            print("  check on kinds %s: observed %.3f golden %.3f rivals %s" % (ks, c_["truth"], c_["golden"], {
                k: round(v, 3) for k, v in c_["rivals"].items()}))
    fals = dict(check([1, 2]), check="warning and judgement rejections per 1,000 checked payments in batches of an "
                "hour or less submitted six hours or more into the watch at Suppliers and Treasury, predicted from "
                "the unchecked half's reversals", observes_target=False)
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
    mem_id = {DESKS[d]: "leaving_2027_d%d" % d for d in range(ND)}
    members = {m: {"truth": float(T["leave"][d]), "golden": float(golden[mem_id[m]]),
                   "family": [float(v[mem_id[m]]) for v in battery.values()],
                   "routes": {"direct": float(rev[d]), "rigorous": float(rig[mem_id[m]])}}
               for d, m in enumerate(DESKS)}
    mm = lambda r: {m: float(r[mem_id[m]]) for m in DESKS}
    keys = ["rigorous"] + list(run) + list(fam)
    allr = dict(run, rigorous=rig, **fam)
    figures = []
    for d, m in enumerate(DESKS):
        figures.append({"id": mem_id[m], "block": "ask", "weight": 1.0, "member": m})
    for fid in golden:
        if fid.startswith("leaving_2027_"):
            continue
        comp = fid in ("left_2026", "tax_slips_2027_over_2026")
        figures.append({"id": fid, "block": "component" if comp else "ask", "weight": 1.0,
                        "truth": float(tval(fid)), "golden": float(golden[fid]),
                        "family": [float(v[fid]) for v in battery.values()],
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
                                    "so the hour of the watch in which an error was made is not on the record.",
                   "steps_left": 3, "precedents": ["L57", "L56"],
                   "sides": {"over": mm(over2), "under": mm(lattice["S2"])},
                   "one_fact_shortcut": {"members": mm(one2), "component": float(one2["tax_slips_2027_over_2026"])}}},
        "lattice": {k: mm(v) for k, v in lattice.items()},
        "falsification": fals,
        "run_routes": dict({"generous": mm(run["generous"]), "hedge": mm(run["hedge"]), "cutoff": mm(run["cutoff"]),
                            "calibrated": {"none": "no file observes a wrong payment that left and was never "
                                                   "reversed, or the hour in which any payment was keyed"}},
                           **{k: mm(v) for k, v in fam.items()}),
        "figures": figures,
    }
    top2 = lambda r: tuple(sorted(sorted(DESKS, key=lambda m: (-r[mem_id[m]], m))[:2]))
    gcall = top2(golden)
    say = print
    say("== task32 architecture 2: South's six desks, wrong payments leaving per 1,000 in 2027, the call the top two ==")
    hdr = ["truth", "golden", "fam lo", "fam hi", "S1 lost", "S2 lost", "reflex", "direct", "rigor", "gener",
           "hedge", "cutoff", "1fact1", "1fact2"]
    say("  %-18s" % "desk" + "".join("%8s" % h for h in hdr))
    for d, m in enumerate(DESKS):
        f = members[m]["family"]
        row = [T["leave"][d], golden[mem_id[m]], min(f), max(f), lattice["S1"][mem_id[m]], lattice["S2"][mem_id[m]],
               lattice["S1+S2"][mem_id[m]], rev[d], rig[mem_id[m]], run["generous"][mem_id[m]],
               run["hedge"][mem_id[m]], run["cutoff"][mem_id[m]], one1[mem_id[m]], one2[mem_id[m]]]
        say("  %-18s" % m + "".join("%8.2f" % x for x in row))
    say("  top two: truth %s | golden %s | S1 lost %s | S2 lost %s | reflex %s | rigorous %s" % (
        tuple(sorted(sorted(DESKS, key=lambda m: -T["leave"][DESKS.index(m)])[:2])), gcall, top2(lattice["S1"]),
        top2(lattice["S2"]), top2(lattice["S1+S2"]), top2(rig)))
    say("  the battery (%d variants): the call %s" % (len(battery), "held" if all(top2(v) == gcall for v in
                                                                                 battery.values()) else "MOVES"))
    say("  components: left_2026 truth %.2f golden %.2f (S1 lost %.2f, S2 lost %.2f); Tax slips 2027 over 2026 truth %.2f "
        "golden %.2f (S1 lost %.2f, S2 lost %.2f, midpoint %.2f)" % (
            T["left26"], golden["left_2026"], lattice["S1"]["left_2026"], lattice["S2"]["left_2026"], T["mult"],
            golden["tax_slips_2027_over_2026"], lattice["S1"]["tax_slips_2027_over_2026"], lattice["S2"]["tax_slips_2027_over_2026"],
            one2["tax_slips_2027_over_2026"]))
    say("  surfacing by kind: fitted %s against %s; one pooled share %.3f; catch fitted, fresh and last band: %s "
        "against %s" % (np.round(s_kind(C)[0], 3), S0, sbar, np.round(catch_mult(C)[:, [0, 4]], 3).tolist(),
                        np.round((D0[:, None] * BB[None, :])[:, [0, 4]], 3).tolist()))
    say("  falsification: observed %.2f, golden %.2f, rivals %s" % (
        fals["truth"], fals["golden"], {k: round(v, 2) for k, v in fals["rivals"].items()}))
    # ---- every route with a setting, priced on both rubrics
    lat = {corelib._key(k.split("+")): v for k, v in spec["lattice"].items()}
    cfigs, _ = corelib._figures(spec, lat)
    def price(r):
        vals = {f["id"]: (r[f["id"]]) for f in cfigs}
        right = top2(r) == gcall
        return right, corelib._score(cfigs, right, lambda f: vals[f["id"]]), corelib._score_v4(
            cfigs, right, lambda f: vals[f["id"]])
    fails, groups = [], {}
    for name, r in fam.items():
        right, hs, v4 = price(r)
        g = name.split(" x ")[0].split(" at ")[0].split(" of ")[0].split(" factor")[0].split(" pooled")[0]
        g = g + (" | " + name.rsplit(", ", 1)[1] if ", " in name else " | " + name.rsplit(" on ", 1)[1])
        groups.setdefault(g, []).append((name, right, hs, v4, top2(r)))
        if DIAG and (hs > 44.0 or v4 > 44.0):
            say("  landed by %s: %s" % (name[:60], " ".join(f["id"].replace("leaving_", "L_").replace("made_2027", "M")
                                                           for f in cfigs if corelib._earned(f, r[f["id"]]))))
        if right or hs > 50.0 or v4 > 50.0:
            fails.append(name)
            say("  FAILS: %-70s %-5s %5.1f / %5.1f  %s" % (name[:70], "RIGHT" if right else "wrong", hs, v4, " ".join(
                "%5.2f" % r[mem_id[m]] for m in DESKS)))
    say("== the swept families (%d routes), house / v4-ECF, the dearest setting of each ==" % len(fam))
    for g, rows in groups.items():
        top = max(rows, key=lambda x: (x[1], x[2] + x[3]))
        say("  %-58s %2d settings, %s; dearest %5.1f / %5.1f" % (
            g[:58], len(rows), "all wrong" if not any(x[1] for x in rows) else "RIGHT AT: " + "; ".join(
                x[0] for x in rows if x[1])[:120], max(x[2] for x in rows), max(x[3] for x in rows)))
        if DIAG:
            for x in rows:
                say("      %-58s %-5s %5.1f / %5.1f  %-11s %s | %5.2f %5.2f" % (
                    x[0][:58], "RIGHT" if x[1] else "wrong", x[2], x[3], "+".join(m[:5] for m in x[4]),
                    " ".join("%5.2f" % fam[x[0]][mem_id[m]] for m in DESKS), fam[x[0]]["left_2026"],
                    fam[x[0]]["tax_slips_2027_over_2026"]))
    for name, r in (("the reflex route", lattice["S1+S2"]), ("S1 lost", lattice["S1"]), ("S2 lost", lattice["S2"]),
                    ("rigorous", rig), ("generous", run["generous"]), ("hedge", run["hedge"]),
                    ("cutoff", run["cutoff"]), ("S1 one-fact shortcut", one1), ("S2 one-fact shortcut", one2),
                    ("S1 over-corrected", over1), ("S2 over-corrected", over2)):
        right, hs, v4 = price(r)
        say("  %-24s call %-5s %s  %5.1f / %5.1f" % (name, "RIGHT" if right else "wrong",
                                                    "+".join(m[:8] for m in top2(r)), hs, v4))
    say("== swept families: %d routes, %s ==" % (len(fam), "every one files a wrong call at 50 or under" if not fails
                                                 else "%d FILE THE GOLDEN CALL OR EARN OVER 50" % len(fails)))
    rc = corelib.run(spec)
    if fails:
        say("CORE FAIL  task32: %d swept routes file the golden call or earn over 50" % len(fails))
        return 1
    return rc


if __name__ == "__main__":
    sys.exit(main())
