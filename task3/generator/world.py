"""The commission around core.py's world: the arrays come from core.build(3301) untouched; this module adds what
the organisation's systems hold beside them (route and stop numbering, the fleet, the sweeps' dates, teams, rides and
vehicles) on random streams of its own, so nothing here can move a figure core.py computes.

Two parts of core.py's world are replayed draw for draw to recover structure core.py does not return, and each
replay is asserted equal to core.py's own arrays: the fleet's sensor types (counters_world's first draws) and the
sweep and ride each check row belongs to (inspection_rows).
"""
import datetime as dt
import functools
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

import core  # noqa: E402

SEED = 3301
ORG = "Harrowmere Regional Transit Commission"
ORG_SHORT = "HRTC"
NAMES = core.NAMES
BAND_CODE = ["AM", "MID", "PM", "EVE"]
BAND_LABEL = ["AM peak", "Midday", "PM peak", "Evening"]
SENSOR = ["A", "B", "C", "D"]
CHANGE_DAY = dt.date(2026, 5, 3)            # the spring 2026 service change (board period from Sunday 3 May)
PEOPLE = {"lead": "Javier Robinson", "ops": "Timothy Garza", "apc": "Preston Austin", "finance": "Jessica Warren"}
STREET = {"Ashby": "Ashby Road", "Brook": "Brook Street", "Calder": "Calder Avenue", "Dunmore": "Dunmore Road",
          "Elm": "Elm Street", "Fenner": "Fenner Road", "Garrow": "Garrow Drive", "Holt": "Holt Avenue"}
CROSS = ["Kerr", "Lansdowne", "Maple", "Wentworth", "Birchmount", "Carlaw", "Ellery", "Fairview", "Gladstone",
         "Hollis", "Inglewood", "Jardine", "Kingsmere", "Larch", "Melrose", "Norwood", "Oakridge", "Pinecrest",
         "Queensway", "Ravine", "Selkirk", "Tamarack", "Uxbridge", "Victoria", "Willowdale", "Yarrow", "Alder",
         "Beaumont", "Cedarvale", "Dorset", "Eastbourne", "Fernhill", "Glenholme", "Hawthorne", "Ironwood",
         "Juniper", "Kensal", "Linden", "Montrose", "Northcliffe", "Orchard", "Parkhurst", "Quarry", "Rosedale",
         "Spruce", "Thornbury", "Upland", "Valleyview", "Westmount", "Aspen", "Bayview", "Chestnut", "Drummond",
         "Elmwood", "Foxglove", "Granby", "Heron", "Islington", "Jasper", "Kildare", "Lakeshore", "Mercer",
         "Nelson", "Ogilvie", "Prospect", "Redpath", "Sherbourne", "Trillium", "Union", "Vaughan", "Whitby",
         "Ashgrove", "Burnhamthorpe", "Cobourg", "Denison", "Erindale", "Frontenac", "Galt", "Huron", "Iroquois",
         "Keewatin", "Lorne", "Mowat", "Nipigon", "Oriole", "Pembroke", "Renfrew", "Simcoe", "Temiskaming",
         "Muskoka", "Algonquin", "Brant", "Carleton", "Dundas", "Elgin", "Fleming", "Grenville", "Haliburton",
         "Kent", "Lennox", "Middlesex", "Northumberland", "Oxford", "Perth", "Russell", "Stormont", "Waterloo",
         "Wellington", "Bruce", "Durham", "Essex", "Frances", "Grey", "Hastings", "Lambton", "Peel", "Prescott",
         "Glengarry", "Dufresne", "Beverley", "Coxwell", "Danforth", "Euclid"]
KIND_SUFFIX = ["Street", "Avenue", "Road", "Drive", "Crescent", "Boulevard"]
ABBR = {"Street": "ST", "Avenue": "AVE", "Road": "RD", "Drive": "DR", "Crescent": "CRES", "Boulevard": "BLVD"}
TERMINALS = ["Harrowmere Centre Terminal", "Union Square Terminal", "Northgate Exchange", "Riverside Station",
             "Eastview Mall", "Lakeview Loop", "College Park Terminal", "Westbrook Exchange"]


