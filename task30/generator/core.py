#!/usr/bin/env python3
"""task30 architecture 2, the stump core (stumping Part 1d). Arithmetic on this world's own arrays: nothing here
reads a prompt or solves a task.

The world. Velmark's Labour Agency pays a short-time allowance for hours an establishment cannot employ its staff.
An establishment may claim only once its working-time accounts stand at the lower limit of its agreement class, and
it keeps working at capacity for as long as its order book lasts. Neither the hours standing in the accounts nor the
work standing in the books is recorded anywhere: the payroll return holds overtime paid out (the account was full)
and the ledger holds hours claimed (the account was empty); the production survey holds orders booked and output
delivered, and never the orders cancelled. The review asks which industries' 2027 short-time hours reach 3 per cent
of contract hours with each establishment's order intake held at its July to December 2026 average.

Two judgments, each with its own estimator on its own records:
  S1 (when)  the hours in the accounts: hours worked are fitted on output for every establishment from the months
             its account stood at a limit (the only months hours worked are known), the balance is run forward from
             its last known state, and the month it reaches the lower limit decides when the claim starts.
  S2 (what)  the work in the books: orders less deliveries less the cancellations the survey never sees (their rate
             is fitted on the months a book ran out), run forward to the month output falls to the intake.
"""
import os
import sys

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills",
                                "stumping"))
import corelib

SEED = 30212
C = 150.0                 # contract hours per worker and month
LINE = 3.0                # the agency's line: 2027 short-time hours, per cent of contract hours
T0, H = 96, 12            # months of record (January 2019 to December 2026) and the forward year
CLASSES = {"A": (40.0, 60.0), "B": (80.0, 120.0), "C": (160.0, 240.0)}   # hours per worker: lower, upper limit
IND = ["pumps", "bearings", "machine_tools", "rail_vehicles", "auto_parts", "packaging", "drives"]
MEMBERS = IND
STUMPS = ["S1", "S2"]
# per industry: establishments, class mix, share hit by the downturn, onset (mean month, sd), depth (mean, sd),
# share with a large contract before the onset, its level and length, norm output range, cancellation rate a month
PAR = {
    "pumps":         dict(n=120, mix=(0.04, 0.08, 0.88), hit=0.92, on=(87, 1.5), depth=(0.30, 0.03),
                          bk=(0.50, 1.18, 14), ys=(0.90, 0.97), chi=0.030),
    "bearings":      dict(n=120, mix=(0.10, 0.55, 0.35), hit=0.80, on=(82, 3), depth=(0.21, 0.04),
                          bk=(0.50, 1.16, 14), ys=(0.80, 0.89), chi=0.030),
    "machine_tools": dict(n=120, mix=(0.60, 0.35, 0.05), hit=0.85, on=(90, 1.5), depth=(0.38, 0.04),
                          bk=(1.00, 1.22, 20), ys=(0.90, 0.97), chi=0.046),
    "rail_vehicles": dict(n=120, mix=(0.60, 0.35, 0.05), hit=0.85, on=(88, 2.5), depth=(0.28, 0.04),
                          bk=(0.92, 1.32, 26), ys=(0.90, 0.97), chi=0.015),
    "auto_parts":    dict(n=120, mix=(0.55, 0.45, 0.00), hit=0.85, on=(78, 6), depth=(0.22, 0.05),
                          bk=(0.50, 1.18, 14), ys=(0.90, 0.97), chi=0.030),
    "packaging":     dict(n=120, mix=(0.30, 0.50, 0.20), hit=0.22, on=(86, 5), depth=(0.17, 0.04),
                          bk=(0.55, 1.16, 14), ys=(0.90, 0.97), chi=0.030),
    "drives":        dict(n=120, mix=(0.30, 0.50, 0.20), hit=0.35, on=(84, 5), depth=(0.19, 0.04),
                          bk=(0.55, 1.18, 14), ys=(0.90, 0.97), chi=0.030),
}


# ------------------------------------------------------------------------------------------------ the world

def simulate(O, phi, ys, L, U, chi, nu, b0=None, B0=None):
    """The process, month by month: output is the smaller of capacity (1) and the work in hand; hours worked follow
    output; the account takes the difference to contract hours between its limits; what overflows is paid out as
    overtime and what falls below the lower limit is claimed."""
    n, T = O.shape
    Y, ot, cl, bal, bk = (np.zeros((n, T)) for _ in range(5))
    B = np.zeros(n) if B0 is None else B0.copy()
    b = U / 2 if b0 is None else b0.copy()
    for t in range(T):
        avail = B * (1 - (chi[:, t] if np.ndim(chi) == 2 else chi)) + O[:, t]
        y = np.minimum(1.0, avail)
        B = avail - y
        z = phi + (1 - phi) * y / ys + nu[:, t]
        b2 = b + C * (z - 1)
        ot[:, t] = np.maximum(0, b2 - U)
        cl[:, t] = np.maximum(0, -L - b2)
        b = np.clip(b2, -L, U)
        Y[:, t], bal[:, t], bk[:, t] = y, b, B
    return Y, ot, cl, bal, bk


