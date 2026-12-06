#!/usr/bin/env python3
"""task31 generator/core.py: the core of the gateway hubs draw, proved on the world's own arrays.

The world. A protected upland landscape has four valleys, each crossed by one road with a candidate gateway hub at
its west and its east end (eight candidates). Two records exist. (1) The car-park sign controllers keep, for every
honeypot car park, the number of occupied bays at each five-minute mark of the 2026 season (4 May to 3 October);
the bay sensors' own changes are not kept, and the car parks are free, so nothing else counts a visit. (2) The road
loggers at the cattle grids at the two ends of each valley road keep one row per vehicle (second, direction) for
the same season, with no plate.

The figure (the programme's filed sizing rule). Daily hub users at a gateway = the parties that park at the
valley's honeypot car parks on a season day and came into the valley through that gateway. Hubs are built in
modules of 120 bays: one module for every full 500 users a season day at a gateway, three at most (so the lines are
500, 1,000 and 1,500).

S1 (what): the controller log holds what is present, the hub is sized on what enters. Arrivals offset by departures
inside a poll never show, so the rises of the log are neither the visits nor a fixed share of them.
S2 (who): neither record holds which gateway a parked party came through. The road loggers see every vehicle at a
gateway (the car parks' parties, the people bound for the village, the inns and the farms, residents, through
traffic) and cannot tell which went on to park, so the road's own split, raw or by any balance of ins and outs, any
stretch of hours or any kind of day, is the split of everything on the road; the bay counts see the parked parties
and cannot tell where they came from, so a car park's place on the road gives only its nearer gateway. What joins
the two records is time: a party that enters at a gateway changes one car park's count one drive later, so the
entries at a gateway that are followed, one drive on, by a change in a car park's bays, over the pairs chance alone
makes (read on the half hour of offsets just before, where no party of that gateway can sit), count the parties
that came through it.

Nothing here reads a prompt or solves a task: it is arithmetic on this world's arrays (CLAUDE.md, the STOP block).
"""
import os
import sys

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".claude", "skills", "stumping"))
import corelib

SEED = 3107
DAYS = 153                      # Monday 4 May to Saturday 3 October 2026 (day 0 is a Monday)
POLL = 5.0                      # minutes between controller marks
T0, T1 = 5 * 60.0, 23 * 60.0    # the controllers log 05:00 to 23:00
NB = int((T1 - T0) / POLL)
PPH = int(60 / POLL)
RDAYS = 153                     # the road loggers ran the same season, 4 May to 3 October 2026
S0, S1_ = 5 * 3600.0, 23 * 3600.0
MAXLAG_S = 2400.0
LINES = [500.0, 1000.0, 1500.0]  # one hub module for every full 500 users a season day, three at most
CLASSES = ["0 mod", "1 mod", "2 mod", "3 mod"]
TOWN_STAY_H = 1.9               # the town car parks' ticketed mean stay (a figure a run could borrow)
BAND_SE = 2.5                   # a stated band: the battery's range and this many standard errors of the estimate
BAND_ROOM = (1.0, 0.01)         # a valley's arrivals band reaches one unit and one per cent above its widest rebuild
BAND_PCT = 0.01                 # every other graded band runs past its widest rebuild, on each side, by one unit of
PREC = {"users": 1.0, "share": 0.1}     # the figure's stated precision (whole users; a share in per cent to one
                                # decimal) plus this share of the figure, so a rebuild the battery did not run still
                                # lands; where that room would let in the figure of a route with no free setting
                                # that the battery's band kept out, the band stops one unit of precision short of it

TOUR_SWING = 0.5                # how far a touring stream's day moves with the visiting day (1: in step with it)
HEADWAY_S = 2.0                 # two vehicles never pass one logger in one lane less than this apart, in seconds
HEADWAY_GAMMA = (2.0, 0.2)      # and each driver keeps a little more behind the one ahead: a gamma (shape, seconds)

SURVEY0 = 0                     # the road loggers' first day is the season's first (4 May)
ACCESS_S = 60.0                 # from the valley road to a car park's bays, in seconds
DRIVE_SPREAD = 0.06             # a drive from a gateway to a car park varies by this share of itself (lognormal)
GATE_TILT = 0.30                # a car park further from a gateway draws that much less of its parties through it:
                                # the west share moves by this times the car park's place less the valley's mean
SAME_GATE = 0.95                # share of visitors who leave by the gateway they came in through
STOP_SHARE = 0.25               # share of the car parks' parties that stop on the way in (a shop, a viewpoint, a
                                # lay-by) before they park, and the same share again on the way out
STOP_S = (300.0, 600.0, 0.7)    # a stop lasts five minutes and a lognormal more (median seconds, log spread)
OTHER_STAY_S = (1500.0, 5.5 * 3600.0, 0.4)   # a visitor bound for anywhere else is in the valley 25 minutes and a
                                # lognormal more (median seconds, log spread): the village, the inns, the farms
RES_AWAY_S = (10.25 * 3600.0, 0.12)          # a resident who drives out in the morning is away a working day
                                # (median seconds, log spread): out about 08:00, home about 18:15

# valley: car parks (mean arrivals a season day, share of short stays, place on the road as a share of the way from
# the west gateway to the east); west (share of the car parks' parties that come in through the west gateway: the
# towns they come from decide it, and the car parks sit nearer the other end); transit (seconds, end to end),
# spread (of the transit, as a share of it), residents (return trips a day: out in the morning, back in the
# evening, the same every day) and res_w (share of them living at the west end); other (visiting vehicles a day
# that do not use a honeypot car park: the village, the inns, the lakeshore, the farms' own fields), other_w
# (share of them at the west gateway) and other_brief (share of them that keep the short stayers' hours: they are
# day visitors like the car parks' own, on the same days and at much the same hours); streams of through traffic
# (direction, vehicles a day, clock centre in hours, clock spread in hours, kind: "tour" follows the visiting
# days, "work" the working week, the same number each way at each end of the day)
WORLD = {
    "Corvendale": {"parks": [(1900, 0.58, 0.58), (1400, 0.52, 0.70)], "west": 0.624,
                   "transit": 720.0, "spread": 0.05, "residents": 150, "res_w": 0.2,
                   "other": 1300, "other_w": 0.16, "other_brief": 0.45,
                   "streams": [("WE", 200, 14.5, 2.6, "tour"), ("EW", 100, 14.5, 2.6, "tour"),
                               ("WE", 40, 8.2, 1.5, "work"), ("EW", 40, 8.2, 1.5, "work"),
                               ("WE", 40, 16.6, 1.9, "work"), ("EW", 40, 16.6, 1.9, "work")]},
    "Thrangill": {"parks": [(257, 0.25, 0.08), (249, 0.25, 0.13), (244, 0.27, 0.18), (239, 0.23, 0.22),
                            (233, 0.25, 0.26), (228, 0.25, 0.30), (219, 0.25, 0.34), (214, 0.25, 0.38),
                            (199, 0.25, 0.42)], "west": 0.115,
                  "transit": 840.0, "spread": 0.06, "residents": 30, "res_w": 0.2,
                  "other": 1400, "other_w": 0.97, "other_brief": 0.20,
                  "streams": [("WE", 100, 14.5, 2.6, "tour"), ("EW", 250, 14.5, 2.6, "tour"),
                              ("WE", 30, 8.2, 1.5, "work"), ("EW", 30, 8.2, 1.5, "work"),
                              ("WE", 30, 16.6, 1.9, "work"), ("EW", 30, 16.6, 1.9, "work")]},
    "Wythebeck": {"parks": [(800, 0.45, 0.26), (600, 0.45, 0.38)], "west": 0.125,
                  "transit": 600.0, "spread": 0.07, "residents": 1800, "res_w": 0.95,
                  "other": 600, "other_w": 0.92, "other_brief": 0.35,
                  "streams": [("WE", 100, 14.5, 2.6, "tour"), ("EW", 100, 14.5, 2.6, "tour"),
                              ("WE", 25, 8.2, 1.5, "work"), ("EW", 25, 8.2, 1.5, "work"),
                              ("WE", 25, 16.6, 1.9, "work"), ("EW", 25, 16.6, 1.9, "work")]},
    "Stanraw": {"parks": [(257, 0.15, 0.54), (236, 0.15, 0.58), (232, 0.18, 0.62), (222, 0.12, 0.66),
                          (212, 0.15, 0.70), (201, 0.15, 0.75), (191, 0.15, 0.80), (187, 0.15, 0.85),
                          (176, 0.15, 0.90)], "west": 0.895,
                "transit": 900.0, "spread": 0.06, "residents": 150, "res_w": 0.9,
                "other": 1300, "other_w": 0.01, "other_brief": 0.10,
                "streams": [("WE", 250, 15.5, 2.6, "tour"), ("EW", 100, 14.5, 2.6, "tour"),
                            ("WE", 30, 8.2, 1.5, "work"), ("EW", 30, 8.2, 1.5, "work"),
                            ("WE", 30, 16.6, 1.9, "work"), ("EW", 30, 16.6, 1.9, "work")]},
}
VALLEYS = list(WORLD)
ENDS = ("West", "East")
MEMBERS = ["%s %s" % (v, e) for v in VALLEYS for e in ENDS]


def _tn(rng, mu, sd, lo, hi, n):
    x = rng.normal(mu, sd, n)
    bad = (x < lo) | (x > hi)
    while bad.any():
        x[bad] = rng.normal(mu, sd, int(bad.sum()))
        bad = (x < lo) | (x > hi)
    return x


def _headway(t, gap):
    """One lane's passages in time order (a logger's entries, or its exits, on one day), each vehicle held at least
    its own gap behind the one ahead: a vehicle that would overrun its leader passes that much later."""
    if len(t) == 0:
        return t
    c = np.cumsum(gap)
    return np.maximum.accumulate(t - c) + c


