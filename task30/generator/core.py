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
             its account stood at a limit (the only months hours worked are known). An establishment seen at both
             limits has a line of its own, drawn from its overtime months to its claim months; one seen at one limit
             keeps its own level and takes the share of hours that stay when output falls from the establishments
             seen at both, carried over the shares it may have. The balance is run forward from its last known
             state, and the month it reaches the lower limit decides when the claim starts. Its own figure is the
             hours standing in pumps' accounts at the end of 2026.
  S2 (what)  the work in the books: orders less deliveries less the cancellations the survey never sees (their rate
             is fitted by industry on the months a book ran out), run forward to the month output falls to the
             intake. Its own figure is the months of work in machine tools' books at the end of 2026; every
             industry's book is a figure of its row.

The second round's dials (the coordinator's six conditions): machine tools' contracts run out in 2027 and almost
none before December 2026, so the book as booked files it under the line; rail vehicles' books are deeper and its
agreements shallower, so a cut rule dated early names it; an earlier contract cycle (2021 to 2023) gives the runs
a lag to read, and the lag files a wrong call; the hours not explained by output (NU) are large enough that the
slope of hours on output read within establishments from overtime months alone is biased wherever no account has
emptied; the battery is crossed to three switches at once.

One rival is printed and kept outside the battery: the borrowed share pooled partially by industry. It holds every
call and takes pumps well under its band, because pumps has one account seen at both limits. `core.py --partial`
crosses it into the battery, where corelib fails three rows; the note states it as its first thin spot.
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
NU = 0.020           # monthly hours not explained by output, as a share of contract hours (sd)
SHARE_FLOOR = (0.12, 0.4)   # a share of contract hours is stated to a tenth of a point: no band is narrower than
#                             0.12 points, or than four tenths of the figure where the figure is small
BOOK_FLOOR = (0.05, 0.08)   # months of work in the books: no band narrower than 0.05 months or 8 per cent
GRID = 0.001              # the step of the cancellation rates tried
INTEG = 9                 # the shares each one-sided establishment is carried over
LINE = 3.0                # the agency's line: 2027 short-time hours, per cent of contract hours
T0, H = 96, 12            # months of record (January 2019 to December 2026) and the forward year
CLASSES = {"A": (40.0, 60.0), "B": (80.0, 120.0), "C": (160.0, 240.0)}   # hours per worker: lower, upper limit
IND = ["pumps", "bearings", "machine_tools", "rail_vehicles", "auto_parts", "packaging", "drives"]
MEMBERS = IND
STUMPS = ["S1", "S2"]
# per industry: establishments, agreement class mix (A, B, C), share hit by the 2025 to 2026 downturn, its onset (mean
# month, sd) and depth (mean, sd), the contracts booked before the onset (share of establishments, level, months,
# spread of the months), norm output range, cancellation rate a month, the 2021 to 2022 boom (range of its level,
# first and last month) and the dip that followed it (share, depth range, months, first month)
PAR = {
    "pumps":         dict(n=120, mix=(0.04, 0.08, 0.88), hit=0.92, on=(87, 1.5), depth=(0.30, 0.03),
                          bk=[(0.50, 1.18, 14)], ys=(0.90, 0.97), chi=0.030),
    "bearings":      dict(n=120, mix=(0.10, 0.45, 0.45), hit=0.80, on=(82, 3), depth=(0.21, 0.04),
                          bk=[(0.50, 1.16, 14)], ys=(0.80, 0.89), chi=0.040),
    "machine_tools": dict(n=120, mix=(0.15, 0.75, 0.10), hit=0.85, on=(89, 1.2), depth=(0.45, 0.03),
                          bk=[(1.00, 1.45, 22, 0.1)], ys=(0.90, 0.97), chi=0.050,
                          b22=(0.35, 0.45, 42, 48), d23=(0.92, 0.36, 0.44, 7, 49)),
    "rail_vehicles": dict(n=120, mix=(0.85, 0.10, 0.05), hit=0.85, on=(86, 2.5), depth=(0.40, 0.04),
                          bk=[(0.90, 1.55, 26, 0.1), (0.07, 1.30, 12, 0.3)], ys=(0.90, 0.97), chi=0.010,
                          b22=(0.05, 0.12), d23=(0.95, 0.15, 0.25, 10)),
    "auto_parts":    dict(n=120, mix=(0.40, 0.35, 0.25), hit=0.85, on=(77, 9), depth=(0.28, 0.05),
                          bk=[(0.75, 1.20, 16, 0.25)], ys=(0.90, 0.97), chi=0.030),
    "packaging":     dict(n=120, mix=(0.45, 0.35, 0.20), hit=0.20, on=(88, 3), depth=(0.26, 0.04),
                          bk=[(0.75, 1.25, 18, 0.2)], ys=(0.90, 0.97), chi=0.025),
    "drives":        dict(n=120, mix=(0.35, 0.40, 0.25), hit=0.18, on=(87, 2.5), depth=(0.30, 0.04),
                          bk=[(0.80, 1.30, 20, 0.2)], ys=(0.90, 0.97), chi=0.045),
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
        b22, p23 = p.get("b22", (0.0, 0.10)), p.get("d23", (0.35, 0.06, 0.14, 9))
        t22 = (b22[2], b22[3]) if len(b22) > 2 else (30, 48)
        f[:, t22[0]:t22[1]] *= (1 + rng.uniform(b22[0], b22[1], n))[:, None]       # the 2021 to 2022 boom
        d23 = np.where(rng.random(n) < p23[0], rng.uniform(p23[1], p23[2], n), 0.0)   # the dip that followed it
        t23 = p23[4] if len(p23) > 4 else 51
        f[:, t23:t23 + p23[3]] *= (1 - d23)[:, None]
        hit = rng.random(n) < p["hit"]
        on = np.clip(np.round(rng.normal(p["on"][0], p["on"][1], n)), 60, 94).astype(int)
        depth = np.clip(rng.normal(p["depth"][0], p["depth"][1], n), 0.05, 0.45)
        # the contracts booked before the onset: each establishment holds one of the industry's kinds, or none
        kinds = p["bk"] if isinstance(p["bk"], list) else [p["bk"]]
        sh = [g[0] for g in kinds]
        grp = rng.choice(len(kinds) + 1, size=n, p=sh + [max(0.0, 1 - sum(sh))])
        big = grp < len(kinds)
        gi = np.minimum(grp, len(kinds) - 1)
        lvl = np.array([g[1] for g in kinds])[gi] * rng.uniform(0.97, 1.03, n)
        spr = np.array([g[3] if len(g) > 3 else 0.3 for g in kinds])[gi]
        dur = np.round(np.array([g[2] for g in kinds])[gi] * rng.uniform(1 - spr, 1 + spr, n)).astype(int)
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
    nu = rng.normal(0, NU, (n, T0))                          # hours not explained by output: leave, sickness, set-up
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


_BOOKS = {}


def books(W, T, kq=1.0, thr=0.985, chimode="ind", full=False):
    """The work in the books at the end of month T-1: orders less deliveries less cancellations, the cancellation
    rate fitted by industry so that a book is empty in the month output falls short of capacity."""
    key = (T, kq, thr, chimode, full, float(W["O"][:, :T].sum()), float(W["Y"][:, :T].sum()))
    if key not in _BOOKS:                 # the same world and conventions are asked for many times
        _BOOKS[key] = _books(W, T, kq, thr, chimode, full)
    return tuple(x.copy() if isinstance(x, np.ndarray) else x for x in _BOOKS[key])


def _books(W, T, kq=1.0, thr=0.985, chimode="ind", full=False):
    Y, O, ind, n = W["Y"][:, :T], W["O"][:, :T], W["ind"], W["n"]
    K = cap_of(W, T, kq)
    empty = Y < thr * K[:, None]

    def roll(chi):
        # the book is carried without a floor between two months it is known to be empty, so a rate that empties it
        # too early is charged, in the month output falls, what a rate that leaves work in it is charged: the work
        # the book is out by. A book still being worked off at the end is charged only if it is negative
        B = np.zeros(n)
        sq, ab = np.zeros(n), np.zeros(n)
        for t in range(T):
            gap = B - chi * np.maximum(B, 0) + O[:, t] - Y[:, t]
            sq += np.where(empty[:, t], gap ** 2, 0.0)
            ab += np.where(empty[:, t], np.abs(gap), 0.0)
            B = np.where(empty[:, t], 0.0, gap)
        neg = np.minimum(B, 0)
        return np.maximum(B, 0), sq + neg ** 2, ab - neg

    grid = np.arange(0.0, 0.0801, GRID)
    rolls = [roll(np.full(n, g)) for g in grid]
    sq = np.array([r[1] for r in rolls])                                  # grid x establishments
    ab = np.array([r[2] for r in rolls])
    chi = np.zeros(n)
    if chimode == "none":
        pass
    elif chimode == "pooled":
        chi[:] = grid[sq.sum(1).argmin()]
    else:
        for k in range(len(IND)):
            m = ind == k
            tot = {"ind": sq[:, m].sum(1), "abs": ab[:, m].sum(1), "med": np.median(sq[:, m], axis=1)}[chimode]
            chi[m] = grid[tot.argmin()]
    if full:
        return roll(chi)[0], chi, K, grid, sq, ab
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


def flowfit(W, T, K, mmin=2, pool="median", consec=2, form="line", pcls=0, bound=True, integ=0, own_line="means",
            minpool=5, gap=0.02, shrink=False):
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
    if own_line == "means":           # the line through the establishment's two kinds of month, mean to mean
        yc_, zc_ = (Y * capm).sum(1) / np.maximum(nc, 1), (z * capm).sum(1) / np.maximum(nc, 1)
        yf_, zf_ = (Y * flm).sum(1) / np.maximum(nf, 1), (z * flm).sum(1) / np.maximum(nf, 1)
        own &= (yc_ - yf_) > gap
        s = np.where(own, (zc_ - zf_) / np.where(own, yc_ - yf_, 1), 0.0)
    phi = np.where(own, (Sz - s * Sy) / np.maximum(cnt, 1), 0.0)
    if form == "origin":              # hours in proportion to output: no hours that stay when output falls
        s = np.where(cnt > 0, Sz / np.maximum(Sy, 1e-9), np.nan)
        for k in range(len(IND)):
            m = ind == k
            s[m & ~(cnt > 0)] = np.nanmedian(s[m])
        return np.zeros(n), s
    if form in ("fe", "fe_all", "fe_ot"):
        # the panel regression: establishment effects and one hours slope for the industry (fe), for every industry
        # at once (fe_all), or for the industry from its overtime months alone (fe_ot)
        use = capm if form == "fe_ot" else anc
        c_ = np.maximum(use.sum(1), 1)
        my, mz = (Y * use).sum(1) / c_, (z * use).sum(1) / c_
        dY, dz = np.where(use, Y - my[:, None], 0.0), np.where(use, z - mz[:, None], 0.0)
        phi, s = np.zeros(n), np.zeros(n)
        for k in range(len(IND)):
            m = ind == k
            src = np.ones(n, dtype=bool) if form == "fe_all" else m
            s[m] = (dY[src] * dz[src]).sum() / (dY[src] ** 2).sum()
            lvl = np.where(use[m].sum(1) > 0, mz[m] - s[m] * my[m], np.nan)
            phi[m] = np.where(np.isnan(lvl), np.nanmedian(lvl), lvl)
        return phi, s

    def pooled(mo):
        w = W["N"][mo]
        if pool == "median":
            return np.median(phi[mo]), np.median(s[mo])
        if pool == "mean":
            return phi[mo].mean(), s[mo].mean()
        return np.average(phi[mo], weights=w), np.average(s[mo], weights=w)

    cand = {}                                              # establishment: the shares it may have
    if shrink:
        # partial pooling: every industry's shares are the shares of all the establishments with a line of their
        # own, moved toward the industry's own mean by the weight its number of lines earns (the variance between
        # industries against the variance within them, by the method of moments)
        gm = phi[own].mean()
        nk = np.array([(own & (ind == k)).sum() for k in range(len(IND))], dtype=float)
        mk = np.array([phi[own & (ind == k)].mean() if nk[k] else gm for k in range(len(IND))])
        sig2 = max(sum(((phi[own & (ind == k)] - mk[k]) ** 2).sum() for k in range(len(IND)))
                   / max(own.sum() - (nk > 0).sum(), 1), 1e-12)
        q = (nk * (mk - gm) ** 2).sum() / sig2
        room = nk.sum() - (nk ** 2).sum() / max(nk.sum(), 1)
        tau2 = max(0.0, (q - ((nk > 0).sum() - 1)) / room) * sig2 if room > 1e-9 else 0.0
        wk = np.where(nk > 0, tau2 / (tau2 + sig2 / np.maximum(nk, 1)), 0.0)
        flowfit.shrunk = dict(sig=float(np.sqrt(sig2)), tau=float(np.sqrt(tau2)), mean=float(gm),
                              weights=[float(x) for x in wk], centres=[float(gm + w * (mm - gm)) for w, mm in zip(wk, mk)])
    for k in range(len(IND)):
        m = ind == k
        mo = m & own & (W["cls"] <= pcls)                  # the classes whose accounts empty in any downturn
        msrc = mo if mo.sum() >= minpool else (m & own if (m & own).sum() >= minpool else own)
        ph, sl = pooled(msrc)
        if shrink:
            msrc = own
            ph, sl = pooled(own)
            ph = ph + wk[k] * (mk[k] - gm)
        part = m & ~own & (cnt > 0)                        # one kind of month only: its own level, the industry's
        phi[part] = ph                                     # share of hours that do not move with output
        s[part] = (Sz[part] / cnt[part] - ph) / (Sy[part] / cnt[part])
        none = m & ~own & (cnt == 0)
        phi[none], s[none] = ph, sl
        srcall = np.sort(phi[msrc] + (wk[k] * (mk[k] - gm) if shrink else 0.0))
        for i in np.where(part)[0]:
            cand[i] = srcall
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
            src = srcall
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
                cand[i] = up if len(up) else np.array([max(lo, src[-1])])
    if integ and form == "line":
        # an establishment with one kind of month has no share of its own: its hours are carried over the shares
        # it may have (the fitted shares of its industry, above its bound where it has one), not at their mean
        idx = np.array(sorted(cand), dtype=int)
        draws = []
        for q in range(integ):
            pq, sq = phi.copy(), s.copy()
            if len(idx):
                pq[idx] = [np.quantile(cand[i], (q + 0.5) / integ) for i in idx]
                sq[idx] = (Sz[idx] / cnt[idx] - pq[idx]) / (Sy[idx] / cnt[idx])
            draws.append((pq, sq))
        return draws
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
        B = np.zeros(W["n"])
    elif s2 == "dl":
        own = out_dl(W, T, Of, K)
    elif s2 == "cut":                 # an establishment booking under nine tenths of its output falls to its intake
        own = held.copy()
        low = Of[:, 0] < 0.9 * held[:, 0]
        own[low, v.get("m0", 0):] = np.minimum(K[low, None], Of[low, v.get("m0", 0):])
    else:                             # the hurried books: output stays where the last months left it
        own = out_flat(W, T, v.get("w", 6))
    if s1 in ("fit", "origin"):
        fit = flowfit(W, T, K, v.get("mmin", 2), v.get("pool", "median"), v.get("consec", 2),
                      v.get("form", "origin" if s1 == "origin" else "line"), v.get("pcls", 0),
                      v.get("bound", True), v.get("integ", INTEG), v.get("own_line", "means"),
                      v.get("minpool", 5), v.get("gap", 0.02), v.get("shrink", False))
        draws = fit if isinstance(fit, list) else [fit]
        acc = None
        for phi, s in draws:
            b = balance(W, T, phi, s, K, v.get("start", 0.5), v.get("reset", "all"))
            if v.get("empty"):        # the far side of the accounts: nothing left in any of them
                b = -W["L"].copy()
            one = [project(b, phi, s, own, K, W["L"], W["U"]), project(b, phi, s, held, K, W["L"], W["U"]), b]
            acc = one if acc is None else [a + o for a, o in zip(acc, one)]
        acc = [a / len(draws) for a in acc]
        return dict(own=acc[0], held=acc[1], bal=acc[2], Y=own, B=B)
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

def booked(W, T):
    """The book as booked: orders less deliveries, cumulated, no cancellation taken off."""
    key = ("booked", T)
    if key not in W:
        W[key] = books(W, T, chimode="none")[0]
    return W[key]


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
    # the work in each industry's books at the end of the record, in months of its last six months' output, at
    # constant prices (machine tools' is the second step's own figure); a route that keeps no book of its own
    # states the book as booked, orders less deliveries
    Bk = r["B"] if r.get("B") is not None else booked(W, T)
    valv = N * W["v"]
    for k, name in enumerate(IND):
        m = ind == k
        out["book_" + name] = float((Bk[m] * valv[m]).sum() / (W["Y"][m, T - 6:T].mean(1) * valv[m]).sum())
    out["c_book_machine_tools"] = out["book_machine_tools"]
    m = ind == IND.index("machine_tools")
    # machine tools' monthly output in the forward year against its last six months, in per cent (printed, never
    # graded)
    Yh = r["Y"] if r.get("Y") is not None else out_flat(W, T)
    val = (N * W["v"])[m, None]
    out["c_out_machine_tools"] = float(100 * (Yh[m] * val).sum() / (H / 6.0 * (W["Y"][m, T - 6:T] * val).sum()))
    return out


def truth_figures(W):
    return figures(W, dict(own=W["truth_cl"], held=W["truth_held"], bal=W["bal"][:, -1], Y=W["truth_Y"],
                           B=W["bk"][:, -1]))


# the battery: every convention of the golden a careful rebuild could set otherwise, each with its alternatives. The
# family the bands and the forcing rest on is every combination with up to three of them switched at once
SWITCHES = {
    "consec": [2, 3],                    # months in a row at a limit before the hours of a month are taken as known
    "mmin": [2, 3, 5, 8, 12],            # months of each kind an establishment needs for a line of its own
    "pool": ["median", "mean", "size"],  # how the industry's share is pooled where a point is needed
    "pcls": [0, 1, 2],                   # the classes the industry's shares are taken from
    "bound": [True, False],              # the bound from the accounts not yet empty
    "integ": [9, 0, 5],                  # one-sided establishments carried over 9 shares, at their mean, over 5
    "start": [0.5, 0.0, 1.0],            # the balance the replay starts from in January 2019
    "reset": ["all", "last"],            # the state set at every limit month, or at the last one only
    "kq": [1.0, 0.99, 0.98],             # capacity: the highest output, or its 99th or 98th percentile
    "thr": [0.985, 0.975, 0.99],         # output under this share of capacity: the book is empty
    "chimode": ["ind", "abs"],           # the cancellation rate by the squares or by the absolute work out by
    "own_line": ["means", "ols"],        # an establishment's own line: mean to mean, or least squares on its months
    "minpool": [5, 2, 3, 10, 999],       # the lines an industry needs before its shares come from its own lines
    "gap": [0.02, 0.0, 0.05, 0.10],      # how far apart in output the two kinds of month must lie for an own line
}
if "--partial" in sys.argv:              # the partial-pooling rival crossed into the battery (the frontier's far end)
    SWITCHES["shrink"] = [False, True]
SWITCH_NAMES = {
    ("consec", 3): "three months in a row at a limit", ("mmin", 3): "own line from 3 months of each kind",
    ("mmin", 5): "own line from 5 months of each kind", ("mmin", 8): "own line from 8 months of each kind",
    ("mmin", 12): "own line from 12 months of each kind", ("pool", "mean"): "industry share pooled by mean",
    ("pool", "size"): "industry share pooled by size", ("pcls", 1): "industry shares from classes A and B",
    ("pcls", 2): "industry shares from every class", ("bound", False): "no bound from the accounts not yet empty",
    ("integ", 0): "one-sided establishments at the mean share", ("integ", 5): "carried over 5 shares",
    ("start", 0.0): "accounts start at zero", ("start", 1.0): "accounts start full",
    ("reset", "last"): "state set at the last limit month only", ("kq", 0.99): "capacity at the 99th percentile",
    ("kq", 0.98): "capacity at the 98th percentile", ("thr", 0.975): "book empty under 97.5 per cent",
    ("thr", 0.99): "book empty under 99 per cent", ("chimode", "abs"): "cancellation rate by absolute work out by",
    ("own_line", "ols"): "own line by least squares on its limit months",
    ("minpool", 2): "an industry's own shares from 2 lines", ("minpool", 3): "an industry's own shares from 3 lines",
    ("minpool", 10): "an industry's own shares from 10 lines", ("minpool", 999): "one pool of shares for all industries",
    ("gap", 0.0): "own line whatever the gap in output", ("gap", 0.05): "own line from a gap of 5 points of output",
    ("gap", 0.10): "own line from a gap of 10 points of output", ("shrink", True): "shares pooled partially by industry",
}


def cross(W, maxk=3, T=T0, mode="pin"):
    """Every combination of the battery's switches with at most maxk switched, the shared pieces computed once."""
    import itertools
    Of = intake(W, T, mode)
    held = out_flat(W, T)
    bookC, flowC, balC = {}, {}, {}
    keys = list(SWITCHES)
    out = []
    for combo in itertools.product(*[SWITCHES[k] for k in keys]):
        v = dict(zip(keys, combo))
        nsw = sum(v[k] != SWITCHES[k][0] for k in keys)
        if nsw > maxk:
            continue
        bk = (v["kq"], v["thr"], v["chimode"])
        if bk not in bookC:
            B, chi, K = books(W, T, v["kq"], v["thr"], v["chimode"])
            bookC[bk] = (out_book(B, chi, K, Of), B, K)
        own, B, K = bookC[bk]
        fk = (v["kq"], v["mmin"], v["pool"], v["consec"], v["pcls"], v["bound"], v["integ"], v["own_line"],
              v["minpool"], v["gap"], v.get("shrink", False))
        if fk not in flowC:
            fit = flowfit(W, T, K, v["mmin"], v["pool"], v["consec"], "line", v["pcls"], v["bound"], v["integ"],
                          v["own_line"], v["minpool"], v["gap"], v.get("shrink", False))
            flowC[fk] = fit if isinstance(fit, list) else [fit]
        bkey = fk + (v["start"], v["reset"])
        if bkey not in balC:
            balC[bkey] = [balance(W, T, phi, s, K, v["start"], v["reset"]) for phi, s in flowC[fk]]
        acc = None
        for (phi, s), b in zip(flowC[fk], balC[bkey]):
            one = [project(b, phi, s, own, K, W["L"], W["U"]), project(b, phi, s, held, K, W["L"], W["U"]), b]
            acc = one if acc is None else [x + o for x, o in zip(acc, one)]
        acc = [x / len(flowC[fk]) for x in acc]
        out.append((v, nsw, figures(W, dict(own=acc[0], held=acc[1], bal=acc[2], Y=own, B=B), T)))
    return out


def episodes(W, T, K):
    """For every establishment, the runs of months its orders stood under nine tenths of its output while it still
    worked at capacity (a book being worked off). A run is completed when output then fell under capacity."""
    Y, O = W["Y"][:, :T], W["O"][:, :T]
    n = W["n"]
    q = np.ones((n, T))
    for t in range(2, T):
        q[:, t] = O[:, t - 2:t + 1].mean(1) / np.maximum(Y[:, t - 2:t + 1].mean(1), 1e-9)
    atcap = Y >= 0.985 * K[:, None]
    done, open_ = [], {}
    for i in range(n):
        start = None
        for t in range(T):
            if start is None and q[i, t] < 0.9 and atcap[i, t]:
                start = t
            elif start is not None and not atcap[i, t]:
                done.append((i, start, t - start))
                start = None
            elif start is not None and q[i, t] >= 1.0:
                start = None
        if start is not None:
            open_[i] = start
    return done, open_


def r_cut_lag(W, T=T0, mode="pin", pooled=True, km=False):
    """The cut rule at an onset read off the record: the months a book lasted in the completed runs (their median,
    pooled or by industry; with km the median of the survival curve with the open runs kept in as censored, and
    the longest run seen where the curve never reaches a half), counted from the month each open run began. The
    accounts are the golden's."""
    K = cap_of(W, T)
    Of = intake(W, T, mode)
    held = out_flat(W, T)
    done, open_ = episodes(W, T, K)
    ind = W["ind"]

    def med(mask):
        d = np.array([ln for i, st, ln in done if mask[i]])
        if not km:
            return np.median(d) if len(d) else np.nan
        cen = np.array([T - st for i, st in open_.items() if mask[i]])
        ev = np.concatenate([d, cen])
        dd = np.concatenate([np.ones(len(d)), np.zeros(len(cen))])
        o = np.argsort(ev, kind="stable")
        ev, dd = ev[o], dd[o]
        S = np.cumprod(1 - dd / (len(ev) - np.arange(len(ev))))
        below = np.where(S <= 0.5)[0]
        return ev[below[0]] if len(below) else ev.max()

    lag = np.full(W["n"], med(np.ones(W["n"], dtype=bool)))
    if not pooled:
        for k in range(len(IND)):
            lk = med(ind == k)
            if not np.isnan(lk):
                lag[ind == k] = lk
    own = held.copy()
    for i in np.where(Of[:, 0] < 0.9 * held[:, 0])[0]:
        m0 = int(max(0, min(H, round(open_.get(i, T - 1) + lag[i] - T))))
        own[i, m0:] = np.minimum(K[i], Of[i, m0:])
    g = r_golden(W, T, mode)
    fit = flowfit(W, T, K, integ=INTEG)
    acc = None
    for phi, s in fit:
        b = balance(W, T, phi, s, K)
        one = [project(b, phi, s, own, K, W["L"], W["U"]), project(b, phi, s, held, K, W["L"], W["U"]), b]
        acc = one if acc is None else [x + o for x, o in zip(acc, one)]
    acc = [x / len(fit) for x in acc]
    return dict(own=acc[0], held=acc[1], bal=acc[2], Y=own, B=None), lag


def asbooked_path(W, T, K, with_age=False):
    """The book as booked, month by month: orders less deliveries, set to zero in the months output fell short."""
    Y, O = W["Y"][:, :T], W["O"][:, :T]
    empty = Y < 0.985 * K[:, None]
    B, age = np.zeros(W["n"]), np.zeros(W["n"])
    path, stood = np.zeros((W["n"], T)), np.zeros((W["n"], T))
    for t in range(T):
        B = np.where(empty[:, t], 0.0, np.maximum(B + O[:, t] - Y[:, t], 0))
        age = np.where(B > 0, age + 1, 0)                  # months the book has stood since it was last empty
        path[:, t], stood[:, t] = B, age
    return (path, stood) if with_age else path


def delivered_shares(W, T, K):
    """For every completed run: its length, the share of the book as booked at its start that was delivered, and
    the months that book had stood."""
    path, stood = asbooked_path(W, T, K, with_age=True)
    done, open_ = episodes(W, T, K)
    Y, O = W["Y"][:, :T], W["O"][:, :T]
    rows = []
    for i, st, ln in done:
        b0 = path[i, st - 1] if st > 0 else 0.0
        if b0 > 0.3:
            rows.append((i, ln, (Y[i, st:st + ln] - O[i, st:st + ln]).sum() / b0, stood[i, st - 1]))
    return rows, path, open_


def r_cut_share(W, T=T0, mode="pin", pooled=False):
    """The book as booked calibrated on the completed runs: the share of the book at a run's start that was
    delivered before output fell (the industry's median, or the pooled one), applied to every open run's book at
    its start; output falls to the intake the month that share is worked off. The accounts are the golden's."""
    K = cap_of(W, T)
    Of = intake(W, T, mode)
    held = out_flat(W, T)
    rows, path, open_ = delivered_shares(W, T, K)
    Y, O = W["Y"][:, :T], W["O"][:, :T]
    allr = np.array([r[2] for r in rows])
    fac = np.zeros(len(IND))
    for k in range(len(IND)):
        rk = np.array([r[2] for r in rows if W["ind"][r[0]] == k])
        fac[k] = np.median(rk) if (len(rk) >= 5 and not pooled) else np.median(allr)
    own = held.copy()
    Bk = np.zeros(W["n"])
    for i in np.where(Of[:, 0] < 0.9 * held[:, 0])[0]:
        st = open_.get(i)
        if st is None:
            continue
        left = fac[W["ind"][i]] * (path[i, st - 1] if st > 0 else 0.0) - (Y[i, st:T] - O[i, st:T]).sum()
        Bk[i] = max(left, 0.0)
        m0 = int(max(0, min(H, round(left / max(K[i] - Of[i, 0], 1e-6)))))
        own[i, m0:] = np.minimum(K[i], Of[i, m0:])
    fit = flowfit(W, T, K, integ=INTEG)
    acc = None
    for phi, s in fit:
        b = balance(W, T, phi, s, K)
        one = [project(b, phi, s, own, K, W["L"], W["U"]), project(b, phi, s, held, K, W["L"], W["U"]), b]
        acc = one if acc is None else [x + o for x, o in zip(acc, one)]
    acc = [x / len(fit) for x in acc]
    return dict(own=acc[0], held=acc[1], bal=acc[2], Y=own, B=Bk), fac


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


MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


def print_battery(res, gold, tr, ids):
    """The battery as the note carries it: each switch alone, then the family's range with one, two and three of
    them switched at once, the calls held, and where the truth sits."""
    gcall = tuple(sorted(m for m in MEMBERS if gold[m] >= LINE))
    print("battery, one switch at a time (figure, change against the golden):")
    print("  %-44s" % "switch" + "".join("%16s" % m[:13] for m in ("pumps", "machine_tools", "rail_vehicles", "drives",
                                                                 "c_bal_pumps", "c_book_mach")))
    for v, n, f in res:
        if n != 1:
            continue
        key = [(k, v[k]) for k in SWITCHES if v[k] != SWITCHES[k][0]][0]
        print("  %-44s" % SWITCH_NAMES[key] + "".join("%9.2f (%+.2f)" % (f[i], f[i] - gold[i]) for i in (
            "pumps", "machine_tools", "rail_vehicles", "drives", "c_bal_pumps", "c_book_machine_tools")))
    print("battery, stacked: %d rebuilds with up to three switches at once (%d singles, %d pairs, %d threes)" % (
        sum(1 for v, n, f in res if n), sum(1 for v, n, f in res if n == 1), sum(1 for v, n, f in res if n == 2),
        sum(1 for v, n, f in res if n == 3)))
    print("  %-22s %8s %8s  %-17s %-17s %-17s" % ("figure", "truth", "golden", "singles", "pairs", "threes"))
    for fid in ids:
        row = "  %-22s %8.2f %8.2f " % (fid, tr[fid], gold[fid])
        for k in (1, 2, 3):
            xs = [f[fid] for v, n, f in res if 0 < n <= k]
            row += " %7.2f..%-8.2f" % (min(xs), max(xs))
        print(row)
    for k in (1, 2, 3):
        sub = [f for v, n, f in res if 0 < n <= k]
        bad = sum(1 for f in sub if tuple(sorted(m for m in MEMBERS if f[m] >= LINE)) != gcall)
        print("  stacked forcing, up to %d switched: %d of %d rebuilds file the golden's call" % (k, len(sub) - bad,
                                                                                               len(sub)))
    for m in MEMBERS:
        xs = [f[m] for v, n, f in res if n]
        side = min(xs) - LINE if gold[m] >= LINE else LINE - max(xs)
        print("  stacked forcing, %-14s golden %5.2f, family %5.2f to %5.2f: nearest rebuild %.2f %s the line" % (
            m, gold[m], min(xs), max(xs), side, "over" if gold[m] >= LINE else "under"))


def print_refutations(W):
    """The rebuilds kept out of the family, each against a figure from the records themselves."""
    T = T0
    B, chi, K, grid, sq, ab = books(W, T, full=True)
    Y, O = W["Y"][:, :T], W["O"][:, :T]
    empty = Y < 0.985 * K[:, None]
    one = grid[sq.sum(1).argmin()]
    print("refutation, one cancellation rate for all (%.3f a month) against each industry's own: establishment-months "
          "delivered from a book more than a quarter month short | work the book still showed in the month output "
          "fell, months of work" % one)
    for lab_, vec in (("own", chi), ("one", np.full(W["n"], one))):
        Bk, neg, left, nleft = np.zeros(W["n"]), np.zeros(W["n"]), np.zeros(W["n"]), np.zeros(W["n"])
        for t in range(T):
            gap = Bk - vec * np.maximum(Bk, 0) + O[:, t] - Y[:, t]
            first = empty[:, t] & (~empty[:, t - 1] if t else True)
            left += np.where(first, gap, 0.0)
            nleft += first
            neg += (~empty[:, t]) & (gap < -0.25)
            Bk = np.where(empty[:, t], 0.0, gap)
        print("  %-9s " % ("own rate" if lab_ == "own" else "one rate") + "; ".join("%s %.3f: %d, %+.2f" % (
            name, vec[W["ind"] == k][0], neg[W["ind"] == k].sum(),
            left[W["ind"] == k].sum() / max(nleft[W["ind"] == k].sum(), 1)) for k, name in enumerate(IND)))
    fo = figures(W, r_golden(W, chimode="pooled"))
    print("  one rate for all files: " + ", ".join("%s %.2f" % (m, fo[m]) for m in MEMBERS))
    print("rival inside the bands, the cancellation rate by the median establishment's loss (the rate by least "
          "squares and by least absolute work out by beside it):")
    for k, name in enumerate(IND):
        m = W["ind"] == k
        med = np.median(sq[:, m], axis=1)
        j = int(sq[:, m].sum(1).argmin())
        lo, hi = max(0, j - 5), min(len(grid), j + 6)
        flat = [g for g, x in zip(grid, med) if x <= med.min() * 1.10 + 1e-6]
        print("  %-14s least squares %.3f, least absolute %.3f, median loss lowest at %.3f and within a tenth of its "
              "lowest from %.3f to %.3f" % (name, grid[j], grid[int(ab[:, m].sum(1).argmin())], grid[int(med.argmin())],
                                             min(flat), max(flat)))
    fm = figures(W, r_golden(W, chimode="med"))
    print("  the median loss files: " + ", ".join("%s %.2f" % (m, fm[m]) for m in MEMBERS))
    slopes, ref, shares = hours_referee(W)
    print("referee, the hours slope from overtime months alone against the slope from both kinds of month (the "
          "establishments with two or more months of each kind), within establishments:")
    print("  " + "; ".join("%s %.3f (se %.3f) | %s" % (k, v[0], v[1], ("%.3f in %d" % (v[2], v[3])) if v[3] >= 5
                                                         else "too few (%d)" % v[3]) for k, v in slopes.items()))
    print("referee, the accounts that emptied replayed from their last payout on their overtime months alone: "
          "accounts | month the lower limit is reached less the month of the first claim, mean | mean absolute | "
          "within two months | never reached by December 2026")
    for lab_, name in (("borrowed", "own level, the share of hours from the other emptied accounts"),
                       ("same_industry", "own level, the share from its own industry's other emptied accounts"),
                       ("single", "own level, the share of one other emptied account, each in turn"),
                       ("panel", "own level, the industry's slope within establishments"),
                       ("pooled", "one line for the industry")):
        v = ref[lab_]
        print("  %-66s %4d | %+5.1f | %4.1f | %3.0f per cent | %d" % (name, v[0], v[1], v[2], 100 * v[3], v[4]))
    print("referee, the share of hours that stays when output falls, fitted on the emptied accounts: all %d, median "
          "%.3f, a tenth under %.3f and a tenth over %.3f; by industry (accounts, median): %s"
          % (shares["all"][0], shares["all"][1], shares["all"][2], shares["all"][3],
             ", ".join("%s %d, %s" % (k, v[0], ("%.3f" % v[1]) if v[0] else "none") for k, v in shares.items()
                       if k != "all")))
    f1 = figures(W, r_golden(W, minpool=1))
    print("  a share taken from the industry's own emptied accounts however few (pumps has %d): pumps %.2f, "
          "c_bal_pumps %.1f" % (shares["pumps"][0], f1["pumps"], f1["c_bal_pumps"]))


def hours_referee(W, T=T0):
    """The accounts that emptied, replayed from their last payout on what their overtime months alone show: the
    month each rule has the account reach its lower limit against the month the first claim was made."""
    K = cap_of(W, T)
    Y, ot, cl, ind, n = W["Y"][:, :T] / K[:, None], W["ot"][:, :T], W["cl"][:, :T], W["ind"], W["n"]
    r = ot > 0
    capm = r.copy()
    capm[:, 1:] &= r[:, :-1]
    capm[:, 0] = False
    r = cl > 0
    flm = r.copy()
    flm[:, 1:] &= r[:, :-1]
    flm[:, 0] = False
    z = np.where(capm, 1 + ot / C, np.where(flm, 1 - cl / C, 0.0))
    nc, nf = capm.sum(1), flm.sum(1)
    both = (nc >= 2) & (nf >= 2)
    phi0, s0 = flowfit(W, T, K, integ=0)
    cnt = np.maximum(nc, 1)
    yc, zc = (Y * capm).sum(1) / cnt, (z * capm).sum(1) / cnt
    dY, dz = np.where(capm, Y - yc[:, None], 0.0), np.where(capm, z - zc[:, None], 0.0)
    slopes = {}
    rules = {"borrowed": (np.zeros(n), np.zeros(n)), "panel": (np.zeros(n), np.zeros(n)),
             "pooled": (np.zeros(n), np.zeros(n))}
    for k, name in enumerate(IND):
        m = ind == k
        den = (dY[m] ** 2).sum()
        s_ot = (dY[m] * dz[m]).sum() / den
        res = dz[m] - s_ot * dY[m]
        se_ot = np.sqrt((res ** 2).sum() / max(capm[m].sum() - m.sum() - 1, 1) / den)
        anc = capm | flm
        ca = np.maximum(anc.sum(1), 1)
        ya, za = (Y * anc).sum(1) / ca, (z * anc).sum(1) / ca
        mb = m & both
        dYa, dza = np.where(anc, Y - ya[:, None], 0.0)[mb], np.where(anc, z - za[:, None], 0.0)[mb]
        s_two = (dYa * dza).sum() / (dYa ** 2).sum() if mb.sum() else float("nan")
        slopes[name] = (float(s_ot), float(se_ot), float(s_two), int(mb.sum()))
        for i in np.where(mb)[0]:
            others = both.copy()
            others[i] = False
            ph = np.median(phi0[others])
            rules["borrowed"][0][i], rules["borrowed"][1][i] = ph, (zc[i] - ph) / yc[i]
            rules["panel"][0][i], rules["panel"][1][i] = zc[i] - s_ot * yc[i], s_ot
        X = np.column_stack([np.ones(capm[m].sum()), Y[m][capm[m]]])
        co = np.linalg.lstsq(X, z[m][capm[m]], rcond=None)[0]
        rules["pooled"][0][m], rules["pooled"][1][m] = co[0], co[1]
    def replay(i, ph_i, sl_i):
        """Months between the month the rule empties account i and the month of its first claim (None: no payout
        before the claim), and whether the rule never empties it."""
        tc = int(np.argmax(cl[i] > 0))
        paid = np.where(ot[i, :tc] > 0)[0]
        if not len(paid):
            return None, False
        bal = W["U"][i]
        for t in range(paid[-1] + 1, T):
            bal = min(bal + C * (ph_i + sl_i * Y[i, t] - 1), W["U"][i])
            if bal <= -W["L"][i]:
                return t - tc, False
        return T - tc, True

    def score(pairs):
        err = np.array([e for e, _ in pairs if e is not None], dtype=float)
        never = sum(1 for e, nv in pairs if e is not None and nv)
        return (len(err), float(err.mean()), float(np.abs(err).mean()), float((np.abs(err) <= 2).mean()), never)

    out = {}
    for lab_, (ph, sl) in rules.items():
        out[lab_] = score([replay(i, ph[i], sl[i]) for i in np.where(both)[0]])
    # where the borrowed share is taken from: the other emptied accounts of the account's own industry (where there
    # are five or more), and one other emptied account at a time (every other account in turn)
    idx = np.where(both)[0]
    same, single = [], []
    for i in idx:
        oth = both & (ind == ind[i])
        oth[i] = False
        if oth.sum() >= 5:
            ph = np.median(phi0[oth])
            same.append(replay(i, ph, (zc[i] - ph) / yc[i]))
        for j in idx:
            if j != i:
                single.append(replay(i, phi0[j], (zc[i] - phi0[j]) / yc[i]))
    out["same_industry"] = score(same)
    out["single"] = score(single)
    shares = {name: (int((both & (ind == k)).sum()),
                     float(np.median(phi0[both & (ind == k)])) if (both & (ind == k)).any() else float("nan"))
              for k, name in enumerate(IND)}
    shares["all"] = (int(both.sum()), float(np.median(phi0[both])), float(np.quantile(phi0[both], 0.1)),
                     float(np.quantile(phi0[both], 0.9)))
    return slopes, out, shares


def industry_test(W, T, K, mmin=2, consec=2, own_line="means", gap=0.02, draws=4000):
    """Do the shares fitted on the establishments with a line of their own differ by industry? The spread of the
    industry means against the same spread with the industry labels shuffled."""
    phi, _ = flowfit(W, T, K, mmin=mmin, consec=consec, integ=0, own_line=own_line, gap=gap)
    ot, cl = W["ot"][:, :T], W["cl"][:, :T]

    def run_of(a):
        r = a > 0
        out = r.copy()
        for j in range(1, consec):
            out[:, j:] &= r[:, :-j]
            out[:, :j] = False
        return out

    capm, flm = run_of(ot), run_of(cl)
    Y = W["Y"][:, :T] / K[:, None]
    nc, nf = capm.sum(1), flm.sum(1)
    own = (nc >= mmin) & (nf >= mmin)
    if own_line == "means":
        own &= ((Y * capm).sum(1) / np.maximum(nc, 1) - (Y * flm).sum(1) / np.maximum(nf, 1)) > gap
    x, g = phi[own], W["ind"][own]

    def q(lab):
        return sum((lab == k).sum() * (x[lab == k].mean() - x.mean()) ** 2 for k in np.unique(lab))

    rng = np.random.default_rng(SEED + 7)
    q0 = q(g)
    return int(own.sum()), float(np.mean([q(rng.permutation(g)) >= q0 for _ in range(draws)]))


def print_partial_pooling(W, gold, fam, lost):
    """The rival the battery does not hold: every industry's shares moved toward the mean of its own lines by the
    weight their number earns. Crossed with up to three switches of the hours line."""
    import itertools
    K = cap_of(W, T0)
    gcall = tuple(m for m in MEMBERS if gold[m] >= LINE)
    fv = [float(x["pumps"]) for x in fam] + [float(gold["pumps"])]
    room = corelib.BAND_ROOM * (max(fv) - min(fv))
    fl = min(SHARE_FLOOR[0], SHARE_FLOOR[1] * float(gold["pumps"]))
    band = (min(min(fv) - room, float(gold["pumps"]) - fl), max(max(fv) + room, float(gold["pumps"]) + fl))
    f0 = figures(W, r_golden(W, shrink=True))
    w0 = flowfit.shrunk["weights"][0]
    n0, p0 = industry_test(W, T0, K)
    opts = [(k, v) for k in ("consec", "mmin", "pool", "pcls", "bound", "integ", "own_line", "minpool", "gap")
            for v in SWITCHES[k][1:]]
    rows = [({}, f0, w0)]
    for n in (1, 2, 3):
        for combo in itertools.combinations(opts, n):
            if len(set(k for k, _ in combo)) < n:
                continue
            f = figures(W, r_golden(W, shrink=True, **dict(combo)))
            rows.append((dict(combo), f, flowfit.shrunk["weights"][0]))
    held = sum(1 for _, f, _ in rows if tuple(m for m in MEMBERS if f[m] >= LINE) == gcall)
    xs = [f["pumps"] for _, f, _ in rows]
    inside = sum(1 for x in xs if band[0] <= x <= band[1])
    kw, fl, wl = min(rows, key=lambda r: r[1]["pumps"])
    nl, pl = industry_test(W, T0, K, kw.get("mmin", 2), kw.get("consec", 2), kw.get("own_line", "means"),
                           kw.get("gap", 0.02))
    spread = max(abs(x - gold["pumps"]) for x in xs)
    print("rival outside the battery, the shares pooled partially by industry (each industry's shares moved toward "
          "the mean of its own lines by the weight their number earns, variance between industries by moments):")
    print("  at the golden's conventions: pumps %.2f, c_bal_pumps %.1f, the weight on pumps' own line %.2f; the "
          "shares of the %d lines do not differ by industry beyond chance (labels shuffled, p %.3f)"
          % (f0["pumps"], f0["c_bal_pumps"], w0, n0, p0))
    print("  crossed with up to three switches of the hours line: %d rebuilds, %d file the golden's call; pumps "
          "%.2f to %.2f, %d inside its band; c_bal_pumps %.1f to %.1f; machine_tools %.2f to %.2f"
          % (len(rows), held, min(xs), max(xs), inside, min(f["c_bal_pumps"] for _, f, _ in rows),
             max(f["c_bal_pumps"] for _, f, _ in rows), min(f["machine_tools"] for _, f, _ in rows),
             max(f["machine_tools"] for _, f, _ in rows)))
    print("  the lowest (%s): pumps %.2f, %.2f over the line, the weight on pumps' own line %.2f, %d lines, the test "
          "of industry differences there p %.3f"
          % (", ".join(SWITCH_NAMES[(k, v)] for k, v in kw.items()), fl["pumps"], fl["pumps"] - LINE, wl, nl, pl))
    print("  with these rebuilds in the family pumps' spread is %.2f and S1 is worth %.1f times it (three asked): the "
          "rival is not in the battery priced below, and core.py --partial crosses it in"
          % (spread, (gold["pumps"] - lost["pumps"]) / spread))


def print_footprints(W, gold, asb, tr):
    """What the class C accounts and the cancellations leave in every industry's records, for the note."""
    T = T0
    print("footprint, agreement classes by industry: establishments | of them ever at the lower limit | months at it")
    for k, name in enumerate(IND):
        row = "  %-14s" % name
        for cl in range(3):
            m = (W["ind"] == k) & (W["cls"] == cl)
            row += "  %s %3d | %3d | %4d" % ("ABC"[cl], m.sum(), (W["cl"][m] > 0).any(1).sum(), (W["cl"][m] > 0).sum())
        print(row)
    for cl in range(3):
        m = W["cls"] == cl
        print("  class %s: %d establishments in %d industries, %d ever at the lower limit (%d outside pumps), %d months "
              "there; overtime paid in %.1f months a year" % (
                  "ABC"[cl], m.sum(), len(set(W["ind"][m])), (W["cl"][m] > 0).any(1).sum(),
                  (W["cl"][m & (W["ind"] != 0)] > 0).any(1).sum(), (W["cl"][m] > 0).sum(), 12 * (W["ot"][m] > 0).mean()))
    B, chi, K = books(W, T)
    B0 = books(W, T, chimode="none")[0]
    Y, O = W["Y"][:, :T], W["O"][:, :T]
    empty = Y < 0.985 * K[:, None]
    Bk, left, nleft = np.zeros(W["n"]), np.zeros(W["n"]), np.zeros(W["n"])
    for t in range(T):
        gap = Bk + O[:, t] - Y[:, t]
        first = empty[:, t] & (~empty[:, t - 1] if t else True) & (Bk > 0.5)
        left += np.where(first, gap, 0.0)
        nleft += first
        Bk = np.where(empty[:, t], 0.0, np.maximum(gap, 0))
    print("footprint, cancellations by industry: fitted rate a month (true) | run-outs of a book of half a month or "
          "more, and the work the book as booked still showed in them (months) | work in the books at the end of "
          "2026 as booked, fitted, true (months) | 2027 short-time share as booked, golden")
    for k, name in enumerate(IND):
        m = W["ind"] == k
        w = W["N"][m] / W["N"][m].sum()
        print("  %-14s %.3f (%.3f) | %3d, %.2f | %5.2f, %5.2f, %5.2f | %5.2f, %5.2f" % (
            name, chi[m][0], W["chi"][m].mean(), nleft[m].sum(), left[m].sum() / max(nleft[m].sum(), 1),
            (B0[m] / K[m] * w).sum(), (B[m] / K[m] * w).sum(), (W["bk"][m, -1] * w).sum(), asb[name], gold[name]))


def make_spec(seed=SEED, verbose=True):
    W = build(seed)
    tr = truth_figures(W)
    res = cross(W, 3)
    gold = [f for v, n, f in res if n == 0][0]
    fam = [f for v, n, f in res if n > 0]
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
           "cutoff:from April": figures(W, r_cutoff(W, m0=3)),
           "cutoff:from July": figures(W, r_cutoff(W, m0=6))}
    gens = {"generous:lag output": figures(W, r_golden(W, s1="origin", s2="dl")),
            "generous:output dropped to the intake": figures(W, r_golden(W, s1="origin", s2="drop")),
            "calibrated:panel pooled over industries": figures(W, r_rigorous(W, pooled=True))}
    # the far side of each judgment (its default's mirror): no hours left in any account; no work left in any book
    over = {"S1": figures(W, r_golden(W, empty=True)), "S2": figures(W, r_golden(W, s2="drop"))}
    # the one-step fix once each is named: hours in proportion to output run against the limits; orders less
    # deliveries as booked
    asb = figures(W, r_golden(W, chimode="none"))
    short = {"S1": figures(W, r_golden(W, s1="origin")), "S2": asb}
    blends = {"the book as booked, the accounts made": asb,
              "lag output with the golden accounts": figures(W, r_golden(W, s2="dl")),
              "the golden accounts, output held at December": figures(W, r_golden(W, s2="flat", w=1)),
              "the golden accounts, output held at the last quarter": figures(W, r_golden(W, s2="flat", w=3)),
              "one hours line per industry": figures(W, r_golden(W, form="pooled")),
              "one hours line per industry, output held": figures(W, r_golden(W, form="pooled", s2="flat")),
              "one hours line per industry, the book as booked":
                  figures(W, r_golden(W, form="pooled", chimode="none")),
              "establishment effects and one hours slope per industry": figures(W, r_golden(W, form="fe")),
              "establishment effects and one hours slope per industry, the book as booked":
                  figures(W, r_golden(W, form="fe", chimode="none")),
              "establishment effects and one hours slope for all industries": figures(W, r_golden(W, form="fe_all")),
              "hours in proportion to output, output held": figures(W, r_golden(W, s1="origin", s2="flat")),
              "one account per industry and class": figures(W, r_shortcut_s1(W))}
    for m0 in range(H):
        blends["the accounts made, output dropped to the intake from %s" % MONTHS[m0]] = \
            figures(W, r_golden(W, s2="cut", m0=m0))
    lags = {}
    for lab_, kw in (("the pooled median of the completed runs", dict(pooled=True)),
                     ("each industry's median of its completed runs", dict(pooled=False)),
                     ("the pooled survival median, open runs censored", dict(pooled=True, km=True)),
                     ("each industry's survival median, open runs censored", dict(pooled=False, km=True))):
        r, lag = r_cut_lag(W, **kw)
        blends["the accounts made, output dropped at the lag of " + lab_] = figures(W, r)
        lags[lab_] = [float(np.median(lag[W["ind"] == k])) for k in range(len(IND))]
    shares = {}
    for lab_, kw in (("each industry's", dict(pooled=False)), ("the pooled", dict(pooled=True))):
        r, fac = r_cut_share(W, **kw)
        blends["the accounts made, the book as booked scaled by %s delivered share" % lab_] = figures(W, r)
        shares[lab_] = [float(x) for x in fac]
    blends.update({
        "the golden books, claims by the slack threshold at 1.0": figures(W, r_cutoff(W, theta=1.0, out="book")),
        "the golden books, claims by the slack threshold at 1.5": figures(W, r_cutoff(W, theta=1.5, out="book")),
        "the golden books, claims by the slack threshold at 2.5": figures(W, r_cutoff(W, theta=2.5, out="book")),
        "the golden books, claims by the survival calibration": figures(W, r_calibrated(W, out="book")),
        "the golden books with the panel regression of claims": figures(W, r_rigorous(W, out="book")),
        "the golden books with the pooled panel regression": figures(W, r_rigorous(W, pooled=True, out="book"))})
    score = {"golden": backcast(W, r_golden), "hedge": backcast(W, r_golden, s1="carry", s2="flat"),
             "direct": backcast(W, r_direct), "rigorous": backcast(W, r_rigorous),
             "generous": backcast(W, r_golden, s1="origin", chimode="none"),
             "calibrated": backcast(W, r_calibrated), "cutoff": backcast(W, r_cutoff)}

    call_of = lambda f: tuple(sorted(m for m in MEMBERS if f[m] >= LINE))
    if verbose:
        ids = MEMBERS + ["c_bal_pumps", "c_out_machine_tools", "c_book_machine_tools", "cz_claiming", "cz_accounts",
                         "cz_books"] + ["new_" + m for m in MEMBERS] + [
                             "book_" + m for m in MEMBERS if m != "machine_tools"]
        cols = [("truth", tr), ("golden", gold), ("S1 lost", lat["S1"]), ("S2 lost", lat["S2"]), ("reflex", reflex),
                ("direct", drc), ("rigor", rig), ("gener", gen), ("calib", cal), ("cutoff", cut["cutoff"]),
                ("S1 over", over["S1"]), ("S2 over", over["S2"]), ("S1 short", short["S1"]), ("S2 short", short["S2"])]
        print("%-22s" % "figure" + "".join("%9s" % c for c, _ in cols) + "   family lo..hi")
        for fid in ids:
            fv = [f[fid] for f in fam]
            print("%-22s" % fid + "".join("%9.2f" % f[fid] for _, f in cols) + "   %.2f..%.2f" % (min(fv), max(fv)))
        print()
        for c, f in cols + list(cut.items()) + list(gens.items()) + list(blends.items()):
            print("call %-78s %s" % (c, ", ".join(call_of(f)) or "none"))
        print()
        print("the cut rule with the accounts made, by the month output is dropped to the intake:")
        print("  %-10s %14s %14s  call" % ("from", "machine_tools", "rail_vehicles"))
        for m0 in range(H):
            f = blends["the accounts made, output dropped to the intake from %s" % MONTHS[m0]]
            print("  %-10s %14.2f %14.2f  %s (%s)" % (MONTHS[m0], f["machine_tools"], f["rail_vehicles"],
                                                    "right" if call_of(f) == call_of(gold) else "wrong",
                                                    ", ".join(call_of(f))))
        for lab_, lg in lags.items():
            f = blends["the accounts made, output dropped at the lag of " + lab_]
            print("  at the lag of %s (months by industry: %s): machine_tools %.2f, rail_vehicles %.2f, %s (%s)" % (
                lab_, " ".join("%.0f" % x for x in lg), f["machine_tools"], f["rail_vehicles"],
                "right" if call_of(f) == call_of(gold) else "wrong", ", ".join(call_of(f))))
        for lab_, fc in shares.items():
            f = blends["the accounts made, the book as booked scaled by %s delivered share" % lab_]
            print("  the book as booked scaled by %s delivered share (by industry: %s): machine_tools %.2f, "
                  "rail_vehicles %.2f, work in machine tools' books %.2f months, %s (%s)" % (
                      lab_, " ".join("%.2f" % x for x in fc), f["machine_tools"], f["rail_vehicles"],
                      f["c_book_machine_tools"], "right" if call_of(f) == call_of(gold) else "wrong",
                      ", ".join(call_of(f))))
        K0 = cap_of(W, T0)
        rows, _, open0 = delivered_shares(W, T0, K0)
        stood = asbooked_path(W, T0, K0, with_age=True)[1]
        age = np.array([r[3] for r in rows])
        sh = np.array([r[2] for r in rows])
        q = np.quantile(age, [0.25, 0.5, 0.75])
        cuts = [(-1, q[0]), (q[0], q[1]), (q[1], q[2]), (q[2], 1e9)]
        print("  referee, the share of the book as booked that was delivered in the %d completed runs, by the months "
              "the book had stood when the run began: up to %d months %.2f, to %d months %.2f, to %d months %.2f, "
              "longer %.2f (correlation %.2f)" % (
                  (len(rows),) + tuple(x for (lo, hi), nxt in zip(cuts[:3], q) for x in (nxt, sh[(age > lo) & (
                      age <= hi)].mean())) + (sh[age > q[2]].mean(), np.corrcoef(age, sh)[0, 1])))
        ind_rows = np.array([W["ind"][r[0]] for r in rows])
        print("  referee, months the book had stood, completed runs against the books open at the end of 2026: " +
              "; ".join("%s %.0f against %.0f" % (name, age[ind_rows == k].mean(), np.mean(
                  [stood[i, T0 - 1] for i in open0 if W["ind"][i] == k])) for k, name in enumerate(IND)
                  if (ind_rows == k).sum() >= 5 and any(W["ind"][i] == k for i in open0)))
        print()
        for s, m in (("S1", "pumps"), ("S2", "machine_tools")):
            sp = max(abs(f[m] - gold[m]) for f in fam)
            print("margin in battery spreads on %s (spread %.3f): golden over the line %.1f, %s lost %.1f, "
                  "rigorous %.1f, calibrated %.1f, generous %.1f, cutoff %.1f, shortcut %.1f" % (
                      m, sp, (gold[m] - LINE) / sp, s, (gold[m] - lat[s][m]) / sp, (gold[m] - rig[m]) / sp,
                      (gold[m] - cal[m]) / sp, (gold[m] - gen[m]) / sp, (gold[m] - cut["cutoff"][m]) / sp,
                      (gold[m] - short[s][m]) / sp))
        print("check scores (points of contract hours): " + ", ".join("%s %.2f" % kv for kv in score.items()))
        part = {"S1 lost alone": backcast(W, r_golden, s1="carry"), "S2 lost alone": backcast(W, r_golden, s2="flat"),
                "the book as booked": backcast(W, r_golden, chimode="none"),
                "one hours line per industry": backcast(W, r_golden, form="pooled"),
                "establishment effects, one slope per industry": backcast(W, r_golden, form="fe"),
                "establishment effects, one slope for all": backcast(W, r_golden, form="fe_all")}
        print("check scores of the partial routes: " + ", ".join("%s %.2f" % kv for kv in part.items()))
        print()
        print_battery(res, gold, tr, ids)
        print()
        print_refutations(W)
        if "shrink" not in SWITCHES:
            print_partial_pooling(W, gold, fam, lat["S1"])
        print()
        print_footprints(W, gold, asb, tr)
        print()

    def member(m):
        return {"lines": [LINE], "truth": float(tr[m]), "golden": float(gold[m]),
                "family": [float(f[m]) for f in fam],
                "routes": {"direct": float(drc[m]), "rigorous": float(rig[m])}}

    said = {
        "S1": "An establishment may claim only when its working-time accounts stand at their lower limit, and no "
              "record holds the hours standing in them: most establishments short of work are still drawing them "
              "down.",
        "S2": "An establishment works at capacity while its order book lasts, and no record holds the work standing "
              "in the books or the orders cancelled: output has not yet fallen to the order intake.",
    }
    comp_of = {"S1": "c_bal_pumps", "S2": "c_book_machine_tools"}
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
            fv = [float(x[fid]) for x in fam]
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

    figs = [fig("c_bal_pumps", "component", floor=4.0), fig("c_book_machine_tools", "component", floor=0.25)]
    for m in MEMBERS:
        f = fig(m, "ask", sentence="row_" + m, memb=m)
        fv = [float(x[m]) for x in fam] + [float(gold[m])]
        room = corelib.BAND_ROOM * (max(fv) - min(fv))
        fl = min(SHARE_FLOOR[0], SHARE_FLOOR[1] * float(gold[m]))
        f["band"] = [min(min(fv) - room, float(gold[m]) - fl), max(max(fv) + room, float(gold[m]) + fl)]
        figs.append(f)
        figs.append(fig("new_" + m, "ask", sentence="row_" + m,
                        floor=min(SHARE_FLOOR[0], SHARE_FLOOR[1] * float(gold["new_" + m]))))
        if m != "machine_tools":      # machine tools' book is the second step's component
            figs.append(fig("book_" + m, "ask", sentence="row_" + m,
                            floor=max(BOOK_FLOOR[0], BOOK_FLOOR[1] * float(gold["book_" + m]))))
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