def build(seed=SEED):
    rng = np.random.default_rng(seed)
    cols = {k: [] for k in ("ind", "cls", "N", "phi", "ys", "chi", "O")}
    for k, name in enumerate(IND):
        p = PAR[name]
        n = p["n"]
        cls = rng.choice(3, size=n, p=p["mix"])
        N = np.clip(np.exp(rng.normal(np.log(200), 0.5, n)), 50, 1500).round()
        phi = np.clip(rng.normal(0.30, 0.05, n), 0.15, 0.45)
        ys = rng.uniform(p["ys"][0], p["ys"][1], n)
        f = np.ones((n, T0)) * rng.uniform(0.97, 1.01, n)[:, None]
        d20 = np.where(rng.random(n) < 0.7, rng.uniform(0.08, 0.22, n), 0.0)       # the 2020 dip
        f[:, 15:21] *= (1 - d20)[:, None]
        f[:, 30:48] *= (1 + rng.uniform(0.0, 0.10, n))[:, None]                    # the 2021 to 2022 boom
        d23 = np.where(rng.random(n) < 0.35, rng.uniform(0.06, 0.14, n), 0.0)      # the 2023 dip
        f[:, 51:60] *= (1 - d23)[:, None]
        hit = rng.random(n) < p["hit"]
        on = np.clip(np.round(rng.normal(p["on"][0], p["on"][1], n)), 60, 94).astype(int)
        depth = np.clip(rng.normal(p["depth"][0], p["depth"][1], n), 0.05, 0.45)
        big = rng.random(n) < p["bk"][0]
        lvl = p["bk"][1] * rng.uniform(0.97, 1.03, n)
        dur = np.round(p["bk"][2] * rng.uniform(0.7, 1.3, n)).astype(int)
        for i in range(n):
            if big[i]:
                f[i, max(0, on[i] - dur[i]):on[i]] *= lvl[i]
            if hit[i]:
                ramp = np.clip((np.arange(T0) - on[i] + 1) / 4.0, 0, 1)
                f[i] *= 1 - depth[i] * ramp
        e = np.zeros((n, T0))
        for t in range(1, T0):
            e[:, t] = 0.5 * e[:, t - 1] + rng.normal(0, 0.035, n)
        cols["O"].append(f * np.exp(e))
        for key, v in (("ind", np.full(n, k)), ("cls", cls), ("N", N), ("phi", phi), ("ys", ys),
                       ("chi", np.full(n, p["chi"]))):
            cols[key].append(v)
    W = {k: np.concatenate(v) for k, v in cols.items()}
    lim = np.array([CLASSES[c] for c in "ABC"])
    W["L"], W["U"] = lim[W["cls"], 0], lim[W["cls"], 1]
    n = len(W["N"])
    nu = rng.normal(0, 0.012, (n, T0))                       # hours not explained by output: leave, sickness, set-up
    # cancellations come in lumps: a month's cancelled share of the book is the industry's rate on average
    chit = np.minimum(0.6, W["chi"][:, None] * rng.gamma(1.5, 1 / 1.5, (n, T0)))
    Y, ot, cl, bal, bk = simulate(W["O"], W["phi"], W["ys"], W["L"], W["U"], chit, nu)
    W.update(Y=Y, ot=ot, cl=cl, bal=bal, bk=bk, n=n)
    # the forward year the review asks about: every establishment's intake held at its July to December average
    Of = np.repeat(W["O"][:, T0 - 6:].mean(1)[:, None], H, axis=1)
    Yf, _, clf, _, _ = simulate(Of, W["phi"], W["ys"], W["L"], W["U"], W["chi"], np.zeros((n, H)),
                                b0=bal[:, -1], B0=bk[:, -1])
    clh = project(bal[:, -1], W["phi"], (1 - W["phi"]) / W["ys"], np.repeat(Y[:, T0 - 6:].mean(1)[:, None], H, 1),
                  np.ones(n), W["L"], W["U"])                               # the same year with output held
    W.update(truth_cl=clf, truth_Y=Yf, truth_held=clh)
    # output per worker at capacity differs by establishment (its own stream, so no other draw moves): the survey's
    # output and orders are values at constant prices, Y times the workforce times this
    W["v"] = np.exp(np.random.default_rng(seed + 7).normal(0, 0.2, n))
    return W


# ------------------------------------------------------------------------------------------------ estimators

def cap_of(W, T, kq=1.0):
    Y = W["Y"][:, :T]
    return Y.max(1) if kq >= 1 else np.quantile(Y, kq, axis=1)


def books(W, T, kq=1.0, thr=0.985, chimode="ind"):
    """The work in the books at the end of month T-1: orders less deliveries less cancellations, the cancellation
    rate fitted so that a book is empty in the months output fell short of capacity."""
    Y, O, ind, n = W["Y"][:, :T], W["O"][:, :T], W["ind"], W["n"]
    K = cap_of(W, T, kq)
    empty = Y < thr * K[:, None]

    def roll(chi):
        B = np.zeros(n)
        loss = np.zeros(n)
        for t in range(T):
            avail = B * (1 - chi) + O[:, t]
            gap = avail - Y[:, t]
            loss += np.where(empty[:, t], np.maximum(gap, 0) ** 2, np.minimum(gap, 0) ** 2)
            B = np.where(empty[:, t], 0.0, np.maximum(gap, 0))
        return B, loss

    grid = np.arange(0.0, 0.0601, 0.0025)
    losses = np.array([roll(np.full(n, g))[1] for g in grid])            # grid x establishments
    chi = np.zeros(n)
    if chimode == "none":
        pass
    elif chimode == "pooled":
        chi[:] = grid[losses.sum(1).argmin()]
    else:
        for k in range(len(IND)):
            m = ind == k
            tot = losses[:, m].sum(1) if chimode == "ind" else np.median(losses[:, m], axis=1)
            chi[m] = grid[tot.argmin()]
    return roll(chi)[0], chi, K


def intake(W, T, mode):
    """The forward year's order intake: the last six months' average (the review's convention), or for a back-cast
    the orders actually booked."""
    if mode == "real":
        return W["O"][:, T:T + H]
    return np.repeat(W["O"][:, T - 6:T].mean(1)[:, None], H, axis=1)


