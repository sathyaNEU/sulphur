#!/usr/bin/env python3
"""task3 core: which bus corridors a fare-compliance program pays for in 2027.

The world: a city bus operator with eight corridors (two routes each). The decision quantity is the fare revenue
each corridor loses in 2027: boardings x the share riding with no valid fare x the average fare, read against the
program's yearly cost on that corridor over the recoverable share the business case allows.

Two records, two instruments, two judgments:
  SB  the door counters miss passages at busy doors (more on alightings, more on the older sensors), so boardings
      are short by a corridor-specific amount; the miss is fitted on the balance every trip group must close.
  SE  the inspection check rows hold a no-fare rate depressed by three recording conditions (a uniformed team, the
      stop order after the team boards, the hours into the sweep), tangled with each other and with where and when
      the teams work; the rate with no inspector about is a joint fit read at the reference condition.

Every rebuild of either fit carries a one-line definition and is sorted by a test printed here: admitted, refused,
or (the share fit only) kept as a banded sensitivity. The battery is the cross of the admitted counter rebuilds
with the admitted and the banded share rebuilds, and the arrays are held at the precision the pack ships.

Standard library and numpy only. Nothing here reads a prompt: it is arithmetic on this world's arrays.
"""
import datetime
import math
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = int(os.environ.get("CORE_SEED", "3301"))
NAMES = ["Ashby", "Brook", "Calder", "Dunmore", "Elm", "Fenner", "Garrow", "Holt"]
R, B = 8, 4
RHO = 0.60                      # the business case's recoverable share of lost fare revenue (filed)
STOP_COST, TEAM_COST = 1.9, 45.0  # CAD thousand a year: per stop the team has to cover, and the team itself
SPEC_TOL = 0.01                 # the counters' filed bench tolerance: single-file passages counted within 1 per cent

# ----------------------------------------------------------------------------------------------- counters world
BANDS = [("am", 85, 0.234), ("mid", 40, 0.416), ("pm", 70, 0.234), ("eve", 16, 0.116)]
MIRROR = {0: 2, 1: 1, 2: 0, 3: 3}
TYPES = [dict(doors=2, sev=1.35, seats=40, cap=75), dict(doors=2, sev=1.0, seats=40, cap=75),
         dict(doors=3, sev=1.0, seats=36, cap=72), dict(doors=4, sev=0.7, seats=57, cap=108)]
# the operator's planning load (mean peak load per trip the service plan schedules to): about 1.4 seats a place
PLAN_LOAD = {"40ft": 55.0, "60ft": 80.0}
ARTIC_ROUTES = 4                 # the heaviest routes run the articulated buses in the peaks; off-peak a 40 ft fills in
ARTIC_OFF = 0.65                 # the articulated share of an articulated route's off-peak trips
ARTIC_LOAN = 0.5                 # what is left of a lighter route's drawn articulated share (spare buses interlined)
MIX_FLOOR = 0.06                 # a depot runs a type on a route at a real share or not at all
KN = np.array([2.0, 4.0, 7.0, 11.0, 16.0, 24.0])


def phi(x):
    return 0.26 * np.clip((x - 3.0) / 15.0, 0, 1) ** 1.15


