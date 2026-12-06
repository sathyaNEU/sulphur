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

Standard library and numpy only. Nothing here reads a prompt: it is arithmetic on this world's arrays.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills", "stumping"))
import corelib  # noqa: E402

SEED = int(os.environ.get("CORE_SEED", "3301"))
NAMES = ["Ashby", "Brook", "Calder", "Dunmore", "Elm", "Fenner", "Garrow", "Holt"]
R, B = 8, 4
RHO = 0.60                      # the business case's recoverable share of lost fare revenue (filed)
STOP_COST, TEAM_COST = 1.9, 45.0  # CAD thousand a year: per stop the team has to cover, and the team itself

# ----------------------------------------------------------------------------------------------- counters world
BANDS = [("am", 85, 0.234), ("mid", 40, 0.416), ("pm", 70, 0.234), ("eve", 16, 0.116)]
MIRROR = {0: 2, 1: 1, 2: 0, 3: 3}
TYPES = [dict(doors=2, sev=1.35), dict(doors=2, sev=1.0), dict(doors=3, sev=1.0), dict(doors=4, sev=0.7)]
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
    cells = []
    for k, Rt in enumerate(routes):
        S = Rt["S"]; w_res = Rt["base"]; w_hub = Rt["hub"] * 6.0 + 0.15 * Rt["base"]; sch = Rt["school"]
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
                T = int(trips_year * sh)
                N = r.poisson(mu_d * Rt["mu"] * r.lognormal(0, 0.25, T))
                OD = r.multinomial(N, P.ravel()).reshape(T, S, S)
                bt = OD.sum(2); at = OD.sum(1)
                tp = r.choice(4, T, p=Rt["tmix"])
                veh = np.empty(T, int)
                for t in range(4):
                    m = tp == t; pool = np.flatnonzero(vtype == t); veh[m] = r.choice(pool, m.sum())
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
    return dict(cells=cells, routes=routes, corr=corr)


def basis(x, kn=KN):
    return np.array([np.clip((x - kn[k]) / (kn[k + 1] - kn[k]), 0, 1) for k in range(len(kn) - 1)])


def intensity(W, per="rdbt"):
    acc = {}
    for c in W["cells"]:
        key = (c["route"], c["d"], c["band"], c["vt"]) if per == "rdbt" else (c["route"], c["d"], c["band"])
        a = acc.setdefault(key, [0, 0.0, 0.0]); a[0] += c["n"]; a[1] = a[1] + c["on"] + c["off"]; a[2] += c["n"] * c["doors"]
    for c in W["cells"]:
        key = (c["route"], c["d"], c["band"], c["vt"]) if per == "rdbt" else (c["route"], c["d"], c["band"])
        n, s, nd = acc[key]; c["x"] = s / n / c["doors"] if per == "rdbt" else s / nd


def fit_miss(W, kn=KN, pool=False, group="rdbt", wt="sqrt", months=None, per="rdbt", ridge=0.0):
    """The miss by passages per door, a piecewise-linear curve per sensor type for boardings and for alightings,
    fitted so that every (route, direction, band, type) group's corrected boardings equal its corrected alightings."""
    intensity(W, per); K = len(kn) - 1; agg = {}
    for c in W["cells"]:
        if months is not None and c["month"] not in months:
            continue
        key = (c["route"], c["d"], c["band"], c["vt"]) + ((c["month"],) if group == "month" else ())
        Bm = basis(c["x"], kn); a = agg.setdefault(key, [np.zeros(K), np.zeros(K), 0.0, 0.0, c["vt"]])
        a[0] += Bm @ c["on"]; a[1] += Bm @ c["off"]; a[2] += c["on"].sum(); a[3] += c["off"].sum()
    C = {}
    for t in ([None] if pool else range(4)):
        rows = [v for v in agg.values() if pool or v[4] == t]
        A = np.array([v[0] for v in rows]); Bf = np.array([v[1] for v in rows])
        on = np.array([v[2] for v in rows]); off = np.array([v[3] for v in rows])
        y = -(on - off); X = np.hstack([A, -Bf])
        ww = 1 / np.sqrt(on + off) if wt == "sqrt" else (1 / (on + off) if wt == "inv" else np.ones(len(y)))
        Xw = X * ww[:, None]; yw = y * ww
        if ridge:
            Xw = np.vstack([Xw, ridge * np.eye(X.shape[1])]); yw = np.r_[yw, np.zeros(X.shape[1])]
        co = np.linalg.lstsq(Xw, yw, rcond=None)[0]
        C[t] = (co[:K], co[K:])
    return dict(C=C, kn=kn, pool=pool, per=per)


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