def out_book(B, chi, K, Of):
    Yh = np.zeros_like(Of)
    B = B.copy()
    for h in range(Of.shape[1]):
        avail = B * (1 - chi) + Of[:, h]
        Yh[:, h] = np.minimum(K, avail)
        B = avail - Yh[:, h]
    return Yh


def out_flat(W, T, w=6):
    return np.repeat(W["Y"][:, T - w:T].mean(1)[:, None], H, axis=1)


def out_dl(W, T, Of, K, lags=12):
    """Output on the current and twelve lagged months of order intake, by industry, establishment effects in."""
    Y, O, ind, n = W["Y"][:, :T] / K[:, None], W["O"][:, :T] / K[:, None], W["ind"], W["n"]
    Oall = np.concatenate([O, Of / K[:, None]], axis=1)
    Yh = np.zeros((n, H))
    for k in range(len(IND)):
        m = np.where(ind == k)[0]
        rows = [np.column_stack([Oall[m, t - j] for j in range(lags + 1)]) for t in range(lags, T)]
        X = np.concatenate(rows)
        y = np.concatenate([Y[m, t] for t in range(lags, T)])
        fe = np.tile(np.arange(len(m)), T - lags)
        ym = np.array([y[fe == i].mean() for i in range(len(m))])
        xm = np.array([X[fe == i].mean(0) for i in range(len(m))])
        beta = np.linalg.lstsq(X - xm[fe], y - ym[fe], rcond=None)[0]
        for h in range(H):
            x = np.column_stack([Oall[m, T + h - j] for j in range(lags + 1)])
            Yh[m, h] = np.clip(ym + (x - xm) @ beta, 0, 1.0)
    return Yh * K[:, None]


def flowfit(W, T, K, mmin=2, pool="median", consec=2, form="line", pcls=0, bound=True):
    """Hours worked on output, establishment by establishment, from the months its account stood at a limit: overtime
    paid out in this month and the last (hours worked are contract hours plus the payout), or hours claimed in this
    month and the last (contract hours less the claim)."""
    Y, ot, cl, ind, n = W["Y"][:, :T] / K[:, None], W["ot"][:, :T], W["cl"][:, :T], W["ind"], W["n"]

    def run_of(a):
        r = a > 0
        out = r.copy()
        for j in range(1, consec):
            out[:, j:] &= r[:, :-j]
            out[:, :j] = False
        return out

    capm, flm = run_of(ot), run_of(cl)
    z = np.where(capm, 1 + ot / C, np.where(flm, 1 - cl / C, 0.0))
    anc = capm | flm
    nc, nf = capm.sum(1), flm.sum(1)
    cnt = anc.sum(1)
    Sy, Sz = (Y * anc).sum(1), (z * anc).sum(1)
    Syy, Syz = (Y * Y * anc).sum(1), (Y * z * anc).sum(1)
    den = cnt * Syy - Sy ** 2
    own = (nc >= mmin) & (nf >= mmin) & (den > 1e-9)
    s = np.where(own, (cnt * Syz - Sy * Sz) / np.where(den > 1e-9, den, 1), 0.0)
    phi = np.where(own, (Sz - s * Sy) / np.maximum(cnt, 1), 0.0)
    if form == "origin":              # hours in proportion to output: no hours that stay when output falls
        s = np.where(cnt > 0, Sz / np.maximum(Sy, 1e-9), np.nan)
        for k in range(len(IND)):
            m = ind == k
            s[m & ~(cnt > 0)] = np.nanmedian(s[m])
        return np.zeros(n), s
    def pooled(mo):
        w = W["N"][mo]
        if pool == "median":
            return np.median(phi[mo]), np.median(s[mo])
        if pool == "mean":
            return phi[mo].mean(), s[mo].mean()
        return np.average(phi[mo], weights=w), np.average(s[mo], weights=w)

    for k in range(len(IND)):
        m = ind == k
        mo = m & own & (W["cls"] <= pcls)                  # the classes whose accounts empty in any downturn
        ph, sl = pooled(mo) if mo.sum() >= 5 else (pooled(m & own) if (m & own).sum() >= 5 else pooled(own))
        part = m & ~own & (cnt > 0)                        # one kind of month only: its own level, the industry's
        phi[part] = ph                                     # share of hours that do not move with output
        s[part] = (Sz[part] / cnt[part] - ph) / (Sy[part] / cnt[part])
        none = m & ~own & (cnt == 0)
        phi[none], s[none] = ph, sl
        if form == "pooled":                               # one line for the industry, every establishment on it
            a = anc[m]
            X = np.column_stack([np.ones(a.sum()), Y[m][a]])
            co = np.linalg.lstsq(X, z[m][a], rcond=None)[0]
            phi[m], s[m] = co[0], co[1]
            continue
        if bound:
            # an establishment that has drawn its account since its last payout and has not yet claimed bounds its
            # own share from below: with a smaller share its account would already be empty. Its share is the mean
            # of the industry's fitted shares above that bound.
            src = np.sort(phi[mo] if mo.sum() >= 5 else phi[own])
            zc = np.where(nc > 0, (z * capm).sum(1) / np.maximum(nc, 1), np.nan)
            yc = np.where(nc > 0, (Y * capm).sum(1) / np.maximum(nc, 1), np.nan)
            for i in np.where(part & (nc > 0) & (nf == 0))[0]:
                paid = np.where(ot[i] > 0)[0]
                t1 = paid[-1] + 1
                if t1 >= T or (cl[i, t1:] > 0).any():
                    continue
                A = (1 - zc[i] * Y[i, t1:] / yc[i]).sum()
                G = (1 - Y[i, t1:] / yc[i]).sum()
                if G <= 1e-6:
                    continue
                lo = (A - (W["L"][i] + W["U"][i]) / C) / G
                up = src[src > lo]
                phi[i] = up.mean() if len(up) else max(lo, src[-1])
                s[i] = (zc[i] - phi[i]) / yc[i]
    return phi, s