def counters_world(seed, trips_year=7000, months=12, off_ratio=1.25, sev_sd=0.25):
    r = np.random.default_rng(seed)
    routes = []
    for k in range(16):
        S = int(r.integers(16, 25))
        kind = "radial" if k < 9 else ("through" if k < 13 else "feeder")
        if kind == "radial":
            hub = np.zeros(S); hub[-1] = 1.0; hub[-int(r.integers(3, 6))] = 0.5
        elif kind == "through":
            c1 = int(S * 0.3); c2 = int(S * 0.7); hub = np.zeros(S); hub[(c1 + c2) // 2] = 1.0; hub[c1 + 1] = 0.4
        else:
            hub = np.zeros(S); hub[-1] = 0.9
        base = r.lognormal(0, 0.5, S); base /= base.sum()
        school = np.zeros(S)
        if r.random() < 0.7:
            school[int(r.integers(1, S - 2))] = r.uniform(0.3, 0.8)
        tmix = r.dirichlet([1.2, 1.5, 2.0 if kind != "feeder" else 0.4, 1.0 if kind == "radial" else 0.3])
        routes.append(dict(S=S, hub=hub, base=base, school=school, kind=kind, mu=r.uniform(0.6, 1.5), tmix=tmix,
                           oneway=r.lognormal(0, 0.04, S)))
    V = 160
    vtype = r.choice(4, V, p=[0.25, 0.3, 0.3, 0.15])
    vsev = np.array([TYPES[t]["sev"] for t in vtype]) * r.lognormal(0, sev_sd, V)
    vdoors = np.array([TYPES[t]["doors"] for t in vtype])
    vcap = np.array([TYPES[t]["cap"] for t in vtype])
    # each route's origin-destination pattern by direction and band
    ODP = {}
    for k, Rt in enumerate(routes):
        w_res = Rt["base"]; w_hub = Rt["hub"] * 6.0 + 0.15 * Rt["base"]; sch = Rt["school"]
        P0 = {}
        for b in range(4):
            if b == 0:
                won, woff = w_res + 0.2 * w_hub, w_hub + 0.1 * w_res + 4 * sch
            elif b == 2:
                won, woff = w_hub + 0.1 * w_res + 4 * sch, w_res + 0.2 * w_hub
            else:
                won, woff = w_res + 0.6 * w_hub, w_res + 0.6 * w_hub
            P = np.triu(np.outer(won, woff), 1); P0[b] = P / P.sum()
        for d in (0, 1):
            for b, (nm, mu, sh) in enumerate(BANDS):
                if d == 0:
                    P = P0[b]; mu_d = mu
                else:
                    Pm = P0[MIRROR[b]] * np.outer(Rt["oneway"], 1 / Rt["oneway"]); P = Pm.T[::-1, ::-1]; P = P / P.sum()
                    mu_d = BANDS[MIRROR[b]][1]
                prof = np.cumsum(P.sum(1) - P.sum(0)).max()    # the peak load as a share of a trip's riders
                ODP[(k, d, b)] = (P, mu_d, sh, prof)
    # the service plan: the heaviest routes run the articulated buses (a 3-door 40 ft fills in), the rest the 40 ft
    # fleet in the mix each depot runs; each cell's trips are set so the mean peak load per trip stays under the
    # planning load of the vehicle the route is planned on, the riders spread over the added trips
    heavy = [max(ODP[(k, d, b)][1] * routes[k]["mu"] * ODP[(k, d, b)][3] for d in (0, 1) for b in range(4)) for k in range(16)]
    artic = set(np.argsort(heavy)[::-1][:ARTIC_ROUTES].tolist())
    for k, Rt in enumerate(routes):
        Rt["tmix_drawn"] = Rt["tmix"]
        Rt["artic"] = k in artic
        small = np.r_[np.where(Rt["tmix"][:3] < MIX_FLOOR, 0.0, Rt["tmix"][:3]), 0.0]; small /= small.sum()
        if k in artic:
            off = ARTIC_OFF * np.eye(4)[3] + (1 - ARTIC_OFF) * small
            Rt["tmix_band"] = [np.eye(4)[3] if b in (0, 2) else off for b in range(4)]
        else:
            m = Rt["tmix"] * np.r_[1.0, 1.0, 1.0, ARTIC_LOAN]; m = np.where(m < MIX_FLOOR, 0.0, m)
            Rt["tmix_band"] = [m / m.sum()] * 4
        Rt["tmix"] = sum(sh * Rt["tmix_band"][b] for b, (nm, mu, sh) in enumerate(BANDS))   # the year's mix of trips
    plan_t = {}
    cells = []
    for k, Rt in enumerate(routes):
        S = Rt["S"]; pl = PLAN_LOAD["60ft" if Rt["artic"] else "40ft"]
        for d in (0, 1):
            for b, (nm, mu, sh) in enumerate(BANDS):
                P, mu_d, sh, prof = ODP[(k, d, b)]
                T0 = int(trips_year * sh)
                lam = mu_d * Rt["mu"] * np.exp(0.25 ** 2 / 2)        # riders a trip carries on average at the base trips
                s = max(1.0, lam * prof / pl)
                T = int(np.ceil(T0 * s)); plan_t[(k, d, b)] = (T0, T)
                N = r.poisson(mu_d * Rt["mu"] * (T0 / T) * r.lognormal(0, 0.25, T))
                OD = r.multinomial(N, P.ravel()).reshape(T, S, S)
                tp = r.choice(4, T, p=Rt["tmix_band"][b])
                veh = np.empty(T, int)
                for t in range(4):
                    m = tp == t; pool = np.flatnonzero(vtype == t); veh[m] = r.choice(pool, m.sum())
                # riders beyond the bus's capacity at a stop are left behind there and are not carried
                cap = vcap[veh]; aboard = np.zeros(T)
                for i in range(S):
                    aboard = aboard - OD[:, :i, i].sum(1)
                    on_i = OD[:, i, :].sum(1); room = np.maximum(cap - aboard, 0)
                    over = on_i > room
                    if over.any():
                        keep = np.where(over, room / np.maximum(on_i, 1), 1.0)
                        OD[over, i, :] = r.binomial(OD[over, i, :], keep[over][:, None])
                        on_i = OD[:, i, :].sum(1)
                        while (on_i > room).any():          # the thinning is drawn: trim the rare trip still over
                            j = np.flatnonzero(on_i > room)[0]; dst = np.flatnonzero(OD[j, i, :])[0]
                            OD[j, i, dst] -= 1; on_i[j] -= 1
                    aboard = aboard + on_i
                bt = OD.sum(2); at = OD.sum(1)
                x = (at + bt) / vdoors[veh][:, None]
                p_on = np.clip(vsev[veh][:, None] * phi(x), 0, 0.6)
                p_off = np.clip(off_ratio * vsev[veh][:, None] * phi(x), 0, 0.7)
                on = r.binomial(bt, 1 - p_on) + r.poisson(0.004 * bt); off = r.binomial(at, 1 - p_off) + r.poisson(0.004 * at)
                mon = r.integers(0, months, T)
                stop_id = np.arange(S) if d == 0 else np.arange(S)[::-1]
                for t in range(4):
                    for mo in range(months):
                        m = (tp == t) & (mon == mo)
                        if m.sum() == 0:
                            continue
                        cells.append(dict(route=k, d=d, band=b, vt=t, month=mo, n=int(m.sum()),
                                          on=on[m].sum(0).astype(float), off=off[m].sum(0).astype(float),
                                          b=bt[m].sum(0).astype(float), a=at[m].sum(0).astype(float), stop=stop_id,
                                          doors=TYPES[t]["doors"]))
    # a corridor is two routes; routes are paired by how heavily they load, and the pairs named in a fixed shuffle
    rank = np.argsort(np.argsort([Rt["mu"] for Rt in routes])); corr = r.permutation(R)[rank // 2]
    return dict(cells=cells, routes=routes, corr=corr, plan_trips=plan_t)


def basis(x, kn=KN):
    return np.array([np.clip((x - kn[k]) / (kn[k + 1] - kn[k]), 0, 1) for k in range(len(kn) - 1)])


def gform(x, form):
    """A miss curve's basis at load x: the piecewise-linear curve on knots, or one of the rival families."""
    k = form[0]
    if k == "spline":
        return basis(x, form[1])
    if k == "lin":                                 # a straight line above a break
        return np.maximum(x - form[1], 0.0)[None, :] / 10.0
    if k == "pow":                                 # a power of the load above a break
        return (np.maximum(x - form[2], 0.0) ** form[1])[None, :] / 10.0 ** form[1]
    if k == "log":                                 # the log of the load over a break: ln(load / break) above it, zero below
        return np.log(np.maximum(x, form[1]) / form[1])[None, :]
    if k == "log1p":                               # the log of one plus the load above a break: ln(1 + load - break), zero below
        return np.log1p(np.maximum(x - form[1], 0.0))[None, :]
    if k == "poly":                                # a polynomial of the load above a break
        d = np.maximum(x - form[2], 0.0) / 10.0
        return np.array([d ** j for j in range(1, form[1] + 1)])
    raise KeyError(form)


def loads(W, per="rdbt"):
    """Passages per door per stop on a trip, the load a miss is read against, for every cell as (in side, out side).
    rdbt: the year's mean on the route, direction, band and sensor type; rdb: the same over all sensor types;
    month: the month's own mean; side1: each side's own passages per trip and per door (the way in for the curve of
    the way in, the way out for the curve of the way out); side: twice each side's own, so that the knots sit where
    they sit on the two-side load."""
    cache = W.setdefault("_loads", {})
    if per in cache:
        return cache[per]
    cells = W["cells"]; acc = {}
    for j, c in enumerate(cells):
        c["i"] = j
        key = (c["route"], c["d"], c["band"]) + (() if per == "rdb" else (c["vt"],))
        a = acc.setdefault(key, [0, 0.0, 0.0, 0]); a[0] += c["n"]; a[1] = a[1] + c["on"]; a[2] = a[2] + c["off"]; a[3] += c["n"] * c["doors"]
    out = []
    for c in cells:
        n, o, f, nd = acc[(c["route"], c["d"], c["band"]) + (() if per == "rdb" else (c["vt"],))]
        if per == "rdbt":
            x = (o + f) / n / c["doors"]; out.append((x, x)); c["x"] = x
        elif per == "rdb":
            x = (o + f) / nd; out.append((x, x))
        elif per == "month":
            x = (c["on"] + c["off"]) / c["n"] / c["doors"]; out.append((x, x))
        elif per == "side1":
            out.append((o / n / c["doors"], f / n / c["doors"]))
        elif per == "side":
            out.append((2 * o / n / c["doors"], 2 * f / n / c["doors"]))
        else:
            raise KeyError(per)
    cache[per] = out
    return out


def intensity(W, per="rdbt"):
    loads(W, per)


def fit_miss(W, kn=KN, form=None, pool=False, pool_s=False, group="rdbt", wt="sqrt", months=None, per="rdbt", ridge=0.0,
             par="add", lean=1.0, close="mean"):
    """The miss by load on a door, one curve per sensor type for the way in and one for the way out, fitted by weighted
    least squares so that every (route, direction, band, type) group's corrected passages in equal its corrected
    passages out. par="add" reads true = recorded x (1 + curve); par="frac" reads true = recorded / (1 - curve)."""
    form = form or ("spline", np.asarray(kn, float)); xs = loads(W, per); loads(W, "rdbt"); agg = {}
    for j, c in enumerate(W["cells"]):
        if months is not None and c["month"] not in months:
            continue
        key = (c["route"], c["d"], c["band"], c["vt"]) + ((c["month"],) if group == "month" else ())
        go = gform(xs[j][0], form); gf = go if xs[j][1] is xs[j][0] else gform(xs[j][1], form)
        a = agg.get(key)
        if a is None:
            a = agg[key] = [np.zeros(len(go)), np.zeros(len(go)), 0.0, 0.0, c["vt"], 0, []]
        a[0] += go @ c["on"]; a[1] += gf @ c["off"]; a[2] += c["on"].sum(); a[3] += c["off"].sum(); a[5] += c["n"]
        if par == "frac":
            a[6].append((c["on"], go, c["off"], gf))
    C = {}
    for t in ([None] if pool else range(4)):
        rows = [v for v in agg.values() if pool or v[4] == t]
        A = np.array([v[0] for v in rows]); Bf = np.array([v[1] for v in rows]); K = A.shape[1]
        on = np.array([v[2] for v in rows]); off = np.array([v[3] for v in rows]); n = np.array([v[5] for v in rows], float)
        ww = {"sqrt": 1 / np.sqrt(on + off), "inv": 1 / (on + off), "none": np.ones(len(on)), "pertrip": 1 / n,
              "sqrtn": 1 / np.sqrt(n)}[wt]
        if par == "add":
            y = -(on - off); X = (A - Bf) if pool_s else np.hstack([A, -Bf])
            Xw = X * ww[:, None]; yw = y * ww
            if ridge:
                Xw = np.vstack([Xw, ridge * np.eye(X.shape[1])]); yw = np.r_[yw, np.zeros(X.shape[1])]
            co = np.linalg.lstsq(Xw, yw, rcond=None)[0]
            C[t] = (co, co) if pool_s else (co[:K], co[K:])
        else:                                      # Gauss-Newton on the same closing condition
            co = np.zeros(2 * K)
            for _ in range(40):
                res = np.empty(len(rows)); J = np.empty((len(rows), 2 * K))
                for i_, v in enumerate(rows):
                    ro = fo = 0.0; jo = np.zeros(K); jf = np.zeros(K)
                    for on_, go, off_, gf in v[6]:
                        do = np.maximum(1 - co[:K] @ go, 0.2); df = np.maximum(1 - co[K:] @ gf, 0.2)
                        ro += (on_ / do).sum(); fo += (off_ / df).sum(); jo += go @ (on_ / do ** 2); jf += gf @ (off_ / df ** 2)
                    res[i_] = ro - fo; J[i_, :K] = jo; J[i_, K:] = -jf
                step = np.linalg.lstsq(J * ww[:, None], -res * ww, rcond=None)[0]; co = co + 0.7 * step
                if np.abs(step).max() < 1e-7:
                    break
            C[t] = (co[:K], co[K:])
    if lean != 1.0:                            # the fitted curves leaned up or down together
        C = {t: (lean * co[0], lean * co[1]) for t, co in C.items()}
    return dict(C=C, form=form, pool=pool, per=per, par=par, xs=xs, close=close)


def miss_curves(F, x=1.0):
    """The fitted miss at load x as a per cent of true passages, signed (a negative value is an over-count), for every
    fitted curve: sensor type A to D, the way in then the way out. With true = recorded x (1 + c) it is c / (1 + c);
    with true = recorded / (1 - c) it is c."""
    g = gform(np.array([x]), F["form"])[:, 0]; out = []
    for co in F["C"].values():
        for s in (0, 1):
            v = float(co[s] @ g); out.append(100 * (v if F["par"] == "frac" else 1 - 1 / (1 + v)))
    return out


def miss_at(F, x=1.0):
    """The largest fitted miss at load x in absolute value (per cent of true passages) over the fitted curves."""
    return max(abs(v) for v in miss_curves(F, x))


def xref(W):
    acc = {}
    for c in W["cells"]:
        a = acc.setdefault((c["route"], c["d"], c["band"], c["vt"]), [0, 0.0, 0.0]); a[0] += c["n"]; a[1] = a[1] + c["on"]; a[2] = a[2] + c["off"]
    ref = {}
    for (r_, d, b, t), (n, o, f) in acc.items():
        ref[(r_, d, b, t)] = (o / n, f / n)
        if t == 3 and n >= 200:
            ref[(r_, d, b)] = (o / n, f / n)
    return ref


def sides(c, how, F=None, ref=None):
    """A cell's passages in and out after a route's corrections and before the two sides are set equal."""
    on, off = c["on"], c["off"]
    if how == "truth":
        return c["b"], c["a"]
    if how in ("raw", "to_mean", "to_max"):
        return on, off
    if how == "vendor":                        # the filed bench tolerance laid flat as one multiplication
        return on * (1 + SPEC_TOL), off * (1 + SPEC_TOL)
    if how == "crowd_flat":                    # busy doors raised by a flat tenth
        m = c["x"] > 5.0; return on * np.where(m, 1.10, 1.0), off * np.where(m, 1.10, 1.0)
    if how == "golden":
        co = F["C"][None if F["pool"] else c["vt"]]; xo, xf = F["xs"][c["i"]]
        go = co[0] @ gform(xo, F["form"]); gf = co[1] @ gform(xf, F["form"])
        if F["par"] == "frac":
            return on / np.maximum(1 - go, 0.2), off / np.maximum(1 - gf, 0.2)
        return on * (1 + go), off * (1 + gf)
    if how == "xtype_bal":                     # every sensor type scaled stop by stop to the newest type
        k = ref.get((c["route"], c["d"], c["band"]))
        if k is None:
            return on, off
        mine = ref[(c["route"], c["d"], c["band"], c["vt"])]
        so = np.where(mine[0] > 0, k[0] / np.maximum(mine[0], 1e-9), 1.0); sf = np.where(mine[1] > 0, k[1] / np.maximum(mine[1], 1e-9), 1.0)
        return on * so, off * sf
    raise KeyError(how)


def corrected(c, how, F=None, ref=None):
    """The same after the route's closing step: nothing (as recorded, the specification), the larger side, or the
    mean of the two sides (every other route, the golden included)."""
    o, f = sides(c, how, F, ref); close = F["close"] if how == "golden" else "mean"
    if how in ("truth", "raw", "vendor") or close == "in":
        return o, f
    s = max(o.sum(), f.sum()) if how == "to_max" or close == "max" else (o.sum() + f.sum()) / 2
    return o * s / max(o.sum(), 1), f * s / max(f.sum(), 1)


def boardings(W, how, **kw):
    """Boardings by corridor and band (thousands a year)."""
    out = np.zeros((R, B))
    for c in W["cells"]:
        o, f = corrected(c, how, **kw); out[W["corr"][c["route"]], c["band"]] += o.sum()
    return out / 1e3


def counter_stats(W, how, **kw):
    """Two statistics of the counter rows themselves, for any way of restoring the counts, and the boardings it gives.
    closing gap: over the trip groups (route, direction, band, sensor type, month), the sum of |passages in - passages
        out| after the corrections and before the two sides are set equal, per 100 corrected passages (in plus out).
    type disagreement: for each older sensor type (A, B, C) and band, over the (route, direction, month) groups in
        which both that type and type D ran, the sum of the type's restored boardings per trip over the sum of type
        D's restored boardings per trip; the statistic is the largest distance of those twelve ratios from 1, per 100.
    No file holds the true boardings; both are identities the restored counts have to meet."""
    out = np.zeros((R, B)); num = den = 0.0; acc = {}
    for c in W["cells"]:
        o, f = sides(c, how, **kw); num += abs(o.sum() - f.sum()); den += o.sum() + f.sum()
        s = corrected(c, how, **kw)[0].sum(); out[W["corr"][c["route"]], c["band"]] += s
        acc.setdefault((c["route"], c["d"], c["month"], c["band"]), {})[c["vt"]] = s / c["n"]
    tab = np.zeros((3, B))
    for t in range(3):
        for b in range(B):
            pairs = [(v[t], v[3]) for k, v in acc.items() if k[3] == b and t in v and 3 in v]
            tab[t, b] = sum(p[0] for p in pairs) / sum(p[1] for p in pairs)
    return dict(B=out / 1e3, gap=100 * num / den, tab=tab, dev=100 * float(np.abs(tab - 1).max()))


GAP_MAX, DEV_MAX, QUIET_MAX = 1.25, 5.0, 1.0   # the admission test of a counter rebuild (see counter_table)
_K = lambda *a: np.array(a, float)
REB_B = [("base", {}),
         # the fit's conventions
         ("rows unscaled", dict(wt="none")), ("rows scaled by one over passages", dict(wt="inv")), ("rows scaled by one over trips", dict(wt="pertrip")),
         ("rows scaled by one over root trips", dict(wt="sqrtn")), ("month groups", dict(group="month")),
         ("month groups, rows scaled by one over trips", dict(group="month", wt="pertrip")), ("load by month", dict(per="month")),
         ("load by month, month groups", dict(per="month", group="month")),
         ("load by month, month groups, rows scaled by one over trips", dict(per="month", group="month", wt="pertrip")),
         ("load over all sensor types", dict(per="rdb")), ("load each side's own", dict(per="side1")),
         ("load twice each side's own", dict(per="side")),
         ("first half year", dict(months=range(0, 6))), ("second half year", dict(months=range(6, 12))), ("light ridge", dict(ridge=0.5)),
         ("miss as a share of true passages", dict(par="frac")), ("miss as a share, load by month", dict(par="frac", per="month")),
         # a leaning: every fitted curve scaled together
         ("curves leaned to 0.90", dict(lean=0.90)), ("curves leaned to 0.93", dict(lean=0.93)), ("curves leaned to 0.95", dict(lean=0.95)),
         ("curves leaned to 0.98", dict(lean=0.98)), ("curves leaned to 1.02", dict(lean=1.02)), ("curves leaned to 1.05", dict(lean=1.05)),
         ("curves leaned to 1.07", dict(lean=1.07)), ("curves leaned to 1.10", dict(lean=1.10)),
         # the closing step after the curve
         ("corrected way in, no closing", dict(close="in")), ("closed on the larger corrected side", dict(close="max")),
         # a more pooled curve
         ("sensor types pooled", dict(pool=True)), ("in and out pooled", dict(pool_s=True)),
         # the knots: where the curve starts, how fine it is, where it ends
         ("knots 2,5,9,14,24", dict(kn=_K(2, 5, 9, 14, 24))), ("knots 1.5,3,5,8,12,24", dict(kn=_K(1.5, 3, 5, 8, 12, 24))),
         ("knots 2.5,4.5,7.5,11,16,24", dict(kn=_K(2.5, 4.5, 7.5, 11, 16, 24))), ("knots 2,3.5,5.5,8,11,15,24", dict(kn=_K(2, 3.5, 5.5, 8, 11, 15, 24))),
         ("knots 1,2,4,7,11,16,24", dict(kn=_K(1, 2, 4, 7, 11, 16, 24))), ("knots 0.5,1,2,4,7,11,16,24", dict(kn=_K(0.5, 1, 2, 4, 7, 11, 16, 24))),
         ("knots 0,1,2,4,7,11,16,24", dict(kn=_K(0, 1, 2, 4, 7, 11, 16, 24))), ("knots 0,2,4,7,11,16,24", dict(kn=_K(0, 2, 4, 7, 11, 16, 24))),
         ("knots 3,5,8,12,17,24", dict(kn=_K(3, 5, 8, 12, 17, 24))), ("knots 3,6,10,15,24", dict(kn=_K(3, 6, 10, 15, 24))),
         ("knots 2,4,7,11,16,24,40", dict(kn=_K(2, 4, 7, 11, 16, 24, 40))), ("knots 2,4,7,11,16", dict(kn=_K(2, 4, 7, 11, 16))),
         ("knots every 2 from 2 to 24", dict(kn=np.arange(2.0, 25.0, 2.0))), ("knots 1,3,5,8,12,17,24", dict(kn=_K(1, 3, 5, 8, 12, 17, 24))),
         # another family of curve
         ("quadratic above 2", dict(form=("poly", 2, 2.0))), ("cubic above 2", dict(form=("poly", 3, 2.0))), ("cubic above 1", dict(form=("poly", 3, 1.0))),
         ("quartic above 0", dict(form=("poly", 4, 0.0))),
         ("linear above 0", dict(form=("lin", 0.0))), ("linear above 1", dict(form=("lin", 1.0))), ("linear above 2", dict(form=("lin", 2.0))),
         ("linear above 3", dict(form=("lin", 3.0))), ("power 0.8 above 1", dict(form=("pow", 0.8, 1.0))),
         ("power 0.65 above 1", dict(form=("pow", 0.65, 1.0))), ("square root above 1", dict(form=("pow", 0.5, 1.0))),
         ("square root above 3", dict(form=("pow", 0.5, 3.0))), ("power 0.25 above 3", dict(form=("pow", 0.25, 3.0))),
         ("power 0.25 above 5", dict(form=("pow", 0.25, 5.0))),
         ("log above 1", dict(form=("log", 1.0))), ("log above 2", dict(form=("log", 2.0))), ("log above 3", dict(form=("log", 3.0))),
         ("log above 4", dict(form=("log", 4.0))), ("log above 5", dict(form=("log", 5.0))),
         ("log of one plus the load above 3", dict(form=("log1p", 3.0))), ("log of one plus the load above 5", dict(form=("log1p", 5.0))),
         # the one-parameter families as a share of true passages on the month's load, rows scaled by one over trips
         ("linear above 1, as a share, by month", dict(form=("lin", 1.0), par="frac", per="month", group="month", wt="pertrip")),
         ("square root above 1, as a share, by month", dict(form=("pow", 0.5, 1.0), par="frac", per="month", group="month", wt="pertrip")),
         ("log above 1, as a share, by month", dict(form=("log", 1.0), par="frac", per="month", group="month", wt="pertrip")),
         ("log above 3, as a share, by month", dict(form=("log", 3.0), par="frac", per="month", group="month", wt="pertrip")),
         ("log above 5, as a share, by month", dict(form=("log", 5.0), par="frac", per="month", group="month", wt="pertrip"))]


def _num(x):
    return ("%g" % x)


def defn_b(kw):
    """A counter rebuild in one line, from the same switches fit_miss takes: the base fit in full, any other rebuild
    as what it changes."""
    form = kw.get("form") or ("spline", KN); k = form[0]
    if k == "spline":
        curve = "piecewise-linear in the load on the knots %s, zero below the first and flat above the last" % ", ".join(_num(x) for x in form[1])
    elif k == "lin":
        curve = "c x (load - %s) above a load of %s, zero below" % (_num(form[1]), _num(form[1]))
    elif k == "pow":
        curve = "c x (load - %s)^%s above a load of %s, zero below" % (_num(form[2]), _num(form[1]), _num(form[2]))
    elif k == "log":
        curve = "c x ln(load / %s) above a load of %s, zero below" % (_num(form[1]), _num(form[1]))
    elif k == "log1p":
        curve = "c x ln(1 + load - %s) above a load of %s, zero below" % (_num(form[1]), _num(form[1]))
    else:
        curve = "a polynomial of degree %d in (load - %s) with no constant above a load of %s, zero below" % (form[1], _num(form[2]), _num(form[2]))
    load = {"rdbt": "the stop's recorded passages in plus out per trip and per door over the year, on the route, direction, band and sensor type",
            "rdb": "the same load taken over all sensor types on the route, direction and band",
            "month": "the same load taken in the month's own trips",
            "side1": "each side's own recorded passages per trip and per door (the way in for its curve, the way out for its curve)",
            "side": "twice each side's own recorded passages per trip and per door (so a knot sits where it sits on the two-side load)"}[kw.get("per", "rdbt")]
    rows = {"sqrt": "each group's row scaled by one over the root of its recorded passages (squared residuals weighted by one over passages)",
            "inv": "each group's row scaled by one over its recorded passages (squared residuals weighted by one over passages squared)",
            "none": "rows unscaled (every group's squared residual counts the same)",
            "pertrip": "each group's row scaled by one over its trips", "sqrtn": "each group's row scaled by one over the root of its trips"}[kw.get("wt", "sqrt")]
    if not kw:
        return ("the miss curve c(load), one per sensor type and side, %s; load = %s; true passages = recorded x (1 + c); fitted by least squares so "
                "that corrected passages in equal corrected passages out in every year group (route, direction, band, sensor type), %s; then the "
                "two corrected sides of each trip group set to their mean" % (curve, load, rows))
    ch = []
    if "form" in kw or "kn" in kw:
        ch.append("curve " + (curve if "form" in kw else "piecewise-linear on the knots %s, zero below the first and flat above the last" % ", ".join(_num(x) for x in kw["kn"])))
    if "per" in kw:
        ch.append("load = " + load)
    if "par" in kw:
        ch.append("true passages = recorded / (1 - c), the curve a share of true passages")
    if kw.get("group") == "month":
        ch.append("the balance closed in every month group (route, direction, band, sensor type, month)")
    if "wt" in kw:
        ch.append(rows)
    if "months" in kw:
        ch.append("fitted on months %d to %d only" % (min(kw["months"]) + 1, max(kw["months"]) + 1))
    if "ridge" in kw:
        ch.append("a ridge of %s on every coefficient" % _num(kw["ridge"]))
    if "lean" in kw:
        ch.append("every fitted curve multiplied by %s" % _num(kw["lean"]))
    if kw.get("close") == "in":
        ch.append("the corrected way in kept as it is, the two sides not set equal")
    if kw.get("close") == "max":
        ch.append("the two corrected sides of each trip group set to the larger")
    if kw.get("pool"):
        ch.append("one pair of curves for all four sensor types")
    if kw.get("pool_s"):
        ch.append("one curve for the way in and the way out, per sensor type")
    return "the base fit with: " + "; ".join(ch)


def counter_table(W):
    """Every rebuild of the counter fit with its one-line definition and the test that admits or refuses it. A rebuild
    is inside the battery when its closing gap is no more than GAP_MAX times the base fit's, no older sensor type sits
    more than DEV_MAX per cent off type D in any band, and no fitted curve is further than QUIET_MAX per cent of true
    passages from zero at a load of one passage per door, in either direction (the filed bench test counted
    single-file passages within 1 per cent)."""
    T = []
    for nm, kw in REB_B:
        F = fit_miss(W, **kw); s = counter_stats(W, "golden", F=F)
        T.append(dict(name=nm, kw=kw, defn=defn_b(kw), F=F, B=s["B"], gap=s["gap"], dev=s["dev"], tab=s["tab"], quiet=miss_at(F),
                      quiet8=miss_curves(F)))
    for t in T:
        t["ratio"] = t["gap"] / T[0]["gap"]
        t["admitted"] = bool(t["ratio"] <= GAP_MAX and t["dev"] <= DEV_MAX and t["quiet"] <= QUIET_MAX)
        t["why"] = "; ".join(w for w, bad in (("closing gap %.2f times the base's" % t["ratio"], t["ratio"] > GAP_MAX),
                                              ("type disagreement %.1f per 100" % t["dev"], t["dev"] > DEV_MAX),
                                              ("%.2f per cent of true passages off zero at one passage per door" % t["quiet"], t["quiet"] > QUIET_MAX)) if bad)
    assert T[0]["admitted"]
    return T


# --------------------------------------------------------------------------------------------- inspection world
D0, S1, S0, LAM = 0.22, 0.17, 0.09, 0.13
PC_JOIN = (0.5, 2.0)                   # hours into a sweep at which a plain-clothes pair joins it
PC_GAP = (0.15, 0.35)                  # hours between a plain-clothes pair's boardings (a uniformed team's: 0.2 to 0.45)


def deployment(seed, crowd):
    """Where and how the teams work: a corridor's own practice (sweep length, stops ridden, covert pairs)."""
    r = np.random.default_rng(seed + 7)
    crank = np.argsort(np.argsort(crowd)) / (R - 1.0)            # 0 the quietest corridor, 1 the most crowded
    trunk = np.clip(0.75 * crank + 0.25 * r.uniform(0, 1, R), 0, 1)  # how heavily the corridor is swept
    covert = np.clip(0.75 - 0.35 * trunk + r.normal(0, 0.04, R), 0.30, 0.85)   # share of sweeps a covert pair joins
    return dict(trunk=trunk, crank=crank, covert=covert, d0=D0 + r.normal(0, 0.008, R),
                cb=np.array([-0.28, 0.0, 0.10, 0.45]) + r.normal(0, 0.04, B), dev=r.normal(0, 0.04, (R, B)))


def p_natural(a, dep):
    return 1 / (1 + np.exp(-(a[:, None] + dep["cb"][None, :] + dep["dev"])))


def inspection_rows(seed, p0, dep, scale=9.0, with_sweep=False):
    """One row per team, vehicle and stop over three years of sweeps: corridor, band, uniformed, stop order, hours
    into the sweep, riders checked, riders with no valid fare (and the mean the world drew them from, kept out of
    every estimator). A sweep is opened by a uniformed team; on a share of sweeps a plain-clothes pair is sent out
    to join it once it has been running for half an hour to two hours."""
    r = np.random.default_rng(seed + 11)
    trunk = dep["trunk"]
    nsw = (r.uniform(70, 130, R) * (0.6 + 0.9 * trunk) * scale).astype(int)
    out = []; sweep = []
    for i in range(R):
        ns = int(nsw[i])
        dur = np.clip(r.gamma(4, (0.5 + 1.3 * trunk[i]) / 4 * 2.4, ns), 0.5, 6.5)
        bstart = r.choice(B, ns, p=[0.22, 0.50, 0.23, 0.05] if trunk[i] < 0.5 else [0.20, 0.38, 0.30, 0.12])
        cov = r.random(ns) < dep["covert"][i]
        for u in (1, 0):
            idx = np.arange(ns) if u else np.flatnonzero(cov)
            t0 = np.zeros(len(idx)) if u else r.uniform(PC_JOIN[0], PC_JOIN[1], len(idx))
            gaps = r.uniform(0.2, 0.45, (len(idx), 36)) if u else r.uniform(PC_GAP[0], PC_GAP[1], (len(idx), 36)); t = t0[:, None] + np.cumsum(gaps, 1) - gaps
            ok = t < dur[idx][:, None]
            sh = t[ok]; sw = np.repeat(idx, ok.sum(1)); bs = bstart[sw]
            sb = np.minimum(B - 1, bs + ((sh > 3.0) & (bs < 2)))
            K = 1 + r.poisson((0.3 + 3.2 * trunk[i]) * (1.0 if u else 0.5), len(sh))
            fr = np.exp(r.normal(-0.02, 0.20, len(sh)))          # the vehicle's own riders
            rep = np.repeat(np.arange(len(sh)), K); k = np.arange(K.sum()) - np.repeat(np.cumsum(K) - K, K)
            n = np.maximum(1, r.poisson((22 - 9 * trunk[i]) * 0.75 ** k))
            h = sh[rep]; b = sb[rep]
            pr = np.minimum(0.95, p0[i, b] * fr[rep] * (1 - dep["d0"][i] * u) * np.exp(-(S1 if u else S0) * k) * np.exp(-LAM * h))
            out.append(np.column_stack([np.full(len(k), i), b, np.full(len(k), u), k, h, n, r.binomial(n, pr), pr * n]))
            sweep.append(i * 100000 + sw[rep])
    rows = np.vstack(out).astype(float)
    return (rows, np.concatenate(sweep)) if with_sweep else rows


def glm(X, y, n, link="log", it=40, tol_eta=None):
    """Iteratively reweighted least squares: Poisson with the log link (riders checked as the exposure) or binomial
    with the logit. tol_eta, where given, also stops on the fitted predictor (a design with an aliased column has
    coefficients that never settle though its fit does)."""
    b = np.zeros(X.shape[1]); p = y.sum() / n.sum(); b[0] = np.log(p) if link == "log" else np.log(p / (1 - p))
    for _ in range(it):
        eta = X @ b
        if link == "log":
            mu = n * np.exp(np.clip(eta, -12, 2)); Wt = mu
        else:
            pr = 1 / (1 + np.exp(-eta)); mu = n * pr; Wt = n * pr * (1 - pr)
        z = eta + (y - mu) / np.maximum(Wt, 1e-9)
        nb = np.linalg.solve(X.T @ (X * Wt[:, None]) + 1e-8 * np.eye(X.shape[1]), X.T @ (Wt * z))
        done = np.abs(nb - b).max() < 1e-9 or (tol_eta is not None and np.abs(X @ nb - eta).max() < tol_eta); b = nb
        if done:
            break
    return b


def design(D, v, terms):
    i = D[:, 0].astype(int); b = D[:, 1].astype(int); u = D[:, 2]; k = D[:, 3]; h = D[:, 4]
    if "add" in v or "inter" in v:                # corridor and band as separate effects (and the evening band by corridor)
        cols = [np.ones(len(D))] + [(i == j).astype(float) for j in range(1, R)] + [(b == j).astype(float) for j in range(1, B)]
        if "inter" in v:
            cols += [((i == j) & (b == 3)).astype(float) for j in range(1, R)]
    else:                                         # one level per corridor and band
        cols = [np.ones(len(D))] + [((i == j // B) & (b == j % B)).astype(float) for j in range(1, R * B)]
    hh = np.minimum(h, 5.0) if "cap5" in v else (np.minimum(h, 3.0) if "cap3" in v else h); extra = []
    if "u" in terms:
        extra.append(u)
    if "k" in terms:
        extra += [(k == 1).astype(float), (k == 2).astype(float), (k >= 3).astype(float), (k >= 3) * (k - 3.0)] if "kcat" in v else [k]
    if "uk" in terms:
        extra.append(u * k)
    if "h" in terms and ("Lg" in v or "Sq" in v):  # the hours effect on another scale
        extra.append(np.log1p(hh) if "Lg" in v else np.sqrt(hh))
    elif "h" in terms and ("Hcat" in v or "Dcat" in v):
        # hours as categories: with minute 0 its own level (the reading's), or whole hours from 0 (Hcatw)
        cuts = [(1.0, 2.0), (2.0, 3.0), (3.0, 4.0), (4.0, 99.0)]
        extra += [((hh >= a) & (hh < z)).astype(float) for a, z in ([] if "Hcatw" in v else [(1e-9, 1.0)]) + cuts]
        if "Dcat" in v:                           # the dress gap free in each whole hour after the second (the first hour plain clothes ride is the gap's own)
            extra += [u * ((hh >= a) & (hh < z)) for a, z in cuts[1:]]
    elif "h" in terms:
        extra.append(hh)
        if "Dq" in v:                             # a curve in the hours for each dress: a quadratic, its slope and its bend free by dress
            extra += [hh * hh, u * hh, u * hh * hh]
        if "Dsp" in v:                            # a spline in the hours bending at 1, 2 and 4, its bends free by dress after the first hour
            extra += [np.maximum(hh - z, 0.0) for z in (1.0, 2.0, 4.0)] + [u * np.maximum(hh - z, 0.0) for z in (1.0, 2.0, 4.0)]
        if "Dcub" in v:                           # a cubic in the hours for each dress
            extra += [hh * hh, hh ** 3, u * hh, u * hh * hh, u * hh ** 3]
        if "Dpw" in v:                            # a line in the hours bending at 2 and 4, its slope and both bends free by dress
            extra += [np.maximum(hh - 2.0, 0.0), np.maximum(hh - 4.0, 0.0), u * hh, u * np.maximum(hh - 2.0, 0.0), u * np.maximum(hh - 4.0, 0.0)]
        if "hq" in v:
            extra.append(hh * hh)
        if "hpw" in v:                           # the hours effect free to bend at 1, 2 and 4 hours
            extra += [np.maximum(hh - z, 0.0) for z in (1.0, 2.0, 4.0)]
    if "uh" in v:
        extra.append(u * hh)
    # a condition's effect left free to differ by corridor (pooled against per group)
    if "corr_dress" in v:
        extra += [((i == j) * u).astype(float) for j in range(1, R)]
    if "corr_hours" in v or "dress_hours" in v:
        extra += [((i == j) * hh).astype(float) for j in range(1, R)]
    if "corr_stop" in v:
        extra += [((i == j) * k).astype(float) for j in range(1, R)]
    if "band_cond" in v:                          # every condition's effect left free to differ by band
        extra += [((b == j) * z).astype(float) for j in range(1, B) for z in (u, k, hh)]
    # free(<effects>@<classification>): condition effects (d dress, s stop order, x dress by stop order, h hours) left
    # free to differ over a classification of the check rows; group 0 keeps the fit's effect
    eff = {"d": u, "s": k, "x": u * k, "h": hh}
    for effs, g in FREE.findall(v):
        grp, ng = free_groups(i, b, g)
        extra += [((grp == j) * eff[e]).astype(float) for j in range(1, ng) for e in effs]
    return np.column_stack(cols + extra), len(cols)


FREE = re.compile(r"free\(([dsxh]+)@(\w+)\)")
PEAK = (0, 2)                                    # the two peak time bands (am, pm); midday and evening are off-peak


def free_groups(i, b, g):
    """(group per row, number of groups) for a classification a condition effect is freed over: corr the eight
    corridors; band the four time bands; cell every corridor and time band; peak every corridor by peak or off-peak;
    pk a corridor's peak bands (the off-peak rows of every corridor stay together); cN corridor N against the rest;
    cNpeak corridor N by peak or off-peak against the rest."""
    pk = np.isin(b, PEAK)
    if g == "corr":
        return i, R
    if g == "band":
        return b, B
    if g == "cell":
        return i * B + b, R * B
    if g == "peak":
        return i * 2 + pk, 2 * R
    if g == "pk":
        return np.where(pk, 1 + i, 0), R + 1
    m = re.fullmatch(r"c(\d)(peak)?", g); own = i == int(m.group(1))
    return (np.where(own, 1 + pk, 0), 3) if m.group(2) else (own.astype(int), 2)


def fit_cond(D, v="base", terms=("u", "k", "uk", "h")):
    """The share fit of one rebuild on the check rows: (design, number of level columns, link, coefficients)."""
    X, nc = design(D, v, terms); link = "logit" if "logit" in v else "log"; tol = 1e-10 if FREE.search(v) else None
    if "first5" in v:
        m = D[:, 4] <= 5.0; bta = glm(X[m], D[m, 6], D[m, 5], link, tol_eta=tol)
    else:
        bta = glm(X, D[:, 6], D[:, 5], link, tol_eta=tol)
    return X, nc, link, bta


def at_rows(at=(0.0, 0.0, 0.0)):
    """One check row per corridor and time band at a recording condition (team dress, stop order, hours into the sweep)."""
    S = np.zeros((R * B, 8)); S[:, 0] = np.repeat(np.arange(R), B); S[:, 1] = np.tile(np.arange(B), R)
    S[:, 2], S[:, 3], S[:, 4] = at; S[:, 5] = 1.0
    return S


def model(D, v="base", terms=("u", "k", "uk", "h"), ref=True, at=(0.0, 0.0, 0.0)):
    """(rate by corridor and band, fitted mean per row). ref=True reads the fit at one recording condition, `at`
    (team dress 1 uniformed or 0 plain clothes, stop order after the team boards, hours into the sweep); the default
    is no inspector about: plain clothes, the first stop, the start of the sweep. ref=False leaves each corridor at
    its own mix of conditions."""
    X, nc, link, bta = fit_cond(D, v, terms)
    inv = (lambda e: np.exp(e)) if link == "log" else (lambda e: 1 / (1 + np.exp(-e)))
    if ref:
        return inv(design(at_rows(at), v, terms)[0] @ bta).reshape(R, B), inv(X @ bta) * D[:, 5]
    rate = np.zeros((R, B)); cellwise = not ("add" in v or "inter" in v)
    for i in range(R):
        m = D[:, 0] == i; xm = (X[m][:, nc:] * D[m][:, 5:6]).sum(0) / D[m][:, 5].sum()
        for b in range(B):
            x = np.zeros(X.shape[1]); x[0] = 1
            if cellwise:
                if i * B + b > 0:
                    x[i * B + b] = 1
            else:
                if i > 0:
                    x[i] = 1
                if b > 0:
                    x[R - 1 + b] = 1
                if "inter" in v and i > 0 and b == 3:
                    x[R + B - 2 + i] = 1
            x[nc:] = xm
            rate[i, b] = inv(x @ bta)
    return rate, inv(X @ bta) * D[:, 5]


def cells(D, mask):
    n = np.zeros((R, B)); f = np.zeros((R, B))
    np.add.at(n, (D[mask, 0].astype(int), D[mask, 1].astype(int)), D[mask, 5]); np.add.at(f, (D[mask, 0].astype(int), D[mask, 1].astype(int)), D[mask, 6])
    return n, f


def strat(D, mask, minn=40):
    """Recorded rate by corridor and band on the rows kept; a thin cell takes the corridor's rate times the band's
    pooled relativity. Returns (rate, rows kept per corridor)."""
    n, f = cells(D, mask); band = f.sum(0) / np.maximum(n.sum(0), 1); pool = f.sum() / n.sum(); out = np.zeros((R, B))
    for i in range(R):
        ri = f[i].sum() / max(n[i].sum(), 1)
        out[i] = np.where(n[i] >= minn, f[i] / np.maximum(n[i], 1), ri * band / pool)
    return out, n.sum(1)


def e_routes(D):
    """Every way the no-fare rate is read from the check rows: {route: rate by corridor and band}."""
    allm = np.ones(len(D), bool); o = {}
    pool = D[:, 6].sum() / D[:, 5].sum()
    n = np.bincount(D[:, 0].astype(int), D[:, 5], R); f = np.bincount(D[:, 0].astype(int), D[:, 6], R)
    o["raw"] = np.repeat((f / n)[:, None], B, 1)
    o["stratified"] = strat(D, allm)[0]
    o["standard_reg"] = model(D, "base", ref=False)[0]
    k0 = D[:, 3] == 0; pl = D[:, 2] == 0; early = D[:, 4] < 1.0; cleanest = pl & k0 & (D[:, 4] < 2.0)

    def ratio(mask):
        # the kept rows' no-fare count over what the same corridors and bands record on all their rows
        return D[mask, 6].sum() / (o["stratified"][D[mask, 0].astype(int), D[mask, 1].astype(int)] * D[mask, 5]).sum()

    def cut(mask, minn=150):
        s, nn = strat(D, mask)
        return np.where((nn >= minn)[:, None], s, o["stratified"] * ratio(mask))
    o["cut_first_stop"] = strat(D, k0)[0]
    o["cut_plain"] = cut(pl)
    o["cut_clean_cell"] = cut(cleanest)          # the cleanest cell the log holds: plain clothes, first stop, under two hours
    o["pooled_clean_ratio"] = o["stratified"] * ratio(cleanest)
    o["cut_early_first"] = cut(k0 & early)       # first stop in a sweep's first hour (uniformed teams and the pairs that join early)
    o["cut_plain_earliest"] = cut(pl & k0 & (D[:, 4] < PC_JOIN[0] + 0.5))   # the earliest plain-clothes checks: first stop, their first half hour
    o["k_only"] = model(D, "base", terms=("k",))[0]
    o["uniform_only"] = model(D, "base", terms=("u",))[0]
    o["hours_only"] = model(D, "base", terms=("h",))[0]
    rk, ru, rh = ratio(k0), ratio(pl), ratio(early)
    o["marginal_ratios"] = o["stratified"] * rk * ru * rh
    # the joint fit's network-wide factor laid flat on every corridor's recorded rate
    eg = model(D, "base")[0]
    o["network_factor"] = o["stratified"] * (eg[D[:, 0].astype(int), D[:, 1].astype(int)] * D[:, 5]).sum() / D[:, 6].sum()
    # the same joint fit read at another recording condition than no inspector about
    o["read_uniformed"] = model(D, "base", at=(1.0, 0.0, 0.0))[0]    # a uniformed team, the first stop, the start of the sweep
    o["read_hour_one"] = model(D, "base", at=(0.0, 0.0, 1.0))[0]     # plain clothes, the first stop, one hour into the sweep
    return o


# every rebuild of the condition fit: (label, design switches, condition terms)
_T = ("u", "k", "uk", "h")
REB_E = [("base", "base", _T),
         # a more pooled model
         ("corridor and band as separate effects", "add", _T), ("separate effects, evening by corridor", "inter", _T),
         ("no dress by stop order term", "base", ("u", "k", "h")), ("hours capped at 3", "cap3", _T), ("hours capped at 5", "cap5", _T),
         ("separate effects, stop order by step", "add_kcat", _T),
         # a freer model across the network
         ("stop order by step", "kcat", _T), ("dress by hours", "uh", _T), ("stop order by step, dress by hours", "kcat_uh", _T),
         ("hours squared", "hq", _T), ("hours bending at 1, 2 and 4", "hpw", _T),
         # the hours effect in another form, and free by dress (each read at hour 0)
         ("hours squared and dress by hours", "hq_uh", _T), ("a quadratic in the hours for each dress", "Dq", _T),
         ("hours bending at 1, 2 and 4, the bends free by dress", "Dsp", _T),
         ("a cubic in the hours for each dress", "Dcub", _T), ("hours bending at 2 and 4, the slope and the bends free by dress", "Dpw", _T),
         ("hour categories, the start of a sweep its own", "Hcat", _T), ("whole-hour categories", "Hcatw", _T),
         ("hour categories, the start of a sweep its own, the dress gap free by hour", "Dcat", _T),
         ("whole-hour categories, the dress gap free by hour", "Dcat_Hcatw", _T),
         ("hours as log(1 + h)", "Lg", _T), ("hours as log(1 + h), dress by hours", "Lg_uh", _T),
         ("hours as their square root", "Sq", _T),
         # an effect free by corridor or by time band
         ("dress effect by corridor", "free(d@corr)", _T), ("hours effect by corridor", "free(h@corr)", _T),
         ("stop order effect by corridor", "free(s@corr)", _T), ("dress and hours effects by corridor", "free(dh@corr)", _T),
         ("all three effects by corridor", "free(dsh@corr)", _T), ("all three effects by band", "free(dsh@band)", _T),
         ("all four effects by corridor", "free(dsxh@corr)", _T), ("all four effects by band", "free(dsxh@band)", _T),
         ("all four effects by corridor and by band", "free(dsxh@corr)free(dsxh@band)", _T),
         # an effect split inside a corridor by part of the day
         ("all four effects by corridor and time band", "free(dsxh@cell)", _T),
         ("all four effects by corridor, peak and off-peak", "free(dsxh@peak)", _T),
         ("dress and hours effects by corridor and time band", "free(dh@cell)", _T),
         ("dress and hours effects by corridor, peak and off-peak", "free(dh@peak)", _T),
         ("dress effect by corridor and time band", "free(d@cell)", _T), ("hours effect by corridor and time band", "free(h@cell)", _T),
         ("dress effect by corridor, peak and off-peak", "free(d@peak)", _T), ("hours effect by corridor, peak and off-peak", "free(h@peak)", _T),
         ("dress effect by corridor, hours effect by corridor and time band", "free(d@corr)free(h@cell)", _T),
         # a part of a classification: the peak bands without the corridor's own effect, one corridor at a time (below)
         ("hours effect by corridor in the peak", "free(h@pk)", _T),
         ("dress effect by corridor, hours effect by corridor in the peak", "free(d@corr)free(h@pk)", _T),
         ("dress effect by corridor, hours effect by corridor, peak and off-peak", "free(d@corr)free(h@peak)", _T),
         ("all four effects by corridor, hours also by peak and off-peak", "free(dsx@corr)free(h@peak)", _T),
         # a leaning: the four fitted condition effects scaled together, the corridor and band levels refitted
         ("condition effects leaned to 0.95", "lean:0.95", _T), ("condition effects leaned to 0.97", "lean:0.97", _T),
         ("condition effects leaned to 0.98", "lean:0.98", _T), ("condition effects leaned to 0.99", "lean:0.99", _T),
         ("condition effects leaned to 1.01", "lean:1.01", _T), ("condition effects leaned to 1.02", "lean:1.02", _T),
         ("condition effects leaned to 1.03", "lean:1.03", _T), ("condition effects leaned to 1.05", "lean:1.05", _T),
         # another link, another window
         ("logit link", "logit", _T), ("logit link, stop order by step", "logit_kcat", _T), ("logit link, dress by hours", "logit_uh", _T),
         ("fitted on the first five hours", "first5", _T)]
# one corridor at a time: its four effects its own, and its effects apart in its peak and its off-peak bands
REB_E += [("%s's four effects its own" % nm, "free(dsxh@c%d)" % c, _T) for c, nm in enumerate(NAMES)]
REB_E += [("%s's four effects by peak and off-peak" % nm, "free(dsxh@c%dpeak)" % c, _T) for c, nm in enumerate(NAMES)]
REB_E += [("%s's dress and hours effects by peak and off-peak" % nm, "free(dh@c%dpeak)" % c, _T) for c, nm in enumerate(NAMES)]
P_MIN = 0.05                                     # the level of every test of the check rows below
EFFECT = {"d": "dress", "s": "stop order", "x": "dress by stop order", "h": "hours"}
ONE_WAY = re.compile(r"corr|band|c\d")           # a whole filed classification: the corridors (or one of them), the time bands


def defn_e(v, terms):
    """A share rebuild in one line, from the same switches design() takes: the base fit in full, any other rebuild as
    what it changes."""
    if v == "base" and terms == _T:
        return ("no-fare riders on a check row ~ Poisson, mean = riders checked x exp(level of the corridor and time band (32 levels) + a x uniformed "
                "+ b x stop order + c x uniformed x stop order + d x hours into the sweep); read at plain clothes, stop order 0, hour 0")
    ch = []
    if "inter" in v:
        ch.append("corridor and time band as separate levels (8 + 4 in place of 32), the evening band free by corridor")
    elif "add" in v:
        ch.append("corridor and time band as separate levels (8 + 4 in place of 32)")
    if "uk" not in terms:
        ch.append("no uniformed x stop order term")
    for cap in ("3", "5"):
        if "cap" + cap in v:
            ch.append("hours into the sweep capped at %s" % cap)
    if "kcat" in v:
        ch.append("stop order as steps (1, 2, 3 or more, and a slope past 3) in place of its slope")
    if "uh" in v:
        ch.append("a uniformed x hours term added")
    if "hq" in v:
        ch.append("hours squared added")
    if "hpw" in v:
        ch.append("the hours effect free to bend at 1, 2 and 4 hours")
    if "Dq" in v:
        ch.append("hours squared, uniformed x hours and uniformed x hours squared added (a quadratic in the hours for each dress)")
    if "Dsp" in v:
        ch.append("the hours effect free to bend at 1, 2 and 4 hours, each bend free by dress")
    if "Dcub" in v:
        ch.append("hours squared and cubed added, each hours term free by dress (a cubic in the hours for each dress)")
    if "Dpw" in v:
        ch.append("the hours effect free to bend at 2 and 4 hours, its slope and each bend free by dress")
    if "Lg" in v:
        ch.append("hours entered as log(1 + hours) in place of hours")
    if "Sq" in v:
        ch.append("hours entered as their square root in place of hours")
    if "Hcat" in v or "Dcat" in v:
        ch.append("hours as categories in place of the slope (%s1 to 2, 2 to 3, 3 to 4, 4 or more against %s)" % (
            "" if "Hcatw" in v else "over 0 to 1, ", "under 1" if "Hcatw" in v else "the start of the sweep, hour 0"))
    if "Dcat" in v:
        ch.append("the uniformed gap free in each category from 2 hours on")
    where = {"corr": "by corridor (7 further terms for each)", "band": "by time band (3 for each)", "cell": "by corridor and time band (31 for each)",
             "peak": "by corridor and by peak (am, pm) or off-peak (midday, evening) (15 for each)",
             "pk": "by corridor in the peak bands (am, pm), the off-peak rows of every corridor kept together (8 for each)"}
    for effs, g in FREE.findall(v):
        m = re.fullmatch(r"c(\d)(peak)?", g)
        w = where[g] if not m else ("for %s alone%s" % (NAMES[int(m.group(1))], ", apart in its peak (am, pm) and its off-peak bands (2 for each)" if m.group(2) else " (1 for each)"))
        names = [EFFECT[e] for e in effs]
        ch.append("the %s effect%s free to differ %s" % (", ".join(names[:-1]) + (" and " if len(names) > 1 else "") + names[-1], "s" if len(names) > 1 else "", w))
    if v.startswith("lean:"):
        ch.append("the four fitted condition coefficients multiplied by %s and held, the 32 levels refitted" % v[5:])
    if "logit" in v:
        ch.append("a binomial fit with the logit link in place of the log link")
    if "first5" in v:
        ch.append("fitted on the check rows of a sweep's first five hours, the deviance read on every row")
    return "the base fit with: " + "; ".join(ch)


def chi2_sf(x, k):
    """The upper tail of chi-square on k degrees of freedom (series and continued fraction)."""
    if x <= 0:
        return 1.0
    a, z = k / 2.0, x / 2.0; lead = math.exp(-z + a * math.log(z) - math.lgamma(a))
    if z < a + 1:
        term = s = 1.0 / a; n = a
        for _ in range(5000):
            n += 1; term *= z / n; s += term
            if abs(term) < abs(s) * 1e-15:
                break
        return max(0.0, 1.0 - s * lead)
    tiny = 1e-300; b = z + 1 - a; c = 1 / tiny; d = 1 / b; h = d
    for i in range(1, 5000):
        an = -i * (i - a); b += 2; d = an * d + b; d = tiny if abs(d) < tiny else d
        c = b + an / c; c = tiny if abs(c) < tiny else c; d = 1 / d; delta = d * c; h *= delta
        if abs(delta - 1) < 1e-15:
            break
    return h * lead


def deviance(y, mu):
    """The Poisson deviance of fitted counts mu against recorded counts y."""
    return float(2 * (np.where(y > 0, y * np.log(np.maximum(y, 1e-12) / mu), 0.0) - (y - mu)).sum())


def bin_deviance(y, n, mu):
    """The binomial deviance of fitted counts mu out of n against recorded counts y."""
    return float(2 * (np.where(y > 0, y * np.log(np.maximum(y, 1e-12) / mu), 0.0)
                      + np.where(n - y > 0, (n - y) * np.log(np.maximum(n - y, 1e-12) / np.maximum(n - mu, 1e-12)), 0.0)).sum())


def link_test(D, v="base", terms=_T):
    """The goodness-of-link test of a share fit: the square of the fit's own linear predictor is added as one more
    term and the fit repeated; returns (the drop in scaled deviance, its p on one degree of freedom). A link the rows
    accept leaves the square nothing to explain. The deviance and its scale are the fit's own family's: Poisson for
    the log link, binomial for the logit (the Pearson statistic over the residual degrees of freedom)."""
    X, nc, link, bta = fit_cond(D, v, terms); y = D[:, 6]; n = D[:, 5]; eta = X @ bta
    X2 = np.column_stack([X, eta ** 2]); b2 = glm(X2, y, n, link)
    if link == "log":
        mu0 = n * np.exp(eta); mu1 = n * np.exp(X2 @ b2); d0, d1 = deviance(y, mu0), deviance(y, mu1)
        sc = float(((y - mu0) ** 2 / mu0).sum() / (len(y) - X.shape[1]))
    else:
        mu0 = n / (1 + np.exp(-eta)); mu1 = n / (1 + np.exp(-(X2 @ b2))); d0, d1 = bin_deviance(y, n, mu0), bin_deviance(y, n, mu1)
        sc = float(((y - mu0) ** 2 / (mu0 * (1 - mu0 / n))).sum() / (len(y) - X.shape[1]))
    d = (d0 - d1) / sc
    return d, chi2_sf(d, 1)


def drop_effect(v, j, e):
    """The switches of a rebuild without effect e of its j-th free(...) token."""
    out, last, k = [], 0, 0
    for m in FREE.finditer(v):
        out.append(v[last:m.start()]); effs = m.group(1).replace(e, "") if k == j else m.group(1)
        out.append("free(%s@%s)" % (effs, m.group(2)) if effs else ""); last = m.end(); k += 1
    return "".join(out) + v[last:] or "base"


def whole(v):
    """A rebuild's switches with every freed effect taken over its whole classification: one corridor's own effect over
    all eight corridors; a corridor's peak bands, or one corridor's parts of the day, over every corridor by peak and
    off-peak."""
    def one(m):
        g = m.group(2)
        g = "peak" if g == "pk" or re.fullmatch(r"c\dpeak", g) else ("corr" if re.fullmatch(r"c\d", g) else g)
        return "free(%s@%s)" % (m.group(1), g)
    return FREE.sub(one, v)


def cond_table(D):
    """Every rebuild of the condition fit with its one-line definition and the one test that sorts it: the likelihood
    ratio on the check rows at P_MIN. The deviance is the Poisson deviance of a rebuild's fitted no-fare counts on
    every check row, scaled by the base fit's Pearson statistic over its residual degrees of freedom; a rebuild's
    terms are the rank of its design.
      A rebuild that fits worse than the base (terms given up, effects leaned, hours capped, a shorter window) is
        refused when chi-square rejects the rise in scaled deviance, on the terms it gives up (one at least).
      A rebuild on another link is refused when the rows reject the link (link_test).
      A rebuild that adds terms is admitted only when the rows support what it adds: all the added terms together
        against the base and, where it frees more than one effect, each freed effect given the rest of the rebuild.
        An effect is tested over the whole classification it is freed on (whole()): every corridor, every time band,
        every corridor by part of the day with the corridor's own effect in, never one corridor or one part of the
        day picked after the rows were seen. A rebuild the rows do not support is not a basis for a figure. It is
        kept as a banded sensitivity when it frees effects one way (across the network, by corridor, by time band):
        it joins the cross and the bands take it. It is refused when it splits an effect inside a corridor by part
        of the day.
    Each row carries verdict (admitted, banded, refused), admitted, banded, tests, pval (the deciding p), why, and for
    a rebuild that frees effects: thin (the fewest plain-clothes checks behind any group an effect is freed for), se
    (the standard error of the log of its reading by corridor and band) and aic (the change in deviance plus twice the
    added terms)."""
    y = D[:, 6]; n = D[:, 5]; T = []; memo = {}
    Xb, nc = design(D, "base", _T); bb = glm(Xb, y, n, "log"); off = Xb[:, nc:] @ bb[nc:]
    ii = D[:, 0].astype(int); bi = D[:, 1].astype(int); cell = ii * B + bi; plain = D[:, 2] == 0; S0 = at_rows()

    def fit(v, terms):
        if (v, terms) not in memo:
            X, _, link, bta = fit_cond(D, v, terms)
            if link == "logit":
                pr = 1 / (1 + np.exp(-(X @ bta))); Xs = design(S0, v, terms)[0]
                memo[(v, terms)] = dict(rate=(1 / (1 + np.exp(-(Xs @ bta)))).reshape(R, B), mu=n * pr, p=X.shape[1], dev=bin_deviance(y, n, n * pr), se=None)
            else:
                mu = n * np.exp(X @ bta); A = X.T @ (X * mu[:, None]); s = np.sqrt(np.diag(A)); ev, U = np.linalg.eigh(A / np.outer(s, s))
                keep = ev > 1e-9 * ev.max(); cov = (U[:, keep] / ev[keep]) @ U[:, keep].T / np.outer(s, s); Xs = design(S0, v, terms)[0]
                memo[(v, terms)] = dict(rate=np.exp(Xs @ bta).reshape(R, B), mu=mu, p=int(keep.sum()), dev=deviance(y, mu),
                                        se=np.sqrt(np.maximum(np.einsum("ij,jk,ik->i", Xs, cov, Xs), 0.0)).reshape(R, B))
        return memo[(v, terms)]

    for nm, v, terms in REB_E:
        t = dict(name=nm, v=v, terms=terms, defn=defn_e(v, terms), se=None)
        if v.startswith("lean:"):
            o = float(v[5:]) * off; rate = (np.bincount(cell, y, R * B) / np.bincount(cell, n * np.exp(o), R * B)).reshape(R, B)
            t.update(rate=rate, mu=n * rate.ravel()[cell] * np.exp(o), p=Xb.shape[1] - 1); t["dev"] = deviance(y, t["mu"])
        else:
            t.update(fit(v, terms))
        T.append(t)
    base = T[0]; scale = float(((y - base["mu"]) ** 2 / base["mu"]).sum() / (len(y) - base["p"]))
    base["link_test"] = link_test(D, "base", _T)
    for t in T:
        v = t["v"]; toks = FREE.findall(v); t["df"] = t["p"] - base["p"]; t["tests"] = []; t["thin"] = t["aic"] = None
        if t["se"] is not None:
            t["se"] = t["se"] * math.sqrt(scale)
        if toks:
            t["thin"] = min(int(np.bincount(g_[plain], minlength=ng).min()) for g_, ng in (free_groups(ii, bi, g) for _, g in toks))
        if "logit" in v:
            d, p = link_test(D, v, t["terms"]); t["d"] = d; t["tests"].append(("the square of its own predictor", 1, d, p))
            t["verdict"] = "refused" if p < P_MIN else ("admitted" if t["df"] <= 0 else "banded")
            t["why"] = "the rows %s the link: the square of its own predictor takes %.1f off the scaled deviance, p %.2g (on the log link %.1f, p %.2g)" % (
                "reject" if p < P_MIN else "accept", d, p, base["link_test"][0], base["link_test"][1])
        else:
            d = t["d"] = (t["dev"] - base["dev"]) / scale; df = t["df"]
            if t is base or (d <= 0 and df <= 0):
                t["tests"].append(("against the base", 0, 0.0, 1.0)); t["verdict"] = "admitted"; t["why"] = "the base fit" if t is base else "it fits no worse on no more terms"
            elif d > 0:
                k = max(1, -df); p = chi2_sf(d, k); t["tests"].append(("the rise on the %d term%s it gives up" % (k, "" if k == 1 else "s"), k, d, p))
                t["verdict"] = "refused" if p < P_MIN else "admitted"
                t["why"] = "the rows %s it: scaled deviance up %.1f on %d term%s, p %.2g" % ("reject" if p < P_MIN else "do not reject", d, k, "" if k == 1 else "s", p)
                if df > 0:                        # more terms and a worse fit: the form itself misses the rows
                    t["why"] = "the rows %s it: it fits worse than the base on %d more terms, scaled deviance up %.1f, p %.2g on 1 term" % (
                        "reject" if p < P_MIN else "do not reject", df, d, p)
            else:
                t["aic"] = (t["dev"] - base["dev"]) + 2 * df; vw = whole(v); fw = fit(vw, t["terms"]); own = ""
                if vw != v:
                    own = "taken over the whole classification (its own %d term%s, %.1f off the scaled deviance, p %.2g): " % (df, "" if df == 1 else "s", -d, chi2_sf(-d, df))
                dw = (fw["dev"] - base["dev"]) / scale; kw = fw["p"] - base["p"]; p = chi2_sf(-dw, kw); t["tests"].append(("all %d added terms" % kw if kw > 1 else "the added term", kw, -dw, p))
                blocks = [(j, e) for j, (effs, g) in enumerate(FREE.findall(vw)) for e in effs]
                if p < P_MIN and len(blocks) > 1:
                    for j, e in blocks:
                        fm = fit(drop_effect(vw, j, e), t["terms"]); k = fw["p"] - fm["p"]
                        if k > 0:
                            dd = (fm["dev"] - fw["dev"]) / scale
                            t["tests"].append(("the %s effect's %d term%s given the rest" % (EFFECT[e], k, "" if k == 1 else "s"), k, dd, chi2_sf(dd, k)))
                said = own + "; ".join("%s, %.1f off the scaled deviance, p %.2g" % (lab, dd, pp) for lab, k, dd, pp in t["tests"])
                if all(x[3] < P_MIN for x in t["tests"]):
                    t["verdict"] = "admitted"; t["why"] = "the rows support what it adds: " + said
                elif all(ONE_WAY.fullmatch(g) for _, g in toks):
                    t["verdict"] = "banded"; t["why"] = "the rows do not support what it adds (%s); it adds them %s, so it is kept as a banded sensitivity" % (
                        said, "across the network" if not toks else "one way, by corridor or by time band")
                else:
                    t["verdict"] = "refused"; t["why"] = "the rows do not support what it adds (%s) and it splits an effect inside a corridor by part of the day" % said
        t["pval"] = max(x[3] for x in t["tests"]); t["admitted"] = t["verdict"] == "admitted"; t["banded"] = t["verdict"] == "banded"
        t["gap"] = profile_gap(D, t["mu"])
    assert T[0]["admitted"]
    return T, scale


def profile_gap(D, fitted):
    """Recorded against fitted no-fare riders over the 32 recording conditions (team dress: uniformed or plain; stop
    order after the team boards: 0, 1, 2, 3 or more; hours into the sweep: under 1, 1 to under 2, 2 to under 4, 4 or
    more): the sum of |recorded - fitted| over the 32 cells per 100 recorded. A statistic of the check rows' own
    cells; no file holds the rate with no inspector about."""
    kk = np.minimum(D[:, 3], 3).astype(int); hb = np.digitize(D[:, 4], [1.0, 2.0, 4.0]); key = (D[:, 2].astype(int) * 4 + kk) * 4 + hb
    obs = np.bincount(key, D[:, 6], 32); fit = np.bincount(key, fitted, 32)
    return 100 * np.abs(obs - fit).sum() / obs.sum()


def const_fit(D, rate):
    return rate[D[:, 0].astype(int), D[:, 1].astype(int)] * D[:, 5]


# ------------------------------------------------------------------------------------------------- build the world
def sweep_days(seed, sweep):
    """The organisation's record around the sweeps: the day each sweep ran (2024 to 2026, fewer at weekends and over
    the year end) and the 19 days the handheld application was down and checks were written on paper sheets."""
    q = np.random.default_rng(93_000 + seed)
    d0 = datetime.date(2024, 1, 1); allday = [d0 + datetime.timedelta(d) for d in range((datetime.date(2026, 12, 31) - d0).days + 1)]
    wt = np.array([{5: 0.55, 6: 0.35}.get(d.weekday(), 1.0) * (0.45 if (d.month == 12 and d.day >= 22) or (d.month == 1 and d.day <= 2) else 1.0)
                   * (1 + 0.12 * np.cos(2 * np.pi * (d.timetuple().tm_yday - 40) / 365.25)) for d in allday])
    wt = wt / wt.sum()
    outage = set(np.sort(q.choice(len(allday), 19, replace=False)).tolist())
    q.choice(np.arange(1, 40), 15, replace=False); q.choice(np.arange(1, 20), 6, replace=False)   # the team rosters
    ids = np.unique(sweep); day = np.array([int(q.choice(len(allday), p=wt)) for _ in ids])
    return ids, day, outage


def recorded_hours(seed, hours, sweep):
    """Hours into the sweep as the check log holds them: minutes since the sweep began to the hundredth from the
    handhelds, whole minutes on the rows keyed from paper sheets. Returns (hours as recorded, paper rows)."""
    ids, day, outage = sweep_days(seed, sweep)
    paper = np.isin(sweep, ids[np.array([d in outage for d in day])])
    mins = hours * 60.0
    rec = np.where(paper, np.floor(mins + 0.5), np.array([float("%.2f" % m) for m in mins]))
    return rec / 60.0, paper


def arrays(seed):
    """The world's records and filed tables at the precision the organisation's systems hold them."""
    W = counters_world(seed)
    r = np.random.default_rng(seed + 3)
    Bt = boardings(W, "truth"); Braw = boardings(W, "raw")
    stops = np.array([sum(W["routes"][k]["S"] for k in range(16) if W["corr"][k] == c) for c in range(R)])
    growth = np.round(r.uniform(0.97, 1.06, R), 3)          # the 2027 service plan's boardings factor (filed)
    fare = np.round(r.uniform(1.62, 2.08, R), 2)            # average fare per paid boarding in 2026, CAD (finance's fare table)
    cost = TEAM_COST + STOP_COST * stops                    # the program's yearly cost on the corridor, CAD thousand
    line = cost / RHO                                       # the lost revenue at which the program pays for itself
    rawerr = Braw.sum(1) / Bt.sum(1) - 1
    dep = deployment(seed, -rawerr)
    # roles by the world's own ranks: M1 the corridor the counters miss most; M2 the middle corridor of the rest by
    # how heavily it is swept; then the busiest left and the least swept left, both short of their lines
    order = list(np.argsort(rawerr))
    m1 = order[0]
    rest = [c for c in range(R) if c != m1]
    m2 = sorted(rest, key=lambda c: dep["trunk"][c])[len(rest) // 2]
    rest = [c for c in rest if c != m2]
    near = min(rest, key=lambda c: rawerr[c])
    rest = [c for c in rest if c != near]
    near2 = min(rest, key=lambda c: dep["trunk"][c])
    rest = [c for c in rest if c != near2]
    target = np.zeros(R); target[m1] = 1.095; target[m2] = 1.22; target[near] = 0.90; target[near2] = 0.90
    for c, t in zip(rest, [2.7, 2.3, 0.74, 0.56]):
        target[c] = t
    # the members are placed by how much fare evasion each corridor has, never by moving a line
    wt = Bt / Bt.sum(1, keepdims=True)
    want = target * line / (Bt.sum(1) * growth * fare)
    a = np.full(R, -2.2)
    for _ in range(60):
        cur = (wt * p_natural(a, dep)).sum(1); a += np.log(want / cur)
    p0 = p_natural(a, dep)
    Dw, sweep = inspection_rows(seed, p0, dep, with_sweep=True)
    D = Dw.copy(); D[:, 4], paper = recorded_hours(seed, Dw[:, 4], sweep)
    plan, rhours = plan_changes(seed, growth, W)
    assert np.array_equal(plan_factor(plan), growth), "the plan's changes must reproduce the world's 2027 factor"
    return dict(W=W, growth=growth, fare=fare, cost=cost, line=line, dep=dep, p0=p0, D=D, Dw=Dw, sweep=sweep, paper=paper,
                m1=m1, m2=m2, near=near, near2=near2, stops=stops, plan=plan, route_hours=rhours)


# ------------------------------------------------------------------------------------- the 2027 service plan (step 3)
PLAN_TREND, PLAN_ELAST = 0.012, 0.40     # the plan's filed basis: underlying growth, and boardings per unit of service hours
EQ_DAYS = 296.0                          # weekday-equivalent days in a year: a year's trips over this are a weekday's trips
BAND_RT = (1.18, 1.0, 1.24, 0.86)        # scheduled running time by time band against midday (am, mid, pm, eve)
PLAN_MONTHS = ("January", "April", "May", "June", "September")
MONTHS = {"January": 12, "April": 9, "May": 8, "June": 7, "September": 4}   # a change runs from the first of its month to December
PLAN_HOW = ("golden", "trips_only", "full_year", "unweighted", "no_trend")


def timetable_2026(seed, W):
    """The 2026 weekday timetable the scheduling system holds: weekday trips by route, direction and time band (a year's
    trips in the counter record over EQ_DAYS) and the band's scheduled running time in whole minutes, the same for
    every trip of a route, direction and band. Its own stream (seed + 31): no other draw moves."""
    q = np.random.default_rng(seed + 31)
    n = np.zeros((16, 2, B), int); rt = np.zeros((16, 2, B), int)
    for k in range(16):
        S = W["routes"][k]["S"]; u = q.uniform(1.7, 2.5); dirf = q.uniform(0.95, 1.08, 2)
        for d in (0, 1):
            for b in range(B):
                n[k, d, b] = max(1, int(round(W["plan_trips"][(k, d, b)][1] / EQ_DAYS)))
                rt[k, d, b] = int(round(S * u * BAND_RT[b] * dirf[d]))
    return n, rt


def plan_factor(plan, how="golden"):
    """The 2027 boardings factor by corridor, on the plan's filed basis: (1 + 1.2 per cent) x (1 + 0.40 x the change in
    the corridor's weekday service hours), the change being the corridor's average weekday service hours over 2027 less
    its weekday service hours in the 2026 timetable, as a share of the latter; weekday service hours are the scheduled
    running time of every weekday trip on the corridor's two routes, both directions, from the 2026 timetable (trips by
    route, direction and band, each band's running time) and the plan's change rows (trips added or withdrawn in a band,
    each way, at the band's running time; minutes added to or taken off every trip); a change runs from the first of the
    month it takes effect to December; three decimals. The wrong ways a run could take it: trips_only (the change in
    weekday trips, running times ignored, so an extension or a cut back counts nothing), full_year (every change for the
    whole year), unweighted (the two routes' changes averaged plainly), no_trend (the underlying growth left out)."""
    n, rt, corr = plan["n"], plan["rt"], plan["corr"]
    hrs = (n * rt).sum((1, 2)) / 60.0; trips = n.sum((1, 2)).astype(float)
    dh = np.zeros(16); dt = np.zeros(16)
    for x in plan["changes"]:
        m = 12 if how == "full_year" else MONTHS[x["month"]]
        k = x["k"]
        if x["kind"] == "trips":
            dh[k] += x["dn"] * (rt[k, 0, x["band"]] + rt[k, 1, x["band"]]) / 60.0 * m / 12.0; dt[k] += 2 * x["dn"] * m / 12.0
        else:
            dh[k] += x["dmin"] * n[k].sum() / 60.0 * m / 12.0
    s = np.zeros(R)
    for c in range(R):
        ks = [k for k in range(16) if corr[k] == c]
        if how == "trips_only":
            s[c] = sum(dt[k] for k in ks) / sum(trips[k] for k in ks)
        elif how == "unweighted":
            s[c] = np.mean([dh[k] / hrs[k] for k in ks])
        else:
            s[c] = sum(dh[k] for k in ks) / sum(hrs[k] for k in ks)
    return np.round((1.0 if how == "no_trend" else 1 + PLAN_TREND) * (1 + PLAN_ELAST * s), 3)


def plan_changes(seed, growth, W):
    """One weekday service change on each corridor route for 2027: trips added or withdrawn in one time band, each way,
    or minutes added to (an extension) or taken off (a cut back) every trip; the month it takes effect. Drawn so that
    the plan's filed basis gives the world's own 2027 factor on every corridor to three decimals, with 0.0004 to spare
    at the rounding, at least one change of the two after January and the two changes the same way (looser settings only where no change
    meets these, never on seed 3301). Its own streams
    (seed + 29 and the timetable's seed + 31): no other draw moves."""
    corr = W["corr"]; n, rt = timetable_2026(seed, W)
    q = np.random.default_rng(seed + 29)
    hrs = (n * rt).sum((1, 2)) / 60.0
    out = []
    for c in range(R):
        a, b = [k for k in range(16) if corr[k] == c]
        need = (growth[c] / (1 + PLAN_TREND) - 1) / PLAN_ELAST          # the year-average change the factor asks for
        sg0 = 1 if need >= 0 else -1
        def options(k, dnmax=3, frac=0.2, signs=None):
            o = []
            for sg in (signs or (sg0,)):
                for mo in PLAN_MONTHS:
                    for bb in range(B):
                        for dn in range(1, dnmax + 1):
                            if sg < 0 and min(n[k, 0, bb], n[k, 1, bb]) - dn < 1:
                                continue
                            o.append(dict(k=k, kind="trips", band=bb, dn=sg * dn, dmin=0, month=mo,
                                          dh=sg * dn * (rt[k, 0, bb] + rt[k, 1, bb]) / 60.0 * MONTHS[mo] / 12.0))
                    for dm in range(2, max(3, int(frac * rt[k, :, 1].min()) + 1)):    # at most a fifth of the midday running time
                        o.append(dict(k=k, kind="minutes", band=-1, dn=0, dmin=sg * dm, month=mo,
                                      dh=sg * dm * n[k].sum() / 60.0 * MONTHS[mo] / 12.0))
            return [o[i] for i in q.permutation(len(o))]
        best = None
        # the first setting finds every corridor on seed 3301; the looser ones are tried only where it finds none
        for tol, later, dnmax, frac, signs in ((0.0001, True, 3, 0.2, None), (0.0004, True, 3, 0.2, None), (0.0004, False, 4, 0.3, None),
                                               (0.0004, False, 4, 0.3, (1, -1))):
            oa, ob = options(a, dnmax, frac, signs), options(b, dnmax, frac, signs)
            for xa in oa:
                for xb in ob:
                    if later and xa["month"] == "January" and xb["month"] == "January":
                        continue
                    f = (1 + PLAN_TREND) * (1 + PLAN_ELAST * (xa["dh"] + xb["dh"]) / (hrs[a] + hrs[b]))
                    if abs(f - growth[c]) < tol and round(f, 3) == growth[c] and best is None:
                        best = (xa, xb)
                if best:
                    break
            if best:
                break
        if best is None:
            raise AssertionError("no plan change reproduces corridor %d's factor" % c)
        for x in best:
            out.append({kk: (int(v) if isinstance(v, (np.integer,)) else v) for kk, v in x.items() if kk != "dh"})
    return dict(n=n, rt=rt, corr=np.array(corr), changes=out), hrs


def estimates(G):
    """Everything read from the records: the counter routes, the counter rebuilds with their tests. G needs W (cells
    with the world's true passages b and a beside the recorded ones), D, growth, fare, cost, line and the roles."""
    W = G["W"]; loads(W, "rdbt")
    G["ref"] = ref = xref(W)
    G["Bt"] = Bt = boardings(W, "truth")
    Brt = {h: boardings(W, h) for h in ("raw", "to_mean", "to_max", "vendor", "crowd_flat")}
    Brt["xtype_bal"] = boardings(W, "xtype_bal", ref=ref)
    G["BT"] = BT = counter_table(W)
    G["F0"] = BT[0]["F"]; Brt["golden"] = BT[0]["B"]
    Brt["top_flat"] = Brt["raw"] * (Brt["golden"].sum(1) / Brt["raw"].sum(1)).max()   # the busiest corridor's gross-up laid flat
    G["Brt"] = Brt; G["BF"] = [t["B"] for t in BT if t["admitted"]]
    G["rawerr"] = Brt["raw"].sum(1) / Bt.sum(1) - 1
    return G


def build(seed):
    return estimates(arrays(seed))


def loss(Bcb, rate, G):
    """CAD thousand of fare revenue lost in 2027, by corridor."""
    return (Bcb * rate).sum(1) * G["growth"] * G["fare"]


def share(Bcb, rate):
    return (Bcb * rate).sum(1) / Bcb.sum(1)


def funded(v, line):
    return "".join(n[0] for n, x, ln in zip(NAMES, v, line) if x >= ln)


def band_of(g, fam, ln=None):
    """A graded figure's band: the battery's range (the golden with it) and a quarter of its width on each side; a
    corridor's band stops at the corridor's line, since a figure across the line files the other verdict."""
    lo, hi = min(min(fam), g), max(max(fam), g); w = hi - lo; lo, hi = lo - 0.25 * w, hi + 0.25 * w
    if ln is not None:
        lo, hi = (max(lo, ln), hi) if g >= ln else (lo, min(hi, ln))
    return [float(lo), float(hi)]


def condition_pins(D):
    """What the check rows themselves show about the recording condition the fit is read at: at the boarding stop,
    one to under two hours into a sweep (the first hour in which plain-clothes pairs are out), the no-fare share
    recorded by plain-clothes checks against uniformed ones, with the riders per check, by corridor and by stop."""
    i = D[:, 0].astype(int); u = D[:, 2]; k = D[:, 3]; h = D[:, 4]; n = D[:, 5]; y = D[:, 6]; win = (h >= 1.0) & (h < 2.0)
    sh = lambda m: float(y[m].sum() / n[m].sum())
    a, b = (u == 0) & (k == 0) & win, (u == 1) & (k == 0) & win
    return dict(plain=100 * sh(a), uniformed=100 * sh(b), checks=(int(a.sum()), int(b.sum())), riders=(float(n[a].mean()), float(n[b].mean())),
                by_corridor=[sh(a & (i == c)) / sh(b & (i == c)) for c in range(R)],
                by_stop=[sh((u == 0) & (k == j) & win) / sh((u == 1) & (k == j) & win) for j in range(5)],
                first_plain=float(h[u == 0].min()), early_uniformed=int(((u == 1) & (k == 0) & (h < 0.25)).sum()))


def v6_price(spec, mem, vals):
    """(call right, what a route earns on the v6 rubric) for a route given as its member figures and a value for every
    graded figure: corelib's own pricing (instruction following 10, the recommendation 15, each step its share by the
    criteria it lands inside the band stretched by half again or the 3 per cent floor)."""
    lat = {corelib._key(k.split("+")): v for k, v in spec["lattice"].items()}
    figs, _ = corelib._figures(spec, lat); shares = corelib._shares(corelib._steps(spec))
    gcall = corelib._calls(spec, {m: spec["members"][m]["golden"] for m in spec["members"]})
    right = corelib._calls(spec, mem) == gcall
    return right, corelib._score_v6(figs, shares, right, lambda f: vals[f["id"]])


def step_kept(spec, vals, step):
    lat = {corelib._key(k.split("+")): v for k, v in spec["lattice"].items()}
    figs, _ = corelib._figures(spec, lat)
    own = [f for f in figs if f.get("step") == step]
    return sum(1 for f in own if corelib._earned_v6(f, vals[f["id"]])), len(own)


def core(seed, verbose=True):
    G = build(seed); D = G["D"]; Brt = G["Brt"]; Bg = Brt["golden"]; W = G["W"]; line = G["line"]
    ER = e_routes(D)
    ET, scale = cond_table(D)
    eg, fit_g = ET[0]["rate"], ET[0]["mu"]
    BA = [t for t in G["BT"] if t["admitted"]]; EA = [t for t in ET if t["admitted"]]; EB = [t for t in ET if t["banded"]]
    truth = loss(G["Bt"], G["p0"], G); golden = loss(Bg, eg, G)
    # the battery: every admitted counter rebuild crossed with every admitted share rebuild and every banded sensitivity
    cross = [(tb, te) for tb in BA for te in EA + EB if not (tb is BA[0] and te is EA[0])]
    family = [loss(tb["B"], te["rate"], G) for tb, te in cross]
    m1, m2, near = G["m1"], G["m2"], G["near"]
    lat = {"SB": loss(Brt["raw"], eg, G), "SE": loss(Bg, ER["stratified"], G), "SB+SE": loss(Brt["raw"], ER["stratified"], G)}
    routes = {"direct": loss(Brt["raw"], ER["raw"], G), "rigorous": loss(Brt["to_mean"], ER["standard_reg"], G)}
    # the joint fit's network-wide factor weighted by a route's own boardings (the other natural weighting)
    nfb = lambda Bx: ER["stratified"] * (Bx * eg).sum() / (Bx * ER["stratified"]).sum()
    ER["network_factor_b"] = nfb(Bg)
    READ_U = "cutoff:the joint fit read at a uniformed team, first stop, hour zero"
    READ_H = "cutoff:the joint fit read at plain clothes, first stop, hour one"
    run = {"generous": loss(Brt["to_max"], nfb(Brt["to_max"]), G),
           "generous:the network factor weighted by checks": loss(Brt["to_max"], ER["network_factor"], G),
           "generous:each condition's ratio multiplied": loss(Brt["to_max"], ER["marginal_ratios"], G),
           "generous:the largest corridor correction on every corridor": loss(Brt["top_flat"], ER["network_factor"], G),
           "cutoff:first stop, first hour": loss(Brt["crowd_flat"], ER["cut_early_first"], G),
           "calibrated": loss(Brt["xtype_bal"], ER["pooled_clean_ratio"], G),
           "hedge": loss(Brt["raw"], ER["stratified"], G),
           "cutoff": loss(Brt["crowd_flat"], ER["cut_first_stop"], G),
           "cutoff:plain clothes only": loss(Brt["crowd_flat"], ER["cut_plain"], G),
           "cutoff:clean cell": loss(Brt["crowd_flat"], ER["cut_clean_cell"], G),
           "cutoff:the earliest plain-clothes checks": loss(Brt["crowd_flat"], ER["cut_plain_earliest"], G),
           "cutoff:larger side, first stop": loss(Brt["to_max"], ER["cut_first_stop"], G),
           "generous:one condition at a time, stop order": loss(Brt["to_max"], ER["k_only"], G),
           "generous:one condition at a time, team dress": loss(Brt["to_max"], ER["uniform_only"], G),
           "generous:one condition at a time, hours": loss(Brt["to_max"], ER["hours_only"], G),
           "calibrated:own clean cell": loss(Brt["xtype_bal"], ER["cut_clean_cell"], G),
           "hedge:half the corrections": 0.5 * (loss(Brt["raw"], ER["stratified"], G) + loss(Brt["to_max"], ER["network_factor"], G)),
           # the golden boardings and the golden fit, read at another recording condition than no inspector about
           READ_U: loss(Bg, ER["read_uniformed"], G), READ_H: loss(Bg, ER["read_hour_one"], G)}
    # one-fact shortcuts: the one-step fix once the mechanism is named, the nearest of them on the stump's own figure
    b1g = Bg[m1].sum()
    sb_one = min(("to_max", "crowd_flat", "vendor"), key=lambda h: abs(Brt[h][m1].sum() - b1g))
    e2g = share(Bg, eg)[m2]
    se_one = min(("cut_clean_cell", "cut_plain", "cut_first_stop", "cut_early_first", "cut_plain_earliest", "pooled_clean_ratio", "network_factor", "network_factor_b"),
                 key=lambda h: abs(share(Bg, ER[h])[m2] - e2g))
    over_b = Bg * Bg / Brt["raw"]; over_e = eg * eg / ER["stratified"]
    # falsification: the counters' closing gap and type disagreement plus the check rows' condition profile
    cs = {h: counter_stats(W, h) for h in ("truth", "raw", "to_mean", "to_max", "vendor", "crowd_flat")}
    cs["xtype_bal"] = counter_stats(W, "xtype_bal", ref=G["ref"]); cs["golden"] = dict(B=Bg, gap=BA[0]["gap"], dev=BA[0]["dev"], tab=BA[0]["tab"])
    cs["top_flat"] = cs["raw"]
    sym = {h: v["gap"] + v["dev"] for h, v in cs.items()}
    pg = {"truth": profile_gap(D, D[:, 7]), "golden": profile_gap(D, fit_g)}
    for h in ("stratified", "standard_reg", "marginal_ratios", "network_factor", "network_factor_b", "pooled_clean_ratio", "cut_first_stop",
              "cut_plain", "cut_clean_cell", "cut_early_first", "cut_plain_earliest"):
        pg[h] = profile_gap(D, const_fit(D, ER[h])) if h != "standard_reg" else profile_gap(D, model(D, "base", terms=())[1])
    for h, tm in (("k_only", ("k",)), ("uniform_only", ("u",)), ("hours_only", ("h",))):
        pg[h] = profile_gap(D, model(D, "base", terms=tm)[1])
    fals = {"check": "the counter rows' closing gap (passages in against passages out over the trip groups, before the two sides are set "
                     "equal, per 100 passages) plus their type disagreement (the largest distance from 1, per 100, of an older sensor "
                     "type's restored boardings per trip over type D's on the same routes, directions and months, by band), plus the "
                     "check rows' condition profile (recorded against fitted no-fare riders over team dress, stop order and hours "
                     "into the sweep, per 100 recorded); statistics of the counter rows and the check rows themselves",
            "observes_target": False, "truth": sym["truth"] + pg["truth"], "golden": sym["golden"] + pg["golden"],
            "rivals": {"SB lost": sym["raw"] + pg["golden"], "SE lost": sym["golden"] + pg["stratified"],
                       "reflex": sym["raw"] + pg["stratified"], "rigorous": sym["to_mean"] + pg["standard_reg"],
                       "generous": sym["to_max"] + pg["network_factor_b"], "generous, weighted by checks": sym["to_max"] + pg["network_factor"],
                       "calibrated": sym["xtype_bal"] + pg["pooled_clean_ratio"],
                       "cutoff": sym["crowd_flat"] + pg["cut_first_stop"], "one condition, stop order": sym["golden"] + pg["k_only"],
                       "one condition, team dress": sym["golden"] + pg["uniform_only"], "one condition, hours": sym["golden"] + pg["hours_only"]}}
    members = {}
    for c, nm in enumerate(NAMES):
        members[nm] = {"lines": [float(line[c])], "truth": float(truth[c]), "golden": float(golden[c]),
                       "family": [float(f[c]) for f in family], "routes": {k: float(v[c]) for k, v in routes.items()}}
    M = lambda arr: {nm: float(arr[c]) for c, nm in enumerate(NAMES)}
    b1_fam = [float(tb["B"][m1].sum()) for tb, te in cross]
    e2_fam = [float(share(tb["B"], te["rate"])[m2]) for tb, te in cross]
    # the bands: the battery's range and a quarter of its width each side, a corridor's band stopping at its line
    fam = np.array(family)
    bands = [band_of(golden[c], fam[:, c], line[c]) for c in range(R)]; bc1 = band_of(b1g, b1_fam); bc2 = band_of(e2g, e2_fam)
    tight = int(np.argmin(np.abs(fam - line).min(0) / line))   # the corridor the battery leaves the least room to its line
    comp_routes_b = {"rigorous": "to_mean", "generous": "to_max", "calibrated": "xtype_bal", "hedge": "raw", "cutoff": "crowd_flat"}
    comp_routes_e = {"rigorous": ("to_mean", "standard_reg"), "generous": ("to_max", "network_factor"), "calibrated": ("xtype_bal", "pooled_clean_ratio"),
                     "hedge": ("raw", "stratified"), "cutoff": ("crowd_flat", "cut_first_stop")}
    e_run = {k: float(share(Brt[hb], ER[he])[m2]) for k, (hb, he) in comp_routes_e.items()}
    e_run["generous"] = float(share(Brt["to_max"], nfb(Brt["to_max"]))[m2])
    b_run = {k: float(Brt[h][m1].sum()) for k, h in comp_routes_b.items()}
    # ---- the three independent steps and the figures each owns (the spec of 2026-12-07). Every graded figure moves
    # with its own step's stump only: boardings with the counters' miss (step 1), the no-fare rate with the recording
    # conditions (step 2), the 2027 factor with neither (step 3, the plan's filed basis). Lost fares 2027 by corridor
    # need all three and are the Combine: not graded, only the call is.
    rshare = lambda Bx, rt: 100.0 * share(Bx, rt)          # per cent, the four time bands weighted by the boardings given
    Braw = Brt["raw"]; nfb_max = nfb(Brt["to_max"])
    S1F, S2F, S3F = "boardings 2026 %s (thousand)", "no-fare rate %s (per cent)", "2027 factor %s"
    b_rt = {"rigorous": Brt["to_mean"], "generous": Brt["to_max"], "calibrated": Brt["xtype_bal"], "hedge": Braw, "cutoff": Brt["crowd_flat"]}
    e_rt = {"rigorous": rshare(Brt["to_mean"], ER["standard_reg"]), "generous": rshare(Brt["to_max"], nfb_max),
            "calibrated": rshare(Brt["xtype_bal"], ER["pooled_clean_ratio"]), "hedge": rshare(Braw, ER["stratified"]),
            "cutoff": rshare(Brt["crowd_flat"], ER["cut_first_stop"])}
    s1g = Bg.sum(1); s1fam = np.array([tb["B"].sum(1) for tb in BA[1:]])
    s2g = rshare(Braw, eg)          # weighted by the boardings as the counters recorded them: no step-1 figure enters
    s2fam = np.array([rshare(Braw, te["rate"]) for te in (EA + EB)[1:]] + [rshare(tb["B"], eg) for tb in BA[1:]])
    s3g = plan_factor(G["plan"])
    figures = []
    for c, nm in enumerate(NAMES):
        figures.append({"id": S1F % nm, "step": "S1", "golden": float(s1g[c]), "family": [float(x) for x in s1fam[:, c]],
                        "band": band_of(s1g[c], s1fam[:, c]),
                        "lattice": {"SB": float(Braw[c].sum()), "SE": float(s1g[c]), "SB+SE": float(Braw[c].sum())},
                        "routes": {k: float(v[c].sum()) for k, v in b_rt.items()}})
    for c, nm in enumerate(NAMES):
        figures.append({"id": S2F % nm, "step": "S2", "golden": float(s2g[c]), "family": [float(x) for x in s2fam[:, c]],
                        "band": band_of(s2g[c], s2fam[:, c]),
                        "lattice": {"SB": float(s2g[c]), "SE": float(rshare(Braw, ER["stratified"])[c]),
                                    "SB+SE": float(rshare(Braw, ER["stratified"])[c])},
                        "routes": {k: float(v[c]) for k, v in e_rt.items()}})
    for c, nm in enumerate(NAMES):
        figures.append({"id": S3F % nm, "step": "S3", "golden": float(s3g[c]), "exact": True,
                        "lattice": {k: float(s3g[c]) for k in ("SB", "SE", "SB+SE")},
                        "routes": {k: float(s3g[c]) for k in ("rigorous", "generous", "calibrated", "hedge", "cutoff")}})
    steps = {"S1": {"title": "Boardings each corridor carried in 2026, from door counters that miss passages at busy doors",
                    "stumps": ["SB"], "share": 27.5},
             "S2": {"title": "The share of riders without a valid fare when no inspector is about, from a check log its own teams lower",
                    "stumps": ["SE"], "share": 27.5},
             "S3": {"title": "The 2027 boardings factor by corridor, from the service plan's timetable changes on its filed basis",
                    "stumps": [], "share": 20.0}}
    spec = {
        "task": "task3", "call": "lines", "members": members, "steps": steps,
        "stumps": {
            "SB": {"axis": "what", "opens": NAMES[m1],
                   "said_out_loud": "the door counters miss passages when many people use a door at once, more on the way out than on the way in",
                   "steps_left": 4, "precedents": ["L48", "L26", "L56"],
                   "sides": {"over": M(loss(over_b, eg, G))},
                   "one_fact_shortcut": {"members": M(loss(Brt[sb_one], eg, G)),
                                         "figures": {S1F % nm: float(Brt[sb_one][c].sum()) for c, nm in enumerate(NAMES)}}},
            "SE": {"axis": "when", "opens": NAMES[m2],
                   "said_out_loud": "fewer riders are recorded without a fare once a uniformed team is seen, at each later stop of the same "
                                    "vehicle and as a sweep goes on",
                   "steps_left": 4, "precedents": ["L56", "L57", "L58"],
                   "sides": {"over": M(loss(Bg, over_e, G))},
                   "one_fact_shortcut": {"members": M(loss(Bg, ER[se_one], G)),
                                         "figures": {S2F % nm: float(rshare(Braw, ER[se_one])[c]) for c, nm in enumerate(NAMES)}}}},
        "lattice": {k: M(v) for k, v in lat.items()},
        "falsification": fals,
        "run_routes": {k: M(v) for k, v in run.items()},
        "figures": figures,
    }
    if verbose:
        pct = lambda a, b: np.round(100 * (a / b - 1), 1)
        # ---- the three independent steps: each figure's golden and band, and where each route lands
        print("  THE THREE INDEPENDENT STEPS (v6): each step's figures by corridor, golden [band], and each route's figure")
        for lab, fmt, rt, gold in (("S1 boardings 2026, thousand", S1F, dict({"SB lost (recorded)": Braw.sum(1)}, **{k: v.sum(1) for k, v in b_rt.items()}), s1g),
                                   ("S2 no-fare rate with no inspector about, per cent", S2F, dict({"SE lost (recorded, stratified)": rshare(Braw, ER["stratified"])}, **e_rt), s2g)):
            fs = {f["id"]: f for f in figures}
            print("     %s" % lab)
            print("       %-34s %s" % ("golden", "  ".join("%s %.4g [%.4g to %.4g]" % (nm[:5], gold[c], fs[fmt % nm]["band"][0], fs[fmt % nm]["band"][1]) for c, nm in enumerate(NAMES))))
            for k, v in rt.items():
                inside = sum(1 for c, nm in enumerate(NAMES) if corelib._earned_v6(dict(golden=gold[c], band=fs[fmt % nm]["band"]), float(v[c])))
                print("       %-34s %s  | %d of 8 inside" % (k, "  ".join("%s %+.1f%%" % (nm[:5], 100 * (v[c] / gold[c] - 1)) for c, nm in enumerate(NAMES)), inside))
        print("     S3 2027 factor (the plan's filed basis): %s" % "  ".join("%s %.3f" % (nm[:5], s3g[c]) for c, nm in enumerate(NAMES)))
        for how in PLAN_HOW[1:]:
            v = plan_factor(G["plan"], how)
            print("       %-34s %s  | %d of 8 equal; calls %s" % (how, "  ".join("%s %.3f" % (nm[:5], v[c]) for c, nm in enumerate(NAMES)),
                                                              int((v == s3g).sum()), funded((Bg * eg).sum(1) * v * G["fare"], line)))
        PL = G["plan"]; hrs = G["route_hours"]
        print("       2026 weekday service hours by route: %s" % "  ".join("%d:%s %.2f" % (k, NAMES[PL["corr"][k]][:3], hrs[k]) for k in range(16)))
        print("       the plan's changes: %s" % "; ".join(
            "%s route %d %s %s" % (NAMES[PL["corr"][x["k"]]], x["k"], x["month"],
                                   ("%+d trips each way in band %s" % (x["dn"], BANDS[x["band"]][0])) if x["kind"] == "trips" else ("%+d minutes on every trip" % x["dmin"]))
            for x in PL["changes"]))
        # ---- each step left out alone and in pairs, with the call and the v6 price
        loss_g = lambda Bx, rt, gr: (Bx * rt).sum(1) * gr * G["fare"]
        g_wrong = plan_factor(G["plan"], "full_year")
        print("  STEPS LEFT OUT (step 1 left out: boardings as recorded; step 2: the recorded rate stratified by corridor and band; "
              "step 3: every timetable change counted for the whole year), the call and the v6 price")
        for lab, l1, l2, l3 in (("none (the golden)", 0, 0, 0), ("step 1", 1, 0, 0), ("step 2", 0, 1, 0), ("step 3", 0, 0, 1),
                                ("steps 1 and 2", 1, 1, 0), ("steps 1 and 3", 1, 0, 1), ("steps 2 and 3", 0, 1, 1), ("all three", 1, 1, 1)):
            Bx = Braw if l1 else Bg; rt = ER["stratified"] if l2 else eg; gr = g_wrong if l3 else G["growth"]
            L = loss_g(Bx, rt, gr); vals = {}
            for c, nm in enumerate(NAMES):
                vals[S1F % nm] = float(Bx[c].sum()); vals[S2F % nm] = float(rshare(Braw, rt)[c]); vals[S3F % nm] = float(gr[c])
            ok, sc = v6_price(spec, M(L), vals)
            print("     %-20s funds %-5s %-5s earns %3.0f   lost fares %s" % (lab, funded(L, line), "right" if ok else "wrong", sc, np.round(L, 1).tolist()))
        gset = funded(golden, line)
        print("seed %d  checks %d in %d rows (%d rows in %d sweeps keyed from paper); roles: counters member %s, inspection member %s, near misses %s and %s" % (
            seed, int(D[:, 5].sum()), len(D), int(G["paper"].sum()) if "paper" in G else -1,
            len(np.unique(G["sweep"][G["paper"]])) if "paper" in G else -1, NAMES[m1], NAMES[m2], NAMES[near], NAMES[G["near2"]]))
        print("  %-8s %8s %8s %8s %7s | boardings k: truth golden raw%% | no-fare %%: truth golden recorded%%" % ("corridor", "line", "truth", "golden", "g/line"))
        et, egs, es = share(G["Bt"], G["p0"]), share(Bg, eg), share(Bg, ER["stratified"])
        for c, nm in enumerate(NAMES):
            print("  %-8s %8.1f %8.1f %8.1f %7.3f | %7.0f %7.0f %6.1f | %5.2f %5.2f %6.1f" % (
                nm, line[c], truth[c], golden[c], golden[c] / line[c], G["Bt"][c].sum(), Bg[c].sum(), 100 * G["rawerr"][c],
                100 * et[c], 100 * egs[c], 100 * (es[c] / egs[c] - 1)))
        # ---- the counter step: every rebuild, its test and where it lands
        print("  COUNTER REBUILDS (admitted: closing gap within %.2f of the base's, type disagreement at most %.1f per 100, no fitted curve more than %.1f per cent "
              "of true passages off zero at one passage per door)" % (GAP_MAX, DEV_MAX, QUIET_MAX))
        print("     %-58s %7s %6s %6s %6s %-8s %6s %s" % ("rebuild", "gap/100", "ratio", "type", "quiet", "verdict", NAMES[m1][:5] + " k", "loss % off golden by corridor; call"))
        for t in G["BT"]:
            L = loss(t["B"], eg, G)
            print("     %-58s %7.2f %6.2f %6.1f %6.2f %-8s %6.0f %s %s" % (t["name"][:58], t["gap"], t["ratio"], t["dev"], t["quiet"],
                  "ADMITTED" if t["admitted"] else "REFUSED", t["B"][m1].sum(), pct(L, golden).tolist(), funded(L, line)))
        ta = [t for t in G["BT"] if t["admitted"]]; tr = [t for t in G["BT"] if not t["admitted"]]
        print("     admitted %d of %d: largest gap ratio %.2f, largest type disagreement %.1f; refused: smallest gap ratio among those refused on the gap %.2f, "
              "smallest type disagreement among those refused on type %.1f; sets filed by the refused: %s" % (
                  len(ta), len(G["BT"]), max(t["ratio"] for t in ta), max(t["dev"] for t in ta),
                  min([t["ratio"] for t in tr if t["ratio"] > GAP_MAX] or [float("nan")]), min([t["dev"] for t in tr if t["dev"] > DEV_MAX] or [float("nan")]),
                  ", ".join(sorted(set(funded(loss(t["B"], eg, G), line) for t in tr)))))
        print("     the fitted curves at one passage per door, per cent of true passages (negative is an over-count), sensor type A to D, way in then way out, "
              "for the rebuilds refused on it:")
        for t in tr:
            if t["quiet"] > QUIET_MAX:
                print("        %-40s %s  largest in absolute value %.2f" % (t["name"][:40], np.round(t["quiet8"], 2).tolist(), t["quiet"]))
        print("     the base curve (per cent of true passages missed, by load on a door 4, 7, 11, 16, 24; way in then way out):")
        for tt in range(4):
            co = G["F0"]["C"][tt]; g = gform(np.array([4.0, 7.0, 11.0, 16.0, 24.0]), G["F0"]["form"])
            print("        type %s  in %s  out %s" % ("ABCD"[tt], np.round(100 * (1 - 1 / (1 + co[0] @ g)), 1).tolist(), np.round(100 * (1 - 1 / (1 + co[1] @ g)), 1).tolist()))
        ng = len(set((c["route"], c["d"], c["band"], c["vt"]) for c in W["cells"]))
        below = np.mean([c["off"].sum() < c["on"].sum() for c in W["cells"]])
        agg = [(sum(c["on"].sum() for c in W["cells"] if c["vt"] == tt), sum(c["off"].sum() for c in W["cells"] if c["vt"] == tt)) for tt in range(4)]
        print("     the counter rows as recorded: %d trip groups in %d year groups (route, direction, band, sensor type) of %d stop rows; passages out below passages "
              "in on %.1f per cent of trip groups; out under in by sensor type A to D, per cent of passages in: %s" % (
                  len(W["cells"]), ng, sum(len(c["on"]) for c in W["cells"]), 100 * below, "  ".join("%.1f" % (100 * (1 - f_ / o_)) for o_, f_ in agg)))
        print("  COUNTER ROUTES, the same two statistics (closing gap per 100; type disagreement per 100; type A over D by band); vendor is the filed bench "
              "tolerance of %.0f per cent laid flat:" % (100 * SPEC_TOL))
        for h in ("truth", "golden", "raw", "to_mean", "to_max", "vendor", "crowd_flat", "xtype_bal"):
            print("     %-12s gap %6.2f  type %5.1f  A/D %s  %s boardings %.0f" % (h, cs[h]["gap"], cs[h]["dev"], np.round(cs[h]["tab"][0], 3).tolist(), NAMES[m1], cs[h]["B"][m1].sum()))
        # ---- the condition step
        lt = ET[0]["link_test"]
        print("  CONDITION REBUILDS (base deviance %.1f on %d terms, scale %.3f; one test, the likelihood ratio on the check rows at %.2f: a rebuild the rows reject "
              "is REFUSED; one that adds terms is ADMITTED only when the rows support what it adds, all of it against the base and each freed effect given the rest; "
              "unsupported, it is BANDED when it frees effects across the network, by corridor or by time band, and REFUSED when it splits an effect inside a "
              "corridor by part of the day)" % (ET[0]["dev"], ET[0]["p"], scale, P_MIN))
        print("     the base's own link: the square of its predictor takes %.2f off the scaled deviance, p %.2g" % lt)
        print("     %-58s %5s %8s %8s %7s %6s %-16s %-8s %7s %6s %s" % ("rebuild", "terms", "scaled d", "p", "AIC", "plain", NAMES[tight][:6] + " se", "verdict", "profile",
              NAMES[m2][:5] + " %", "loss % off golden by corridor; call"))
        for t in ET:
            L = loss(Bg, t["rate"], G); se = t["se"]
            print("     %-58s %+5d %+8.1f %8.2g %7s %6s %-16s %-8s %7.2f %6.2f %s %s" % (
                t["name"][:58], t["df"], t["d"], t["pval"], "" if t["aic"] is None else "%+.1f" % t["aic"], "" if t["thin"] is None else "%d" % t["thin"],
                "" if se is None or not FREE.search(t["v"]) else "%.2f to %.2f" % (se[tight].min(), se[tight].max()), t["verdict"].upper(),
                t["gap"], 100 * share(Bg, t["rate"])[m2], pct(L, golden).tolist(), funded(L, line)))
        print("     columns: terms and scaled d against the base (for a logit row, d is what the square of its own predictor takes off); p the deciding test's "
              "(the weakest of a rebuild's tests where it has several); AIC the change in deviance plus twice the added terms; plain the fewest "
              "plain-clothes checks behind any group an effect is freed for; %s se the standard error of the log of the rebuild's reading over %s's four bands "
              "(the base's: %.2f to %.2f)" % (NAMES[tight], NAMES[tight], ET[0]["se"][tight].min(), ET[0]["se"][tight].max()))
        for lab, sel in (("admitted", lambda t: t["admitted"]), ("banded", lambda t: t["banded"]), ("refused", lambda t: t["verdict"] == "refused")):
            rows = [t for t in ET if sel(t)]; Ls = [loss(Bg, t["rate"], G) for t in rows]
            print("     %s %d: sets filed on the base counters %s; %s %.2f to %.2f per cent; %s %.1f to %.1f" % (
                lab, len(rows), ", ".join(sorted(set(funded(L, line) for L in Ls))), NAMES[m2], 100 * min(share(Bg, t["rate"])[m2] for t in rows),
                100 * max(share(Bg, t["rate"])[m2] for t in rows), NAMES[tight], min(L[tight] for L in Ls), max(L[tight] for L in Ls)))
        movers = [t for t in ET if funded(loss(Bg, t["rate"], G), line) != gset]
        print("     rebuilds that file another set on the base counters (%d, every one refused: %s):" % (len(movers), all(t["verdict"] == "refused" for t in movers)))
        for t in movers:
            L = loss(Bg, t["rate"], G)
            print("        %-58s %s  %s %.1f against %.1f; %s" % (t["name"][:58], funded(L, line), NAMES[tight], L[tight], line[tight], t["why"]))
        closest = sorted([t for t in ET if t["verdict"] == "refused" and t["aic"] is not None], key=lambda t: t["pval"])[:6]
        print("     the refused extensions nearest to support (smallest deciding p):")
        for t in closest:
            L = loss(Bg, t["rate"], G)
            print("        %-58s p %.3g  %s  %s %.1f; %s" % (t["name"][:58], t["pval"], funded(L, line), NAMES[tight], L[tight], "; ".join("%s: %.1f, p %.3g" % (x[0], x[2], x[3]) for x in t["tests"])))
        byv = {t["v"]: t for t in ET}; inc = []
        for e, nm in (("d", "dress"), ("h", "hours")):
            for g, lab in (("cell", "by time band"), ("peak", "by peak and off-peak")):
                hi, lo = byv["free(%s@%s)" % (e, g)], byv["free(%s@corr)" % e]; dd = (lo["dev"] - hi["dev"]) / scale; k = hi["p"] - lo["p"]
                inc.append("%s %s %.1f on %d terms, p %.2g" % (nm, lab, dd, k, chi2_sf(dd, k)))
        print("     a split inside a corridor's day read as an increment over the same effect by corridor (not the rule's test, which takes the whole "
              "effect's terms): %s" % "; ".join(inc))
        print("  CONDITION ROUTES, the condition profile per 100 recorded: %s" % "  ".join("%s %.2f" % kv for kv in pg.items()))
        # ---- the two other readings of the same fit, and what the check rows show about the condition
        cp = condition_pins(D); uh = [t for t in ET if t["name"] == "dress by hours"][0]
        print("  THE READING CONDITION: the joint fit read at plain clothes, first stop, hour zero is the golden (%s %.2f per cent, set %s)" % (NAMES[m2], 100 * e2g, gset))
        for lab, key in (("a uniformed team, first stop, hour zero", "read_uniformed"), ("plain clothes, first stop, hour one", "read_hour_one")):
            L = loss(Bg, ER[key], G)
            print("     read at %-40s %s %.2f per cent; losses %s; set %s" % (lab + ":", NAMES[m2], 100 * share(Bg, ER[key])[m2], np.round(L, 1).tolist(), funded(L, line)))
        print("     the check rows at the boarding stop, one to under two hours into a sweep: plain-clothes checks record %.2f per cent with no valid fare "
              "(%d checks, %.1f riders a check), uniformed teams %.2f (%d checks, %.1f riders a check); plain over uniformed by corridor %s; by stop order 0 to 4 %s"
              % (cp["plain"], cp["checks"][0], cp["riders"][0], cp["uniformed"], cp["checks"][1], cp["riders"][1], np.round(cp["by_corridor"], 2).tolist(),
                 np.round(cp["by_stop"], 2).tolist()))
        print("     the earliest plain-clothes check sits %.2f hours into its sweep; uniformed checks at the first stop inside a sweep's first quarter hour: %d; "
              "the dress by hours term takes %.1f off the scaled deviance on 1 term (p %.2g)" % (cp["first_plain"], cp["early_uniformed"], -uh["d"], uh["tests"][0][3]))
        # ---- the cross
        calls = sorted(set(funded(f, line) for f in family)); is_adm = np.array([te["admitted"] for tb, te in cross])
        print("  THE BATTERY: %d admitted counter rebuilds x (%d admitted + %d banded share rebuilds) = %d variants beside the golden; calls filed: %s" % (
            len(BA), len(EA), len(EB), len(family), ", ".join(calls)))
        print("     %-8s %8s %8s %8s %8s   least room to the line (per cent), the variant   | the admitted alone: min, max, least room" % ("corridor", "golden", "min", "max", "line"))
        for c, nm in enumerate(NAMES):
            side = fam[:, c] - line[c]; j = int(np.argmin(np.abs(side))); fa = fam[is_adm, c]; sa = fa - line[c]
            print("     %-8s %8.1f %8.1f %8.1f %8.1f   %+5.1f  %s x %s   | %.1f, %.1f, %+.1f" % (nm, golden[c], fam[:, c].min(), fam[:, c].max(), line[c], 100 * side[j] / line[c],
                  cross[j][0]["name"], cross[j][1]["name"], fa.min(), fa.max(), 100 * sa[int(np.argmin(np.abs(sa)))] / line[c]))
        print("  family spread %% of golden (max abs): %s" % np.round(100 * np.abs(fam / golden - 1).max(0), 1).tolist())
        # the refused share rebuilds crossed the same way: where they would put the tight corridor
        worst = []
        for te in ET:
            if te["verdict"] == "refused":
                x = max(loss(tb["B"], te["rate"], G)[tight] for tb in BA) if golden[tight] < line[tight] else min(loss(tb["B"], te["rate"], G)[tight] for tb in BA)
                worst.append((x, te["name"]))
        over = [w for w in worst if (w[0] >= line[tight]) != (golden[tight] >= line[tight])]
        print("     refused share rebuilds that put %s across its line of %.1f on some admitted counter rebuild: %d of %d (%s)" % (
            NAMES[tight], line[tight], len(over), len(worst), "; ".join("%s %.1f" % (nm, x) for x, nm in sorted(over, reverse=True)) or "none"))
        # what the logit rows would do to the bands if they were admitted
        lg = [t for t in ET if "logit" in t["v"]]
        fam_l = np.array(family + [loss(tb["B"], te["rate"], G) for tb in BA for te in lg])
        bl = [band_of(golden[c], fam_l[:, c], line[c]) for c in range(R)]
        print("  THE LOGIT LINK: refused on its link test; on the base counters its figures sit %s; were the %d logit rows admitted the calls would stay %s and "
              "the bands would read %s (C2 %.2f to %.2f)" % (
                  "inside every band" if all(bands[c][0] <= loss(Bg, t["rate"], G)[c] <= bands[c][1] for t in lg for c in range(R)) else "outside a band",
                  len(lg), ", ".join(sorted(set(funded(f, line) for f in fam_l))),
                  "; ".join("%s %.1f to %.1f" % (nm, bl[c][0], bl[c][1]) for c, nm in enumerate(NAMES) if np.abs(np.array(bl[c]) - np.array(bands[c])).max() > 0.05),
                  100 * band_of(e2g, e2_fam + [float(share(tb["B"], te["rate"])[m2]) for tb in BA for te in lg])[0],
                  100 * band_of(e2g, e2_fam + [float(share(tb["B"], te["rate"])[m2]) for tb in BA for te in lg])[1]))
        print("  routes, %% off the golden by corridor:")
        for k, v in list(lat.items()) + list(routes.items()) + list(run.items()):
            print("     %-68s %s %s" % (k, pct(v, golden).tolist(), funded(v, line)))
        print("  the same in CAD thousand by corridor, with the truth, the family's range, the one-fact shortcuts and the over-corrections:")
        ext = [("truth", truth), ("golden", golden), ("family min", fam.min(0)), ("family max", fam.max(0))] + list(lat.items()) + list(routes.items()) + list(run.items()) + [
            ("one-fact SB", loss(Brt[sb_one], eg, G)), ("one-fact SE", loss(Bg, ER[se_one], G)), ("over SB", loss(over_b, eg, G)), ("over SE", loss(Bg, over_e, G))]
        for k, v in ext:
            print("     %-68s %s" % (k, np.round(v, 1).tolist()))
        print("  %s boardings 2026 (thousand) by counter route: %s" % (NAMES[m1], "  ".join("%s %.0f" % (h, Brt[h][m1].sum()) for h in Brt)))
        print("  %s no-fare rate (per cent) by inspection route: %s" % (NAMES[m2], "  ".join("%s %.2f" % (h, 100 * share(Bg, ER[h])[m2]) for h in ER)))
        print("  across the battery: %s boardings %.0f to %.0f thousand; %s rate %.2f to %.2f per cent (with SB lost it reads %.2f)" % (
            NAMES[m1], min(b1_fam), max(b1_fam), NAMES[m2], 100 * min(e2_fam), 100 * max(e2_fam), 100 * share(Brt["raw"], eg)[m2]))
        n_all, f_all = cells(D, np.ones(len(D), bool))
        print("  the recorded rate: fewest riders checked in a corridor and band %d (no band falls back); the network factor weighted by the golden "
              "boardings %.3f, by checks %.3f, by the larger-side boardings %.3f" % (int(n_all.min()), (Bg * eg).sum() / (Bg * ER["stratified"]).sum(),
              (eg[D[:, 0].astype(int), D[:, 1].astype(int)] * D[:, 5]).sum() / D[:, 6].sum(), (Brt["to_max"] * eg).sum() / (Brt["to_max"] * ER["stratified"]).sum()))
        up = egs / es - 1
        print("  the recorded rate under the fitted by corridor %.1f to %.1f per cent (the fitted over the recorded by %.1f to %.1f per cent)" % (
            100 * (1 - es / egs).min(), 100 * (1 - es / egs).max(), 100 * up.min(), 100 * up.max()))
        print("  one-fact shortcuts: SB %s (%s boardings %+.1f%%), SE %s (%s rate %+.1f%%, call %s)" % (
            sb_one, NAMES[m1], 100 * (Brt[sb_one][m1].sum() / b1g - 1), se_one, NAMES[m2], 100 * (share(Bg, ER[se_one])[m2] / e2g - 1),
            funded(loss(Bg, ER[se_one], G), line)))
        print("  falsification, counters part (closing gap + type disagreement, per 100): %s" % "  ".join("%s %.2f" % kv for kv in sym.items()))
        # ---- every route and setting on the v6 rubric: each step's figures inside their bands (stretched by half again about
        # the golden, never under the 3 per cent floor, as corelib prices them) and the call; step 3 is the plan's basis
        print("  BANDS (the battery's range and a quarter of its width each side): %s" % "; ".join(
            "%s %s" % (f["id"], "%.4g to %.4g" % tuple(f["band"]) if f.get("band") else "exact") for f in figures))
        print("  EVERY ROUTE AND SETTING ON THE V6 RUBRIC (instruction following 10, the call 15, step 1 27.5, step 2 27.5, step 3 20; a "
              "figure is earned inside its band stretched by half again about the golden, never under 3 per cent each side):")
        priced = [("SB lost (boardings as recorded, the golden rate)", Brt["raw"], eg), ("SE lost (the golden boardings, the recorded rate)", Bg, ER["stratified"]),
                  ("reflex (both lost)", Brt["raw"], ER["stratified"]), ("direct", Brt["raw"], ER["raw"]), ("rigorous", Brt["to_mean"], ER["standard_reg"]),
                  ("generous (larger side, the network factor weighted by boardings)", Brt["to_max"], nfb(Brt["to_max"])),
                  ("generous, the network factor weighted by checks", Brt["to_max"], ER["network_factor"]),
                  ("generous, each condition's ratio multiplied", Brt["to_max"], ER["marginal_ratios"]),
                  ("generous, the largest corridor correction everywhere", Brt["top_flat"], ER["network_factor"]),
                  ("calibrated", Brt["xtype_bal"], ER["pooled_clean_ratio"]), ("calibrated, own clean cell", Brt["xtype_bal"], ER["cut_clean_cell"]),
                  ("hedge", Brt["raw"], ER["stratified"]), ("cutoff", Brt["crowd_flat"], ER["cut_first_stop"]),
                  ("cutoff, first stop in the first hour", Brt["crowd_flat"], ER["cut_early_first"]), ("cutoff, plain clothes only", Brt["crowd_flat"], ER["cut_plain"]),
                  ("cutoff, clean cell", Brt["crowd_flat"], ER["cut_clean_cell"]), ("cutoff, larger side and first stop", Brt["to_max"], ER["cut_first_stop"]),
                  ("cutoff, the earliest plain-clothes checks", Brt["crowd_flat"], ER["cut_plain_earliest"]),
                  ("the earliest plain-clothes checks with the golden boardings", Bg, ER["cut_plain_earliest"]),
                  ("the golden fit read at a uniformed team, first stop, hour zero", Bg, ER["read_uniformed"]),
                  ("the golden fit read at plain clothes, first stop, hour one", Bg, ER["read_hour_one"]),
                  ("one-fact SB (%s) with the golden rate" % sb_one, Brt[sb_one], eg), ("one-fact SE (%s) with the golden boardings" % se_one, Bg, ER[se_one]),
                  ("the golden with the first refused log curve (log above 3)", [x for x in G["BT"] if x["name"] == "log above 3"][0]["B"], eg)]
        for nm, Bx, rt in priced:
            L = loss(Bx, rt, G); vals = {}
            for c_, n_ in enumerate(NAMES):
                vals[S1F % n_] = float(Bx[c_].sum()); vals[S2F % n_] = float(rshare(Bx, rt)[c_]); vals[S3F % n_] = float(s3g[c_])
            ok, sc = v6_price(spec, M(L), vals)
            k1, k2 = step_kept(spec, vals, "S1")[0], step_kept(spec, vals, "S2")[0]
            print("     %-68s call %-5s %-5s step 1 %d of 8, step 2 %d of 8, step 3 8 of 8; earns %3.0f" % (
                nm, funded(L, line), "right" if ok else "wrong", k1, k2, sc))
        # ---- every rebuild's one-line definition and the sentence of its verdict
        print("  DEFINITIONS, counter rebuilds:")
        for t in G["BT"]:
            print("     %s: %s%s" % (t["name"], t["defn"], "" if t["admitted"] else " | refused: " + t["why"]))
        print("  DEFINITIONS, share rebuilds:")
        for t in ET:
            print("     %s: %s | %s: %s" % (t["name"], t["defn"], t["verdict"], t["why"]))
    return spec


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "sweep":
        import contextlib
        import io
        for sd in [int(x) for x in sys.argv[2:]] or [SEED] + list(range(3302, 3310)):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = corelib.run(core(sd, verbose=False))
            last = [ln for ln in buf.getvalue().splitlines() if ln.strip()][-1]
            fails = [ln.strip()[:150] for ln in buf.getvalue().splitlines() if ln.strip().startswith("FAIL")]
            print("seed %d: %s%s" % (sd, last, ("  | " + " | ".join(fails)) if fails else ""))
        sys.exit(0)
    sys.exit(corelib.run(core(SEED)))