def corrected(c, how, F=None, ref=None):
    on, off = c["on"], c["off"]
    if how == "truth":
        return c["b"], c["a"]
    if how == "raw":
        return on, off
    if how == "to_mean":                       # the textbook balance: both sides scaled to their mean
        s = (on.sum() + off.sum()) / 2; return on * s / max(on.sum(), 1), off * s / max(off.sum(), 1)
    if how == "to_max":                        # the larger side taken as right
        s = max(on.sum(), off.sum()); return on * s / max(on.sum(), 1), off * s / max(off.sum(), 1)
    if how == "vendor":                        # the usual counter specification as one multiplication
        return on * 1.02, off * 1.02
    if how == "crowd_flat":                    # busy doors raised by a flat tenth, then closed on the mean
        m = c["x"] > 5.0; o = on * np.where(m, 1.10, 1.0); f = off * np.where(m, 1.10, 1.0)
        s = (o.sum() + f.sum()) / 2; return o * s / max(o.sum(), 1), f * s / max(f.sum(), 1)
    if how == "golden":
        co = F["C"][None if F["pool"] else c["vt"]]; Bm = basis(c["x"], F["kn"])
        o = on * (1 + co[0] @ Bm); f = off * (1 + co[1] @ Bm)
        s = (o.sum() + f.sum()) / 2; return o * s / max(o.sum(), 1), f * s / max(f.sum(), 1)
    if how == "xtype_bal":                     # every sensor type scaled stop by stop to the newest type, then balanced
        k = ref.get((c["route"], c["d"], c["band"]))
        if k is None:
            o, f = on, off
        else:
            mine = ref[(c["route"], c["d"], c["band"], c["vt"])]
            so = np.where(mine[0] > 0, k[0] / np.maximum(mine[0], 1e-9), 1.0); sf = np.where(mine[1] > 0, k[1] / np.maximum(mine[1], 1e-9), 1.0)
            o, f = on * so, off * sf
        s = (o.sum() + f.sum()) / 2; return o * s / max(o.sum(), 1), f * s / max(f.sum(), 1)
    raise KeyError(how)


def boardings(W, how, **kw):
    """Boardings by corridor and band (thousands a year)."""
    out = np.zeros((R, B))
    for c in W["cells"]:
        o, f = corrected(c, how, **kw); out[W["corr"][c["route"]], c["band"]] += o.sum()
    return out / 1e3


def symmetry(W, how, **kw):
    """At one stop over a month, both directions together, people boarding and people alighting match: the gap per
    100 passages. A statistic of the counters' own rows; no file holds the true boardings."""
    acc = {}
    for c in W["cells"]:
        o, f = corrected(c, how, **kw)
        a = acc.setdefault((c["route"], c["month"]), [np.zeros(len(o)), np.zeros(len(o))])
        a[0][c["stop"]] += o; a[1][c["stop"]] += f
    num = sum(np.abs(a[0] - a[1]).sum() for a in acc.values()); den = sum((a[0] + a[1]).sum() for a in acc.values())
    return 100 * num / den