@functools.lru_cache(maxsize=1)
def world():
    """core.py's world for the shipped seed, with the organisation's identifiers around it."""
    G = core.build(SEED)
    W = G["W"]
    r = np.random.default_rng(91_000 + SEED)          # the organisation's own stream; core.py's draws are untouched
    V = fleet(G)
    routes = route_numbers(W, r)
    stops = stop_names(W, routes, r)
    return dict(G=G, W=W, fleet=V, routes=routes, stops=stops)


def fleet(G):
    """The sensor type of each of the 160 buses, replayed from counters_world's first draws and checked against the
    routes core.py returned; then fleet numbers, install years and models on the organisation's stream."""
    r = np.random.default_rng(SEED)
    W = G["W"]
    for k in range(16):
        S = int(r.integers(16, 25))
        kind = "radial" if k < 9 else ("through" if k < 13 else "feeder")
        if kind == "radial":
            r.integers(3, 6)
        r.lognormal(0, 0.5, S)
        if r.random() < 0.7:
            r.uniform(0.3, 0.8)          # the right-hand side of core.py's assignment is drawn first
            r.integers(1, S - 2)
        tmix = r.dirichlet([1.2, 1.5, 2.0 if kind != "feeder" else 0.4, 1.0 if kind == "radial" else 0.3])
        mu = r.uniform(0.6, 1.5)
        r.lognormal(0, 0.04, S)
        Rt = W["routes"][k]
        assert S == Rt["S"] and abs(mu - Rt["mu"]) < 1e-15 and np.allclose(tmix, Rt["tmix_drawn"], atol=0, rtol=0), k
    vtype = r.choice(4, 160, p=[0.25, 0.3, 0.3, 0.15])
    q = np.random.default_rng(92_000 + SEED)
    series = {0: (1100, 1240, (2011, 2013)), 1: (2300, 2480, (2015, 2017)), 2: (3400, 3590, (2018, 2021)),
              3: (8100, 8190, (2022, 2024))}
    models = {0: "40 ft low floor, 2 doors", 1: "40 ft low floor, 2 doors", 2: "40 ft low floor, 3 doors",
              3: "60 ft articulated, 4 doors"}
    rows = []
    for t in range(4):
        idx = np.flatnonzero(vtype == t)
        lo, hi, (y0, y1) = series[t]
        nums = np.sort(q.choice(np.arange(lo, hi), len(idx), replace=False))
        years = np.sort(q.integers(y0, y1 + 1, len(idx)))
        for j, v in enumerate(idx):
            rows.append(dict(v=int(v), fleet_no=int(nums[j]), type=t, doors=core.TYPES[t]["doors"],
                             model=models[t], built=int(years[j]),
                             installed=int(years[j] if t != 1 else years[j] + int(q.integers(0, 2))),
                             depot=str(q.choice(["Northgate", "Eastview", "Westbrook"], p=[0.42, 0.33, 0.25]))))
    rows.sort(key=lambda d: d["fleet_no"])
    return dict(vtype=vtype, rows=rows, by_v={d["v"]: d for d in rows})


def route_numbers(W, r):
    """Route numbers before and after the spring 2026 service change; six routes were renumbered."""
    nums = r.choice(np.arange(2, 70), 16, replace=False)
    renum = sorted(r.choice(16, 6, replace=False).tolist())
    new = {}
    taken = set(int(x) for x in nums)
    for k in range(16):
        if k in renum:
            while True:
                n = int(r.integers(100, 190))
                if n not in taken:
                    taken.add(n)
                    new[k] = n
                    break
        else:
            new[k] = int(nums[k])
    out = []
    for k in range(16):
        c = int(W["corr"][k])
        out.append(dict(k=k, old=int(nums[k]), new=new[k], renumbered=k in renum, corridor=NAMES[c], c=c,
                        kind=W["routes"][k]["kind"], S=W["routes"][k]["S"]))
    return out