def balance(W, T, phi, s, K, start=0.5, reset="all"):
    """The account run from January 2019 on the fitted hours, set to its known state in every month a payout or a
    claim shows the account stood at a limit."""
    Y, ot, cl, L, U = W["Y"][:, :T] / K[:, None], W["ot"][:, :T], W["cl"][:, :T], W["L"], W["U"]
    b = U * start
    last = np.zeros(W["n"], dtype=int)
    for t in range(T):
        last = np.where((ot[:, t] > 0) | (cl[:, t] > 0), t, last)
    for t in range(T):
        b = np.clip(b + C * (phi + s * Y[:, t] - 1), -L, U)
        hard = np.ones(W["n"], dtype=bool) if reset == "all" else (t == last)
        b = np.where(hard & (ot[:, t] > 0), U, np.where(hard & (cl[:, t] > 0), -L, b))
    return b


def project(b, phi, s, Yh, K, L, U):
    cl = np.zeros_like(Yh)
    b = b.copy()
    for h in range(Yh.shape[1]):
        b2 = b + C * (phi + s * Yh[:, h] / K - 1)
        cl[:, h] = np.maximum(0, -L - b2)
        b = np.clip(b2, -L, U)
    return cl


def last_seen(W, T):
    """The balance a pass with no account model would state: every establishment at the limit it last stood at."""
    ot, cl = W["ot"][:, :T], W["cl"][:, :T]
    b = W["U"] / 2
    for t in range(T):
        b = np.where(ot[:, t] > 0, W["U"], np.where(cl[:, t] > 0, -W["L"], b))
    return b


# ------------------------------------------------------------------------------------------------ routes
# every route returns the hours claimed per worker for each establishment and forward month under its own output
# path and under output held at the last six months' average, with its balance and its output path where it has one

def r_golden(W, T=T0, mode="pin", s1="fit", s2="book", **v):
    K = cap_of(W, T, v.get("kq", 1.0))
    Of = intake(W, T, mode)
    held = out_flat(W, T)
    B = None
    if s2 == "book":
        B, chi, _ = books(W, T, v.get("kq", 1.0), v.get("thr", 0.985), v.get("chimode", "ind"))
        own = out_book(B, chi, K, Of)
    elif s2 == "drop":
        own = np.minimum(K[:, None], Of)
    elif s2 == "dl":
        own = out_dl(W, T, Of, K)
    elif s2 == "cut":                 # an establishment booking under nine tenths of its output falls to its intake
        own = held.copy()
        low = Of[:, 0] < 0.9 * held[:, 0]
        own[low, v.get("m0", 0):] = np.minimum(K[low, None], Of[low, v.get("m0", 0):])
    else:                             # the hurried books: output stays where the last months left it
        own = out_flat(W, T, v.get("w", 6))
    if s1 in ("fit", "origin"):
        phi, s = flowfit(W, T, K, v.get("mmin", 2), v.get("pool", "median"), v.get("consec", 2),
                         v.get("form", "origin" if s1 == "origin" else "line"), v.get("pcls", 0),
                         v.get("bound", True))
        b = balance(W, T, phi, s, K, v.get("start", 0.5), v.get("reset", "all"))
        if v.get("empty"):            # the far side of the accounts: nothing left in any of them
            b = -W["L"].copy()
        return dict(own=project(b, phi, s, own, K, W["L"], W["U"]), held=project(b, phi, s, held, K, W["L"], W["U"]),
                    bal=b, Y=own, B=B)
    # the hurried accounts: today's claiming is the state. Who claims keeps claiming, and claims the hours lost with
    # any further fall in output in proportion; who absorbs a shortfall today keeps absorbing it
    base = W["cl"][:, T - 6:T].mean(1)[:, None]
    yb = W["Y"][:, T - 6:T].mean(1)[:, None]
    more = np.where(base > 0, C * np.maximum(0, (yb - own) / yb), 0.0)
    return dict(own=base + more, held=np.repeat(base, H, axis=1), bal=None, Y=own, B=B)


def r_direct(W, T=T0, mode="pin"):
    base = np.repeat(W["cl"][:, T - 3:T].mean(1)[:, None], H, axis=1)
    return dict(own=base, held=base, bal=None, Y=None)


def slack_feats(sl, t, cls):
    """Class by class: this month's slack, the hours of slack run up over 6, 12 and 24 months, and their products."""
    c6, c12, c24 = (C * sl[:, t - k + 1:t + 1].sum(1) / 100.0 for k in (6, 12, 24))
    s0 = sl[:, t]
    base = np.column_stack([s0, c6, c12, c24, s0 * c6, s0 * c12, s0 * c24])
    return np.column_stack([np.ones(len(s0))] + [base * (cls == k)[:, None] for k in range(3)])