def type_spread(W, how, **kw):
    """Sensor types on the same stop, band and direction carry the same riders: the spread of boardings and
    alightings per trip between each older type and the newest, per 100. Again the counters' own rows."""
    acc = {}
    for c in W["cells"]:
        o, f = corrected(c, how, **kw)
        a = acc.setdefault((c["route"], c["d"], c["band"], c["vt"]), [0, 0.0, 0.0]); a[0] += c["n"]; a[1] = a[1] + o; a[2] = a[2] + f
    num = den = 0.0
    for (r_, d, b, t), (n, o, f) in acc.items():
        k = acc.get((r_, d, b, 3))
        if t == 3 or k is None or k[0] < 200 or n < 200:
            continue
        w = min(n, k[0]); num += w * (np.abs(o / n - k[1] / k[0]).sum() + np.abs(f / n - k[2] / k[0]).sum())
        den += w * (o / n + k[1] / k[0] + f / n + k[2] / k[0]).sum() / 2
    return 100 * num / den


FAM_B = [("base", {}), ("pooled types", dict(pool=True)), ("monthly cells", dict(group="month")), ("unweighted", dict(wt="none")),
         ("inverse weights", dict(wt="inv")), ("knots 2,5,9,14,24", dict(kn=np.array([2.0, 5, 9, 14, 24]))),
         ("knots 1.5,3,5,8,12,24", dict(kn=np.array([1.5, 3, 5, 8, 12, 24.0]))),
         ("knots 2.5,4.5,7.5,11,16,24", dict(kn=np.array([2.5, 4.5, 7.5, 11, 16, 24.0]))),
         ("first half year", dict(months=range(0, 6))), ("second half year", dict(months=range(6, 12))),
         ("intensity over all types", dict(per="rdb")), ("light ridge", dict(ridge=0.5)),
         ("knots 2,3.5,5.5,8,11,15,24", dict(kn=np.array([2, 3.5, 5.5, 8, 11, 15, 24.0])))]

# --------------------------------------------------------------------------------------------- inspection world
D0, S1, S0, LAM = 0.22, 0.17, 0.09, 0.13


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


def inspection_rows(seed, p0, dep, scale=9.0):
    """One row per team, vehicle and stop over three years of sweeps: corridor, band, uniformed, stop order, hours
    into the sweep, riders checked, riders with no valid fare (and the mean the world drew them from, kept out of
    every estimator). A sweep is opened by a uniformed team; on a share of sweeps a plain-clothes pair is sent out
    to join it once it has been running for an hour or more."""
    r = np.random.default_rng(seed + 11)
    trunk = dep["trunk"]
    nsw = (r.uniform(70, 130, R) * (0.6 + 0.9 * trunk) * scale).astype(int)
    out = []
    for i in range(R):
        ns = int(nsw[i])
        dur = np.clip(r.gamma(4, (0.5 + 1.3 * trunk[i]) / 4 * 2.4, ns), 0.5, 6.5)
        bstart = r.choice(B, ns, p=[0.22, 0.50, 0.23, 0.05] if trunk[i] < 0.5 else [0.20, 0.38, 0.30, 0.12])
        cov = r.random(ns) < dep["covert"][i]
        for u in (1, 0):
            idx = np.arange(ns) if u else np.flatnonzero(cov)
            t0 = np.zeros(len(idx)) if u else r.uniform(1.0, 2.5, len(idx))
            gaps = r.uniform(0.2, 0.45, (len(idx), 36)); t = t0[:, None] + np.cumsum(gaps, 1) - gaps
            ok = t < dur[idx][:, None]
            sh = t[ok]; bs = bstart[np.repeat(idx, ok.sum(1))]
            sb = np.minimum(B - 1, bs + ((sh > 3.0) & (bs < 2)))
            K = 1 + r.poisson((0.3 + 3.2 * trunk[i]) * (1.0 if u else 0.5), len(sh))
            fr = np.exp(r.normal(-0.02, 0.20, len(sh)))          # the vehicle's own riders
            rep = np.repeat(np.arange(len(sh)), K); k = np.arange(K.sum()) - np.repeat(np.cumsum(K) - K, K)
            n = np.maximum(1, r.poisson((22 - 9 * trunk[i]) * 0.75 ** k))
            h = sh[rep]; b = sb[rep]
            pr = np.minimum(0.95, p0[i, b] * fr[rep] * (1 - dep["d0"][i] * u) * np.exp(-(S1 if u else S0) * k) * np.exp(-LAM * h))
            out.append(np.column_stack([np.full(len(k), i), b, np.full(len(k), u), k, h, n, r.binomial(n, pr), pr * n]))
    return np.vstack(out).astype(float)