def stop_names(W, routes, r):
    """Each route's stops in direction 0 order: a code, the published name and the counting system's spelling.
    Radial routes end at a terminal (bay by route), through routes cross the centre, feeders run to an exchange."""
    used_codes = set()
    pool = list(CROSS)
    out = {}
    for R_ in routes:
        k = R_["k"]
        S = R_["S"]
        main = STREET[R_["corridor"]]
        crosses = list(r.choice(pool, S, replace=False))
        suf = r.choice(KIND_SUFFIX, S, p=[0.34, 0.3, 0.16, 0.08, 0.06, 0.06])
        term = TERMINALS[int(r.integers(0, len(TERMINALS)))]
        bay = int(r.integers(1, 14))
        lst = []
        for j in range(S):
            while True:
                code = int(r.integers(1000, 9900))
                if code not in used_codes:
                    used_codes.add(code)
                    break
            if j == S - 1 and R_["kind"] in ("radial", "feeder"):
                pub = "%s Bay %d" % (term, bay)
                apc = "%s BAY %d" % (term.upper().replace("TERMINAL", "TERM").replace("EXCHANGE", "EXCH")
                                     .replace("STATION", "STN"), bay)
            else:
                pub = "%s at %s %s" % (main, crosses[j], suf[j])
                ms, mk = main.rsplit(" ", 1)
                apc = "%s %s & %s %s" % (ms.upper(), ABBR[mk], crosses[j].upper(), ABBR[suf[j]])
            lst.append(dict(seq=j + 1, code=code, pub=pub, apc=apc))
        out[k] = lst
    return out


# ------------------------------------------------------------------------------------------------- the sweeps
@functools.lru_cache(maxsize=1)
def sweeps():
    """inspection_rows replayed draw for draw with the sweep and ride of every row kept (asserted equal to core.py's
    rows), then the organisation's record around them: a date per sweep, the team, the route and vehicle of each ride,
    the stop of each check."""
    w = world()
    G = w["G"]
    D = G["Dw"]
    dep, p0 = G["dep"], G["p0"]
    r = np.random.default_rng(SEED + 11)
    trunk = dep["trunk"]
    R, B = core.R, core.B
    nsw = (r.uniform(70, 130, R) * (0.6 + 0.9 * trunk) * 9.0).astype(int)
    sweep_of, ride_of, cols = [], [], []
    nride = 0
    for i in range(R):
        ns = int(nsw[i])
        dur = np.clip(r.gamma(4, (0.5 + 1.3 * trunk[i]) / 4 * 2.4, ns), 0.5, 6.5)
        bstart = r.choice(B, ns, p=[0.22, 0.50, 0.23, 0.05] if trunk[i] < 0.5 else [0.20, 0.38, 0.30, 0.12])
        cov = r.random(ns) < dep["covert"][i]
        for u in (1, 0):
            idx = np.arange(ns) if u else np.flatnonzero(cov)
            t0 = np.zeros(len(idx)) if u else r.uniform(core.PC_JOIN[0], core.PC_JOIN[1], len(idx))
            gaps = r.uniform(0.2, 0.45, (len(idx), 36)) if u else r.uniform(core.PC_GAP[0], core.PC_GAP[1], (len(idx), 36))
            t = t0[:, None] + np.cumsum(gaps, 1) - gaps
            ok = t < dur[idx][:, None]
            sh = t[ok]
            sw = np.repeat(idx, ok.sum(1))
            bs = bstart[sw]
            sb = np.minimum(B - 1, bs + ((sh > 3.0) & (bs < 2)))
            K = 1 + r.poisson((0.3 + 3.2 * trunk[i]) * (1.0 if u else 0.5), len(sh))
            fr = np.exp(r.normal(-0.02, 0.20, len(sh)))
            rep = np.repeat(np.arange(len(sh)), K)
            k = np.arange(K.sum()) - np.repeat(np.cumsum(K) - K, K)
            n = np.maximum(1, r.poisson((22 - 9 * trunk[i]) * 0.75 ** k))
            h = sh[rep]
            b = sb[rep]
            pr = np.minimum(0.95, p0[i, b] * fr[rep] * (1 - dep["d0"][i] * u) * np.exp(-(core.S1 if u else core.S0) * k)
                            * np.exp(-core.LAM * h))
            y = r.binomial(n, pr)
            cols.append(np.column_stack([np.full(len(k), i), b, np.full(len(k), u), k, h, n, y]))
            sweep_of.append(i * 100000 + sw[rep])
            ride_of.append(nride + rep)
            nride += len(sh)
        assert dur.shape == (ns,)
    X = np.vstack(cols).astype(float)
    assert X.shape[0] == D.shape[0] and np.array_equal(X, D[:, :7]), "the sweep replay differs from core.py's rows"
    sweep = np.concatenate(sweep_of)
    ride = np.concatenate(ride_of)
    return dict(sweep=sweep, ride=ride, nsw=nsw)