def r_rigorous(W, T=T0, mode="pin", pooled=False, out="dl"):
    """The most rigorous standard design the pack affords: output forecast from a distributed lag on order intake,
    hours claimed from a panel regression on slack and its run-up by agreement class, fitted by industry."""
    K = cap_of(W, T)
    Of = intake(W, T, mode)
    res = {}
    own = out_dl(W, T, Of, K) if out == "dl" else r_golden(W, T, mode)["Y"]
    for key, Yh in (("own", own), ("held", out_flat(W, T))):
        Yall = np.concatenate([W["Y"][:, :T], Yh], axis=1) / K[:, None]
        sl = np.maximum(0, 1 - Yall)
        pred = np.zeros((W["n"], H))
        for k in ([0] if pooled else range(len(IND))):
            m = np.ones(W["n"], dtype=bool) if pooled else W["ind"] == k
            X = np.concatenate([slack_feats(sl[m], t, W["cls"][m]) for t in range(24, T)])
            y = np.concatenate([W["cl"][m, t] / C for t in range(24, T)])
            beta = np.linalg.lstsq(X, y, rcond=None)[0]
            for h in range(H):
                pred[m, h] = np.clip(slack_feats(sl[m], T + h, W["cls"][m]) @ beta, 0, sl[m, T + h]) * C
        res[key] = pred
        if key == "own":
            res["Y"] = Yh
    res["bal"] = None
    return res


def spell_ratio(W, T, K, upto=None):
    """For every establishment, the slack run up since its account was last full, in units of its limits' span."""
    Y, ot, cl = W["Y"][:, :T] / K[:, None], W["ot"][:, :T], W["cl"][:, :T]
    span = W["L"] + W["U"]
    run = np.zeros(W["n"])
    fail = np.full(W["n"], np.nan)          # the ratio at the first claim of the latest completed run-down
    for t in range(T):
        run = np.where(ot[:, t] > 0, 0.0, run + C * np.maximum(0, 1 - Y[:, t]) / span)
        first = (cl[:, t] > 0) & ((cl[:, t - 1] == 0) if t else True)
        fail = np.where(first, run, fail)
    return run, fail


def r_calibrated(W, T=T0, mode="pin", out="dl"):
    """The chain calibrated end to end on the establishments whose accounts have already run out: the slack an
    account absorbs per hour of its limits, read as a survival curve with the establishments still absorbing kept
    in as censored, and the hours claimed per hour of slack read off the claiming months."""
    K = cap_of(W, T)
    Of = intake(W, T, mode)
    run, fail = spell_ratio(W, T, K)
    claiming = W["cl"][:, T - 1] > 0
    res = {}
    own = out_dl(W, T, Of, K) if out == "dl" else r_golden(W, T, mode)["Y"]
    for key, Yh in (("own", own), ("held", out_flat(W, T))):
        pred = np.zeros((W["n"], H))
        for k in range(len(IND)):
            m = W["ind"] == k
            done = m & ~np.isnan(fail)
            ev = np.concatenate([fail[done], run[m & ~claiming]])          # failures, then the censored
            d = np.concatenate([np.ones(done.sum()), np.zeros((m & ~claiming).sum())])
            o = np.argsort(ev)
            ev, d = ev[o], d[o]
            at = len(ev) - np.arange(len(ev))
            S = np.cumprod(1 - d / at)                                       # the share still absorbing past ev
            sl = np.maximum(0, 1 - W["Y"][m, T - 6:T] / K[m, None])
            kap = (W["cl"][m, T - 6:T].sum() / C) / max(sl[W["cl"][m, T - 6:T] > 0].sum(), 1e-9)
            idx = np.where(m)[0]
            r = run[idx].copy()
            S0 = np.interp(r, ev, S, left=1.0, right=S[-1])
            for h in range(H):
                s_h = np.maximum(0, 1 - Yh[idx, h] / K[idx])
                r = r + C * s_h / (W["L"][idx] + W["U"][idx])
                Sh = np.interp(r, ev, S, left=1.0, right=S[-1])
                p_in = np.where(claiming[idx], 1.0, 1 - Sh / np.maximum(S0, 1e-9))
                pred[idx, h] = kap * s_h * C * p_in
        res[key] = pred
        if key == "own":
            res["Y"] = Yh
    res["bal"] = None
    return res


def r_cutoff(W, T=T0, mode="pin", theta=1.5, m0=0, out="cut"):
    """Thresholds in place of models: an establishment whose slack over the last twelve months passes theta times
    its limits' span is taken to claim its slack from January, the rest never; an establishment booking under nine
    tenths of its output is taken to fall to its intake from month m0."""
    K = cap_of(W, T)
    Of = intake(W, T, mode)
    held = out_flat(W, T)
    low = Of[:, 0] < 0.9 * held[:, 0]
    own = held.copy()
    own[low, m0:] = np.minimum(K[low, None], Of[low, m0:])
    if out == "book":
        own = r_golden(W, T, mode)["Y"]
    sl12 = C * np.maximum(0, 1 - W["Y"][:, T - 12:T] / K[:, None]).sum(1) / (W["L"] + W["U"])
    claiming = W["cl"][:, T - 1] > 0
    sl = np.maximum(0, 1 - W["Y"][:, T - 6:T] / K[:, None])
    kap = (W["cl"][:, T - 6:T].sum() / C) / max(sl[W["cl"][:, T - 6:T] > 0].sum(), 1e-9)
    inn = (claiming | (sl12 > theta))[:, None]
    f = lambda Yh: np.where(inn, kap * C * np.maximum(0, 1 - Yh / K[:, None]), 0.0)
    return dict(own=f(own), held=f(held), bal=None, Y=own)