def glm(X, y, n, link="log", it=40):
    b = np.zeros(X.shape[1]); p = y.sum() / n.sum(); b[0] = np.log(p) if link == "log" else np.log(p / (1 - p))
    for _ in range(it):
        eta = X @ b
        if link == "log":
            mu = n * np.exp(np.clip(eta, -12, 2)); Wt = mu
        else:
            pr = 1 / (1 + np.exp(-eta)); mu = n * pr; Wt = n * pr * (1 - pr)
        z = eta + (y - mu) / np.maximum(Wt, 1e-9)
        nb = np.linalg.solve(X.T @ (X * Wt[:, None]) + 1e-8 * np.eye(X.shape[1]), X.T @ (Wt * z))
        done = np.abs(nb - b).max() < 1e-9; b = nb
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
    hh = np.minimum(h, 5.0) if "cap5" in v else h; extra = []
    if "u" in terms:
        extra.append(u)
    if "k" in terms:
        extra += [(k == 1).astype(float), (k == 2).astype(float), (k >= 3) * np.maximum(k - 2, 1.0)] if "kcat" in v else [k]
    if "uk" in terms:
        extra.append(u * k)
    if "h" in terms:
        extra.append(hh)
        if "hq" in v:
            extra.append(hh * hh)
    if "uh" in v:
        extra.append(u * hh)
    # a condition's effect left free to differ by corridor (pooled against per group)
    if "corr_dress" in v:
        extra += [((i == j) * u).astype(float) for j in range(1, R)]
    if "corr_hours" in v or "dress_hours" in v:
        extra += [((i == j) * hh).astype(float) for j in range(1, R)]
    if "corr_stop" in v:
        extra += [((i == j) * k).astype(float) for j in range(1, R)]
    return np.column_stack(cols + extra), len(cols)


def model(D, v="base", terms=("u", "k", "uk", "h"), ref=True):
    """(rate by corridor and band, fitted mean per row). ref=True reads the fit with no inspector about (plain
    clothes, the first stop, the start of the sweep); ref=False leaves each corridor at its own mix of conditions."""
    X, nc = design(D, v, terms); link = "logit" if "logit" in v else "log"
    if "first5" in v:
        m = D[:, 4] <= 5.0; bta = glm(X[m], D[m, 6], D[m, 5], link)
    else:
        bta = glm(X, D[:, 6], D[:, 5], link)
    inv = (lambda e: np.exp(e)) if link == "log" else (lambda e: 1 / (1 + np.exp(-e)))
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
            if not ref:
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
    o["cut_early_first"] = cut(k0 & early)       # first stop in a sweep's first hour (uniformed teams only by then)
    o["k_only"] = model(D, "base", terms=("k",))[0]
    o["uniform_only"] = model(D, "base", terms=("u",))[0]
    o["hours_only"] = model(D, "base", terms=("h",))[0]
    rk, ru, rh = ratio(k0), ratio(pl), ratio(early)
    o["marginal_ratios"] = o["stratified"] * rk * ru * rh
    # the joint fit's network-wide factor laid flat on every corridor's recorded rate
    eg = model(D, "base")[0]
    o["network_factor"] = o["stratified"] * (eg[D[:, 0].astype(int), D[:, 1].astype(int)] * D[:, 5]).sum() / D[:, 6].sum()
    return o


FAM_E = ["base", "add", "inter", "logit", "kcat", "uh", "kcat_uh", "logit_kcat", "cap5", "hq", "add_kcat", "logit_uh", "first5",
         "corr_dress", "corr_hours", "corr_stop", "corr_dress_hours"]