def build_world(seed=SEED):
    dow = np.arange(DAYS) % 7
    rng = np.random.default_rng([seed, 0])
    region = np.where(dow >= 5, 1.45, 0.82) * rng.gamma(5.0, 1 / 5.0, DAYS)     # weekends and weather, shared
    W = {}
    for vi, v in enumerate(VALLEYS):
        cfg = WORLD[v]
        tau0, spread = cfg["transit"], cfg["spread"]
        rng = np.random.default_rng([seed, 1, vi])                               # the valley's car parks
        dk = np.random.default_rng([seed, 4, vi])                                # and nightfall at them
        gw = np.random.default_rng([seed, 8, vi])                                # each party's gateways, drives, stops
        theta = region * rng.gamma(30.0, 1 / 30.0, DAYS)
        means = np.array([p[0] for p in cfg["parks"]], dtype=float)
        xs = np.array([p[2] for p in cfg["parks"]], dtype=float)
        xbar = float((means * xs).sum() / means.sum())
        parks = []
        pk = {"day": [], "tin": [], "win": [], "tout": [], "wout": []}
        for mean_day, short_share, x in cfg["parks"]:
            n = rng.poisson(mean_day * theta)
            day = np.repeat(np.arange(DAYS), n)
            N = len(day)
            short = rng.random(N) < short_share
            t = np.where(short, _tn(rng, 13.2 * 60, 150, T0 + 1, 20.5 * 60, N), _tn(rng, 9.9 * 60, 95, T0 + 1, 20.5 * 60, N))
            stay = np.where(short, 15 + rng.lognormal(np.log(30), 0.6, N), 15 + rng.lognormal(np.log(190), 0.45, N))
            night = _tn(dk, 21.5 * 60, 30, 20.0 * 60, T1 - 0.5, N)               # each party's own last light:
            dep = np.minimum(t + stay, np.maximum(night, t + 15))                # nobody is out on the fell past it
            a = np.bincount(day * NB + ((t - T0) // POLL).astype(int), minlength=DAYS * NB).reshape(DAYS, NB)
            d = np.bincount(day * NB + ((dep - T0) // POLL).astype(int), minlength=DAYS * NB).reshape(DAYS, NB)
            # the road side of the same parties: the gateway each came in through (the same whatever its stay), the
            # drive from it, a stop on the way for some, and the gateway and the drive out
            p_w = cfg["west"] + GATE_TILT * (xbar - x)
            d_w, d_e = x * tau0 + ACCESS_S, (1 - x) * tau0 + ACCESS_S
            w_in = gw.random(N) < p_w
            w_out = np.where(gw.random(N) < SAME_GATE, w_in, ~w_in)
            stop_in = np.where(gw.random(N) < STOP_SHARE, STOP_S[0] + gw.lognormal(np.log(STOP_S[1]), STOP_S[2], N), 0.0)
            stop_out = np.where(gw.random(N) < STOP_SHARE, STOP_S[0] + gw.lognormal(np.log(STOP_S[1]), STOP_S[2], N), 0.0)
            t_in = t * 60.0 - np.where(w_in, d_w, d_e) * np.exp(gw.normal(0, DRIVE_SPREAD, N)) - stop_in
            t_out = dep * 60.0 + np.where(w_out, d_w, d_e) * np.exp(gw.normal(0, DRIVE_SPREAD, N)) + stop_out
            pk["day"].append(day); pk["tin"].append(t_in); pk["win"].append(w_in)
            pk["tout"].append(t_out); pk["wout"].append(w_out)
            parks.append({"occ": np.cumsum(a - d, axis=1).astype(float), "arr_day": n.astype(float),
                          "arr_bin": a.astype(float), "x": x, "p_w": p_w, "drive": (d_w, d_e),
                          "drive_filed": (30.0 * round(d_w / 30.0), 30.0 * round(d_e / 30.0)),
                          "via_w": np.bincount(day, weights=w_in, minlength=DAYS).astype(float),
                          "direct": (np.bincount(day, weights=w_in & (stop_in == 0), minlength=DAYS).astype(float),
                                     np.bincount(day, weights=~w_in & (stop_in == 0), minlength=DAYS).astype(float))})
        pk = {k: np.concatenate(x) for k, x in pk.items()}
        order = np.argsort(pk["day"], kind="stable")
        pk = {k: x[order] for k, x in pk.items()}
        cut = np.searchsorted(pk["day"], np.arange(DAYS + 1))
        rng = np.random.default_rng([seed, 2, vi])                               # the through streams on its road
        hw = np.random.default_rng([seed, 3, vi])                                # the headways on it
        fk = np.random.default_rng([seed, 5, vi])                                # each day's traffic
        vr = np.random.default_rng([seed, 6, vi])                                # the valley's other visitors
        rr = np.random.default_rng([seed, 7, vi])                                # and its residents
        sdays = np.arange(SURVEY0, SURVEY0 + RDAYS)
        f_work = np.where(dow[sdays] >= 5, 0.6, 1.16) * fk.gamma(40, 1 / 40, RDAYS)       # the working week
        f_tour = ((1 + TOUR_SWING * (region[sdays] - 1))                                 # touring traffic: the visiting
                  * fk.gamma(20 / TOUR_SWING ** 2, TOUR_SWING ** 2 / 20, RDAYS))         # days, by TOUR_SWING of their swing
        f_visit = theta[sdays] * fk.gamma(60, 1 / 60, RDAYS)                             # the valley's own visiting day
        moved = {"rows": 0, "shared": 0, "moved": 0, "over2": 0, "over30": 0, "max": 0.0, "early": 0,
                 "late": {"inW": 0, "outW": 0, "inE": 0, "outE": 0}, "late_days": 0, "through_last_exit": 0.0}
        days = []
        for i in range(RDAYS):
            f = {"work": f_work[i], "tour": f_tour[i]}
            ev = {"inW": [], "outW": [], "inE": [], "outE": []}
            tr = {"WE": 0, "EW": 0}
            for key, mean, hour, sd_h, kind in cfg["streams"]:
                a_, b_ = ("inW", "outE") if key == "WE" else ("inE", "outW")
                n = rng.poisson(mean * f[kind])
                t = _tn(rng, hour * 3600, sd_h * 3600, S0 + 5, S1_ - 3600, n)
                ev[a_].append(t)
                ev[b_].append(t + tau0 * np.exp(rng.normal(0, spread, n)))
                tr[key] += n
                if n:
                    moved["through_last_exit"] = max(moved["through_last_exit"], float(ev[b_][-1].max()))
            sl = slice(cut[sdays[i]], cut[sdays[i] + 1])                         # the car parks' parties that day
            tin, win, tout, wout = pk["tin"][sl], pk["win"][sl], pk["tout"][sl], pk["wout"][sl]
            ev["inW"].append(tin[win]); ev["inE"].append(tin[~win])
            ev["outW"].append(tout[wout]); ev["outE"].append(tout[~wout])
            n = vr.poisson(cfg["other"] * f_visit[i])                            # visitors bound for anywhere else
            brief = vr.random(n) < cfg["other_brief"]
            t = np.where(brief, _tn(vr, 13.2 * 3600, 9000, S0 + 5, 20.5 * 3600, n),
                         _tn(vr, 9.9 * 3600, 5700, S0 + 5, 20.5 * 3600, n))
            stay = OTHER_STAY_S[0] + vr.lognormal(np.log(OTHER_STAY_S[1]), OTHER_STAY_S[2], n)
            w = vr.random(n) < cfg["other_w"]
            same = vr.random(n) < SAME_GATE
            tout = t + stay                              # a visitor still in the valley at 23:00 leaves unrecorded
            ev["inW"].append(t[w]); ev["inE"].append(t[~w])
            ex_w = (w & same) | (~w & ~same)
            ev["outW"].append(tout[ex_w]); ev["outE"].append(tout[~ex_w])
            n = rr.poisson(cfg["residents"])
            t = _tn(rr, 8.0 * 3600, 3600, S0 + 5, 12 * 3600, n)
            back = t + rr.lognormal(np.log(RES_AWAY_S[0]), RES_AWAY_S[1], n)   # and so does a resident home after 23:00
            w = rr.random(n) < cfg["res_w"]
            ev["outW"].append(t[w]); ev["inW"].append(back[w]); ev["outE"].append(t[~w]); ev["inE"].append(back[~w])
            lanes, late = {}, 0
            for k in ("inW", "outW", "inE", "outE"):                             # each end's in and out is a lane
                x0 = np.sort(np.concatenate(ev[k]))
                moved["early"] += int((x0 < S0).sum())
                x0 = x0[x0 >= S0]                            # the loggers record 05:00 to 23:00 and nothing before
                x = _headway(x0, HEADWAY_S + hw.gamma(HEADWAY_GAMMA[0], HEADWAY_GAMMA[1], len(x0)))
                keep = x < S1_                               # or after
                dx = (x - x0)[keep]
                moved["rows"] += int(keep.sum())
                moved["shared"] += int((np.diff(np.floor(x0[keep])) < 1).sum())
                moved["moved"] += int((dx > 0).sum())
                moved["over2"] += int((dx > 2.0).sum())
                moved["over30"] += int((dx > 30.0).sum())
                moved["max"] = max(moved["max"], float(dx.max()) if len(dx) else 0.0)
                moved["late"][k] += int((~keep).sum())
                late += int((~keep).sum())
                x = x[keep]
                assert len(x) < 2 or (np.diff(np.floor(x)) >= 1).all(), "two passages in one lane share a second"
                lanes[k] = x
            moved["late_days"] += int(late > 0)
            days.append((lanes, tr))
        W[v] = {"parks": parks, "road": days, "weekend": (dow[SURVEY0:SURVEY0 + RDAYS] >= 5).astype(float),
                "headway": moved,
                "via_w_truth": float(sum(p["via_w"].sum() for p in parks) / sum(p["arr_day"].sum() for p in parks))}
    return W


# ---------------------------------------------------------------- S1: arrivals from an occupancy-only log
def _changes(occ, step=1):
    o = occ[:, step - 1::step]
    return np.diff(np.concatenate([np.zeros((o.shape[0], 1)), o], axis=1), axis=1)


def arr_rises(occ, step=1):
    """The hurried and the direct route: every rise of the log is an arrival."""
    return np.maximum(_changes(occ, step), 0).sum(axis=1)


def movements(occ, mode="ma3", step=1):
    """Per day and poll, the squared change of the log with its smooth drift taken out, scaled so that its mean is
    the movements (arrivals plus departures) of that poll: with cars coming and going one by one, the variance of
    a poll's net change is the movements in it."""
    D = _changes(occ, step)
    n = D.shape[1]
    if mode == "d1":
        q = 0.5 * np.diff(D, axis=1) ** 2
        return np.concatenate([q[:, :1], 0.5 * (q[:, 1:] + q[:, :-1]), q[:, -1:]], axis=1)
    if mode == "d2":
        q = (D[:, 2:] - 2 * D[:, 1:-1] + D[:, :-2]) ** 2 / 6.0
        return np.concatenate([q[:, :1], q, q[:, -1:]], axis=1)
    if mode.startswith("ma"):
        k = int(mode[2:])
        pad = np.pad(D, ((0, 0), (k, k)), mode="edge")
        ma = np.stack([pad[:, i:i + n] for i in range(2 * k + 1)], axis=0).mean(axis=0)
        return (D - ma) ** 2 / (1 - 1.0 / (2 * k + 1))
    raise ValueError(mode)


def arr_qv(occ, mode="ma3", step=1):
    """The golden: a day's arrivals are half its movements (every car that came also left)."""
    return 0.5 * movements(occ, mode, step).sum(axis=1)


def movements_ten(occ, kind):
    """Band-only rebuilds on the ten-minute grid (the marks at 05:00, 05:10, ...), per day and ten-minute interval.
    "d2": the squared second difference of the count, halved, set against the later interval (the first repeated).
    "ma7": the squared ten-minute change less its centred seven-mark average (ends repeated), over 6/7."""
    if kind == "d2":
        q = 0.5 * np.diff(_changes(occ, 2), axis=1) ** 2
        return np.concatenate([q[:, :1], q], axis=1)
    return movements(occ, "ma3", 2)


def arr_ten(occ, kind):
    """A day's arrivals on the ten-minute grid: "d2" the squared second differences of the count, summed, over four;
    "ma7" half the movements."""
    if kind == "d2":
        return 0.25 * (np.diff(_changes(occ, 2), axis=1) ** 2).sum(axis=1)
    return 0.5 * movements_ten(occ, kind).sum(axis=1)


def slot_arrivals_ten(occ, kind):
    """Arrivals by ten-minute interval on the season's average day (the movements, and the net from the mean change)."""
    return np.maximum(0.5 * (movements_ten(occ, kind).mean(axis=0) + _changes(occ, 2).mean(axis=0)), 0.0)


def movement_se(occ, mode="ma3", weights=None):
    """The standard error of the season-day movements: alternate quarter-hours are two estimates of the same
    thing, and half their difference is the error of their mean."""
    q = movements(occ, mode)
    if weights is not None:
        q = q * weights
    blk = (np.arange(q.shape[1]) // 3) % 2 == 0
    e1, e2 = 2 * q[:, blk].sum(axis=1), 2 * q[:, ~blk].sum(axis=1)
    return float(np.sqrt(((e1 - e2) ** 2).sum() / 4.0) / q.shape[0])


def slot_rates(occ, mode="ma3"):
    """(arrivals, departures) by poll on the season's average day: the movements from the squared changes, the net
    from the mean change."""
    v = movements(occ, mode).mean(axis=0)
    m = _changes(occ).mean(axis=0)
    return np.maximum(0.5 * (v + m), 0.0), np.maximum(0.5 * (v - m), 0.0)


def rates_across_days(occ):
    """The variance of each clock time's net change across the days (one line once the offsetting is named): the
    day-to-day swing of the net flow sits in that variance."""
    D = _changes(occ)
    v, m = D.var(axis=0, ddof=1), D.mean(axis=0)
    return np.maximum(0.5 * (v + m), 0.0), np.maximum(0.5 * (v - m), 0.0)


def arr_richardson(occ):
    """Rises counted on the 5 and the 10 minute grids and carried in a straight line to a zero interval."""
    p5, p10 = arr_rises(occ, 1).mean(), arr_rises(occ, 2).mean()
    return p5 + (p5 - p10)


def arr_borrowed(occ):
    """Car-hours over a stay borrowed from the ticketed town car parks (the stay taken to be another group's)."""
    return occ.sum() * POLL / 60.0 / occ.shape[0] / TOWN_STAY_H


def expected_rises(a, d, scale, rng, reps=12):
    """The rises a five-minute poll would show on a day whose movements are `scale` times the average day's, cars
    arriving and leaving one by one at rates a and d by poll (the falsification statistic's prediction)."""
    lam_a = np.outer(scale, a)
    lam_d = np.outer(scale, d)
    tot = 0.0
    for _ in range(reps):
        tot += np.maximum(rng.poisson(lam_a) - rng.poisson(lam_d), 0).sum(axis=1).mean()
    return tot / reps


# ---------------------------------------------------------------- S2: through vehicles from two plateless logs
def correlograms(days, a, b, bin_s):
    """Per survey day, the count of (entry at one end, exit at the other) pairs by the lag between them."""
    nb = int((S1_ - S0) / bin_s)
    maxlag = int(MAXLAG_S / bin_s)
    out = np.zeros((len(days), maxlag))
    for i, (ev, _) in enumerate(days):
        x = np.bincount(((ev[a] - S0) // bin_s).astype(int), minlength=nb)[:nb].astype(float)
        y = np.bincount(((ev[b] - S0) // bin_s).astype(int), minlength=nb)[:nb].astype(float)
        out[i] = np.fft.irfft(np.conj(np.fft.rfft(x, 2 * nb)) * np.fft.rfft(y, 2 * nb), 2 * nb)[:maxlag]
    return out


def transit_peak(acc, bin_s):
    L = np.arange(len(acc))
    lo = int(240 / bin_s)
    k = max(1, int(round(30 / bin_s)))
    sm = np.convolve(acc, np.ones(k) / k, mode="same")
    res = sm[lo:-k] - np.polyval(np.polyfit(L[lo:-k], sm[lo:-k], 2), L[lo:-k])
    return int(np.argmax(res)) + lo


def through_peak(acc, n, bin_s, win=3.0, bg="quad_wide", sd_s=None):
    """The golden: the pairs one transit apart over what chance alone pairs. The transit time is the correlogram's
    own peak; chance is a smooth curve fitted to the lags either side of it."""
    L = np.arange(len(acc), dtype=float)
    pk = transit_peak(acc, bin_s)
    w = win * sd_s / bin_s                      # the window is `win` standard deviations of the fitted bell
    lo, hi = max(int(np.floor(pk - w)), 0), min(int(np.ceil(pk + w)), len(acc) - 1)
    if bg == "quad_wide":
        f0, f1, order = 1.2 * w, 3.0 * w, 2
    elif bg == "quad_narrow":
        f0, f1, order = 1.1 * w, 2.4 * w, 2
    else:
        f0, f1, order = 1.1 * w, 1.9 * w, 1
    mask = ((L >= pk - f1) & (L <= pk - f0)) | ((L >= pk + f0) & (L <= pk + f1))
    coef = np.polyfit(L[mask], acc[mask], order)
    area = float((acc[lo:hi + 1] - np.polyval(coef, L[lo:hi + 1])).sum() / n)
    se = float(np.sqrt(acc[lo:hi + 1].sum() * (1 + order * (hi - lo + 1) / float(mask.sum()))) / n)
    return area, pk * bin_s, se


def through_fit(acc, n, bin_s, order=2, span=0.8):
    """The golden: the correlogram either side of the transit time fitted as a bell (the vehicles that passed
    straight through, spread by their speeds) on a smooth curve (the pairs chance alone makes); the bell's area is
    the through vehicles. Returns (area a day, transit seconds, standard error a day)."""
    L = np.arange(len(acc), dtype=float)
    pk = transit_peak(acc, bin_s)
    lo, hi = max(int(pk * (1 - span)), 1), min(int(pk * (1 + span)), len(acc) - 1)
    x, y = L[lo:hi + 1], acc[lo:hi + 1]
    B = np.column_stack([((x - pk) / pk) ** k for k in range(order + 1)])
    best = None
    for c in pk + np.arange(-8, 9) * (5.0 / bin_s):
        for sd in pk * np.arange(0.02, 0.1801, 0.005):
            X = np.column_stack([np.exp(-0.5 * ((x - c) / sd) ** 2), B])
            beta = np.linalg.lstsq(X, y, rcond=None)[0]
            sse = float(((y - X @ beta) ** 2).sum())
            if best is None or sse < best[0]:
                best = (sse, beta, c, sd)
    _, beta, c, sd = best
    amp = beta[0]
    for _ in range(8):                                  # Gauss-Newton from the grid's best
        g = np.exp(-0.5 * ((x - c) / sd) ** 2)
        J = np.column_stack([g, amp * g * (x - c) ** 2 / sd ** 3, amp * g * (x - c) / sd ** 2, B])
        r = y - (amp * g + B @ beta[1:])
        step = np.linalg.lstsq(J, r, rcond=None)[0]
        amp, sd, c = amp + step[0], max(sd + step[1], 0.5), c + step[2]
        beta = np.concatenate([[amp], beta[1:] + step[3:]])
    g = np.exp(-0.5 * ((x - c) / sd) ** 2)
    J = np.column_stack([g, amp * g * (x - c) ** 2 / sd ** 3, amp * g * (x - c) / sd ** 2, B])
    JtJi = np.linalg.pinv(J.T @ J)
    cov = JtJi @ (J.T * np.maximum(y, 1.0)) @ J @ JtJi          # counts: the variance of a bin is its count
    r = y - (amp * g + B @ beta[1:])
    cov = cov * max(1.0, float((r ** 2 / np.maximum(y, 1.0)).sum()) / (len(y) - J.shape[1]))   # and what the fit leaves
    grad = np.zeros(J.shape[1])
    grad[0], grad[1] = sd * np.sqrt(2 * np.pi), amp * np.sqrt(2 * np.pi)
    return float(amp * sd * np.sqrt(2 * np.pi) / n), c * bin_s, float(np.sqrt(grad @ cov @ grad) / n), sd * bin_s


def through_window_match(days, a, b, tau, win=0.25):
    """The cut rule: an entry passed through if an unused exit at the far end falls inside the transit window."""
    tot = 0
    for ev, _ in days:
        x, y = ev[a], ev[b]
        j, ny = 0, len(y)
        for t in x:
            lo, hi = t + tau * (1 - win), t + tau * (1 + win)
            while j < ny and y[j] < lo:
                j += 1
            if j < ny and y[j] <= hi:
                tot += 1
                j += 1
    return tot / float(len(days))


MATCH_FORMS = ("first unused exit", "any exit, reused", "nearest exit, one to one")
MATCH_FRACTIONS = (0.0015, 0.0025, 0.004, 0.006, 0.008, 0.01, 0.0125, 0.015, 0.02, 0.025, 0.03, 0.035, 0.04, 0.05, 0.06,
                   0.07, 0.09, 0.12, 0.15, 0.2, 0.25)        # of the transit, from the loggers' one second up
MATCH_SECONDS = (1, 2, 3, 4, 5, 10, 15, 20, 30, 45, 60, 90, 120)    # one tolerance for every valley


def match_count(days, a, b, tau, h, form):
    """The window-match family on the timestamps as the logs hold them (whole seconds): an entry passed through
    if a far-end exit falls within h seconds of one transit later. Three forms a run writes: the first unused exit
    in the window (one to one), any exit in the window (exits reused), the nearest exit to the expected time (one
    to one, the closest entry keeps it)."""
    tot = 0
    for ev, _ in days:
        x, y = np.floor(ev[a]), np.floor(ev[b])
        if not len(x) or not len(y):
            continue
        if form == "any exit, reused":
            tot += int((np.searchsorted(y, x + tau + h, "right") > np.searchsorted(y, x + tau - h, "left")).sum())
        elif form == "nearest exit, one to one":
            tgt = x + tau
            i = np.searchsorted(y, tgt)
            i0, i1 = np.clip(i - 1, 0, len(y) - 1), np.clip(i, 0, len(y) - 1)
            pick = np.where(np.abs(y[i1] - tgt) < np.abs(y[i0] - tgt), i1, i0)
            tot += len(np.unique(pick[np.abs(y[pick] - tgt) <= h]))
        else:
            j, ny = 0, len(y)
            for t in x:
                lo, hi = t + tau - h, t + tau + h
                while j < ny and y[j] < lo:
                    j += 1
                if j < ny and y[j] <= hi:
                    tot += 1
                    j += 1
    return tot / float(len(days))


def match_family(W, X):
    """{(form, kind, width): {valley: west share}} for every member of the family."""
    out = {}
    for form in MATCH_FORMS:
        for kind, widths in (("fraction", MATCH_FRACTIONS), ("seconds", MATCH_SECONDS)):
            for wd in widths:
                sh = {}
                for v in VALLEYS:
                    days, x = W[v]["road"], X[v]
                    h1 = wd * x["transit"][0] if kind == "fraction" else float(wd)
                    h2 = wd * x["transit"][1] if kind == "fraction" else float(wd)
                    sh[v] = share_w(x["in_w"], x["in_e"], match_count(days, "inW", "outE", x["transit"][0], h1, form),
                                    match_count(days, "inE", "outW", x["transit"][1], h2, form))
                out[(form, kind, wd)] = sh
    return out


def accumulation(days, a, b):
    """The mean daily peak of what has come in at one end less what has gone out at it (the cordon reading)."""
    out = []
    for ev, _ in days:
        t = np.concatenate([ev[a], ev[b]])
        s = np.concatenate([np.ones(len(ev[a])), -np.ones(len(ev[b]))])
        out.append(max(0.0, float(np.cumsum(s[np.argsort(t, kind="stable")]).max())) if len(t) else 0.0)
    return float(np.mean(out))


def fit_on_parks_days(days, weekend, activity):
    """Each gateway's daily entries fitted on the valley's car-park activity that day with a weekend term; the
    share of the entries that move with the visits (per-gateway rates fitted to the day's totals)."""
    X = np.column_stack([np.ones(len(days)), weekend, activity])
    b = {}
    for key in ("inW", "inE"):
        y = np.array([len(ev[key]) for ev, _ in days], dtype=float)
        b[key] = max(float(np.linalg.lstsq(X, y, rcond=None)[0][2]), 0.0)
    return b["inW"] / max(b["inW"] + b["inE"], 1e-9)


def vehicle_hours(days):
    """Vehicle-hours a survey day inside the valley: everything in at either end less everything out, over time."""
    out = []
    for ev, _ in days:
        t = np.concatenate([ev["inW"], ev["inE"], ev["outW"], ev["outE"]])
        s = np.concatenate([np.ones(len(ev["inW"]) + len(ev["inE"])), -np.ones(len(ev["outW"]) + len(ev["outE"]))])
        o = np.argsort(t, kind="stable")
        t, n = t[o], np.cumsum(s[o])
        out.append(float((n[:-1] * np.diff(t)).sum()) / 3600.0)
    return float(np.mean(out))


def entries(days, key):
    return float(np.mean([len(ev[key]) for ev, _ in days]))


def entries_by_hour(days, key):
    """A logger's entries on the survey's average day, by clock hour (each survey day counted once)."""
    return np.mean([np.bincount((ev[key] // 3600).astype(int), minlength=24)[:24] for ev, _ in days], axis=0)


# a cut by the hour of the day: the entries inside one stretch of clock hours, split by gateway (the hours a run
# takes to be free of through traffic once it has plotted the flows by hour). (label, first hour, hour it ends before)
HOUR_MORNINGS = ([("before %02d:00" % h, 5, h) for h in (8, 9, 10, 11, 12, 13, 14)] +
                 [("%02d:00 to %02d:00" % (a, b), a, b) for a, b in ((7, 10), (8, 11), (8, 12), (9, 12), (9, 13),
                                                                      (10, 13), (10, 14))])
HOUR_MIDDAYS = [("%02d:00 to %02d:00" % (a, b), a, b) for a, b in ((11, 15), (12, 16))]
HOUR_AFTERNOONS = [("after %02d:00" % h, h, 23) for h in (12, 13, 14, 15, 16, 18, 20)]
HOUR_CUTS = HOUR_MORNINGS + HOUR_MIDDAYS + HOUR_AFTERNOONS


CRUDE_LEVELS = (("flanks at 0.6 and 1.4 transits", (0.6, 1.4)), ("flanks at 0.5 and 1.5 transits", (0.5, 1.5)),
                ("one lag, 1.8 transits", (1.8,)), ("one lag, 0.5 transits", (0.5,)))
CRUDE_BOXES = (2.0, 3.0, 4.0)                          # deviations of the fitted bell either side of the transit


def pair_excess_box(acc, n, bin_s, tau, sd_s, k, lags):
    """The golden's idea in its crudest form: all pairs a day in a box of k deviations either side of the transit,
    less the mean of the same box at other lags (multiples of the transit) as the level chance alone makes."""
    h = int(round(k * sd_s / bin_s))

    def box(c):
        m = int(round(c / bin_s))
        return float(acc[max(m - h, 0):m + h + 1].sum()) / n

    return box(tau) - float(np.mean([box(f * tau) for f in lags]))


def through_fit_lognormal(acc, n, bin_s, order=2, span=0.8):
    """A rebuild of the golden for the bands alone: the bell drawn lognormal in the lag (a transit is a distance over
    a speed) on the same smooth curve, fitted on a grid and then a finer one. Returns the through vehicles a day."""
    L = np.arange(len(acc), dtype=float)
    pk = transit_peak(acc, bin_s)
    lo, hi = max(int(pk * (1 - span)), 1), min(int(pk * (1 + span)), len(acc) - 1)
    x, y = L[lo:hi + 1], acc[lo:hi + 1]
    B = np.column_stack([((x - pk) / pk) ** k for k in range(order + 1)])

    def fit(c, sg):
        X = np.column_stack([np.exp(-0.5 * (np.log(x / c) / sg) ** 2) / (x * sg * np.sqrt(2 * np.pi)), B])
        beta = np.linalg.lstsq(X, y, rcond=None)[0]
        return float(((y - X @ beta) ** 2).sum()), float(beta[0]), c, sg

    step_c, step_s = 5.0 / bin_s, 0.005
    best = min(fit(c, sg) for c in pk + np.arange(-8, 9) * step_c for sg in np.arange(0.02, 0.1801, step_s))
    best = min(fit(c, sg) for c in best[2] + np.arange(-10, 11) * step_c / 10
               for sg in np.maximum(best[3] + np.arange(-10, 11) * step_s / 10, 0.005))
    return best[1] / n


def through_box_line(acc, n, bin_s, c_s, sd_s, k, f0, f1):
    """A rebuild of the golden for the bands alone: all pairs a day within k deviations of the bell's centre, over a
    straight line fitted to the lags f0 to f1 deviations out on either side."""
    L = np.arange(len(acc), dtype=float) * bin_s
    d = np.abs(L - c_s)
    box, fl = d <= k * sd_s, (d >= f0 * sd_s) & (d <= f1 * sd_s)
    return float((acc[box] - np.polyval(np.polyfit(L[fl], acc[fl], 1), L[box])).sum() / n)


def shift_predictor(days, a, b, bin_s):
    """What chance alone pairs, by lag: each survey day's entries at one end against the exits at the other end on
    the other survey days of the same weekday, a day of exits each (the survey's days are consecutive, so every
    seventh shares a weekday). No vehicle is in both, so it holds no through pair."""
    nb = int((S1_ - S0) / bin_s)
    maxlag = int(MAXLAG_S / bin_s)

    def counts(k):
        return np.array([np.bincount(((ev[k] - S0) // bin_s).astype(int), minlength=nb)[:nb] for ev, _ in days], float)

    def pairs(x, y):
        return np.fft.irfft(np.conj(np.fft.rfft(x, 2 * nb)) * np.fft.rfft(y, 2 * nb), 2 * nb)[:maxlag]

    xs, ys = counts(a), counts(b)
    out = np.zeros(maxlag)
    for g in range(7):
        idx = np.arange(g, len(days), 7)
        if len(idx) > 1:
            own = sum(pairs(xs[i], ys[i]) for i in idx)
            out += (pairs(xs[idx].sum(axis=0), ys[idx].sum(axis=0)) - own) / (len(idx) - 1)
    return out


def through_shift(acc, sp, n, bin_s, c_s, sd_s, k):
    """A rebuild of the golden for the bands alone: all pairs a day within k deviations of the bell's centre, over
    the shift predictor scaled to the observed pairs on the lags away from the bell (0.2 to 1.8 transits, more than
    four deviations out)."""
    L = np.arange(len(acc), dtype=float) * bin_s
    d = np.abs(L - c_s)
    ref = (L >= 0.2 * c_s) & (L <= 1.8 * c_s) & (d > 4 * sd_s)
    box = d <= k * sd_s
    return float((acc[box] - acc[ref].sum() / sp[ref].sum() * sp[box]).sum() / n)


def share_w(in_w, in_e, th_we, th_ew):
    dw, de = max(in_w - th_we, 0.0), max(in_e - th_ew, 0.0)
    return dw / max(dw + de, 1e-9)


# ---------------------------------------------------------------- the estimates, valley by valley
S1_VARIANTS = [("ma3", 1), ("d1", 1), ("d2", 1), ("ma5", 1), ("ma7", 1), ("d2", 2)]


# ---------------------------------------------------------------- S2: which gateway the car parks' parties came through
# The road logs hold every vehicle and the bay counts hold the parked parties; what joins them is time. A party that
# enters at a gateway and drives straight to a car park changes that car park's count one drive later, at the first
# mark after it parks. So, for a car park and a gateway, pair every entry with every five-minute change of the bay
# count by the offset between them (the start of the change's five minutes less the entry's time): the parties that
# drove straight in sit in a box one drive wide of five minutes; every other pair is chance, and chance pairs follow
# the day's own curves (more entries and more parking on a busy day, both through the morning). The golden takes
# from each day's changes what that day was expected to show (the other days' changes at the same poll, per unit of
# their level, times its own level), pairs what is left with the entries, sums the box, and takes from it the level
# of the pairs on the half hour of offsets before the box (a change of the count cannot follow an entry that came
# after it, so what sits there is chance and the day's own error of level, the same at the box). A quarter of the
# parties stop on the way and fall outside the box at both gateways alike, so the box counts are a share of the
# parties and only their proportion between the gateways is read.
CELL = 30.0                                   # the entries are counted in cells of this many seconds
NCELL = int((S1_ - S0) / CELL)
PER = int(POLL * 60 / CELL)                   # cells in one poll
QMIN, QMAX = -80, 110                         # offsets kept, in cells: from -40 minutes to +55
QS = np.arange(QMIN, QMAX + 1)
NOON = int((13 * 60 - T0) / POLL) - 1         # the mark at 13:00
LEVELS = ("hours", "peak", "noon", "rises", "shift")     # what scales a day's expected changes; "shift": nothing
POOLS = ("type", "all")                       # the other days of its kind (weekend or working day), or every other day
# the battery: (pool, level, half-margin of the box in seconds, width of an additive level read on the offsets before
# the box or None, drive times as filed or fitted)
S2_VARIANTS = ([("type", "hours", 30, 1800, "filed")] +
               [("type", "hours", h, None, "filed") for h in (90, 60, 120, 150)] +
               [("all", "hours", 90, None, "filed"), ("all", "hours", 120, None, "filed"),
                ("type", "peak", 90, None, "filed"), ("type", "peak", 120, None, "filed"),
                ("all", "peak", 60, None, "filed"), ("type", "noon", 90, None, "filed"),
                ("type", "noon", 120, None, "filed"), ("type", "hours", 90, 900, "filed"),
                ("type", "hours", 90, 1800, "filed"), ("all", "hours", 120, 1800, "filed"),
                ("type", "peak", 90, 1800, "filed"), ("type", "hours", 60, 1800, "filed"),
                ("type", "hours", 90, None, "fitted"), ("all", "hours", 90, None, "fitted")])
S2_GOLDEN = ("type", "hours", 30, 1800, "filed")
NVAR = len(S2_VARIANTS)
# rebuilds of the arrivals that widen the stated bands and nothing else (the routes and the families stay on the
# diagonal of S1_VARIANTS against S2_VARIANTS): the two a ten-minute grid gives
S1_BAND_ONLY = ["d2", "ma7"]
# and rebuilds of the split that do the same: every member of the admission grid below that its two checks admit in
# every valley (the list is filled by estimate())
ADMITTED = []
BATTERY_KEYS = ["v%d" % i for i in range(NVAR)]


def split_keys():
    return BATTERY_KEYS + ["w%d" % j for j in range(len(ADMITTED))]


ARR_KEYS = ["v%d" % i for i in range(len(S1_VARIANTS))] + ["b%d" % j for j in range(len(S1_BAND_ONLY))]
HOUR_KEYS = ["golden", "alt"] + ["b%d" % j for j in range(len(S1_BAND_ONLY))]
# the admission grid (every box and level a run could write, read against two checks on the pairs themselves)
GRID_H = (0, 30, 60, 90, 120, 150, 180, 240)
GRID_F = (None, 900, 1800)
# the position rules: each car park's parties shared between the gateways by its drive to each, to a power
GRAVITY = (0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 3.0)
NET_HOURS = (11, 12, 13, 14)


def entry_cells(days, key):
    out = np.zeros((len(days), NCELL))
    for i, (ev, _) in enumerate(days):
        out[i] = np.bincount(((ev[key] - S0) // CELL).astype(int), minlength=NCELL)[:NCELL]
    return out


def lag_tensor(n):
    """days x offsets x polls: the entries in the cell that sits each offset before the start of each poll's five
    minutes (offset cell q holds the pairs whose offset is in (30(q - 1), 30q] seconds)."""
    idx = PER * np.arange(NB)[None, :] - QS[:, None]
    ok = (idx >= 0) & (idx < NCELL)
    return n[:, np.clip(idx, 0, NCELL - 1)] * ok


def box(d, h, tail=0.0):
    """The offsets (d - 300 - h, d + h + tail] as a slice of QS: a party that drives d seconds and parks shows at
    the first mark after it, so its offset is within five minutes before d; h is the room for the drive's spread."""
    return slice(int(round((d - POLL * 60 - h) / CELL)) + 1 - QMIN, int(round((d + h + tail) / CELL)) - QMIN + 1)


def flank(d, h, f):
    """The f seconds of offsets before the box: a change of the count cannot follow an entry that came after it."""
    hi = int(round((d - POLL * 60 - h) / CELL)) - QMIN
    return slice(hi - int(round(f / CELL)) + 1, hi + 1)


def expected_changes(D, level, pools):
    """Each day's expected change by poll at one car park: the changes of the other days of its pool, summed, per
    unit of their level, times its own level (level None: their plain mean)."""
    E = np.zeros_like(D)
    for idx in pools:
        tot = D[idx].sum(axis=0)
        if level is None:
            E[idx] = (tot[None, :] - D[idx]) / (len(idx) - 1.0)
        else:
            lv = level[idx]
            E[idx] = lv[:, None] * (tot[None, :] - D[idx]) / (lv.sum() - lv)[:, None]
    return E


def linkage(Wv):
    """Everything the split needs from one valley: per car park and gateway, per day and offset, the pairs of the
    entries with what is left of the bay count's changes under each expected level."""
    days, parks = Wv["road"], Wv["parks"]
    nd = len(days)
    sl = slice(SURVEY0, SURVEY0 + RDAYS)
    occ = [p["occ"][sl] for p in parks]
    D = [_changes(o) for o in occ]
    tot = sum(occ)
    level = {"hours": tot.sum(axis=1), "peak": tot.max(axis=1), "noon": tot[:, NOON],
             "rises": sum(np.maximum(d, 0).sum(axis=1) for d in D), "shift": None}
    wk = Wv["weekend"] > 0
    pools = {"type": [np.where(wk)[0], np.where(~wk)[0]], "all": [np.arange(nd)]}
    series, names = [], {}
    for k, d in enumerate(D):
        for pool in POOLS:
            for lv in LEVELS:
                names[(pool, lv, k)] = len(series)
                series.append(d - expected_changes(d, level[lv], pools[pool]))
        names[("raw", k)] = len(series)
        series.append(d)
        names[("rise", k)] = len(series)
        series.append(np.maximum(d, 0))
    eps = np.stack(series, axis=2)                               # days x polls x series
    A = {g: lag_tensor(entry_cells(days, key)) for g, key in (("W", "inW"), ("E", "inE"))}
    H = {g: np.matmul(A[g], eps) for g in A}                     # days x offsets x series
    Ho = {}
    for g, key in (("W", "outW"), ("E", "outE")):                # the same pairs with the exits, golden level only
        a = lag_tensor(entry_cells(days, key))
        Ho[g] = np.stack([np.einsum("iqj,ij->iq", a, eps[:, :, names[(S2_GOLDEN[0], S2_GOLDEN[1], k)]])
                          for k in range(len(parks))], axis=2)
    drives = {"filed": [p["drive_filed"] for p in parks]}
    shift = []
    for gi, g in enumerate("WE"):                                # the drives a run would read off the pairs: at each
        def held(s):                                             # gateway, the one shift of every filed drive (90 s
            return sum(H[g][:, :, names[(S2_GOLDEN[0], S2_GOLDEN[1], k)]].sum(axis=0)[       # either way) whose
                       box(drives["filed"][k][gi] + s, 0)].sum() for k in range(len(parks)))  # boxes hold most
        shift.append(max((30.0 * s for s in range(-3, 4)), key=held))
    drives["fitted"] = [(d[0] + shift[0], d[1] + shift[1]) for d in drives["filed"]]
    return {"H": H, "Hout": Ho, "A": A, "D": D, "names": names, "drives": drives, "nd": nd, "level": level,
            "nparks": len(parks)}


def linked(L, key, h, f=None, drive="filed", tail=0.0, exits=False):
    """Per day and gateway, the pairs in every car park's box (over a level read on the f seconds before it, if f),
    summed over the valley's car parks: {"W": days, "E": days}. key names the series: (pool, level), "raw", "rise"."""
    out = {}
    for gi, g in enumerate("WE"):
        tot = np.zeros(L["nd"])
        for k in range(L["nparks"]):
            d = L["drives"][drive][k][gi]
            if exits:
                h_ = L["Hout"][g][:, :, k]
                tot -= h_[:, box(-d, h)].sum(axis=1)             # a party that leaves lowers the count one drive
                continue                                         # before it passes the gateway
            h_ = L["H"][g][:, :, L["names"][key + (k,) if isinstance(key, tuple) else (key, k)]]
            b = box(d, h, tail)
            x = h_[:, b].sum(axis=1)
            if f:
                fl = flank(d, h, f)
                x = x - h_[:, fl].mean(axis=1) * (b.stop - b.start)
            tot += x
        out[g] = tot
    return out


def split_of(lk):
    """The west gateway's share of the linked parties and its standard error from the days' own contributions."""
    a, b = lk["W"], lk["E"]
    A_, B_ = max(a.sum(), 0.0), max(b.sum(), 0.0)
    s = A_ / max(A_ + B_, 1e-9)
    z = (B_ * (a - a.mean()) - A_ * (b - b.mean())) / max(A_ + B_, 1e-9) ** 2
    return s, float(np.sqrt((z ** 2).sum()))


def window_entries(L, k, h, drive="filed"):
    """For car park k: per day and poll, the entries at each gateway that sit inside its box before that poll."""
    out = {}
    for gi, g in enumerate("WE"):
        out[g] = L["A"][g][:, box(L["drives"][drive][k][gi], h), :].sum(axis=1)
    return out


def linkage_shortcuts(L, rises_by_park):
    """The one-step uses of the same idea, each a west share: the pairs in the box with nothing taken out (the bay
    count's changes, or its rises alone); each poll's rise shared between the gateways by their entries one drive
    earlier; a regression of the change on both gateways' entries one drive earlier; the correlation of the two;
    and the pairs over the plain mean of the other days (by kind of day, and over every day)."""
    out = {}
    for tag, key in (("lagraw", "raw"), ("lagrise", "rise"), ("lagprofile", ("type", "shift")),
                     ("lagprofile_all", ("all", "shift"))):
        lk = linked(L, key, 90)
        a, b = max(lk["W"].sum(), 0.0), max(lk["E"].sum(), 0.0)
        out[tag] = a / max(a + b, 1e-9)
    sh_w = sh_e = 0.0
    ols = [0.0, 0.0]
    cor_num = cor_den = 0.0
    for k in range(L["nparks"]):
        x = window_entries(L, k, 90)
        d = L["D"][k]
        r = np.maximum(d, 0)
        den = np.maximum(x["W"] + x["E"], 1e-9)
        sh_w += float((r * x["W"] / den).sum())
        sh_e += float((r * x["E"] / den).sum())
        Xm = np.column_stack([np.ones(d.size), x["W"].ravel(), x["E"].ravel()])
        beta = np.linalg.lstsq(Xm, d.ravel(), rcond=None)[0]
        ols[0] += max(beta[1], 0.0) * x["W"].sum()
        ols[1] += max(beta[2], 0.0) * x["E"].sum()
        cw = max(float(np.corrcoef(x["W"].ravel(), d.ravel())[0, 1]), 0.0)
        ce = max(float(np.corrcoef(x["E"].ravel(), d.ravel())[0, 1]), 0.0)
        cor_num += rises_by_park[k] * (cw / max(cw + ce, 1e-9) if cw + ce > 0 else 0.5)
        cor_den += rises_by_park[k]
    out["lagshare"] = sh_w / max(sh_w + sh_e, 1e-9)
    out["lagols"] = ols[0] / max(ols[0] + ols[1], 1e-9) if ols[0] + ols[1] > 0 else 0.5
    out["lagcorr"] = cor_num / cor_den
    return out


def admission(L):
    """Every level and box of the grid with the two checks a run can make on the pairs themselves: with no level
    read before the box, the pairs on the 30 minutes of offsets before it are within two standard errors of none
    at both gateways; with one, its nearer and its further half agree to within two standard errors."""
    out = []
    for pool in POOLS:
        for lv in LEVELS:
            for h in GRID_H:
                for f in GRID_F:
                    ok = True
                    for gi, g in enumerate("WE"):
                        tot = np.zeros(L["nd"])
                        for k in range(L["nparks"]):
                            d = L["drives"]["filed"][k][gi]
                            h_ = L["H"][g][:, :, L["names"][(pool, lv, k)]]
                            n = box(d, h).stop - box(d, h).start
                            if f is None:
                                tot += h_[:, flank(d, h, 1800)].mean(axis=1) * n
                            else:
                                fl = flank(d, h, f)
                                mid = (fl.start + fl.stop) // 2
                                tot += (h_[:, mid:fl.stop].mean(axis=1) - h_[:, fl.start:mid].mean(axis=1)) * n
                        se = tot.std(ddof=1) / np.sqrt(L["nd"])
                        ok = ok and abs(tot.mean()) <= 2.0 * se
                    s, _ = split_of(linked(L, (pool, lv), h, f))
                    out.append(((pool, lv, h, f), ok, s))
    return out


def gravity_share(parks, weights, power):
    """A position rule: each car park's parties shared between the gateways in inverse proportion to its drive to
    each, to a power (a large power is the nearer gateway), the car parks weighted by their own arrivals."""
    num = den = 0.0
    for p, w in zip(parks, weights):
        dw, de = p["drive_filed"]
        num += w * (dw ** -power) / (dw ** -power + de ** -power)
        den += w
    return num / den


# ---------------------------------------------------------------- the estimates, valley by valley
def _hourly_max(by_poll):
    return float(by_poll.reshape(-1, PPH).sum(axis=1).max())


def estimate(W):
    T, P, S, X = {}, {}, {}, {}
    for v in VALLEYS:
        parks = W[v]["parks"]
        occs = [p["occ"] for p in parks]
        t = {"truth": sum(p["arr_day"].mean() for p in parks),
             "rises": sum(arr_rises(o).mean() for o in occs),
             "rich": sum(arr_richardson(o) for o in occs),
             "across": sum(rates_across_days(o)[0].sum() for o in occs),
             "borrowed": sum(arr_borrowed(o) for o in occs),
             "fill": sum(o.max(axis=1).mean() for o in occs)}
        for i, (mode, step) in enumerate(S1_VARIANTS):
            t["v%d" % i] = sum(arr_qv(o, mode, step).mean() for o in occs)
        for j, kind in enumerate(S1_BAND_ONLY):
            t["b%d" % j] = sum(arr_ten(o, kind).mean() for o in occs)
        t["golden"] = t["v0"]
        t["se"] = 0.5 * float(np.sqrt(sum(movement_se(o) ** 2 for o in occs)))
        prof = sum(slot_rates(o)[0] for o in occs).reshape(-1, PPH).sum(axis=1)
        h0 = int(np.argmax(prof)) * PPH
        wts = np.zeros(NB)
        wts[h0:h0 + PPH] = 1.0
        rises_h = _hourly_max(sum(np.maximum(_changes(o), 0).mean(axis=0) for o in occs))
        p = {"truth": _hourly_max(sum(pk["arr_bin"].mean(axis=0) for pk in parks)),
             "golden": _hourly_max(sum(slot_rates(o, "ma3")[0] for o in occs)),
             "alt": _hourly_max(sum(slot_rates(o, "d1")[0] for o in occs)),
             "rises": rises_h,
             "across": _hourly_max(sum(rates_across_days(o)[0] for o in occs))}
        for j, kind in enumerate(S1_BAND_ONLY):                 # the busiest hour on the ten-minute grid
            p["b%d" % j] = float(sum(slot_arrivals_ten(o, kind) for o in occs).reshape(-1, PPH // 2).sum(axis=1).max())
        p["se"] = 0.5 * float(np.sqrt(sum(movement_se(o, "ma3", wts) ** 2 for o in occs)))
        p["rich"] = rises_h * t["rich"] / t["rises"]
        p["borrowed"] = rises_h * t["borrowed"] / t["rises"]
        p["fill"] = rises_h
        days = W[v]["road"]
        nd = len(days)
        wk = W[v]["weekend"] > 0
        in_w, in_e = entries(days, "inW"), entries(days, "inE")
        out_w, out_e = entries(days, "outW"), entries(days, "outE")
        tw, te = float(np.mean([tr["WE"] for _, tr in days])), float(np.mean([tr["EW"] for _, tr in days]))
        # ---- the split the files hold nowhere: the car parks' parties by the gateway they came in through
        L = linkage(W[v])
        s = {"truth": W[v].get("via_w_truth", float("nan"))}
        gl = None
        for i, (pool, lv, h, f, drv) in enumerate(S2_VARIANTS):
            lk = linked(L, (pool, lv), h, f, drv)
            s["v%d" % i], se_i = split_of(lk)
            if (pool, lv, h, f, drv) == S2_GOLDEN:
                gl, s["se"] = lk, se_i
        s["golden"] = s["v%d" % S2_VARIANTS.index(S2_GOLDEN)]
        link_w, link_e = float(gl["W"].mean()), float(gl["E"].mean())
        s.update(linkage_shortcuts(L, [arr_rises(o).mean() for o in occs]))
        gh, gf = S2_GOLDEN[2], S2_GOLDEN[3]
        s["box0"] = split_of(linked(L, S2_GOLDEN[:2], 0, gf))[0]
        s["tail"] = split_of(linked(L, S2_GOLDEN[:2], gh, gf, tail=2400.0))[0]
        s["nolevel"], s["nolevel_se"] = split_of(linked(L, S2_GOLDEN[:2], gh))
        ex = linked(L, S2_GOLDEN[:2], gh, exits=True)
        s["exits_linked"] = split_of(ex)[0]
        # the plain placebos a run reaches for once it pairs the two records: the golden's own box and level with
        # nothing else taken out for chance, or with the plain mean of the other days in the expected changes'
        # place. Where the box holds less than the level at both gateways the pairing has no figure to give and
        # the route falls back on the road's own entries; at one gateway alone, it files that gateway at nought.
        plain = {}
        for tag, key in (("rawlevel", "raw"), ("shiftlevel", ("type", "shift")), ("shiftlevel_all", ("all", "shift"))):
            lk = linked(L, key, gh, gf)
            a_, b_ = float(lk["W"].sum()), float(lk["E"].sum())
            s[tag] = (in_w / (in_w + in_e) if a_ <= 0 and b_ <= 0
                      else max(a_, 0.0) / max(max(a_, 0.0) + max(b_, 0.0), 1e-9))
            plain[tag] = (a_ / nd, b_ / nd)
        # the two readings of the offsets before the golden's box, in boxes a day with their errors: the level the
        # golden takes out (the pairs on its half hour), and that half hour's nearer half less its further half
        placebo, halves = {}, {}
        for tag, key in (("golden", S2_GOLDEN[:2]), ("plain mean of the other days", ("type", "shift")),
                         ("nothing taken out", "raw")):
            row, hrow = [], []
            for gi, g in enumerate("WE"):
                tot, dif = np.zeros(nd), np.zeros(nd)
                for k in range(L["nparks"]):
                    d = L["drives"]["filed"][k][gi]
                    h_ = L["H"][g][:, :, L["names"][key + (k,) if isinstance(key, tuple) else (key, k)]]
                    n = box(d, gh).stop - box(d, gh).start
                    fl = flank(d, gh, gf)
                    mid = (fl.start + fl.stop) // 2
                    tot += h_[:, fl].mean(axis=1) * n
                    dif += (h_[:, mid:fl.stop].mean(axis=1) - h_[:, fl.start:mid].mean(axis=1)) * n
                row.append((float(tot.mean()), float(tot.std(ddof=1) / np.sqrt(nd))))
                hrow.append((float(dif.mean()), float(dif.std(ddof=1) / np.sqrt(nd))))
            placebo[tag], halves[tag] = row, hrow
        grid = admission(L)
        # ---- what the road alone gives: every vehicle at a gateway, split every way a run could cut it
        s["raw"] = in_w / (in_w + in_e)
        s["exits"] = out_w / (out_w + out_e)
        s["both"] = (in_w + out_w) / (in_w + out_w + in_e + out_e)
        # the day's net balance: a gateway's entries less its surplus of entries over exits, the vehicles that came
        # in there and left by the other end
        net = (in_w - max(in_w - out_w, 0.0), in_e - max(in_e - out_e, 0.0))
        s["netflow"] = net[0] / (net[0] + net[1])
        nday = np.array([[min(len(ev["inW"]), len(ev["outW"])), min(len(ev["inE"]), len(ev["outE"]))]
                         for ev, _ in days], dtype=float)
        s["netflow_daily"] = float(nday[:, 0].sum() / nday.sum())                # the same balance struck day by day
        by_hour = (entries_by_hour(days, "inW"), entries_by_hour(days, "inE"))
        ex_hour = (entries_by_hour(days, "outW"), entries_by_hour(days, "outE"))
        for hh in NET_HOURS:                                    # what has come in at a gateway and not gone out by hh
            a_ = max(float(by_hour[0][:hh].sum() - ex_hour[0][:hh].sum()), 0.0)
            b_ = max(float(by_hour[1][:hh].sum() - ex_hour[1][:hh].sum()), 0.0)
            s["netin|%d" % hh] = a_ / max(a_ + b_, 1e-9)
        for label, h0_, h1_ in HOUR_CUTS:                       # the cut by the hour of the day
            s["hours|" + label] = float(by_hour[0][h0_:h1_].sum()
                                        / max(by_hour[0][h0_:h1_].sum() + by_hour[1][h0_:h1_].sum(), 1e-9))
        dw_ = np.array([len(ev["inW"]) for ev, _ in days], dtype=float)
        de_ = np.array([len(ev["inE"]) for ev, _ in days], dtype=float)
        s["weekend"] = float(dw_[wk].sum() / (dw_[wk].sum() + de_[wk].sum()))
        s["weekday"] = float(dw_[~wk].sum() / (dw_[~wk].sum() + de_[~wk].sum()))
        xw, xe = max(dw_[wk].mean() - dw_[~wk].mean(), 0.0), max(de_[wk].mean() - de_[~wk].mean(), 0.0)
        s["weekend_excess"] = xw / max(xw + xe, 1e-9)           # what the weekend adds at each gateway
        # the position rules, the car parks weighted by the golden's own arrivals
        wts_k = [arr_qv(o).mean() for o in occs]
        for pw in GRAVITY:
            s["gravity|%g" % pw] = gravity_share(parks, wts_k, pw)
        s["nearer"] = gravity_share(parks, wts_k, 60.0)
        # ---- the road's own split with the through traffic taken out (the rigorous standard design): pairs of an
        # entry at one end and an exit at the other by the lag between them, a bell at the transit on a smooth level
        cg = {(d, b): correlograms(days, a_, b_, b).sum(axis=0)
              for d, a_, b_ in (("WE", "inW", "outE"), ("EW", "inE", "outW")) for b in (5.0,)}
        gfit = {d: through_fit(cg[(d, 5.0)], nd, 5.0, 2, 0.8) for d in ("WE", "EW")}
        thr = (gfit["WE"][0], gfit["EW"][0], gfit["WE"][1], gfit["EW"][1], gfit["WE"][2], gfit["EW"][2])
        s["local_truth"] = share_w(in_w, in_e, tw, te)
        s["bell"] = share_w(in_w, in_e, thr[0], thr[1])
        m1 = through_window_match(days, "inW", "outE", thr[2])
        m2 = through_window_match(days, "inE", "outW", thr[3])
        s["match"] = share_w(in_w, in_e, m1, m2)
        for tag, wn in (("match07", 0.07), ("match12", 0.12)):
            s[tag] = share_w(in_w, in_e, through_window_match(days, "inW", "outE", thr[2], wn),
                             through_window_match(days, "inE", "outW", thr[3], wn))
        acc_w, acc_e = accumulation(days, "inW", "outW"), accumulation(days, "inE", "outE")
        s["accum"] = acc_w / max(acc_w + acc_e, 1e-9)
        car_hours = sum(o[SURVEY0:SURVEY0 + RDAYS].sum(axis=1) for o in occs) * POLL / 60.0
        s["regress"] = fit_on_parks_days(days, W[v]["weekend"], car_hours)
        day_arr = sum(arr_qv(o)[SURVEY0:SURVEY0 + RDAYS] for o in occs)          # and on the day's fitted arrivals
        s["regress_arrivals"] = fit_on_parks_days(days, W[v]["weekend"], day_arr)
        # routes that put a road figure, or the linked parties themselves, in S1's place
        dest = in_w + in_e - thr[0] - thr[1]
        stay_valley = (vehicle_hours(days) - (thr[0] + thr[1]) * thr[2] / 3600.0) / dest
        season_car_hours = sum(o.sum() for o in occs) * POLL / 60.0 / DAYS
        t["roadsub"] = dest
        t["valleystay"] = season_car_hours / stay_valley
        t["linked"] = link_w + link_e
        p["roadsub"] = p["golden"] * dest / t["golden"]
        p["valleystay"] = rises_h * t["valleystay"] / t["rises"]
        p["linked"] = p["golden"] * t["linked"] / t["golden"]
        T[v], P[v], S[v] = t, p, s
        X[v] = {"in_w": in_w, "in_e": in_e, "out_w": out_w, "out_e": out_e, "through_truth": (tw, te),
                "through_golden": thr[:2], "transit": thr[2:4], "through_match": (m1, m2), "accum": (acc_w, acc_e),
                "dest": dest, "stay_valley": stay_valley, "through_se": thr[4:6],
                "bell_sd": (gfit["WE"][3], gfit["EW"][3]),
                "stay_h": sum(o.sum() for o in occs) * POLL / 60.0 / DAYS / t["truth"],
                "peak_hour": int(np.argmax(by_hour[0] if in_w >= in_e else by_hour[1])),
                "linked": (link_w, link_e), "linked_exits": (float(ex["W"].mean()), float(ex["E"].mean())),
                "direct_truth": (float(sum(pk["direct"][0][SURVEY0:SURVEY0 + RDAYS].mean() for pk in parks)),
                                 float(sum(pk["direct"][1][SURVEY0:SURVEY0 + RDAYS].mean() for pk in parks)))
                if "direct" in parks[0] else (float("nan"), float("nan")),
                "placebo": placebo, "halves": halves, "plain": plain, "grid": grid, "drives": L["drives"],
                "park_truth": [pk.get("p_w") for pk in parks]}
        del L
    # the rebuilds for the bands alone: every member of the grid the two checks admit in every valley
    keys = [g[0] for g in X[VALLEYS[0]]["grid"]]
    held = set((pool, lv, h, f) for pool, lv, h, f, drv in S2_VARIANTS if drv == "filed")
    ADMITTED[:] = [k for i, k in enumerate(keys) if all(X[v]["grid"][i][1] for v in VALLEYS) and k not in held]
    for v in VALLEYS:
        g = {k: s for k, ok, s in X[v]["grid"]}
        for j, k in enumerate(ADMITTED):
            S[v]["w%d" % j] = g[k]
        # a run that pushes the split past the fitted value, as far again from the road's own as the fit sits
        S[v]["mirror"] = float(np.clip(2.0 * S[v]["golden"] - S[v]["raw"], 0.0, 1.0))
    return T, P, S, X


def site_figures(T, S, tk, sk, valley_value=None):
    """{member: figure}: the valley's figure (arrivals, or the busiest hour's) on estimator tk, split by share sk."""
    out = {}
    for v in VALLEYS:
        base = (valley_value or T)[v][tk]
        w = S[v][sk]
        out["%s West" % v] = base * w
        out["%s East" % v] = base * (1 - w)
    return out


def klass(x):
    return CLASSES[sum(1 for l in LINES if x >= l)]


def falsification(W, T, v, rng):
    """Corvendale's own log: the rises a five-minute poll shows a day, against what each candidate arrival series
    would show through the same poll. No file observes an arrival."""
    occs = [p["occ"] for p in W[v]["parks"]]
    obs = sum(arr_rises(o).mean() for o in occs)
    pred = {k: 0.0 for k in ("golden", "rises", "across", "borrowed", "rich")}
    for o in occs:
        a, d = slot_rates(o)
        qd = arr_qv(o)
        sc = qd / qd.mean()
        pred["golden"] += expected_rises(a, d, sc, rng)
        D = _changes(o)
        ra, rd = np.maximum(D, 0).mean(axis=0), np.maximum(-D, 0).mean(axis=0)
        rs = arr_rises(o)
        pred["rises"] += expected_rises(ra, rd, rs / rs.mean(), rng)
        aa, ad = rates_across_days(o)
        pred["across"] += expected_rises(aa, ad, np.ones(o.shape[0]), rng)
        f = arr_borrowed(o) / qd.mean()
        pred["borrowed"] += expected_rises(a * f, d * f, sc, rng)
        f = arr_richardson(o) / rs.mean()
        pred["rich"] += expected_rises(ra * f, rd * f, rs / rs.mean(), rng)
    return obs, pred



def main(verbose=True):
    W = build_world()
    T, P, S, X = estimate(W)
    say = print if verbose else (lambda *a, **k: None)
    SPLIT_KEYS = split_keys()

    say("== S1: honeypot car-park arrivals on a season day, by valley (truth 1.00) ==")
    for v in VALLEYS:
        t = T[v]
        fam = [t["v%d" % i] for i in range(len(S1_VARIANTS))]
        say("  %-11s truth %6.0f  golden %6.1f (%.3f)  family %.3f to %.3f | rises %6.1f (%.2f)  grid to zero %.2f  "
            "across days %.2f  borrowed stay %.2f  day's fill %.2f | mean stay %.2f h" % (
                v, t["truth"], t["golden"], t["golden"] / t["truth"], min(fam) / t["truth"], max(fam) / t["truth"],
                t["rises"], t["rises"] / t["truth"], t["rich"] / t["truth"], t["across"] / t["truth"],
                t["borrowed"] / t["truth"], t["fill"] / t["truth"], X[v]["stay_h"]))
    say("== busiest hour's arrivals, by valley ==")
    for v in VALLEYS:
        p = P[v]
        say("  %-11s truth %5.0f  golden %5.0f  alt %5.0f | rises %5.0f  across days %5.0f" % (
            v, p["truth"], p["golden"], p["alt"], p["rises"], p["across"]))
    say("== S2: the west gateway's share of the car parks' parties (the gateway each came in through) ==")
    for v in VALLEYS:
        s, x = S[v], X[v]
        fam = [s["v%d" % i] for i in range(NVAR)]
        say("  %-11s road entries W %5.0f E %5.0f (through %4.0f/%4.0f) | parties linked a day W %6.1f E %6.1f "
            "(drove straight in, truth %6.1f / %6.1f; %.3f of the fitted arrivals) | share truth %.4f golden %.4f "
            "(se %.4f, %+.1f se) battery %.4f to %.4f, with the band-only rebuilds %.4f to %.4f" % (
                v, x["in_w"], x["in_e"], x["through_truth"][0], x["through_truth"][1], x["linked"][0], x["linked"][1],
                x["direct_truth"][0], x["direct_truth"][1], (x["linked"][0] + x["linked"][1]) / T[v]["golden"],
                s["truth"], s["golden"], s["se"], (s["golden"] - s["truth"]) / s["se"], min(fam), max(fam),
                min(s[k] for k in SPLIT_KEYS), max(s[k] for k in SPLIT_KEYS)))
        say("  %-11s the road alone: raw %.3f exits %.3f both %.3f net balance %.3f (by day %.3f) accumulation %.3f "
            "weekend %.3f working days %.3f weekend's excess %.3f fit on the car parks' days %.3f (on fitted "
            "arrivals %.3f) | through taken out: true %.3f bell %.3f match %.3f | places: nearer %.3f inverse drive "
            "%.3f | pairs in one step: raw %.3f rises %.3f shared %.3f regression %.3f correlation %.3f" % (
                "", s["raw"], s["exits"], s["both"], s["netflow"], s["netflow_daily"], s["accum"], s["weekend"],
                s["weekday"], s["weekend_excess"], s["regress"], s["regress_arrivals"], s["local_truth"], s["bell"],
                s["match"], s["nearer"], s["gravity|1"], s["lagraw"], s["lagrise"], s["lagshare"], s["lagols"],
                s["lagcorr"]))
        say("  %-11s beside the golden: plain mean of the other days %.4f (every day %.4f) | box with no margin "
            "%.4f | the same box with no level read before it %.4f (se %.4f) | box carried 40 minutes on %.4f | the "
            "exits paired with the falls %.4f (linked out W %6.1f E %6.1f) | drives filed %s fitted %s" % (
                "", s["lagprofile"], s["lagprofile_all"], s["box0"], s["nolevel"], s["nolevel_se"], s["tail"],
                s["exits_linked"],
                x["linked_exits"][0], x["linked_exits"][1],
                " ".join("%.0f/%.0f" % d for d in x["drives"]["filed"]),
                " ".join("%.0f/%.0f" % d for d in x["drives"]["fitted"])))
    say("== the golden: pool %s, level %s, margin %d s, the level read on the %d s of offsets before the box, drives "
        "as %s ==" % S2_GOLDEN)
    say("== before the box: the pairs on the %d s of offsets before it, as a box's worth in parties a day (W, E; "
        "with its standard error); the golden takes this level out ==" % S2_GOLDEN[3])
    for v in VALLEYS:
        say("  %-11s %s" % (v, " | ".join("%s: W %+7.1f (%.1f) E %+7.1f (%.1f)" % (
            tag, row[0][0], row[0][1], row[1][0], row[1][1]) for tag, row in X[v]["placebo"].items())))
    say("== the placebo: that stretch's nearer half less its further half, as a box's worth in parties a day (W, E; "
        "with its standard error) ==")
    for v in VALLEYS:
        say("  %-11s %s" % (v, " | ".join("%s: W %+7.1f (%.1f) E %+7.1f (%.1f)" % (
            tag, row[0][0], row[0][1], row[1][0], row[1][1]) for tag, row in X[v]["halves"].items())))
    say("== the plain placebos in the golden's box and level, in parties linked a day (W, E) and the west share each "
        "files: %s ==" % "; ".join("%s %s" % (v, ", ".join(
            "%s W %+.1f E %+.1f share %.4f" % (lab, X[v]["plain"][k][0], X[v]["plain"][k][1], S[v][k])
            for lab, k in (("nothing else taken out", "rawlevel"), ("the other days of its kind", "shiftlevel"),
                           ("every other day", "shiftlevel_all")))) for v in VALLEYS))

    def variant(i, base=None):
        tk, sk = "v%d" % (i % len(S1_VARIANTS)), "v%d" % i
        if base is None:
            return site_figures(T, S, tk, sk)
        return site_figures(T, S, "golden" if i % 2 == 0 else "alt", sk, valley_value=base)

    truth = site_figures(T, S, "truth", "truth")
    golden = site_figures(T, S, "golden", "golden")
    fam = [variant(i) for i in range(NVAR)]
    lattice = {"S1": site_figures(T, S, "rises", "golden"), "S2": site_figures(T, S, "golden", "raw"),
               "S1+S2": site_figures(T, S, "rises", "raw")}
    # every route as (S1 estimator, S2 estimator)
    ROUTES = {
        "direct": ("rises", "raw"),
        "rigorous": ("rich", "bell"),
        "rigorous_accumulation": ("rich", "accum"),
        "generous": ("across", "match"),
        "hedge": ("rises", "raw"),
        "cutoff": ("rich", "match"),
        "cutoff:S2 fitted, S1 by the grid carried to zero": ("rich", "golden"),
        "cutoff:S2 fitted, S1 by the day's fill": ("fill", "golden"),
        "generous:S2 fitted, S1 by the variance across days": ("across", "golden"),
        "generous:S2 fitted, S1 by a borrowed stay": ("borrowed", "golden"),
        "generous:S2 fitted, S1 by the stay the road logs give": ("valleystay", "golden"),
        "generous:S2 fitted, the road's own entries in S1's place": ("roadsub", "golden"),
        "generous:S2 fitted, the linked parties themselves in S1's place": ("linked", "golden"),
        "generous:a borrowed stay and the window match": ("borrowed", "match"),
        "hedge:the variance across days, S2 by the fit on the car parks' days": ("across", "regress"),
    }
    # the families of one-step routes to the split, each member with S1 fitted and with S1 lost. Every one reads
    # the road alone, or the car parks' places alone, or pairs the two records with nothing taken out for chance.
    FAMS = {
        "the road's balances": (
            [("raw entries", "raw"), ("the exits", "exits"), ("entries and exits together", "both"),
             ("the day's net balance at each gateway", "netflow"),
             ("the net balance struck day by day", "netflow_daily"), ("what accumulates at each end", "accum")] +
            [("what has come in and not gone out by %02d:00" % hh, "netin|%d" % hh) for hh in NET_HOURS]),
        "the calendar's slices": [
            ("the weekend days' entries", "weekend"), ("the working days' entries", "weekday"),
            ("what the weekend adds at each gateway", "weekend_excess"),
            ("the fit on the car parks' days", "regress"), ("the fit on the day's fitted arrivals", "regress_arrivals")],
        "the through traffic taken out": [
            ("the fitted bell at the transit", "bell"), ("the window match", "match"),
            ("the window match at the bell's half-height width", "match07"),
            ("the window match at two standard deviations", "match12")],
        "the car parks' places": (
            [("the nearer gateway", "nearer")] +
            [("the inverse drive to the power %g" % pw, "gravity|%g" % pw) for pw in GRAVITY]),
        "the pairs in one step": [
            ("the pairs one drive apart, nothing taken out", "lagraw"),
            ("the rises paired one drive on, nothing taken out", "lagrise"),
            ("each rise shared by the entries one drive earlier", "lagshare"),
            ("a regression of the change on the entries one drive earlier", "lagols"),
            ("the correlation of the change with the entries one drive earlier", "lagcorr"),
            ("the pairs in the golden's box less the level before it, nothing else taken out", "rawlevel"),
            ("the same pairs over the plain mean of the other days of its kind, less the level", "shiftlevel"),
            ("the same pairs over the plain mean of every other day, less the level", "shiftlevel_all")],
    }
    fam_members = {}
    for name, rows in FAMS.items():
        fam_members[name] = []
        for label, key in rows:
            ra, rb = "cutoff:S1 fitted, S2 by %s" % label, "cutoff:S1 lost, S2 by %s" % label
            ROUTES[ra], ROUTES[rb] = ("golden", key), ("rises", key)
            fam_members[name].append((label, key, ra, rb))
    # beside the golden, for information (no claim that they are wrong): the pairs over the plain mean of the other
    # days, the box with no margin, the box carried on, and the exits paired with the falls
    INFO = [("the pairs over the plain mean of the other days of its kind", "lagprofile"),
            ("the pairs over the plain mean of every other day", "lagprofile_all"),
            ("the box with no margin", "box0"), ("the box carried 40 minutes on", "tail"),
            ("the exits paired with the falls of the count", "exits_linked")]
    for label, key in INFO:
        ROUTES["beside the golden, S1 fitted, S2 by %s" % label] = ("golden", key)
    # the window-match family (three forms, thirteen fractions of the transit, nine tolerances in seconds), each
    # with S1 fitted and with S1 lost
    fam_routes = {}
    for (form, kind, wd), sh in match_family(W, X).items():
        tag = "fam|%s|%s|%s" % (form, kind, wd)
        for v in VALLEYS:
            S[v][tag] = sh[v]
        label = "the window match, %s, %s" % (form, ("%.4g of the transit" % wd) if kind == "fraction"
                                              else ("%d s" % wd))
        fam_routes[(form, kind, wd)] = (tag, "cutoff:%s, S1 fitted" % label, "cutoff:%s, S1 lost" % label)
        ROUTES["cutoff:%s, S1 fitted" % label] = ("golden", tag)
        ROUTES["cutoff:%s, S1 lost" % label] = ("rises", tag)
    # the hour-of-day cut family: the entries inside one stretch of clock hours split by gateway. The same stretch
    # in every valley; a stretch chosen valley by valley, on the far side of the day from the hour in which the
    # valley's busier gateway takes most entries (where the valleys differ in that); and the mix no rule could
    # beat, each valley given the stretch whose split sits nearest the golden's. Each with S1 fitted and S1 lost.
    hour_routes = {}

    def hour_route(label, pick, uniform):
        tag = "hourcut|" + label
        for v in VALLEYS:
            S[v][tag] = S[v]["hours|" + pick[v]]
        hour_routes[label] = (tag, "cutoff:the hours %s, S1 fitted" % label, "cutoff:the hours %s, S1 lost" % label,
                              uniform)
        ROUTES["cutoff:the hours %s, S1 fitted" % label] = ("golden", tag)
        ROUTES["cutoff:the hours %s, S1 lost" % label] = ("rises", tag)

    for label, _, _ in HOUR_CUTS:
        hour_route(label, {v: label for v in VALLEYS}, True)
    late = {v: X[v]["peak_hour"] >= 14 for v in VALLEYS}
    if any(late.values()) and not all(late.values()):
        for lm, _, _ in HOUR_MORNINGS:
            for la, _, _ in HOUR_AFTERNOONS:
                hour_route("%s, %s in %s" % (lm, la, " and ".join(v for v in VALLEYS if not late[v])),
                           {v: lm if late[v] else la for v in VALLEYS}, False)
    hour_route("nearest the golden's split, valley by valley",
               {v: min((l for l, _, _ in HOUR_CUTS), key=lambda l: abs(S[v]["hours|" + l] - S[v]["golden"]))
                for v in VALLEYS}, False)
    # and the mix no road-only route could beat: each valley given, of every split the road alone gives (the
    # balances, the calendar's slices, the through traffic taken out, every stretch of hours, every window match),
    # the one nearest the golden's
    road_keys = ([k for name in ("the road's balances", "the calendar's slices", "the through traffic taken out")
                  for _, k in FAMS[name]] + ["hours|" + l for l, _, _ in HOUR_CUTS] + [t[0] for t in fam_routes.values()])
    for v in VALLEYS:
        S[v]["road_oracle"] = min((S[v][k] for k in road_keys), key=lambda x: abs(x - S[v]["golden"]))
    # (a diagnostic and no route: it picks valley by valley with the golden in hand, so it carries no run-route
    # prefix, corelib does not read it and no row fails on it)
    ROUTES["the road-only mix nearest the golden's valley by valley, S1 fitted"] = ("golden", "road_oracle")
    ROUTES["the road-only mix nearest the golden's valley by valley, S1 lost"] = ("rises", "road_oracle")
    route_fig = {r: site_figures(T, S, tk, sk) for r, (tk, sk) in ROUTES.items()}
    member_routes = ("direct", "rigorous", "rigorous_accumulation")

    def band_of(g, family, se, count=False):
        """The battery's band: the battery's range, and BAND_SE standard errors of the estimate itself."""
        lo, hi = min(family + [g - BAND_SE * se]), max(family + [g + BAND_SE * se])
        if count:                                    # a count: one unit and one per cent above the widest rebuild
            hi = max(hi, max(family + [g]) * (1.0 + BAND_ROOM[1]) + BAND_ROOM[0])
        return [lo, hi]

    def admits(g, band, x):
        """corelib's test: a value earns a figure inside its band stretched by the near miss about the golden."""
        return g - corelib.NEAR_MISS * (g - band[0]) <= x <= g + corelib.NEAR_MISS * (band[1] - g)

    def swept(r):
        """A route with a free setting (a window's width, a stretch of hours, a power, an hour of the balance), a
        rebuild beside the golden, or the diagnostic mix: none of them holds a band's room back."""
        return ("the window match, " in r or "the hours " in r or "the inverse drive to the power" in r
                or "not gone out by" in r or "road-only mix nearest" in r or r.startswith("beside the golden"))

    FIXED = [r for r in ROUTES if not swept(r)]
    ROOM = {}

    def band_room(fid, g, family, se, prec, fixed, floor=0.0, cap=None):
        """A graded figure's band: the battery's band, run past the widest rebuild on each side by one unit of the
        figure's precision plus BAND_PCT of the figure where that is more. Where that room would let in the figure
        of a route with no free setting that the battery's band kept out, the band stops one unit of precision
        short of it on that side (never inside the battery's band). A count stops at nought, a share at 100."""
        b0 = band_of(g, family, se)
        lo, hi = min(family + [g]), max(family + [g])
        room = prec + BAND_PCT * abs(g)
        b0 = [max(b0[0], floor), b0[1] if cap is None else min(b0[1], cap)]
        b = [max(min(b0[0], lo - room), floor), max(b0[1], hi + room)]
        if cap is not None:
            b[1] = min(b[1], cap)
        held = {}
        for name, x in fixed:
            if admits(g, b0, x) or not admits(g, b, x):
                continue
            if x < g:
                edge = min(b0[0], g - (g - (x + prec)) / corelib.NEAR_MISS)
                if edge > b[0]:
                    b[0], held["below"] = edge, (name, x)
            else:
                edge = max(b0[1], g + ((x - prec) - g) / corelib.NEAR_MISS)
                if edge < b[1]:
                    b[1], held["above"] = edge, (name, x)
        ROOM[fid] = (b0, list(b), room, (lo, hi), held)
        return b

    # what the bands reach over: every rebuild of the arrivals (the ten-minute grid's two with the six of the
    # battery) crossed with every rebuild of the split, for the loads and for the busiest hour alike
    cross = [site_figures(T, S, tk, sk) for tk in ARR_KEYS for sk in SPLIT_KEYS]
    cross_ph = [site_figures(T, S, hk, sk, valley_value=P) for hk in HOUR_KEYS for sk in SPLIT_KEYS]

    def arr_reach(v):
        return [T[v][k] for k in ARR_KEYS]

    ph_truth = site_figures(T, S, "truth", "truth", valley_value=P)
    ph_golden = site_figures(T, S, "golden", "golden", valley_value=P)
    se_site, se_ph = {}, {}
    for v in VALLEYS:
        for e in ENDS:
            m = "%s %s" % (v, e)
            w = S[v]["golden"] if e == "West" else 1 - S[v]["golden"]
            se_site[m] = golden[m] * float(np.hypot(T[v]["se"] / T[v]["golden"], S[v]["se"] / w))
            se_ph[m] = ph_golden[m] * float(np.hypot(P[v]["se"] / P[v]["golden"], S[v]["se"] / w))
    bands = {}

    members = {}
    for m in MEMBERS:
        members[m] = {"lines": LINES, "truth": truth[m], "golden": golden[m], "family": [f[m] for f in fam],
                      "routes": {r: route_fig[r][m] for r in member_routes}}

    # the graded figures beside the members: each stump's own figure, and the busiest hour at each valley's larger
    # hub. The other valleys' arrivals and splits stand in the workbook behind the loads and are not stated in the
    # answer blocks (shown, not graded): each moves with one stump alone, and each stump keeps one figure of its own.
    funded = [max(("%s West" % v, "%s East" % v), key=lambda m: golden[m]) for v in VALLEYS]
    figs, shown = [], []
    c1v, c2v = "Corvendale", "Thrangill"

    def c1(tk):
        return T[c1v][tk]

    def c2(sk):
        return 100.0 * (1 - S[c2v][sk])

    figs.append({"id": "C1_corvendale_arrivals_a_day", "block": "component", "golden": c1("golden"),
                 "family": [c1("v%d" % (i % len(S1_VARIANTS))) for i in range(NVAR)],
                 "lattice": {"S1": c1("rises"), "S2": c1("golden"), "S1+S2": c1("rises")},
                 "routes": {r: c1(tk) for r, (tk, sk) in ROUTES.items()}, "truth": c1("truth")})
    figs[-1]["band"] = band_of(figs[-1]["golden"], figs[-1]["family"] + arr_reach(c1v), T[c1v]["se"], True)
    figs.append({"id": "C2_thrangill_east_split_pct", "block": "component", "golden": c2("golden"),
                 "family": [c2("v%d" % i) for i in range(NVAR)],
                 "lattice": {"S1": c2("golden"), "S2": c2("raw"), "S1+S2": c2("raw")},
                 "routes": {r: c2(sk) for r, (tk, sk) in ROUTES.items()}, "truth": c2("truth")})
    figs[-1]["band"] = band_room(
        figs[-1]["id"], figs[-1]["golden"], figs[-1]["family"] + [c2(sk) for sk in SPLIT_KEYS], 100.0 * S[c2v]["se"],
        PREC["share"], [(r, c2(ROUTES[r][1])) for r in FIXED] + [("S2 lost alone", c2("raw"))], cap=100.0)
    for v in VALLEYS:
        if v != c1v:
            shown.append({"id": "arrivals_a_day_" + v, "block": "ask", "golden": T[v]["golden"],
                         "family": [T[v]["v%d" % (i % len(S1_VARIANTS))] for i in range(NVAR)],
                         "lattice": {"S1": T[v]["rises"], "S2": T[v]["golden"], "S1+S2": T[v]["rises"]},
                         "routes": {r: T[v][tk] for r, (tk, sk) in ROUTES.items()}, "truth": T[v]["truth"],
                         "sentence": "A3 arrivals " + v})
            shown[-1]["band"] = band_of(shown[-1]["golden"], shown[-1]["family"] + arr_reach(v), T[v]["se"], True)
        if v != c2v:
            shown.append({"id": "west_gateway_split_" + v, "block": "ask", "golden": 100.0 * S[v]["golden"],
                         "family": [100.0 * S[v]["v%d" % i] for i in range(NVAR)],
                         "lattice": {"S1": 100.0 * S[v]["golden"], "S2": 100.0 * S[v]["raw"],
                                     "S1+S2": 100.0 * S[v]["raw"]},
                         "routes": {r: 100.0 * S[v][sk] for r, (tk, sk) in ROUTES.items()},
                         "truth": 100.0 * S[v]["truth"], "sentence": "A3 split " + v})
            shown[-1]["band"] = band_room(
                shown[-1]["id"], shown[-1]["golden"], shown[-1]["family"] + [100.0 * S[v][sk] for sk in SPLIT_KEYS],
                100.0 * S[v]["se"], PREC["share"],
                [(r, 100.0 * S[v][ROUTES[r][1]]) for r in FIXED] + [("S2 lost alone", 100.0 * S[v]["raw"])], cap=100.0)
    lat_names = (("S1", "S1 lost alone"), ("S2", "S2 lost alone"), ("S1+S2", "the reflex route"))
    for m in MEMBERS:
        fid = "users_" + m.replace(" ", "_")
        bands[m] = band_room(fid, golden[m], members[m]["family"] + [f[m] for f in cross], se_site[m], PREC["users"],
                             [(r, route_fig[r][m]) for r in FIXED] + [(n, lattice[k][m]) for k, n in lat_names])
        figs.append({"id": fid, "block": "ask", "member": m, "sentence": "A1 " + m, "band": bands[m]})
    ph_lat = {"S1": site_figures(T, S, "rises", "golden", valley_value=P),
              "S2": site_figures(T, S, "golden", "raw", valley_value=P),
              "S1+S2": site_figures(T, S, "rises", "raw", valley_value=P)}
    ph_route = {r: site_figures(T, S, tk if tk in P[c1v] else "rises", sk, valley_value=P)
                for r, (tk, sk) in ROUTES.items()}
    ph_fam = [variant(i, base=P) for i in range(NVAR)]
    for m in funded:
        figs.append({"id": "busiest_hour_" + m.replace(" ", "_"), "block": "ask", "golden": ph_golden[m],
                     "family": [f[m] for f in ph_fam], "lattice": {k: x[m] for k, x in ph_lat.items()},
                     "routes": {r: ph_route[r][m] for r in ROUTES}, "truth": ph_truth[m], "sentence": "A2 " + m})
        figs[-1]["band"] = band_room(
            figs[-1]["id"], ph_golden[m], figs[-1]["family"] + [f[m] for f in cross_ph], se_ph[m], PREC["users"],
            [(r, ph_route[r][m]) for r in FIXED] + [(n, ph_lat[k][m]) for k, n in lat_names])

    rng = np.random.default_rng(SEED + 1)
    obs, pred = falsification(W, T, c1v, rng)
    s2m = "Thrangill West"

    spec = {
        "task": "task31",
        "call": "lines",
        "members": members,
        "stumps": {
            "S1": {"axis": "what", "opens": "Corvendale West",
                   "said_out_loud": "The sign controllers keep the number of occupied bays at each five-minute mark "
                                    "and nothing else, so a car that arrives while another leaves inside the same "
                                    "five minutes never shows: the rises of the log undercount the visits, by more "
                                    "at the busier car parks.",
                   "steps_left": 4, "precedents": ["L22", "L57", "L56"],
                   "sides": {"over": site_figures(T, S, "across", "golden")},
                   "one_fact_shortcut": {"members": site_figures(T, S, "rich", "golden"), "component": c1("rich")}},
            "S2": {"axis": "who", "opens": s2m,
                   "said_out_loud": "The road loggers count every vehicle that enters at a gateway and cannot tell "
                                    "which of them went on to park at a honeypot car park, and the bay counts cannot "
                                    "tell which gateway a parked party came through, so the split of the road's "
                                    "entries is the split of everything on the road and no file holds the car "
                                    "parks' parties by gateway.",
                   "steps_left": 4, "precedents": ["N27", "N21", "L70"],
                   "sides": {"over": site_figures(T, S, "golden", "mirror")},
                   "one_fact_shortcut": {"members": site_figures(T, S, "golden", "lagshare"),
                                         "component": c2("lagshare")}},
        },
        "lattice": lattice,
        "falsification": {
            "check": "Corvendale's own controller log: the rises a five-minute poll shows on a season day, against "
                     "the rises each candidate arrival series would show through the same poll when cars come and "
                     "go one by one; the fitted series reproduces the count and every rival's misses it",
            "observes_target": False, "truth": obs, "golden": pred["golden"],
            "rivals": {"rises are the arrivals": pred["rises"], "variance across days": pred["across"],
                       "borrowed stay": pred["borrowed"], "grid carried to zero": pred["rich"]}},
        "run_routes": dict(
            {"generous": route_fig["generous"],
             "calibrated": {"none": "no file observes an arrival at any honeypot car park, or the gateway any "
                                    "parked party came through, so there is no slice to calibrate the chain on"},
             "hedge": route_fig["hedge"], "cutoff": route_fig["cutoff"]},
            **{r: route_fig[r] for r in ROUTES if ":" in r}),
        "figures": figs,
    }

    # ------------------------------------------------------------ what the design note quotes
    say("== members: daily hub users on a season day (lines %s) ==" % ", ".join("%.0f" % l for l in LINES))
    for m in MEMBERS:
        f = members[m]["family"]
        lo, hi = min(f + [golden[m]]), max(f + [golden[m]])
        band = bands[m]
        say("  %-16s truth %5.0f golden %5.0f %-8s band %5.0f to %5.0f (truth %s) spread %4.0f | S1 lost %5.0f %-8s "
            "S2 lost %5.0f %-8s reflex %5.0f %-8s rigorous %5.0f %-8s accumulation %5.0f %-8s" % (
                m, truth[m], golden[m], klass(golden[m]), band[0], band[1],
                "inside" if band[0] <= truth[m] <= band[1] else "OUTSIDE", hi - lo,
                lattice["S1"][m], klass(lattice["S1"][m]), lattice["S2"][m], klass(lattice["S2"][m]),
                lattice["S1+S2"][m], klass(lattice["S1+S2"][m]), route_fig["rigorous"][m],
                klass(route_fig["rigorous"][m]), route_fig["rigorous_accumulation"][m],
                klass(route_fig["rigorous_accumulation"][m])))
    say("== the other graded figures ==")
    for f in figs:
        if "member" in f:
            continue
        band = f["band"]
        say("  %-32s truth %7.1f golden %7.1f band %7.1f to %7.1f (truth %s) | S1 lost %7.1f S2 lost %7.1f reflex "
            "%7.1f rigorous %7.1f" % (f["id"], f["truth"], f["golden"], band[0], band[1],
                                     "inside" if band[0] <= f["truth"] <= band[1] else "OUTSIDE",
                                     f["lattice"]["S1"], f["lattice"]["S2"], f["lattice"]["S1+S2"],
                                     f["routes"]["rigorous"]))
    say("== shown in the workbook behind the loads, not graded: %s ==" % "; ".join(
        "%s %.1f (%.1f to %.1f)" % (f["id"], f["golden"], f["band"][0], f["band"][1]) for f in shown))
    zs = [(m, (truth[m] - golden[m]) / se_site[m]) for m in MEMBERS]
    zs += [("C1", (T[c1v]["truth"] - T[c1v]["golden"]) / T[c1v]["se"]),
           ("C2", (S[c2v]["golden"] - S[c2v]["truth"]) / S[c2v]["se"])]
    zs += [("busiest hour " + m, (ph_truth[m] - ph_golden[m]) / se_ph[m]) for m in funded]
    say("== the truth against the golden, in the golden's own standard errors: %s ==" % "; ".join(
        "%s %+.1f" % kv for kv in zs))
    gcall = tuple(klass(golden[m]) for m in MEMBERS)
    say("== the call under every variant of the battery (%d): %s ==" % (
        NVAR, "held" if all(tuple(klass(f[m]) for m in MEMBERS) == gcall for f in fam) else "MOVES"))
    say("== the call under the full cross of the arrival and the split rebuilds (%d x %d): %s ==" % (
        len(ARR_KEYS), len(SPLIT_KEYS),
        "held" if all(tuple(klass(f[m]) for m in MEMBERS) == gcall for f in cross) else "MOVES"))

    def split_name(sk):
        return ("%s %s %s s %s %s" % S2_VARIANTS[int(sk[1:])] if sk[0] == "v"
                else "%s %s %s s %s" % ADMITTED[int(sk[1:])])

    say("== the split rebuilds' reach (west share, per cent; %d of the battery and %d for the bands alone): %s ==" % (
        NVAR, len(ADMITTED), "; ".join(
            "%s %.2f (%s) to %.2f (%s), the battery's own %.2f to %.2f" % (
                v, 100 * min(S[v][k] for k in SPLIT_KEYS), split_name(min(SPLIT_KEYS, key=lambda k: S[v][k])),
                100 * max(S[v][k] for k in SPLIT_KEYS), split_name(max(SPLIT_KEYS, key=lambda k: S[v][k])),
                100 * min(S[v]["v%d" % i] for i in range(NVAR)), 100 * max(S[v]["v%d" % i] for i in range(NVAR)))
            for v in VALLEYS)))
    say("== the band-only rebuilds on the ten-minute grid: %s ==" % "; ".join(
        "%s arrivals %s, busiest hour %s" % (v, " / ".join("%.1f" % T[v]["b%d" % j] for j in range(len(S1_BAND_ONLY))),
                                             " / ".join("%.1f" % P[v]["b%d" % j] for j in range(len(S1_BAND_ONLY))))
        for v in VALLEYS))
    say("== every member's band against the module lines: %s ==" % "; ".join(
        "%s %.0f to %.0f (%.0f over %.0f, %.0f under %.0f)" % (
            m, bands[m][0], bands[m][1], bands[m][0] - max([l for l in LINES if l <= bands[m][0]] or [0.0]),
            max([l for l in LINES if l <= bands[m][0]] or [0.0]),
            min([l for l in LINES if l > bands[m][1]] or [float("inf")]) - bands[m][1],
            min([l for l in LINES if l > bands[m][1]] or [float("inf")])) for m in MEMBERS))
    corner = {}
    for v in VALLEYS:
        ab = next(f["band"] for f in figs + shown if f["id"] == ("C1_corvendale_arrivals_a_day" if v == c1v else "arrivals_a_day_" + v))
        sb = next(f["band"] for f in figs + shown if f["id"] == ("C2_thrangill_east_split_pct" if v == c2v else "west_gateway_split_" + v))
        wlo, whi = ((100 - sb[1]) / 100.0, (100 - sb[0]) / 100.0) if v == c2v else (sb[0] / 100.0, sb[1] / 100.0)
        corner[v + " West"] = (ab[0] * wlo, ab[1] * whi)
        corner[v + " East"] = (ab[0] * (1 - whi), ab[1] * (1 - wlo))
    say("== the corners of the arrivals band against the split band (lowest and highest load each member could be "
        "given from the two stated ranges): %s ==" % "; ".join(
            "%s %.0f to %.0f%s" % (m, corner[m][0], corner[m][1],
                                   "" if klass(corner[m][0]) == klass(corner[m][1]) == klass(golden[m]) else " CROSSES")
            for m in MEMBERS))
    say("== every graded band's room (the battery's band; the band stated; one unit of precision and one per cent "
        "of the figure; the widest rebuilds; what held a side back) ==")
    for fid, (b0, b, room, reach, held) in ROOM.items():
        say("  %-32s battery's band %8.1f to %8.1f | band %8.1f to %8.1f | room %5.1f | rebuilds %8.1f to %8.1f | %s"
            % (fid, b0[0], b0[1], b[0], b[1], room, reach[0], reach[1],
               "; ".join("%s: held short of %s at %.1f" % (side, nm, x) for side, (nm, x) in held.items())
               or "nothing held back"))
    global BAND_FAILS, LANE_FAILS
    BAND_FAILS = [m for m in MEMBERS if not klass(bands[m][0]) == klass(bands[m][1]) == klass(golden[m])]
    if not all(tuple(klass(f[m]) for m in MEMBERS) == gcall for f in cross):
        BAND_FAILS.append("the call moves under the full cross of the rebuilds")
    # the lanes as the world in hand holds them (the generated one, or a pack read back in whole seconds)
    LANE_FAILS = []
    lanes = [x for v in VALLEYS for ev, _ in W[v]["road"] for x in ev.values()]
    same_second = sum(int((np.diff(np.floor(np.sort(x))) < 1).sum()) for x in lanes)
    gaps = np.concatenate([np.diff(np.floor(np.sort(x))) for x in lanes if len(x) > 1])
    say("== the road logs' lanes: %d passages on %d lane-days; %d share a second with the one ahead in their lane; the "
        "most in any one second of a lane %d; the smallest gap %d s; of passages with one ahead, 2 s behind %.2f per "
        "cent, 3 s %.2f, 4 s %.2f ==" % (
            sum(len(x) for x in lanes), len(lanes), same_second,
            max(int(np.unique(np.floor(x), return_counts=True)[1].max()) for x in lanes if len(x)), int(gaps.min()),
            100.0 * (gaps == 2).mean(), 100.0 * (gaps == 3).mean(), 100.0 * (gaps == 4).mean()))
    if same_second:
        LANE_FAILS.append("%d passages share a second with the one ahead in their lane" % same_second)
    if gaps.min() < HEADWAY_S:
        LANE_FAILS.append("the smallest gap in a lane is %d s" % int(gaps.min()))
    say("== the busiest clock hour of any day in each one-way lane (in W, out W, in E, out E): %s ==" % "; ".join(
        "%s %s" % (v, " / ".join("%d" % max(int(np.bincount((ev[k] // 3600).astype(int), minlength=24).max())
                                           for ev, _ in W[v]["road"]) for k in ("inW", "outW", "inE", "outE")))
        for v in VALLEYS))
    for v in VALLEYS:
        for k in ("inW", "outW", "inE", "outE"):
            top = max(int(np.bincount((ev[k] // 3600).astype(int), minlength=24).max()) for ev, _ in W[v]["road"])
            if top > 1200:
                LANE_FAILS.append("%s %s carries %d in its busiest hour" % (v, k, top))
    if all("headway" in W[v] for v in VALLEYS):             # how the headway got them there, where the world says
        hd = {k: sum(W[v]["headway"][k] for v in VALLEYS) for k in ("rows", "shared", "moved", "over2", "over30")}
        say("== the headway: without it %d of the recorded passages would share a second with the one ahead; it moves "
            "%d (%.2f per cent), %d of them by more than two seconds and %d by more than thirty, the furthest %.0f s "
            "==" % (hd["shared"], hd["moved"], 100.0 * hd["moved"] / hd["rows"], hd["over2"], hd["over30"],
                    max(W[v]["headway"]["max"] for v in VALLEYS)))
        late_ = {k: sum(W[v]["headway"]["late"][k + e] for v in VALLEYS for e in "WE") for k in ("in", "out")}
        nd = sum(len(W[v]["road"]) for v in VALLEYS)
        say("== passages at or after 23:00, which no logger records: %d (%d outbound, %d inbound), %.1f a valley-day "
            "over %d valley-days (a day, by lane: %s); entries before 05:00, unrecorded: %d; the last through "
            "vehicle leaves at %s ==" % (
                    late_["in"] + late_["out"], late_["out"], late_["in"], (late_["in"] + late_["out"]) / float(nd), nd,
                    "; ".join("%s %s, on %d of %d days" % (
                        v, " ".join("%s %.1f" % (k, W[v]["headway"]["late"][k] / float(len(W[v]["road"])))
                                    for k in ("outW", "outE", "inW", "inE")),
                        W[v]["headway"]["late_days"], len(W[v]["road"])) for v in VALLEYS),
                    sum(W[v]["headway"].get("early", 0) for v in VALLEYS),
                    "%02d:%02d:%02d" % (lambda x: (x // 3600, x % 3600 // 60, x % 60))(
                        int(max(W[v]["headway"]["through_last_exit"] for v in VALLEYS)))))
        if max(W[v]["headway"]["through_last_exit"] for v in VALLEYS) >= S1_ - 120:
            LANE_FAILS.append("a through vehicle reaches its exit within two minutes of 23:00")
    # the rivals the blocks call refuted, against the bands: each on the figures its own stump moves
    def inside(x, band, g, stretch=1.0):
        return g - stretch * (g - band[0]) <= x <= g + stretch * (band[1] - g)

    fband = {f["id"]: f["band"] for f in figs + shown}
    fgold = {f["id"]: (f["golden"] if "golden" in f else golden[f["member"]]) for f in figs + shown}
    say("== the refuted rivals against the bands (the figures each lands inside its band; inside the band stretched "
        "by corelib's near miss) ==")
    rivals = [("S1", lab, tk, "golden") for lab, tk in (
        ("rises", "rises"), ("grid carried to zero", "rich"), ("variance across days", "across"),
        ("borrowed stay", "borrowed"), ("day's fill", "fill"), ("the linked parties themselves", "linked"))]
    rivals += [("S2", lab, "golden", sk) for name in FAMS for lab, sk in FAMS[name]]
    rivals += [("S2", lab, "golden", sk) for lab, sk in INFO]
    for sid, lab, tk, sk in rivals:
        vals = {}
        if sid == "S1":
            for v in VALLEYS:
                vals["C1_corvendale_arrivals_a_day" if v == c1v else "arrivals_a_day_" + v] = T[v][tk]
        else:
            for v in VALLEYS:
                vals["C2_thrangill_east_split_pct" if v == c2v else "west_gateway_split_" + v] = (
                    100.0 * (1 - S[v][sk]) if v == c2v else 100.0 * S[v][sk])
        lf = site_figures(T, S, tk, sk)
        hf = site_figures(T, S, tk if tk in P[c1v] else "rises", sk, valley_value=P)
        for m in MEMBERS:
            vals["users_" + m.replace(" ", "_")] = lf[m]
        for m in funded:
            vals["busiest_hour_" + m.replace(" ", "_")] = hf[m]
        hit = [k for k, x in vals.items() if inside(x, fband[k], fgold[k])]
        near = [k for k, x in vals.items() if inside(x, fband[k], fgold[k], corelib.NEAR_MISS) and k not in hit]
        say("  %s %-62s %2d figures | inside: %s | near miss: %s" % (
            sid, lab, len(vals), ", ".join("%s %.1f" % (k, vals[k]) for k in hit) or "none",
            ", ".join("%s %.1f" % (k, vals[k]) for k in near) or "none"))
    say("== each stump's likeliest recorded routes on the member it opens, margin in battery spreads ==")
    for sid, m, routes in (
            ("S1", "Corvendale West", [("rises at five minutes", ("rises", "golden")),
                                       ("the grid carried to zero", ("rich", "golden")),
                                       ("the day's fill", ("fill", "golden")),
                                       ("the variance across days", ("across", "golden")),
                                       ("a borrowed stay", ("borrowed", "golden")),
                                       ("the stay the road logs give", ("valleystay", "golden")),
                                       ("the road's own entries", ("roadsub", "golden")),
                                       ("the linked parties themselves", ("linked", "golden"))]),
            ("S2", s2m, [(lab, ("golden", sk)) for name in FAMS for lab, sk in FAMS[name]])):
        f = members[m]["family"]
        spread = max(f + [golden[m]]) - min(f + [golden[m]])
        for label, (tk, sk) in routes:
            x = site_figures(T, S, tk, sk)[m]
            say("  %s %-16s %-62s files %6.0f (%-8s) against %5.0f (%-8s): %+6.1f spreads" % (
                sid, m, label, x, klass(x), golden[m], klass(golden[m]), (x - golden[m]) / spread))
    say("== routes off the lattice, priced on the rubric (house / v4 with error carried forward) ==")
    lat = {corelib._key(k.split("+")): v for k, v in lattice.items()}
    cfigs, _ = corelib._figures(spec, lat)

    def price(r):
        vals = {f["id"]: (route_fig[r][f["member"]] if f["member"] is not None else f["routes"].get(r)) for f in cfigs}
        right = tuple(klass(route_fig[r][m]) for m in MEMBERS) == gcall
        wrong = [m for m in MEMBERS if klass(route_fig[r][m]) != klass(golden[m])]
        return (right, wrong, corelib._score(cfigs, right, lambda f: vals[f["id"]]),
                corelib._score_v4(cfigs, right, lambda f: vals[f["id"]]))

    def short(m):
        return m.replace("endale", "").replace("angill", "").replace("ebeck", "").replace("anraw", "")

    for r in ROUTES:
        if "the window match, " in r or "the hours " in r or ", S2 by " in r or "road-only mix nearest" in r:
            continue
        right, wrong, hs, v4 = price(r)
        say("  %-66s call %-5s (%d of 8 classes wrong%s)  %5.1f / %5.1f" % (
            r, "RIGHT" if right else "wrong", len(wrong),
            ": " + ", ".join("%s %.0f" % (m, route_fig[r][m]) for m in wrong) if len(wrong) <= 2 else "", hs, v4))
    split_band = {v: next(f["band"] for f in figs + shown if f["id"] == ("C2_thrangill_east_split_pct" if v == c2v
                                                                else "west_gateway_split_" + v)) for v in VALLEYS}

    def wband(v):                                    # a valley's band as a west share
        lo, hi = split_band[v]
        return ((100 - hi) / 100.0, (100 - lo) / 100.0) if v == c2v else (lo / 100.0, hi / 100.0)

    def lands(tag):
        return [v for v in VALLEYS if wband(v)[0] <= S[v][tag] <= wband(v)[1]]

    # the one-step families, priced: every member with S1 fitted and with S1 lost
    global OTHER_FAILS
    OTHER_FAILS = {}
    dear = {}
    for name, rows in fam_members.items():
        say("== %s, priced (house / v4): with S1 fitted, with S1 lost, and the valleys whose split each lands ==" % name)
        bad, top = [], [0.0, 0.0, None]
        for label, key, ra, rb in rows:
            ra_, rb_ = price(ra), price(rb)
            for r_, x in ((ra, ra_), (rb, rb_)):
                if x[0] or x[2] > 50.0 or x[3] > 50.0:
                    bad.append(r_)
                if top[2] is None or (x[3], x[2]) > (top[1], top[0]):
                    top = [x[2], x[3], r_]
            say("  %-62s | west share %s | fitted: %-5s %5.1f / %5.1f  wrong: %-44s | S1 lost: %-5s %5.1f / %5.1f | "
                "lands: %s" % (label, " ".join("%.3f" % S[v][key] for v in VALLEYS), "RIGHT" if ra_[0] else "wrong",
                               ra_[2], ra_[3], ", ".join("%s %.0f" % (short(m), route_fig[ra][m]) for m in ra_[1][:3])
                               or "-", "RIGHT" if rb_[0] else "wrong", rb_[2], rb_[3], ", ".join(lands(key)) or "-"))
        dear[name] = top
        if bad:
            OTHER_FAILS[name] = bad
        say("== %s: %d routes; %s; dearest %.1f / %.1f (%s) ==" % (
            name, 2 * len(rows), "every one files a wrong call at 50 or under" if not bad
            else "%d FILE THE GOLDEN CALL OR EARN OVER 50" % len(bad), top[0], top[1], top[2]))
    oracle = ("the road-only mix nearest the golden's valley by valley, S1 fitted",
              "the road-only mix nearest the golden's valley by valley, S1 lost")
    or_ = [price(r) for r in oracle]
    say("== a diagnostic, no route and no row (it picks valley by valley with the golden in hand): the mix no "
        "road-only route could beat (each valley given, of %d road-only splits, the one nearest the "
        "golden's): west share %s against the golden's %s; with S1 fitted: call %s, wrong %s, %.1f / %.1f; with S1 "
        "lost: call %s, %.1f / %.1f ==" % (
            len(road_keys), " ".join("%.3f" % S[v]["road_oracle"] for v in VALLEYS),
            " ".join("%.3f" % S[v]["golden"] for v in VALLEYS), "RIGHT" if or_[0][0] else "wrong",
            ", ".join("%s %.0f" % (short(m), route_fig[oracle[0]][m]) for m in or_[0][1]) or "-", or_[0][2], or_[0][3],
            "RIGHT" if or_[1][0] else "wrong", or_[1][2], or_[1][3]))
    say("== beside the golden, for information (house / v4, S1 fitted) ==")
    for label, key in INFO:
        r = "beside the golden, S1 fitted, S2 by %s" % label
        x = price(r)
        say("  %-62s | west share %s | call %-5s %5.1f / %5.1f  wrong: %-30s | lands: %s" % (
            label, " ".join("%.4f" % S[v][key] for v in VALLEYS), "RIGHT" if x[0] else "wrong", x[2], x[3],
            ", ".join("%s %.0f" % (short(m), route_fig[r][m]) for m in x[1][:3]) or "-", ", ".join(lands(key)) or "-"))
    say("== the window-match family, priced (house / v4): with S1 fitted, with S1 lost, and the valleys whose split "
        "each lands ==")
    global FAMILY_FAILS
    FAMILY_FAILS, top = [], [0.0, 0.0]
    wm_lines = []
    for (form, kind, wd), (tag, ra, rb) in fam_routes.items():
        ra_, rb_ = price(ra), price(rb)
        for r_, x in ((ra, ra_), (rb, rb_)):
            top = [max(top[0], x[2]), max(top[1], x[3])]
            if x[0] or x[2] > 50.0 or x[3] > 50.0:
                FAMILY_FAILS.append(r_)
        wm_lines.append((max(ra_[3], rb_[3]), "  %-24s %-9s | west share %s | fitted: %-5s %5.1f / %5.1f  wrong: %-44s | "
                         "S1 lost: %-5s %5.1f / %5.1f | lands: %s" % (
                             form, ("%.4g" % wd) if kind == "fraction" else ("%d s" % wd),
                             " ".join("%.3f" % S[v][tag] for v in VALLEYS), "RIGHT" if ra_[0] else "wrong", ra_[2],
                             ra_[3], ", ".join("%s %.0f" % (short(m), route_fig[ra][m]) for m in ra_[1][:3]) or "-",
                             "RIGHT" if rb_[0] else "wrong", rb_[2], rb_[3], ", ".join(lands(tag)) or "-")))
    for _, line in sorted(wm_lines, key=lambda x: -x[0])[:6]:    # the six dearest of the family
        say(line)
    say("== the family's range of each valley's west share, every form and width, against its band: %s ==" % "; ".join(
        "%s %.3f to %.3f (band %.3f to %.3f)" % ((v, min(S[v][t[0]] for t in fam_routes.values()),
                                                  max(S[v][t[0]] for t in fam_routes.values())) + wband(v))
        for v in VALLEYS))
    wm_dear = max(fam_routes.values(), key=lambda x: (price(x[1])[3], price(x[1])[2]))
    say("== the window-match family: %d routes; %s; dearest %.1f / %.1f ==" % (
        2 * len(fam_routes), "every one files a wrong call at 50 or under" if not FAMILY_FAILS
        else "%d FILE THE GOLDEN CALL OR EARN OVER 50" % len(FAMILY_FAILS), top[0], top[1]))
    # the hour-of-day cut family, priced the same way
    global HOURCUT_FAILS
    HOURCUT_FAILS, htop, hnear = [], [0.0, 0.0], []
    say("== the hour-of-day cut family, priced (house / v4): the entries inside one stretch of clock hours split by "
        "gateway, with S1 fitted and with S1 lost; the hour each valley's busier gateway takes most entries: %s ==" %
        ", ".join("%s %02d:00" % (v, X[v]["peak_hour"]) for v in VALLEYS))
    for label, (tag, ra, rb, uniform) in hour_routes.items():
        ra_, rb_ = price(ra), price(rb)
        bad = False
        for r_, x in ((ra, ra_), (rb, rb_)):
            htop = [max(htop[0], x[2]), max(htop[1], x[3])]
            if x[0] or x[2] > 50.0 or x[3] > 50.0:
                HOURCUT_FAILS.append(r_)
                bad = True
            elif max(x[2], x[3]) > 45.0:
                hnear.append((r_, x[2], x[3]))
        if uniform or bad or "nearest" in label:
            say("  %-58s | west share %s | fitted: %-5s %5.1f / %5.1f  wrong: %-40s | S1 lost: %-5s %5.1f / %5.1f | "
                "lands: %s" % (label, " ".join("%.3f" % S[v][tag] for v in VALLEYS), "RIGHT" if ra_[0] else "wrong",
                               ra_[2], ra_[3],
                               ", ".join("%s %.0f" % (short(m), route_fig[ra][m]) for m in ra_[1][:3]) or "-",
                               "RIGHT" if rb_[0] else "wrong", rb_[2], rb_[3], ", ".join(lands(tag)) or "-"))
    for v in VALLEYS:
        ok = [label for label, _, _ in HOUR_CUTS
              if all(klass(T[v]["golden"] * x) == klass(golden["%s %s" % (v, e)])
                     for e, x in (("West", S[v]["hours|" + label]), ("East", 1 - S[v]["hours|" + label])))]
        inb = [label for label, _, _ in HOUR_CUTS if wband(v)[0] <= S[v]["hours|" + label] <= wband(v)[1]]
        say("  %-10s stretches that land both its module counts with S1 fitted: %d of %d (%s); its split's band: "
            "%d (%s)" % (v, len(ok), len(HOUR_CUTS), ", ".join(ok) or "none", len(inb), ", ".join(inb) or "none"))
    say("== the hour-of-day cut family: %d routes; %s; dearest %.1f / %.1f; within five points of 50: %s ==" % (
        2 * len(hour_routes), "every one files a wrong call at 50 or under" if not HOURCUT_FAILS
        else "%d FILE THE GOLDEN CALL OR EARN OVER 50" % len(HOURCUT_FAILS), htop[0], htop[1],
        "; ".join("%s %.1f / %.1f" % x for x in hnear[:12]) or "none"))
    # the day's net balance at each gateway, kept under its own name for the pack's replay
    global NETBALANCE_FAILS
    nb = ("cutoff:S1 fitted, S2 by the day's net balance at each gateway",
          "cutoff:S1 lost, S2 by the day's net balance at each gateway")
    nb_ = [price(r) for r in nb]
    NETBALANCE_FAILS = [r_ for r_, x in zip(nb, nb_) if x[0] or x[2] > 50.0 or x[3] > 50.0]
    say("== the day's net balance at each gateway (its entries less its surplus of entries over exits): west share "
        "%s against the golden's %s; C2 %.1f (%s); with S1 fitted: call %s, %s, %.1f / %.1f; with S1 lost: call %s, "
        "%.1f / %.1f ==" % (
            " ".join("%.3f" % S[v]["netflow"] for v in VALLEYS), " ".join("%.3f" % S[v]["golden"] for v in VALLEYS),
            100.0 * (1 - S[c2v]["netflow"]),
            "in band" if split_band[c2v][0] <= 100.0 * (1 - S[c2v]["netflow"]) <= split_band[c2v][1] else "outside",
            "RIGHT" if nb_[0][0] else "wrong",
            ", ".join("%s %.0f" % (m, route_fig[nb[0]][m]) for m in MEMBERS), nb_[0][2], nb_[0][3],
            "RIGHT" if nb_[1][0] else "wrong", nb_[1][2], nb_[1][3]))
    # S2's one-fact shortcut is whichever one-step route does best: a member of any family above, an hour-of-day
    # cut or a window match (a route that files the golden call first, then the dearer on the v4 rubric). The mix
    # no road-only route could beat is no route of its own: it is priced above as a run route and has its own row.
    cands = ([ra for rows in fam_members.values() for _, _, ra, _ in rows] + [wm_dear[1]] +
             [h[1] for h in hour_routes.values()])
    best = max(cands, key=lambda r: (price(r)[0], price(r)[3], price(r)[2]))
    spec["stumps"]["S2"]["one_fact_shortcut"] = {"members": dict(route_fig[best]),
                                                 "component": 100.0 * (1 - S[c2v][ROUTES[best][1]])}
    say("== S2's one-fact shortcut is the one-step route that does best: %s; it files C2 at %.1f, the call %s, at "
        "%.1f / %.1f ==" % (best, 100.0 * (1 - S[c2v][ROUTES[best][1]]), "RIGHT" if price(best)[0] else "wrong",
                            price(best)[2], price(best)[3]))
    # the admission grid: every level and box a run could write, admitted by the two checks or refused
    global GRID_FAILS
    GRID_FAILS = []
    say("== the admission grid (%d levels and pools, %d margins, %d level widths): admitted by the two checks in "
        "every valley, and where the admitted sit ==" % (len(POOLS) * len(LEVELS), len(GRID_H), len(GRID_F)))
    keys = [g[0] for g in X[VALLEYS[0]]["grid"]]
    adm = [k for i, k in enumerate(keys) if all(X[v]["grid"][i][1] for v in VALLEYS)]
    for v in VALLEYS:
        g = {k: (ok, s) for k, ok, s in X[v]["grid"]}
        a = [g[k][1] for k in adm]
        ref_in = sum(1 for k in keys if k not in adm and wband(v)[0] <= g[k][1] <= wband(v)[1])
        out_ = [k for k in adm if not wband(v)[0] <= g[k][1] <= wband(v)[1]]
        say("  %-11s admitted %d of %d: west share %.4f to %.4f against the band %.4f to %.4f, %d outside%s; "
            "refused %d, of which %d sit inside the band; refused in this valley alone %d" % (
                v, len(adm), len(keys), min(a) if a else float("nan"), max(a) if a else float("nan"), wband(v)[0],
                wband(v)[1], len(out_), (" (" + "; ".join("%s %s %d s %s: %.4f" % (k + (g[k][1],)) for k in out_[:4])
                                         + ")") if out_ else "",
                len(keys) - len(adm), ref_in, sum(1 for k in keys if not g[k][0])))
        if out_:
            GRID_FAILS.append("%s: %d admitted outside the band" % (v, len(out_)))
    gk = S2_GOLDEN[:4]
    if gk not in adm:
        GRID_FAILS.append("the golden's own level and box are refused in %s" % ", ".join(
            v for v in VALLEYS if not X[v]["grid"][keys.index(gk)][1]))
    say("== the golden's neighbours on the grid (west share by valley; admitted in every valley, or the valleys that "
        "refuse it): %s ==" % "; ".join(
            "%s %s %d s %s: %s, %s" % (nk + (" ".join("%.4f" % X[v]["grid"][keys.index(nk)][2] for v in VALLEYS),
                                             "admitted" if nk in adm else "refused in " + ", ".join(
                                                 v for v in VALLEYS if not X[v]["grid"][keys.index(nk)][1])))
            for nk in (gk, ("type", "hours", 0, 1800), ("type", "hours", 60, 1800), ("type", "hours", 90, 1800),
                       ("type", "hours", 30, 900), ("type", "hours", 0, 900), ("type", "hours", 30, None),
                       ("type", "hours", 0, None), ("type", "hours", 90, None), ("all", "hours", 30, 1800),
                       ("type", "peak", 30, 1800), ("type", "noon", 30, 1800))))
    moved = 0
    for k in adm:
        i = keys.index(k)
        for v in VALLEYS:
            S[v]["grid_tmp"] = X[v]["grid"][i][2]
        f = site_figures(T, S, "golden", "grid_tmp")
        moved += int(tuple(klass(f[m]) for m in MEMBERS) != gcall)
    say("== the call under every admitted member of the grid, S1 fitted: %s; by level, admitted: %s ==" % (
        "held" if not moved else "MOVES under %d" % moved,
        "; ".join("%s %s %d of %d" % (pool, lv, sum(1 for k in adm if k[:2] == (pool, lv)),
                                      len(GRID_H) * len(GRID_F)) for pool in POOLS for lv in LEVELS)))
    if moved:
        GRID_FAILS.append("the call moves under %d admitted members" % moved)
    say("== falsification: Corvendale's rises a day through a five-minute poll: observed %.0f; fitted %.0f; %s ==" % (
        obs, pred["golden"], "; ".join("%s %.0f" % (k, pred[k]) for k in ("rises", "across", "borrowed", "rich"))))
    for f in figs:
        f.pop("truth", None)
    return spec


FAMILY_FAILS = []
HOURCUT_FAILS = []
NETBALANCE_FAILS = []
BAND_FAILS = []
LANE_FAILS = []
GRID_FAILS = []
OTHER_FAILS = {}


if __name__ == "__main__":
    rc = corelib.run(main())
    if BAND_FAILS:
        print("CORE FAIL  task31: a stated band crosses a module line or the call moves under a rebuild: %s"
              % "; ".join(BAND_FAILS))
        rc = rc or 1
    if LANE_FAILS:
        print("CORE FAIL  task31: the lanes: %s" % "; ".join(LANE_FAILS))
        rc = rc or 1
    if GRID_FAILS:
        print("CORE FAIL  task31: the admission grid: %s" % "; ".join(GRID_FAILS))
        rc = rc or 1
    if FAMILY_FAILS:
        print("CORE FAIL  task31: the window-match family, %d routes file the golden call or earn over 50" % len(FAMILY_FAILS))
        rc = rc or 1
    if HOURCUT_FAILS:
        print("CORE FAIL  task31: the hour-of-day cut family, %d routes file the golden call or earn over 50" % len(HOURCUT_FAILS))
        rc = rc or 1
    if NETBALANCE_FAILS:
        print("CORE FAIL  task31: the day's net balance at each gateway files the golden call or earns over 50: %s"
              % "; ".join(NETBALANCE_FAILS))
        rc = rc or 1
    for name, bad in OTHER_FAILS.items():
        print("CORE FAIL  task31: %s, %d routes file the golden call or earn over 50: %s" % (name, len(bad), "; ".join(bad[:4])))
        rc = rc or 1
    sys.exit(rc)