def days():
    return [dt.date(2024, 1, 1) + dt.timedelta(d) for d in range((dt.date(2026, 12, 31) - dt.date(2024, 1, 1)).days + 1)]


@functools.lru_cache(maxsize=1)
def check_record():
    """Everything the handhelds hold about each check row beyond core.py's columns, row-aligned with core.py's D."""
    w = world()
    G = w["G"]
    D = G["Dw"]
    S = sweeps()
    q = np.random.default_rng(93_000 + SEED)
    allday = days()
    wt = np.array([{5: 0.55, 6: 0.35}.get(d.weekday(), 1.0) * (0.45 if (d.month == 12 and d.day >= 22) or
                                                                (d.month == 1 and d.day <= 2) else 1.0)
                   * (1 + 0.12 * np.cos(2 * np.pi * (d.timetuple().tm_yday - 40) / 365.25)) for d in allday])
    wt = wt / wt.sum()
    # the handheld outages: days the inspection app was down and checks were written on paper sheets
    outage = set(np.sort(q.choice(len(allday), 19, replace=False)).tolist())
    sweep_ids = np.unique(S["sweep"])
    date_of, team_of, pair_of, seq_of = {}, {}, {}, {}
    uteams = ["T%02d" % x for x in sorted(q.choice(np.arange(1, 40), 15, replace=False))]
    pteams = ["P%02d" % x for x in sorted(q.choice(np.arange(1, 20), 6, replace=False))]
    per_day = {}
    for s in sweep_ids:
        d = int(q.choice(len(allday), p=wt))
        date_of[s] = d
        per_day.setdefault(d, []).append(s)
    for d, lst in per_day.items():
        ut = list(q.permutation(uteams))
        pt = list(q.permutation(pteams))
        for j, s in enumerate(lst):
            team_of[s] = ut[j % len(ut)]
            pair_of[s] = pt[j % len(pt)]
    # a sweep's reference as the handheld writes it: date, corridor and the day's sweep number
    cnt = {}
    for s in sorted(sweep_ids, key=lambda s: (date_of[s], s)):
        c = int(s // 100000)
        key = (date_of[s], c)
        cnt[key] = cnt.get(key, 0) + 1
        seq_of[s] = cnt[key]
    routes = w["routes"]
    by_c = {c: [R_ for R_ in routes if R_["c"] == c] for c in range(core.R)}
    vt = w["fleet"]["vtype"]
    pools = {t: [w["fleet"]["by_v"][v]["fleet_no"] for v in np.flatnonzero(vt == t)] for t in range(4)}
    ride = S["ride"]
    nride = int(ride.max()) + 1
    first = np.r_[0, np.flatnonzero(np.diff(ride)) + 1]
    K = np.diff(np.r_[first, len(ride)])
    rc = D[first, 0].astype(int)
    rb = D[first, 1].astype(int)
    r_route = np.empty(nride, int)
    r_veh = np.empty(nride, int)
    r_dir = np.empty(nride, int)
    r_j0 = np.empty(nride, int)
    for j in range(nride):
        two = by_c[int(rc[j])]
        mu = np.array([core_mu(w, R_["k"]) for R_ in two])
        R_ = two[int(q.choice(2, p=mu / mu.sum()))]
        r_route[j] = R_["k"]
        t = int(q.choice(4, p=w["W"]["routes"][R_["k"]]["tmix_band"][int(rb[j])]))   # the types the route runs in that band
        r_veh[j] = int(q.choice(pools[t]))
        r_dir[j] = int(q.integers(0, 2))
        r_j0[j] = int(q.integers(0, R_["S"] - int(K[j]) + 1))
    return dict(date_of=date_of, team_of=team_of, pair_of=pair_of, seq_of=seq_of, outage=outage, allday=allday,
                r_route=r_route, r_veh=r_veh, r_dir=r_dir, r_j0=r_j0, uteams=uteams, pteams=pteams)


def core_mu(w, k):
    return w["W"]["routes"][k]["mu"]


if __name__ == "__main__":
    w = world()
    s = sweeps()
    c = check_record()
    print("routes", [(R_["old"], R_["new"], R_["corridor"]) for R_ in w["routes"]])
    print("sweeps", len(c["date_of"]), "rides", len(c["r_route"]), "outage days", sorted(c["outage"])[:5])