def profile_gap(D, fitted):
    """Recorded against fitted no-fare counts over the recording conditions (team dress x stop order x hours into
    the sweep), per 100 recorded: a statistic of the check rows' own cells; no file holds the natural rate."""
    kk = np.minimum(D[:, 3], 3).astype(int); hb = np.digitize(D[:, 4], [1.0, 2.0, 4.0]); key = (D[:, 2].astype(int) * 4 + kk) * 4 + hb
    obs = np.bincount(key, D[:, 6], 32); fit = np.bincount(key, fitted, 32)
    return 100 * np.abs(obs - fit).sum() / obs.sum()


def const_fit(D, rate):
    return rate[D[:, 0].astype(int), D[:, 1].astype(int)] * D[:, 5]


# ------------------------------------------------------------------------------------------------- build the world
def build(seed):
    W = counters_world(seed)
    r = np.random.default_rng(seed + 3)
    F0 = fit_miss(W); ref = xref(W)
    Bt = boardings(W, "truth")
    Brt = {h: boardings(W, h) for h in ("raw", "to_mean", "to_max", "vendor", "crowd_flat")}
    Brt["xtype_bal"] = boardings(W, "xtype_bal", ref=ref)
    Brt["golden"] = boardings(W, "golden", F=F0)
    Brt["top_flat"] = Brt["raw"] * (Brt["golden"].sum(1) / Brt["raw"].sum(1)).max()   # the busiest corridor's gross-up laid flat
    BF = [boardings(W, "golden", F=fit_miss(W, **kw)) for nm, kw in FAM_B]
    stops = np.array([sum(W["routes"][k]["S"] for k in range(16) if W["corr"][k] == c) for c in range(R)])
    growth = np.round(r.uniform(0.97, 1.06, R), 3)          # the 2027 service plan's boardings factor (filed)
    fare = np.round(r.uniform(1.62, 2.08, R), 2)            # average fare per paid boarding in 2026, CAD (finance's fare table)
    cost = TEAM_COST + STOP_COST * stops                    # the program's yearly cost on the corridor, CAD thousand
    line = cost / RHO                                       # the lost revenue at which the program pays for itself
    rawerr = Brt["raw"].sum(1) / Bt.sum(1) - 1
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
    target = np.zeros(R); target[m1] = 1.085; target[m2] = 1.22; target[near] = 0.90; target[near2] = 0.90
    for c, t in zip(rest, [2.7, 2.3, 0.74, 0.56]):
        target[c] = t
    # the members are placed by how much fare evasion each corridor has, never by moving a line
    wt = Bt / Bt.sum(1, keepdims=True)
    want = target * line / (Bt.sum(1) * growth * fare)
    a = np.full(R, -2.2)
    for _ in range(60):
        cur = (wt * p_natural(a, dep)).sum(1); a += np.log(want / cur)
    p0 = p_natural(a, dep)
    D = inspection_rows(seed, p0, dep)
    return dict(W=W, F0=F0, ref=ref, Bt=Bt, Brt=Brt, BF=BF, growth=growth, fare=fare, cost=cost, line=line, dep=dep, p0=p0, D=D,
                m1=m1, m2=m2, near=near, near2=near2, stops=stops, rawerr=rawerr)


def loss(Bcb, rate, G):
    """CAD thousand of fare revenue lost in 2027, by corridor."""
    return (Bcb * rate).sum(1) * G["growth"] * G["fare"]


def share(Bcb, rate):
    return (Bcb * rate).sum(1) / Bcb.sum(1)