def r_shortcut_s1(W, T=T0, mode="pin"):
    """The one-step fix once the accounts are named: one account per industry and agreement class, run on the
    class's hours in proportion to its output against the class limits; the books as the golden has them."""
    g = r_golden(W, T, mode)
    K = cap_of(W, T)
    N, L, U = W["N"], W["L"], W["U"]
    own, held = np.zeros((W["n"], H)), np.zeros((W["n"], H))
    bal = np.zeros(W["n"])
    for k in range(len(IND)):
        for c in range(3):
            m = (W["ind"] == k) & (W["cls"] == c)
            if not m.any():
                continue
            w = N[m] / N[m].sum()
            y = (W["Y"][m, :T] / K[m, None] * w[:, None]).sum(0)
            ref = y[36:48].mean()                              # 2022, the last year the class paid overtime throughout
            b = U[m][0] / 2
            for t in range(T):
                b = float(np.clip(b + C * (y[t] / ref - 1), -L[m][0], U[m][0]))
            bal[m] = b
            for key, Yh, out in (("own", g["Y"], own), ("held", out_flat(W, T), held)):
                yy = (Yh[m] / K[m, None] * w[:, None]).sum(0)
                bb = b
                for h in range(H):
                    b2 = bb + C * (yy[h] / ref - 1)
                    out[m, h] = max(0.0, -L[m][0] - b2)
                    bb = float(np.clip(b2, -L[m][0], U[m][0]))
    return dict(own=own, held=held, bal=bal, Y=g["Y"])


# ------------------------------------------------------------------------------------------------ figures

def figures(W, r, T=T0):
    """Every figure the answer blocks state, from one route's hours: each industry's 2027 short-time hours as a
    share of contract hours, the part from establishments with no claim in the last six months, the three causes
    nationally, the hours standing in pumps' accounts and machine tools' 2027 output against its last six months."""
    N, ind = W["N"], W["ind"]
    own, held = r["own"].sum(1) * N, r["held"].sum(1) * N
    newc = W["cl"][:, T - 6:T].sum(1) == 0
    now = W["cl"][:, T - 1] > 0
    out = {}
    for k, name in enumerate(IND):
        m = ind == k
        den = N[m].sum() * C * H
        out[name] = 100 * own[m].sum() / den
        out["new_" + name] = 100 * own[m & newc].sum() / den
    den = N.sum() * C * H
    out["cz_claiming"] = 100 * held[now].sum() / den
    out["cz_accounts"] = 100 * held[~now].sum() / den
    out["cz_books"] = 100 * (own.sum() - held.sum()) / den
    b = r["bal"] if r.get("bal") is not None else last_seen(W, T)
    m = ind == IND.index("pumps")
    out["c_bal_pumps"] = float((b[m] * N[m]).sum() / N[m].sum())
    m = ind == IND.index("machine_tools")              # work in the books, in months of capacity output; a route
    Bk = r["B"] if r.get("B") is not None else np.zeros(W["n"])        # with no book files none
    out["c_book_machine_tools"] = float((Bk[m] / cap_of(W, T)[m] * N[m]).sum() / N[m].sum())
    # machine tools' monthly output in 2027 against its July to December 2026 average, in per cent, at constant
    # prices (the second step's own figure, asked for in the decision's words; the months of work in the books
    # above are printed, never graded)
    Yh = r["Y"] if r.get("Y") is not None else out_flat(W, T)
    val = (N * W["v"])[m, None]
    out["c_out_machine_tools"] = float(100 * (Yh[m] * val).sum() / (H / 6.0 * (W["Y"][m, T - 6:T] * val).sum()))
    return out


def truth_figures(W):
    return figures(W, dict(own=W["truth_cl"], held=W["truth_held"], bal=W["bal"][:, -1], Y=W["truth_Y"],
                           B=W["bk"][:, -1]))


VARIANTS = {
    "golden": {},
    "three months at a limit": dict(consec=3),
    "own fit from 3 months of each kind": dict(mmin=3),
    "own fit from 5 months of each kind": dict(mmin=5),
    "industry share pooled by mean": dict(pool="mean"),
    "industry share pooled by size": dict(pool="size"),
    "capacity at the 99th percentile": dict(kq=0.99),
    "capacity at the 98th percentile": dict(kq=0.98),
    "book empty under 97.5 per cent": dict(thr=0.975),
    "book empty under 99 per cent": dict(thr=0.99),
    "one cancellation rate for all": dict(chimode="pooled"),
    "cancellation rate by median loss": dict(chimode="med"),
    "industry share from classes A and B": dict(pcls=1),
    "industry share from every class": dict(pcls=2),
    "no bound from the accounts not yet empty": dict(bound=False),
    "no bound and pooled by mean": dict(bound=False, pool="mean"),
    "accounts start empty of credit": dict(start=0.0),
    "accounts start full": dict(start=1.0),
    "state set at the last limit month only": dict(reset="last"),
    "three months and 99th percentile": dict(consec=3, kq=0.99),
    "pooled by mean and one rate": dict(pool="mean", chimode="pooled"),
}


def backcast(W, route, **kw):
    """The check on the members' own records: the route run on the records to December 2025 with the 2026 orders
    as booked, its 2026 hours by industry against the ledger, mean absolute gap in points of contract hours."""
    T = T0 - H
    r = route(W, T=T, mode="real", **kw)
    N, ind = W["N"], W["ind"]
    gap = []
    for k in range(len(IND)):
        m = ind == k
        den = N[m].sum() * C * H
        gap.append(abs(100 * (r["own"][m].sum(1) * N[m]).sum() / den
                       - 100 * (W["cl"][m, T:T0].sum(1) * N[m]).sum() / den))
    return float(np.mean(gap))


def make_spec(seed=SEED, verbose=True):
    W = build(seed)
    tr = truth_figures(W)
    fam = {name: figures(W, r_golden(W, **v)) for name, v in VARIANTS.items()}
    names = [k for k in VARIANTS if k != "golden"]
    gold = fam["golden"]
    lat = {"S1": figures(W, r_golden(W, s1="carry")), "S2": figures(W, r_golden(W, s2="flat")),
           "S1+S2": figures(W, r_golden(W, s1="carry", s2="flat"))}
    reflex = lat["S1+S2"]
    drc = figures(W, r_direct(W))
    rig = figures(W, r_rigorous(W))
    gen = figures(W, r_golden(W, s1="origin", chimode="none"))
    cal = figures(W, r_calibrated(W))
    cut = {"cutoff": figures(W, r_cutoff(W)),
           "cutoff:span 1.0": figures(W, r_cutoff(W, theta=1.0)),
           "cutoff:span 2.5": figures(W, r_cutoff(W, theta=2.5)),
           "cutoff:from April": figures(W, r_cutoff(W, m0=3))}
    gens = {"generous:lag output": figures(W, r_golden(W, s1="origin", s2="dl")),
            "calibrated:panel pooled over industries": figures(W, r_rigorous(W, pooled=True))}
    # the far side of each judgment (its default's mirror): no hours left in any account; no work left in any book
    over = {"S1": figures(W, r_golden(W, empty=True)), "S2": figures(W, r_golden(W, s2="drop"))}
    # the one-step fix once each is named: hours in proportion to output run against the limits; orders less
    # deliveries as booked
    short = {"S1": figures(W, r_golden(W, s1="origin")), "S2": figures(W, r_golden(W, chimode="none"))}
    blends = {"lag output with the golden accounts": figures(W, r_golden(W, s2="dl")),
              "books without cancellations": figures(W, r_golden(W, chimode="none")),
              "the golden accounts, output held at December": figures(W, r_golden(W, s2="flat", w=1)),
              "the golden accounts, output held at the last quarter": figures(W, r_golden(W, s2="flat", w=3)),
              "one hours line per industry": figures(W, r_golden(W, form="pooled")),
              "one hours line per industry, output held": figures(W, r_golden(W, form="pooled", s2="flat")),
              "one hours line per industry, books without cancellations":
                  figures(W, r_golden(W, form="pooled", chimode="none")),
              "hours in proportion to output, output held": figures(W, r_golden(W, s1="origin", s2="flat")),
              "one account per industry and class": figures(W, r_shortcut_s1(W)),
              "the golden accounts, output by the intake threshold": figures(W, r_golden(W, s2="cut")),
              "the golden accounts, output by the intake threshold from April": figures(W, r_golden(W, s2="cut", m0=3)),
              "the golden accounts, output by the intake threshold from July": figures(W, r_golden(W, s2="cut", m0=6)),
              "the golden accounts, output by the intake threshold from October": figures(W, r_golden(W, s2="cut", m0=9)),
              "the golden books, claims by the slack threshold at 1.0": figures(W, r_cutoff(W, theta=1.0, out="book")),
              "the golden books, claims by the slack threshold at 1.5": figures(W, r_cutoff(W, theta=1.5, out="book")),
              "the golden books, claims by the slack threshold at 2.5": figures(W, r_cutoff(W, theta=2.5, out="book")),
              "the golden books, claims by the survival calibration": figures(W, r_calibrated(W, out="book")),
              "the golden books with the panel regression of claims": figures(W, r_rigorous(W, out="book")),
              "the golden books with the pooled panel regression": figures(W, r_rigorous(W, pooled=True, out="book"))}
    score = {"golden": backcast(W, r_golden), "hedge": backcast(W, r_golden, s1="carry", s2="flat"),
             "direct": backcast(W, r_direct), "rigorous": backcast(W, r_rigorous),
             "generous": backcast(W, r_golden, s1="origin", chimode="none"),
             "calibrated": backcast(W, r_calibrated), "cutoff": backcast(W, r_cutoff)}

    call_of = lambda f: tuple(sorted(m for m in MEMBERS if f[m] >= LINE))
    if verbose:
        ids = MEMBERS + ["c_bal_pumps", "c_out_machine_tools", "c_book_machine_tools", "cz_claiming", "cz_accounts", "cz_books"] + \
              ["new_" + m for m in MEMBERS]
        cols = [("truth", tr), ("golden", gold), ("S1 lost", lat["S1"]), ("S2 lost", lat["S2"]), ("reflex", reflex),
                ("direct", drc), ("rigor", rig), ("gener", gen), ("calib", cal), ("cutoff", cut["cutoff"]),
                ("S1 over", over["S1"]), ("S2 over", over["S2"]), ("S1 short", short["S1"]), ("S2 short", short["S2"])]
        print("%-22s" % "figure" + "".join("%9s" % c for c, _ in cols) + "   family lo..hi")
        for fid in ids:
            fv = [fam[v][fid] for v in names]
            print("%-22s" % fid + "".join("%9.2f" % f[fid] for _, f in cols) + "   %.2f..%.2f" % (min(fv), max(fv)))
        print()
        for c, f in cols + list(cut.items()) + list(gens.items()) + list(blends.items()):
            print("call %-40s %s" % (c, ", ".join(call_of(f)) or "none"))
        print()
        for s, m in (("S1", "pumps"), ("S2", "machine_tools")):
            sp = max(abs(fam[v][m] - gold[m]) for v in names)
            print("margin in battery spreads on %s (spread %.3f): golden over the line %.1f, %s lost %.1f, "
                  "rigorous %.1f, calibrated %.1f, generous %.1f, cutoff %.1f, shortcut %.1f" % (
                      m, sp, (gold[m] - LINE) / sp, s, (gold[m] - lat[s][m]) / sp, (gold[m] - rig[m]) / sp,
                      (gold[m] - cal[m]) / sp, (gold[m] - gen[m]) / sp, (gold[m] - cut["cutoff"][m]) / sp,
                      (gold[m] - short[s][m]) / sp))
        print("check scores (points of contract hours): " + ", ".join("%s %.2f" % kv for kv in score.items()))
        print()

    def member(m):
        return {"lines": [LINE], "truth": float(tr[m]), "golden": float(gold[m]),
                "family": [float(fam[v][m]) for v in names],
                "routes": {"direct": float(drc[m]), "rigorous": float(rig[m])}}

    said = {
        "S1": "An establishment may claim only when its working-time accounts stand at their lower limit, and no "
              "record holds the hours standing in them: most establishments short of work are still drawing them "
              "down.",
        "S2": "An establishment works at capacity while its order book lasts, and no record holds the work standing "
              "in the books or the orders cancelled: output has not yet fallen to the order intake.",
    }
    comp_of = {"S1": "c_bal_pumps", "S2": "c_out_machine_tools"}
    stumps = {s: {"axis": {"S1": "when", "S2": "what"}[s], "opens": {"S1": "pumps", "S2": "machine_tools"}[s],
                  "said_out_loud": said[s], "steps_left": 4,
                  "precedents": {"S1": ["N13", "L63", "L62"], "S2": ["N13", "L65", "N28"]}[s],
                  "sides": {"over": {m: float(over[s][m]) for m in MEMBERS}},
                  "one_fact_shortcut": {"members": {m: float(short[s][m]) for m in MEMBERS},
                                        "component": float(short[s][comp_of[s]])}}
              for s in STUMPS}

    def fig(fid, block, sentence=None, memb=None, floor=None):
        if memb is not None:
            f = {"id": fid, "block": block, "member": memb}
        else:
            fv = [float(fam[v][fid]) for v in names]
            f = {"id": fid, "block": block, "golden": float(gold[fid]), "family": fv,
                 "lattice": {k: float(v[fid]) for k, v in lat.items()},
                 "routes": {"rigorous": float(rig[fid]), "generous": float(gen[fid]), "calibrated": float(cal[fid]),
                            "hedge": float(reflex[fid]), "cutoff": float(cut["cutoff"][fid])}}
            if floor is not None:
                g = float(gold[fid])
                lo, hi = min(fv + [g]), max(fv + [g])
                room = corelib.BAND_ROOM * (hi - lo)
                f["band"] = [min(lo - room, g - floor), max(hi + room, g + floor)]
        if sentence:
            f["sentence"] = sentence
        return f

    figs = [fig("c_bal_pumps", "component", floor=4.0), fig("c_out_machine_tools", "component", floor=1.0)]
    for m in MEMBERS:
        figs.append(fig(m, "ask", sentence="row_" + m, memb=m))
        figs.append(fig("new_" + m, "ask", sentence="row_" + m, floor=0.05))
    figs += [fig("cz_claiming", "ask", sentence="causes", floor=0.05),
             fig("cz_accounts", "ask", sentence="causes", floor=0.05),
             fig("cz_books", "ask", sentence="causes", floor=0.05)]

    run_routes = {"generous": {m: float(gen[m]) for m in MEMBERS}, "calibrated": {m: float(cal[m]) for m in MEMBERS},
                  "hedge": {m: float(reflex[m]) for m in MEMBERS}}
    for lab, c in list(cut.items()) + list(gens.items()):
        run_routes[lab] = {m: float(c[m]) for m in MEMBERS}
    spec = {"task": "task30 architecture 2", "call": "lines", "v4_hardened": True,
            "members": {m: member(m) for m in MEMBERS}, "stumps": stumps,
            "lattice": {k: {m: float(v[m]) for m in MEMBERS} for k, v in lat.items()},
            "falsification": {"check": "each route run on the records to December 2025 with the 2026 orders as "
                                       "booked: its 2026 short-time hours by industry against the claims ledger, "
                                       "mean absolute gap in points of contract hours",
                              "observes_target": False, "truth": 0.0, "golden": float(score["golden"]),
                              "rivals": {k: float(v) for k, v in score.items() if k != "golden"}},
            "run_routes": run_routes, "figures": figs,
            "_extra": {"blends": blends, "settings": dict(list(cut.items()) + list(gens.items()))}}
    return spec