def core(seed, verbose=True):
    G = build(seed); D = G["D"]; Brt = G["Brt"]; Bg = Brt["golden"]
    ER = e_routes(D)
    eg, fit_g = model(D, "base")
    EF = [model(D, v)[0] for v in FAM_E]
    truth = loss(G["Bt"], G["p0"], G); golden = loss(Bg, eg, G)
    family = [loss(bf, eg, G) for bf in G["BF"][1:]] + [loss(Bg, ef, G) for ef in EF[1:]]
    m1, m2, near = G["m1"], G["m2"], G["near"]
    lat = {"SB": loss(Brt["raw"], eg, G), "SE": loss(Bg, ER["stratified"], G), "SB+SE": loss(Brt["raw"], ER["stratified"], G)}
    routes = {"direct": loss(Brt["raw"], ER["raw"], G), "rigorous": loss(Brt["to_mean"], ER["standard_reg"], G)}
    run = {"generous": loss(Brt["to_max"], ER["network_factor"], G),
           "generous:each condition's ratio multiplied": loss(Brt["to_max"], ER["marginal_ratios"], G),
           "generous:the largest corridor correction on every corridor": loss(Brt["top_flat"], ER["network_factor"], G),
           "cutoff:first stop, first hour": loss(Brt["crowd_flat"], ER["cut_early_first"], G),
           "calibrated": loss(Brt["xtype_bal"], ER["pooled_clean_ratio"], G),
           "hedge": loss(Brt["raw"], ER["stratified"], G),
           "cutoff": loss(Brt["crowd_flat"], ER["cut_first_stop"], G),
           "cutoff:plain clothes only": loss(Brt["crowd_flat"], ER["cut_plain"], G),
           "cutoff:clean cell": loss(Brt["crowd_flat"], ER["cut_clean_cell"], G),
           "cutoff:larger side, first stop": loss(Brt["to_max"], ER["cut_first_stop"], G),
           "generous:one condition at a time, stop order": loss(Brt["to_max"], ER["k_only"], G),
           "generous:one condition at a time, team dress": loss(Brt["to_max"], ER["uniform_only"], G),
           "generous:one condition at a time, hours": loss(Brt["to_max"], ER["hours_only"], G),
           "calibrated:own clean cell": loss(Brt["xtype_bal"], ER["cut_clean_cell"], G),
           "hedge:half the corrections": 0.5 * (loss(Brt["raw"], ER["stratified"], G) + loss(Brt["to_max"], ER["network_factor"], G))}
    # one-fact shortcuts: the one-step fix once the mechanism is named, the nearest of them on the stump's own figure
    b1g = Bg[m1].sum()
    sb_one = min(("to_max", "crowd_flat", "vendor"), key=lambda h: abs(Brt[h][m1].sum() - b1g))
    e2g = share(Bg, eg)[m2]
    se_one = min(("cut_clean_cell", "cut_plain", "cut_first_stop", "cut_early_first", "pooled_clean_ratio", "network_factor"), key=lambda h: abs(share(Bg, ER[h])[m2] - e2g))
    over_b = Bg * Bg / Brt["raw"]; over_e = eg * eg / ER["stratified"]
    # falsification: the counters' stop symmetry plus the check rows' condition profile
    W = G["W"]
    both = lambda h, **kw: symmetry(W, h, **kw) + type_spread(W, h, **kw)
    sym = {h: both(h) for h in ("truth", "raw", "to_mean", "to_max", "crowd_flat")}
    sym["golden"] = both("golden", F=G["F0"]); sym["xtype_bal"] = both("xtype_bal", ref=G["ref"])
    pg = {"truth": profile_gap(D, D[:, 7]), "golden": profile_gap(D, fit_g)}
    for h in ("stratified", "standard_reg", "marginal_ratios", "network_factor", "pooled_clean_ratio", "cut_first_stop"):
        pg[h] = profile_gap(D, const_fit(D, ER[h])) if h != "standard_reg" else profile_gap(D, model(D, "base", terms=())[1])
    for h, tm in (("k_only", ("k",)), ("uniform_only", ("u",)), ("hours_only", ("h",))):
        pg[h] = profile_gap(D, model(D, "base", terms=tm)[1])
    fals = {"check": "at one stop over a month, both directions, boardings against alightings (gap per 100 passages), the spread "
                     "between sensor types on the same stops (per 100), plus the "
                     "recorded against fitted no-fare counts over team dress, stop order and hours into the sweep (gap per 100 "
                     "recorded); statistics of the counter rows and the check rows themselves",
            "observes_target": False, "truth": sym["truth"] + pg["truth"], "golden": sym["golden"] + pg["golden"],
            "rivals": {"SB lost": sym["raw"] + pg["golden"], "SE lost": sym["golden"] + pg["stratified"],
                       "reflex": sym["raw"] + pg["stratified"], "rigorous": sym["to_mean"] + pg["standard_reg"],
                       "generous": sym["to_max"] + pg["network_factor"], "calibrated": sym["xtype_bal"] + pg["pooled_clean_ratio"],
                       "cutoff": sym["crowd_flat"] + pg["cut_first_stop"], "one condition, stop order": sym["golden"] + pg["k_only"],
                       "one condition, team dress": sym["golden"] + pg["uniform_only"], "one condition, hours": sym["golden"] + pg["hours_only"]}}
    members = {}
    for c, nm in enumerate(NAMES):
        members[nm] = {"lines": [float(G["line"][c])], "truth": float(truth[c]), "golden": float(golden[c]),
                       "family": [float(f[c]) for f in family], "routes": {k: float(v[c]) for k, v in routes.items()}}
    M = lambda arr: {nm: float(arr[c]) for c, nm in enumerate(NAMES)}
    nB, nE = len(G["BF"]) - 1, len(EF) - 1
    b1_fam = [float(bf[m1].sum()) for bf in G["BF"][1:]] + [float(b1g)] * nE
    e2_fam = [float(share(bf, eg)[m2]) for bf in G["BF"][1:]] + [float(share(Bg, ef)[m2]) for ef in EF[1:]]
    comp_routes_b = {"rigorous": "to_mean", "generous": "to_max", "calibrated": "xtype_bal", "hedge": "raw", "cutoff": "crowd_flat"}
    comp_routes_e = {"rigorous": ("to_mean", "standard_reg"), "generous": ("to_max", "network_factor"), "calibrated": ("xtype_bal", "pooled_clean_ratio"),
                     "hedge": ("raw", "stratified"), "cutoff": ("crowd_flat", "cut_first_stop")}
    figures = [
        {"id": "C1 %s boardings 2026 (thousand)" % NAMES[m1], "block": "component", "golden": float(b1g), "family": b1_fam,
         "lattice": {"SB": float(Brt["raw"][m1].sum()), "SE": float(b1g), "SB+SE": float(Brt["raw"][m1].sum())},
         "routes": {k: float(Brt[h][m1].sum()) for k, h in comp_routes_b.items()}},
        {"id": "C2 %s no-fare rate, no inspector about" % NAMES[m2], "block": "component", "golden": float(e2g), "family": e2_fam,
         "lattice": {"SB": float(share(Brt["raw"], eg)[m2]), "SE": float(share(Bg, ER["stratified"])[m2]),
                     "SB+SE": float(share(Brt["raw"], ER["stratified"])[m2])},
         "routes": {k: float(share(Brt[hb], ER[he])[m2]) for k, (hb, he) in comp_routes_e.items()}},
    ] + [{"id": "lost fares 2027 %s" % nm, "block": "ask", "member": nm} for nm in NAMES]
    spec = {
        "task": "task3", "call": "lines", "v4_hardened": True, "members": members,
        "stumps": {
            "SB": {"axis": "what", "opens": NAMES[m1],
                   "said_out_loud": "the door counters miss passages when many people use a door at once, more on the way out than on the way in",
                   "steps_left": 4, "precedents": ["L48", "L26", "L56"],
                   "sides": {"over": M(loss(over_b, eg, G))},
                   "one_fact_shortcut": {"members": M(loss(Brt[sb_one], eg, G)), "component": float(Brt[sb_one][m1].sum())}},
            "SE": {"axis": "when", "opens": NAMES[m2],
                   "said_out_loud": "fewer riders are recorded without a fare once a uniformed team is seen, at each later stop of the same "
                                    "vehicle and as a sweep goes on",
                   "steps_left": 4, "precedents": ["L56", "L57", "L58"],
                   "sides": {"over": M(loss(Bg, over_e, G))},
                   "one_fact_shortcut": {"members": M(loss(Bg, ER[se_one], G)), "component": float(share(Bg, ER[se_one])[m2])}}},
        "lattice": {k: M(v) for k, v in lat.items()},
        "falsification": fals,
        "run_routes": {k: M(v) for k, v in run.items()},
        "figures": figures,
    }
    if verbose:
        pct = lambda a, b: np.round(100 * (a / b - 1), 1)
        print("seed %d  checks %d in %d rows; roles: counters member %s, inspection member %s, near misses %s and %s" % (
            seed, int(D[:, 5].sum()), len(D), NAMES[m1], NAMES[m2], NAMES[near], NAMES[G["near2"]]))
        print("  %-8s %8s %8s %8s %7s | boardings k: truth golden raw%% | no-fare %%: truth golden recorded%%" % ("corridor", "line", "truth", "golden", "g/line"))
        et, egs, es = share(G["Bt"], G["p0"]), share(Bg, eg), share(Bg, ER["stratified"])
        for c, nm in enumerate(NAMES):
            print("  %-8s %8.1f %8.1f %8.1f %7.3f | %7.0f %7.0f %6.1f | %5.2f %5.2f %6.1f" % (
                nm, G["line"][c], truth[c], golden[c], golden[c] / G["line"][c], G["Bt"][c].sum(), Bg[c].sum(), 100 * G["rawerr"][c],
                100 * et[c], 100 * egs[c], 100 * (es[c] / egs[c] - 1)))
        fam = np.array(family)
        print("  family spread %% of golden (max abs): %s" % np.round(100 * np.abs(fam / golden - 1).max(0), 1).tolist())
        print("  routes, %% off the golden by corridor:")
        for k, v in list(lat.items()) + list(routes.items()) + list(run.items()):
            print("     %-46s %s" % (k, pct(v, golden).tolist()))
        print("  the same in CAD thousand by corridor, with the truth, the family's range, the one-fact shortcuts and the over-corrections:")
        ext = [("truth", truth), ("family min", fam.min(0)), ("family max", fam.max(0))] + list(lat.items()) + list(routes.items()) + list(run.items()) + [
            ("one-fact SB", loss(Brt[sb_one], eg, G)), ("one-fact SE", loss(Bg, ER[se_one], G)), ("over SB", loss(over_b, eg, G)), ("over SE", loss(Bg, over_e, G))]
        for k, v in ext:
            print("     %-46s %s" % (k, np.round(v, 1).tolist()))
        print("  %s boardings 2026 (thousand) by counter route: %s" % (NAMES[m1], "  ".join("%s %.0f" % (h, Brt[h][m1].sum()) for h in Brt)))
        print("  %s no-fare rate (per cent) by inspection route: %s" % (NAMES[m2], "  ".join("%s %.2f" % (h, 100 * share(Bg, ER[h])[m2]) for h in ER)))
        print("  across the battery: %s boardings %.0f to %.0f thousand; %s rate %.2f to %.2f per cent (with SB lost it reads %.2f)" % (
            NAMES[m1], min(b1_fam), max(b1_fam), NAMES[m2], 100 * min(e2_fam), 100 * max(e2_fam), 100 * share(Brt["raw"], eg)[m2]))
        print("  one-fact shortcuts: SB %s (%s boardings %+.1f%%), SE %s (%s rate %+.1f%%)" % (
            sb_one, NAMES[m1], 100 * (Brt[sb_one][m1].sum() / b1g - 1), se_one, NAMES[m2], 100 * (share(Bg, ER[se_one])[m2] / e2g - 1)))
        print("  counters stop symmetry and type spread per 100: %s" % "  ".join("%s %.2f" % kv for kv in sym.items()))
        print("  inspection condition profile per 100: %s" % "  ".join("%s %.2f" % kv for kv in pg.items()))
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