def price_extra(spec, extra):
    """What each partial route and each further run-route setting earns, priced with corelib's own rubric functions
    on the same figures and bands corelib grades (printed for the note; it changes nothing in the spec)."""
    figs, _ = corelib._figures(spec, spec["lattice"])
    gcall = corelib._calls(spec, {m: spec["members"][m]["golden"] for m in MEMBERS})
    for kind, routes in (("partial route priced", extra["blends"]), ("run route setting priced", extra["settings"])):
        for name, r in routes.items():
            call = corelib._calls(spec, {m: r[m] for m in MEMBERS})
            vf = lambda f, r=r: r[f["id"]]
            landed = [f["id"] for f in figs if corelib._earned(f, r[f["id"]])]
            print("%s, %s: call %s, house %.0f, v4-ECF %.0f; lands %s" % (
                kind, name, "right" if call == gcall else "wrong", corelib._score(figs, call == gcall, vf),
                corelib._score_v4(figs, call == gcall, vf), ", ".join(landed) or "nothing"))
    print()


def main():
    spec = make_spec(SEED)
    extra = spec.pop("_extra", None)
    try:
        price_extra(spec, extra)
    except Exception as e:                      # these lines are for the note only
        print("note lines not printed: %s" % e)
    return corelib.run(spec)


if __name__ == "__main__":
    sys.exit(main())
