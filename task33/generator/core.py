#!/usr/bin/env python3
"""task33 core, architecture 2: the availability of a harbour authority's aids to navigation in 2027-28, district by
district, against each district's IALA category target.

The world is simulated night by night from 2019-10-01. Unmonitored lights fail at a rate by type (beacon or buoy) with
a winter excess; nobody knows until a mariner reports it (a chance per passage in sight, higher for a pilot) or a
district inspection finds it; the fault log holds the report or the find and the repair, never the night it went dark.
Monitored solar lanterns report LIT whenever the lamp is energised; below a battery-save setting they run at 40 per
cent of rated intensity until the dusk volts recover past a restore setting. Each depot sets its own pair and no
register holds it. The record shows dusk and dawn volts. This file builds that world on arrays, runs the golden and
every rival on what the files will hold, prints the K rows, and hands the spec to corelib.

The spec of 2026-12-07: one call (the two districts furthest short of target take the retrofit) fed by three
independent steps, level 4. R1, hard (S1, when an unmonitored light went dark; opens North Arm): the hours an
unmonitored outage beginning in 2027-28 leaves the light dark, and the hours the unmonitored lights were dark in the
year just ended, by district. R2, hard (S2, what LIT means on a lantern in battery-save; opens East Passage): the
hours the monitored lanterns are unavailable in 2027-28 and were in the year just ended, by district. R3, demanding,
no stump: the outages the unmonitored lights will have in 2027-28 with the works plan, by district, and the outage
rate per lit year of a beacon and of a buoy. The district figure (percentage points over target) combines the three
and is not graded; only the call is. `python3 core.py` prints the core; `python3 core.py --sweep` reports seeds 11
to 18 (a report: it fails only when no call holds on most seeds).

Arithmetic on the world's own arrays: nothing here reads a prompt.
"""
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"), "/home/user/sulphur/.claude/skills/stumping"):
    if os.path.exists(os.path.join(p, "corelib.py")):
        sys.path.insert(0, p)
        break
import corelib  # noqa: E402

SEED = 12
# ------------------------------------------------------------------ the calendar
CLIM0 = np.datetime64("1965-10-01")         # the climate station's daily record starts
REC0 = np.datetime64("2019-10-01")          # the authority's records start
FWD0 = np.datetime64("2027-10-01")          # the forward year, 2027-10-01 to 2028-09-30
T = int((FWD0 - REC0).astype(int))          # 2922 recorded nights
FW = 366
TAIL = 200                                  # nights after the forward year an outage begun in it can run into
NN = T + FW + TAIL
DATES = np.arange(CLIM0, REC0 + np.timedelta64(NN, "D"))
OFF = int((REC0 - CLIM0).astype(int))
YEARS = 8.0


def doy0(d):
    return (d - d.astype("datetime64[Y]")).astype(int)


def dark_hours(doy):
    """sunset to sunrise at 42.1 S (the photocell switches the lanterns), hours."""
    phi = math.radians(-42.1)
    dec = np.radians(-23.44) * np.cos(2 * np.pi * (doy + 11) / 365.0)
    c = (math.sin(math.radians(-0.833)) - math.sin(phi) * np.sin(dec)) / (math.cos(phi) * np.cos(dec))
    return 24.0 - 2 * np.degrees(np.arccos(np.clip(c, -1, 1))) / 15.0


DOYALL = doy0(DATES)
HDALL = np.round(dark_hours(DOYALL), 2)
HD = HDALL[OFF:]
WIN = np.cos(2 * np.pi * (DOYALL[OFF:] - 171) / 365.25)      # winter excess in the outage rate
LEIS = np.cos(2 * np.pi * (DOYALL[OFF:] - 15) / 365.25)      # summer leisure traffic
CUMH = np.concatenate([[0.0], np.cumsum(HD)])
DEN = HD[T:T + FW].sum()


def shift_years(d, k):
    """the same month and day k years earlier (29 February to the 28th)."""
    y = d.astype("datetime64[Y]").astype(int) + 1970
    m = d.astype("datetime64[M]").astype(int) % 12 + 1
    dd = (d - d.astype("datetime64[M]")).astype(int) + 1
    y2 = y - k
    leap = (y2 % 4 == 0) & ((y2 % 100 != 0) | (y2 % 400 == 0))
    dd = np.where((m == 2) & (dd == 29) & ~leap, 28, dd)
    return np.array(["%04d-%02d-%02d" % t for t in zip(y2, m, dd)], dtype="datetime64[D]")


FWDATES = DATES[OFF + T:OFF + NN]
_SEASON = (np.arange(NN - T) >= FW).astype(int)       # the forward year, then the nights after it
BACK = {k: (shift_years(FWDATES, k + _SEASON) - REC0).astype(int) for k in (1, 2, 3)}   # record night, k seasons back
SEASONS = list(range(1965, 2027))           # climate seasons 1965-66 .. 2026-27
CLIMIDX = np.array([(shift_years(FWDATES[:FW], 2027 - y) - CLIM0).astype(int) for y in SEASONS])

# ------------------------------------------------------------------ the authority
# name, IALA category target (per cent unavailable), unmonitored lights, buoy share, dimming-prone lanterns (panel
# yield over lamp draw, each), other monitored lanterns, depot, passages a night, traffic change (a yearly growth
# when positive; the share of the traffic kept after the ferry's withdrawal when negative), summer leisure swing,
# pilot passages a night, inspection interval (weeks), mean repair wait (days), the same on a monitored light
D = [
    ("Harbour Entrance",  0.20, 20, 0.50, (1.14, 1.14, 1.18, 1.18), 16, "N", 8.00, 0.00, 0.30, 1.00, 13, 2.00, 2.50),
    ("Main Channel",      0.20, 20, 0.80, (1.24, 1.24, 1.28, 1.28), 16, "S", 6.00, 0.00, 0.20, 1.00, 13, 2.00, 3.00),
    ("Inner Basin",       3.00, 20, 0.30, (1.05, 1.05, 1.07, 1.07, 1.09, 1.09, 1.11, 1.11, 1.13, 1.13), 6, "N", 3.50, 0.00, 0.20, 0.00, 13, 1.50, 1.80),
    ("East Passage",      1.00, 10, 0.70, (1.24, 1.24, 1.25, 1.25, 1.26, 1.26, 1.28, 1.28, 1.30, 1.30), 28, "S", 2.00, 0.00, 0.30, 0.00, 52, 1.30, 1.80),
    ("Marina Approach",   3.00, 144, 0.60, (1.07, 1.07, 1.08, 1.08, 1.09, 1.09, 1.10, 1.10, 1.11, 1.11, 1.12, 1.12), 30, "N", 2.50, 0.10, 0.85, 0.00, 13, 1.80, 2.00),
    ("North Arm",         3.00, 160, 0.50, (1.28, 1.28), 20, "N", 3.50, -0.40, 0.70, 0.00, 26, 3.00, 2.00),
    ("Kelp Bay",          3.00, 120, 0.50, (1.06, 1.06, 1.07, 1.07, 1.08, 1.08, 1.09, 1.09, 1.10, 1.10), 2, "N", 9.00, -0.40, 0.10, 0.00, 52, 2.00, 2.00),
    ("Outer Banks",       3.00, 36, 1.00, (1.08, 1.08, 1.10, 1.10, 1.12, 1.12, 1.14, 1.14), 28, "S", 4.00, 0.09, 0.20, 0.00, 13, 4.00, 2.00),
    ("Southern Reach",    3.00, 56, 0.60, (1.08, 1.08, 1.10, 1.10, 1.12, 1.12, 1.14, 1.14), 36, "S", 4.00, -0.50, 0.30, 0.00, 13, 3.20, 2.00)]
ND = len(D)
NAMES = [d[0] for d in D]
TARGET = np.array([d[1] for d in D])
LAM = (0.45, 0.68)            # outages per lit year: fixed beacon, floating buoy
AMP = 0.60                    # winter excess in the outage rate
RG, RP = 0.028, 0.35          # report chance per passage in sight while dark: general traffic, pilot
PFIX = 0.7                    # a light found dark at inspection put right on the spot
STEP_YR = 4.6                 # the ferry to North Arm, Kelp Bay and Southern Reach withdrawn, May 2024
DEPOT = {"N": (11.85, 12.15), "S": (12.20, 12.55)}   # each depot's own battery-save and restore pair (no register)
FACT = (11.85, 12.15)         # the maker's shipped pair (datasheet)
RANGE = ((11.80, 12.30), (11.90, 12.80))             # the adjustable range (datasheet)
HYST = 0.10                   # the controller keeps the restore 0.10 V or more above the battery-save setting
A_AIS = 1.15                  # AIS transponder and controller draw, Ah per 12 hours (datasheet)
DIM = 0.4                     # battery-save intensity (datasheet)
V0, VS, VLVD = 11.75, 1.05, 11.80     # rest volts at empty, volts per unit charge, low-voltage disconnect (datasheet)
SIG_V = 0.012
FADE = (0.045, 0.052)        # capacity lost a year, per lantern
WORKS = ("Outer Banks", 18, "2027-12-01")   # the 2027-28 works plan: piled beacons replace the first 18 of
                                            # Outer Banks' buoys from that date (works_plan_2027-28)


def h0(doy):
    """the daily irradiation at the top of the atmosphere over 42.1 S, kWh per m2 (Duffie and Beckman)."""
    n = doy + 1
    phi = math.radians(-42.1)
    dec = np.radians(23.45) * np.sin(2 * np.pi * (284 + n) / 365.0)
    ws = np.arccos(np.clip(-math.tan(phi) * np.tan(dec), -1, 1))
    e0 = 1 + 0.033 * np.cos(2 * np.pi * n / 365.0)
    return 24 / math.pi * 1.367 * e0 * (math.cos(phi) * np.cos(dec) * np.sin(ws) + ws * math.sin(phi) * np.sin(dec))


KT_MAX, KT_B = 0.77, 1.0      # the clearest sky's clearness index; the spread of the day's cloud on the logit scale
_GH = np.polynomial.hermite_e.hermegauss(40)


def _kt_level(r):
    """the logit level whose mean clearness, over the day-to-day cloud, is r times the clearest sky's."""
    x, w = _GH; w = w / w.sum()
    lo, hi = np.full(np.shape(r), -8.0), np.full(np.shape(r), 8.0)
    for _ in range(50):
        a = (lo + hi) / 2
        m = (w[None, :] / (1 + np.exp(-(a[:, None] + KT_B * x[None, :])))).sum(1)
        lo = np.where(m < r, a, lo); hi = np.where(m < r, hi, a)
    return (lo + hi) / 2


def insolation(rng, doy):
    """the day's global irradiation on the horizontal, kWh per m2: the top of the atmosphere's times a clearness
    index that never passes the clearest sky's, the cloud carried from day to day."""
    n = len(doy)
    mu = 4.05 - 2.55 * np.cos(2 * np.pi * (doy - 171) / 365.25)      # the station's mean by season
    H = h0(doy)
    lev = _kt_level(np.clip(mu / H / KT_MAX, 0.05, 0.95))
    z = np.zeros(n); e = rng.normal(0, 1, n); z[0] = e[0]
    for t in range(1, n):
        z[t] = 0.62 * z[t - 1] + 0.78 * e[t]
    kt = KT_MAX / (1 + np.exp(-(lev + KT_B * z)))
    return np.round(H * kt, 2)


def battery_run(C, Y, L, thd, thr, G, H, soc0=None, state0=None, store=True, wt=None):
    """night by night: dusk volts, dawn volts, battery-save hours and dark hours; C and G are (m,) or (m, n) and (n,)
    or (m, n). With store False only each row's battery-save and dark hours in total come back, each night's weighted
    by wt (m, n) when given (the chance the night is not already a fault night)."""
    m, n = len(Y), len(H)
    soc = np.ones(m) if soc0 is None else soc0.copy()
    st = np.zeros(m, int) if state0 is None else state0.copy()
    c2, g2 = np.ndim(C) == 2, np.ndim(G) == 2
    if store:
        Vd = np.zeros((m, n)); Vn = np.zeros((m, n)); dim = np.zeros((m, n)); off = np.zeros((m, n))
    else:
        dsum = np.zeros(m); osum = np.zeros(m)
    sd = (thd - V0) / VS; slvd = (VLVD - V0) / VS
    for t in range(n):
        c = C[:, t] if c2 else C
        g = G[:, t] if g2 else G[t]
        soc = np.clip(soc + (Y * g - A_AIS * (24 - H[t]) / 12.0) / c, 0, 1)
        v0 = V0 + VS * soc
        st = np.where(v0 >= thr, 0, np.where(v0 < thd, 1, st))
        rf = (L + A_AIS) / (12 * c); rd = (DIM * L + A_AIS) / (12 * c)
        tc = np.where(st == 0, np.maximum(0, soc - sd) / rf, 0.0)
        fh = np.minimum(H[t], tc); s1 = soc - fh * rf; dh = H[t] - fh; s2 = s1 - dh * rd
        ton = np.where(s2 < slvd, np.maximum(0, s1 - slvd) / rd, dh)
        dm = np.minimum(dh, ton); of = dh - dm
        soc = np.where(s2 < slvd, slvd - of * A_AIS / (12 * c), s2).clip(0, 1)
        st = np.where(dh > 0, 1, st)
        if store:
            Vd[:, t] = v0; dim[:, t] = dm; off[:, t] = of; Vn[:, t] = V0 + VS * soc
        elif wt is None:
            dsum += dm; osum += of
        else:
            dsum += dm * wt[:, t]; osum += of * wt[:, t]
    if store:
        return Vd, Vn, dim, off, soc, st
    return dsum, osum, soc, st


def visit_days(r, code):
    """a district's inspection rounds: quarterly through the year (13), or in the boating season only, twice (26:
    late November and late February) or once (52: early January)."""
    if code == 13:
        days = []; t = int(r.integers(0, 91))
        while t < NN:
            days.append(t); t += 91 + int(r.integers(-9, 10))
        return days
    md = ("11-20", "02-20") if code == 26 else ("01-10",)
    days = []
    for y in range(2019, 2031):
        for x in md:
            dd = int((np.datetime64("%d-%s" % (y + (x < "07"), x)) - REC0).astype(int)) + int(r.integers(-10, 11))
            if 0 <= dd < NN:
                days.append(dd)
    return days


def world(seed):
    """the authority's lights night by night. The weather draws from one stream and each district from its own, so a
    district's lights, traffic, inspections, outages and lanterns do not move when another district changes."""
    W = {"seed": seed}
    Gall = insolation(np.random.default_rng([seed, 0]), DOYALL)
    G = Gall[OFF:]
    yrs = np.arange(NN) / 365.25
    rs = [np.random.default_rng([seed, 1, g]) for g in range(ND)]
    ga, mon, buoy, q, ratio, lamt, pdet, insp, wmean, conv = [], [], [], [], [], [], [], [], [], []
    mu_g = np.zeros((ND, NN)); mu_p = np.zeros((ND, NN)); Ng = np.zeros((ND, NN), int); Np = np.zeros((ND, NN), int)
    ev, seg, dend = [], [], []
    lan = {k: [] for k in ("dep", "C0", "fade", "age0", "L", "Y", "thd", "thr", "ratio")}
    k0 = 0
    for g, d in enumerate(D):
        r = rs[g]
        dims = tuple(d[4]); nu = d[2]; nm = len(dims) + d[5]; n = nu + nm
        mn = np.array([False] * nu + [True] * nm)
        bu = r.random(n) < d[3]; qq = r.uniform(0.7, 1.0, n)
        rat = np.array([np.nan] * nu + list(dims) + [1.7] * d[5])
        if d[8] >= 0:
            tr = np.exp(d[8] * np.minimum(yrs, T / 365.25))
        else:
            tr = np.where(yrs < STEP_YR, 1.0, -d[8])
        mu_g[g] = d[7] * tr * (1 + d[9] * LEIS); mu_p[g] = d[10]
        Ng[g] = r.poisson(mu_g[g] * r.gamma(12, 1 / 12, NN)); Np[g] = r.poisson(mu_p[g])
        ngen = r.binomial(Ng[g][None, :], qq[:, None]); npil = r.binomial(Np[g][None, :], qq[:, None])
        ins = np.zeros((n, NN), bool)
        for t in visit_days(r, d[11]):
            for k in range(n):
                ins[k, min(NN - 1, t + int(r.integers(0, 2)))] = True
        lam = np.where(bu, LAM[1], LAM[0]) / 365.25
        lt = lam[:, None] * (1 + AMP * WIN[None, :])
        cv = np.zeros(n, bool)
        if d[0] == WORKS[0]:
            cv[np.where(bu & ~mn)[0][:WORKS[1]]] = True
            tc = T + int((np.datetime64(WORKS[2]) - FWD0).astype(int))
            lt[cv, tc:] = LAM[0] / 365.25 * (1 + AMP * WIN[None, tc:])
        conv += list(cv)
        pd_ = 1 - (1 - RG) ** ngen * (1 - RP) ** npil
        for k in range(n):
            kk = 0; t = 0; dark = False; s = None; K = k0 + k
            while t < T:
                if ins[k, t] and t > kk and not mn[k]:
                    if dark:
                        seg.append((K, kk, t, 1))
                        w = 0 if r.random() < PFIX else int(round(1 + r.gamma(3.0, (d[12] - 1) / 3.0)))
                        ev.append((K, s, t, 0, t + w)); dark = False; t += w; kk = t; continue
                    seg.append((K, kk, t, 2)); kk = t
                if not dark and r.random() < lt[k, t]:
                    dark = True; s = t
                if dark:
                    if mn[k]:
                        w = int(round(r.gamma(2.0, (d[13] - 1) / 2.0)))
                        ev.append((K, s, t, 2, t + 1 + w)); dark = False; t = t + 1 + w; kk = t; continue
                    if r.random() < pd_[k, t]:
                        seg.append((K, kk, t, 0))
                        w = int(round(1 + r.gamma(3.0, (d[12] - 1) / 3.0)))
                        ev.append((K, s, t, 1, t + 1 + w)); dark = False; t = t + 1 + w; kk = t; continue
                t += 1
            if kk < T and not mn[k]:
                seg.append((K, kk, T, 3))
            if dark and not mn[k]:
                dend.append((K, s))
        # the district's solar lanterns
        rm = rat[mn]; dimmer = rm < 1.5; m = nm
        Cnom = np.where(dimmer, 120.0, r.choice([100.0, 120.0, 140.0], m))
        lan["C0"].append(Cnom * r.uniform(0.97, 1.0, m))
        lan["fade"].append(r.uniform(FADE[0], FADE[1], m))
        lan["age0"].append(np.where(dimmer, r.uniform(1.5, 2.5, m), r.uniform(0.5, 3.0, m)))
        L = np.round(r.uniform(1.9, 2.3, m), 2); lan["L"].append(L)
        lan["Y"].append(L * rm * r.normal(1.0, 0.005, m))
        thd = np.clip(np.round(DEPOT[d[6]][0] + r.normal(0, 0.03, m), 2), *RANGE[0])      # the controller's own range
        lan["thd"].append(thd)
        lan["thr"].append(np.clip(np.round(np.maximum(thd + HYST, DEPOT[d[6]][1] + r.normal(0, 0.04, m)), 2), *RANGE[1]))
        lan["dep"].append(np.array([d[6]] * m)); lan["ratio"].append(rm)
        ga += [g] * n; mon += list(mn); buoy += list(bu); q += list(qq); ratio += list(rat)
        lamt.append(lt); insp.append(ins); wmean += [d[12]] * n
        k0 += n
    ga = np.array(ga); mon = np.array(mon); buoy = np.array(buoy); q = np.array(q)
    W["conv"] = np.array(conv); W["tconv"] = int((np.datetime64(WORKS[2]) - FWD0).astype(int))
    W.update(ga=ga, mon=mon, buoy=buoy, q=q, NA=len(ga), mu_g=mu_g, mu_p=mu_p, Ng=Ng, Np=Np, insp=np.vstack(insp),
             ev=np.array(ev), seg=np.array(seg), dend=np.array(dend, int).reshape(-1, 2), wmean=np.array(wmean, float), lamt=np.vstack(lamt))
    mk = np.where(mon)[0]; M = len(mk)
    P = {k: np.concatenate(v) for k, v in lan.items()}
    age = P["age0"][:, None] + np.arange(NN)[None, :] / 365.25
    Ct = P["C0"][:, None] * (1 - P["fade"][:, None]) ** age
    Vd, Vn, dim, off, soc, st = battery_run(Ct[:, :T], P["Y"], P["L"], P["thd"], P["thr"], G[:T], HD[:T])
    W.update(mk=mk, dep=P["dep"], C0=P["C0"], fade=P["fade"], age0=P["age0"], Y=P["Y"], L=P["L"], thd=P["thd"],
             thr=P["thr"], ratio=P["ratio"], Gall=Gall, G=G, Ct=Ct, dim=dim, off=np.round(off, 2), soc_end=soc, st_end=st)
    gm = ga[mk]
    nd = np.zeros_like(Vd); nn = np.zeros_like(Vn)
    for g in range(ND):
        rows = gm == g
        nd[rows] = rs[g].normal(0, SIG_V, (rows.sum(), T)); nn[rows] = rs[g].normal(0, SIG_V, (rows.sum(), T))
    W["Vd_obs"] = np.round(Vd + nd, 2)
    W["Vn_obs"] = np.round(Vn + nn, 2)
    return W


# ================================================================== estimators, read only from what ships
def hours(a, b):
    return CUMH[np.maximum(b, a)] - CUMH[a]


def nelder(f, x0, step, it=900, tol=1e-8):
    n = len(x0); pts = [np.array(x0, float)] + [np.array(x0, float) + np.eye(n)[i] * step[i] for i in range(n)]
    vals = [f(p) for p in pts]
    for _ in range(it):
        o = np.argsort(vals); pts = [pts[i] for i in o]; vals = [vals[i] for i in o]
        c = np.mean(pts[:-1], axis=0); xr = c + (c - pts[-1]); fr = f(xr)
        if fr < vals[0]:
            xe = c + 2 * (c - pts[-1]); fe = f(xe)
            pts[-1], vals[-1] = (xe, fe) if fe < fr else (xr, fr)
        elif fr < vals[-2]:
            pts[-1], vals[-1] = xr, fr
        else:
            xc = c + 0.5 * (pts[-1] - c); fc = f(xc)
            if fc < vals[-1]:
                pts[-1], vals[-1] = xc, fc
            else:
                pts = [pts[0]] + [pts[0] + 0.5 * (p - pts[0]) for p in pts[1:]]; vals = [vals[0]] + [f(p) for p in pts[1:]]
        if max(vals) - min(vals) < tol:
            break
    i = int(np.argmin(vals)); return pts[i], vals[i]


# ------------------------------------------------------------------ S1: when an unmonitored light went dark
def segments(W, t_from=0, t_to=T, dist=None):
    """the spells between known-good points of each unmonitored light, read from the fault log and the inspection
    log: ended by a report (0), a find at inspection (1), an inspection found lit (2) or the record's end (3). A spell
    an inspection closed with the light lit enters the likelihood through sums of the winter term over its nights (the
    log of surviving every night, to the fourth power of the nightly rate); the others night by night."""
    cache = W.setdefault("_seg", {})
    key = (t_from, t_to, dist)
    if key in cache:
        return cache[key]
    seg = W["seg"].copy(); seg = seg[(seg[:, 1] >= t_from) & (seg[:, 1] < t_to)]
    late = seg[:, 2] > t_to
    seg[late, 2] = t_to; seg[late, 3] = 3
    g = W["ga"][seg[:, 0]]
    if dist is not None:
        seg = seg[g == dist]; g = g[g == dist]
    L = seg[:, 2] - seg[:, 1]; kind = seg[:, 3]
    cat3 = np.array([D[x][1] > 2 for x in range(ND)])[g]
    bu = W["buoy"][seg[:, 0]]
    k2 = kind == 2
    a, b = seg[k2, 1], seg[k2, 1] + L[k2]
    two = dict(n0=L[k2].astype(float), BU=bu[k2], CAT3=cat3[k2])
    for p in (1, 2, 3, 4):
        cw = np.concatenate([[0.0], np.cumsum(WIN ** p)])
        two["w%d" % p] = cw[b] - cw[a]
    ix = np.where(~k2)[0]
    lens = L[ix] + 1
    starts = np.concatenate([[0], np.cumsum(lens)[:-1]]).astype(int)
    sid = np.repeat(np.arange(len(ix)), lens)
    night = seg[ix, 1][sid] + (np.arange(lens.sum()) - starts[sid])
    gf = g[ix][sid]
    one = dict(sid=sid, starts=starts, ends=starts + lens - 1, WIN=WIN[night], NG=W["Ng"][gf, night],
               NP=W["Np"][gf, night], Gf=gf, BU=bu[ix], CAT3=cat3[ix], kind=kind[ix])
    S = dict(n=len(L), two=two, one=one, G=g, L=L, kind=kind)
    cache[key] = S
    return S


def s1_nll(th, S, model="golden"):
    """the spells' likelihood: a light lit at the spell's start fails at the outage rate night by night and, once
    dark, is reported with a chance from the night's passages (general and pilot)."""
    lb, lc, amp, ag, ap = th[:5]
    if model == "no_season":
        amp = 0.0
    if abs(amp) > 0.95 or max(lb, lc) > math.log(0.02):
        return 1e12
    eb, ec = math.exp(lb), math.exp(lc)
    fac = math.exp(th[5]) if model == "catfac" else 1.0
    s = S["two"]
    lam = np.where(s["BU"], eb, ec) * np.where(s["CAT3"], fac, 1.0)
    n0, w1, w2, w3, w4 = s["n0"], s["w1"], s["w2"], s["w3"], s["w4"]
    m1 = n0 + amp * w1
    m2 = n0 + 2 * amp * w1 + amp ** 2 * w2
    m3 = n0 + 3 * amp * w1 + 3 * amp ** 2 * w2 + amp ** 3 * w3
    m4 = n0 + 4 * amp * w1 + 6 * amp ** 2 * w2 + 4 * amp ** 3 * w3 + amp ** 4 * w4
    nll = float(np.sum(lam * m1 + lam ** 2 * m2 / 2 + lam ** 3 * m3 / 3 + lam ** 4 * m4 / 4))
    s = S["one"]; sid, st, en = s["sid"], s["starts"], s["ends"]
    lam = (np.where(s["BU"], eb, ec) * np.where(s["CAT3"], fac, 1.0))[sid]
    la = np.clip(lam * (1 + amp * s["WIN"]), 1e-9, 0.5)
    x = np.log1p(-la)
    if model == "perdist":
        pdd = 1 / (1 + np.exp(-np.asarray(th[5:], float)))
        y = np.log1p(-pdd)[s["Gf"]]
    elif model == "distfe":
        rgv = 1 / (1 + np.exp(-np.asarray(th[5:5 + ND], float))); rp = 0.5 * (1 + math.tanh(ap / 2))
        y = np.log1p(-rgv)[s["Gf"]] * s["NG"] + math.log1p(-rp) * s["NP"]
    else:
        rg = 0.5 * (1 + math.tanh(ag / 2)); rp = rg if model == "pooled_r" else 0.5 * (1 + math.tanh(ap / 2))
        y = math.log1p(-rg) * s["NG"] + math.log1p(-rp) * s["NP"]
    cx = np.cumsum(x); cy = np.cumsum(y)
    A = cx - x; A -= A[st][sid]
    Q = cy - y; Q -= Q[st][sid]
    w = np.exp(A + Q[en][sid] - Q) * la
    inc = np.add.reduceat(w, st)
    exc = inc - w[en]
    k = s["kind"]
    out = np.where(k == 0, -np.expm1(y[en]) * inc, np.where(k == 1, exc, np.exp(A[en]) + exc))
    return nll - float(np.sum(np.log(np.maximum(out, 1e-300))))


X0 = [math.log(0.4 / 365), math.log(0.3 / 365), 0.2, -3.5, -1.0]


def s1_fit(W, model="golden", t_from=0, x0=None, t_to=T):
    S = segments(W, t_from, t_to)
    x0 = list(X0 if x0 is None else x0)
    st = [0.3, 0.3, 0.2, 0.5, 0.5]
    if model == "catfac":
        x0 = x0[:5] + [0.0]; st = st + [0.2]
    if model == "perdist":
        x0 = x0[:3] + [0.0, 0.0] + [-2.0] * ND; st = st[:3] + [0.01, 0.01] + [0.6] * ND
    it = {"catfac": 1500, "perdist": 5000}.get(model, 900)
    return nelder(lambda th: s1_nll(th, S, model), x0, st, it=it)


def s1_fit_distfe(W, x, rounds=6):
    """the chance per passage with a district factor (fitted within each district): the golden's joint fit with the
    general-traffic chance on its own logit in each district (eight more parameters), the pilot chance and the outage
    rates shared. The likelihood is a sum over districts, so each district's logit is fitted on its own spells (a
    golden-section search) and the shared inputs refitted on all of them, in turn, until the fit stops moving."""
    S = segments(W); Sg = [segments(W, dist=g) for g in range(ND)]
    th = list(np.asarray(x[:5], float)) + [float(x[3])] * ND
    last = s1_nll(th, S, "distfe")
    for _ in range(rounds):
        for g in range(ND):
            def f(u, g=g):
                t2 = list(th); t2[5 + g] = u
                return s1_nll(t2, Sg[g], "distfe")
            lo, hi = th[5 + g] - 1.5, th[5 + g] + 1.5
            for _ in range(48):
                m1 = hi - 0.618 * (hi - lo); m2 = lo + 0.618 * (hi - lo)
                if f(m1) < f(m2):
                    hi = m2
                else:
                    lo = m1
            th[5 + g] = 0.5 * (lo + hi)
        z, v = nelder(lambda z: s1_nll([z[0], z[1], z[2], th[3], z[3]] + th[5:], S, "distfe"),
                      [th[0], th[1], th[2], th[4]], [0.03, 0.03, 0.05, 0.08], it=400, tol=1e-10)
        th[0], th[1], th[2], th[4] = (float(u) for u in z)
        if last - v < 1e-6:
            last = v
            break
        last = v
    return np.array(th), float(last)


def s1_phase_fit(W, shift, x0):
    """the golden's fit and forecast with the winter excess peaking `shift` nights later than midwinter."""
    global WIN
    old, cache = WIN, W.pop("_seg", None)
    WIN = np.cos(2 * np.pi * (DOYALL[OFF:] - 171 - shift) / 365.25)
    try:
        x, v = s1_fit(W, "golden", x0=list(x0))
        f = s1_forward(W, x)
        c = s1_count(W, x)
        wb = s1_window(W, x)
    finally:
        WIN = old
        W.pop("_seg", None)
        if cache is not None:
            W["_seg"] = cache
    return x, v, f, c, wb


def fwd_dark(p, insp, lam, wait, pfix):
    """expected dark hours from outages beginning in the forward year, per light: the night it fails, every night
    until a report or an inspection finds it, then the repair wait."""
    NA_, J = p.shape; H = HD[T:T + J]
    w = np.broadcast_to(np.asarray(wait, float), (NA_,))
    B = np.zeros(NA_); A = np.zeros((NA_, FW))
    for j in range(J - 1, -1, -1):
        night = H[j] + p[:, j] * w * H[j] + (1 - p[:, j]) * B
        if j < FW:
            A[:, j] = night
        B = np.where(insp[:, j], (1 - pfix) * w * H[j], night)
    return (lam[:, :FW] * A).sum(1)


def waits(W, t_from=0):
    ev = W["ev"]; ga = W["ga"]; rep = (ev[:, 3] == 1) & (ev[:, 2] >= t_from)
    return np.array([(ev[rep & (ga[ev[:, 0]] == g), 4] - ev[rep & (ga[ev[:, 0]] == g), 2] - 1).mean() for g in range(ND)])


def pfix_of(W, t_from=0):
    ev = W["ev"]; fi = (ev[:, 3] == 0) & (ev[:, 2] >= t_from)
    return (ev[fi, 4] == ev[fi, 2]).mean()


def lam_fwd(W, x, model="golden", plan=True):
    """each light's outage rate on every night from the forward year's start, by its structure (a converted buoy
    fails at the beacon rate from the works plan's date) with the winter excess."""
    lb, lc, amp = x[0], x[1], x[2]
    if model == "no_season":
        amp = 0.0
    J = NN - T
    fac = np.ones(W["NA"])
    if model == "catfac":
        fac = np.where(np.array([D[g][1] > 2 for g in range(ND)])[W["ga"]], math.exp(x[5]), 1.0)
    bu = np.repeat(W["buoy"][:, None], J, 1)
    if plan:
        bu[W["conv"], W["tconv"]:] = False
    return np.where(bu, math.exp(lb), math.exp(lc)) * fac[:, None] * (1 + amp * WIN[None, T:])


def s1_count(W, x, model="golden", plan=True):
    """expected outages beginning in the forward year, per unmonitored light."""
    return np.where(W["mon"], 0.0, lam_fwd(W, x, model, plan)[:, :FW].sum(1))


def s1_forward(W, x, model="golden", months=12, wait_from=0, pfix_from=0):
    ga = W["ga"]; J = NN - T
    lb, lc, amp, ag, ap = x[:5]
    rg = 0.5 * (1 + math.tanh(ag / 2)); rp = 0.5 * (1 + math.tanh(ap / 2))
    if model == "pooled_r":
        rp = rg
    if model == "no_season":
        amp = 0.0
    if model == "distfe":
        rgv = 1 / (1 + np.exp(-np.asarray(x[5:5 + ND], float)))
        lnq = np.log1p(-rgv)[:, None] * W["Ng"][:, :T] + np.log1p(-rp) * W["Np"][:, :T]
    else:
        lnq = np.log1p(-rg) * W["Ng"][:, :T] + np.log1p(-rp) * W["Np"][:, :T]
    if months >= 12:
        k = months // 12
        lf = np.mean([lnq[:, BACK[i]] for i in range(1, k + 1)], 0)
    else:
        lf = np.repeat(lnq[:, T - int(round(months * 30.44)):].mean(1, keepdims=True), J, 1)
    p = 1 - np.exp(lf[ga])
    lam = lam_fwd(W, x, model)
    tot = fwd_dark(p, W["insp"][:, T:], lam, waits(W, wait_from)[ga], pfix_of(W, pfix_from))
    return np.where(W["mon"], 0.0, tot)


def s1_forward_recmean(W, x):
    """the golden's fitted report chances projected on the whole record's mean traffic in place of last season's."""
    ga = W["ga"]; J = NN - T
    lb, lc, amp, ag, ap = x[:5]
    rg = 0.5 * (1 + math.tanh(ag / 2)); rp = 0.5 * (1 + math.tanh(ap / 2))
    lnq = np.log1p(-rg) * W["Ng"][:, :T] + np.log1p(-rp) * W["Np"][:, :T]
    p = 1 - np.exp(np.repeat(lnq.mean(1, keepdims=True), J, 1)[ga])
    lam = lam_fwd(W, x)
    tot = fwd_dark(p, W["insp"][:, T:], lam, waits(W)[ga], pfix_of(W))
    return np.where(W["mon"], 0.0, tot)


def s1_perdist_forward(W, x):
    ga = W["ga"]; J = NN - T
    pd = 1 / (1 + np.exp(-np.asarray(x[5:])))
    p = np.repeat(pd[ga][:, None], J, 1)
    lam = lam_fwd(W, x)
    tot = fwd_dark(p, W["insp"][:, T:], lam, waits(W)[ga], pfix_of(W))
    return np.where(W["mon"], 0.0, tot)


def s1_truth(W):
    ga = W["ga"]; q = W["q"]
    mug = W["mu_g"][ga][:, T:]; mup = W["mu_p"][ga][:, T:]
    p = 1 - (1 + mug * q[:, None] * RG / 12.0) ** -12.0 * np.exp(-mup * q[:, None] * RP)
    tot = fwd_dark(p, W["insp"][:, T:], W["lamt"][:, T:], W["wmean"], PFIX)
    return np.where(W["mon"], 0.0, tot)


def lkg_of(W):
    """last known good night of each unmonitored outage: the later of the light's last repair and its last
    inspection found lit before the report or the find."""
    ev = W["ev"]; insp = W["insp"]
    out = np.zeros(len(ev), int)
    prev = np.zeros(W["NA"], int)
    for j in np.lexsort((ev[:, 2], ev[:, 0])):
        k, s, d, kind, r = ev[j]
        if kind < 2:
            ins = np.where(insp[k, prev[k]:d])[0]
            out[j] = prev[k] + (ins[-1] if len(ins) else 0)
        prev[k] = r
    return out


def s1_convention(W, LKG, mode, f=0.5):
    """forward dark hours per unmonitored light from the record's outages dated by a convention, carried at the
    record's hours per light-year: face (from the report or the find), lkg (from the last known good), mid (half
    way), mixed (finds half way, reports at face), finds (finds from the last known good, reports at face), prorata
    (a share f of the interval back from the report or the find)."""
    ev = W["ev"]; ga = W["ga"]; um = ev[:, 3] < 2
    d = ev[:, 2]; r = ev[:, 4]; kind = ev[:, 3]
    if mode == "face":
        st = d
    elif mode == "lkg":
        st = LKG
    elif mode == "mid":
        st = LKG + (d - LKG) // 2
    elif mode == "mixed":
        st = np.where(kind == 0, LKG + (d - LKG) // 2, d)
    elif mode == "finds":
        st = np.where(kind == 0, LKG, d)
    else:
        st = (d - np.round(f * (d - LKG))).astype(int)
    h = hours(st, r)
    out = np.zeros(W["NA"])
    for g in range(ND):
        m = um & (W["ga"][ev[:, 0]] == g); sel = (ga == g) & ~W["mon"]
        out[sel] = h[m].sum() / (sel.sum() * YEARS) * (FW / 365.25)
    return out


def s1_prevalence(W, LKG, years=3):
    """the share of inspection visits that found a light dark, over the outage rate, as the nights an outage stays
    dark unknown (prevalence over incidence), added to each outage at face."""
    ev = W["ev"]; ga = W["ga"]; t0 = T - int(365.25 * years)
    face = s1_convention(W, LKG, "face")
    out = face.copy()
    for g in range(ND):
        sel = (ga == g) & ~W["mon"]
        mm = (ev[:, 3] < 2) & (ga[ev[:, 0]] == g) & (ev[:, 2] >= t0)
        visits = W["insp"][sel, t0:T].sum()
        finds = (mm & (ev[:, 3] == 0)).sum()
        rate = mm.sum() / (sel.sum() * (T - t0))
        dbar = finds / max(visits, 1) / max(rate, 1e-9)
        out[sel] = face[sel] + rate * dbar * DEN
    return out


T0 = T - 365                                # the year just ended, 2026-10-01 to 2027-09-30


def lastgood_end(W):
    """each unmonitored light's last known good night before the record's end: its last inspection found lit or its
    last repair; T when a logged outage is still being repaired at the end (no unlogged spell can follow)."""
    ev = W["ev"]
    out = np.zeros(W["NA"], int)
    for k in range(W["NA"]):
        ins = np.where(W["insp"][k, :T])[0]
        out[k] = ins[-1] if len(ins) else 0
    for k, s, d, kind, r in ev[ev[:, 3] < 2]:
        if r <= T and r > out[k]:
            out[k] = r
        if d < T <= r:
            out[k] = T
    return out


def _post_start(lam, lnq, l, d, kind):
    """weights over the night an outage logged on night d began, from its last known good night l: lit through the
    nights before, dark from that night, never reported before d (and reported on d when kind is 1)."""
    ss = np.arange(l, d + (1 if kind == 1 else 0))
    la = np.clip(lam[ss], 1e-12, 0.5)
    surv = np.concatenate([[0.0], np.cumsum(np.log1p(-la))[:-1]])
    cq = np.concatenate([[0.0], np.cumsum(lnq[l:d + 1])])
    lw = surv + np.log(la) + (cq[d - l] - cq[ss - l])
    w = np.exp(lw - lw.max())
    return ss, w / w.sum()


def window_hours(W, lamk, lnqk, LKG=None):
    """expected hours each unmonitored light was dark in the year just ended: every logged outage's spell placed by
    its posterior start, and the chance a light was dark and still unseen at the record's end. lamk(k) and lnqk(k)
    give the light's nightly outage rate and log chance of no report over the record."""
    ev = W["ev"]; um = ev[:, 3] < 2
    LKG = lkg_of(W) if LKG is None else LKG
    tot = np.zeros(W["NA"])
    for j in np.where(um & (ev[:, 4] > T0))[0]:
        k, _, d, kind, r = ev[j]
        if d < T0:
            tot[k] += CUMH[min(r, T)] - CUMH[T0]
            continue
        ss, w = _post_start(lamk(k), lnqk(k), LKG[j], d, kind)
        a = np.maximum(ss, T0)
        tot[k] += (w * (CUMH[min(r, T)] - CUMH[a])).sum()
    le = lastgood_end(W)
    for k in np.where(~W["mon"] & (le < T))[0]:
        l = le[k]; ss = np.arange(l, T)
        la = np.clip(lamk(k)[ss], 1e-12, 0.5)
        cs = np.concatenate([[0.0], np.cumsum(np.log1p(-la))])
        cq = np.concatenate([[0.0], np.cumsum(lnqk(k)[l:T])])
        lw = cs[ss - l] + np.log(la) + (cq[T - l] - cq[ss - l]); lit = cs[T - l]
        m = max(lw.max(), lit); w = np.exp(lw - m)
        tot[k] += (w * (CUMH[T] - CUMH[np.maximum(ss, T0)])).sum() / (w.sum() + math.exp(lit - m))
    return np.where(W["mon"], 0.0, tot)


def s1_window(W, x, model="golden", LKG=None):
    """window_hours under a fit of the spells' model."""
    lb, lc, amp, ag, ap = x[:5]
    if model == "no_season":
        amp = 0.0
    rg = 0.5 * (1 + math.tanh(ag / 2)); rp = rg if model == "pooled_r" else 0.5 * (1 + math.tanh(ap / 2))
    fac = np.ones(W["NA"])
    if model == "catfac":
        fac = np.where(np.array([D[g][1] > 2 for g in range(ND)])[W["ga"]], math.exp(x[5]), 1.0)
    if model == "perdist":
        pd = 1 / (1 + np.exp(-np.asarray(x[5:], float)))
        lnq = np.repeat(np.log1p(-pd)[:, None], T, 1)
    elif model == "distfe":
        rgv = 1 / (1 + np.exp(-np.asarray(x[5:5 + ND], float)))
        lnq = np.log1p(-rgv)[:, None] * W["Ng"][:, :T] + math.log1p(-rp) * W["Np"][:, :T]
    else:
        lnq = math.log1p(-rg) * W["Ng"][:, :T] + math.log1p(-rp) * W["Np"][:, :T]
    base = np.where(W["buoy"], math.exp(lb), math.exp(lc)) * fac
    season = 1 + amp * WIN[:T]
    return window_hours(W, lambda k: base[k] * season, lambda k: lnq[W["ga"][k]], LKG)


def s1_window_oracle(W):
    """the same expectation at the world's own rates and report chances (each light's sighting share)."""
    q = W["q"]; ga = W["ga"]
    return window_hours(W, lambda k: W["lamt"][k, :T],
                        lambda k: W["Ng"][ga[k], :T] * math.log1p(-q[k] * RG) + W["Np"][ga[k], :T] * math.log1p(-q[k] * RP))


def s1_window_realized(W):
    """the hours each unmonitored light was in fact dark in the year just ended (the world's own spells)."""
    ev = W["ev"]; tot = np.zeros(W["NA"])
    for k, s, d, kind, r in ev[ev[:, 3] < 2]:
        a, b = max(s, T0), min(r, T)
        if b > a:
            tot[k] += CUMH[b] - CUMH[a]
    for k, s in W["dend"]:
        tot[k] += CUMH[T] - CUMH[max(s, T0)]
    return tot


def s1_window_conv(W, LKG, mode, f=0.5):
    """the logged outages in the year just ended, each dated by a convention (as s1_convention), no unseen spell."""
    ev = W["ev"]; um = ev[:, 3] < 2
    d = ev[:, 2]; r = ev[:, 4]; kind = ev[:, 3]
    st = {"face": d, "lkg": LKG, "mid": LKG + (d - LKG) // 2, "mixed": np.where(kind == 0, LKG + (d - LKG) // 2, d),
          "finds": np.where(kind == 0, LKG, d)}.get(mode)
    if st is None:
        st = (d - np.round(f * (d - LKG))).astype(int)
    tot = np.zeros(W["NA"])
    for j in np.where(um)[0]:
        a, b = max(st[j], T0), min(r[j], T)
        if b > a:
            tot[ev[j, 0]] += CUMH[b] - CUMH[a]
    return tot


def s1_mdt_conv(W, LKG, mode, f=0.5):
    """hours of darkness per logged outage over the record, each dated by a convention."""
    ev = W["ev"]; um = ev[:, 3] < 2; ga = W["ga"]
    d = ev[:, 2]; r = ev[:, 4]; kind = ev[:, 3]
    st = {"face": d, "lkg": LKG, "mid": LKG + (d - LKG) // 2, "mixed": np.where(kind == 0, LKG + (d - LKG) // 2, d),
          "finds": np.where(kind == 0, LKG, d)}.get(mode)
    if st is None:
        st = (d - np.round(f * (d - LKG))).astype(int)
    h = hours(st, r)
    return np.array([h[um & (ga[ev[:, 0]] == g)].mean() for g in range(ND)])


def s1_prev_parts(W, years=3):
    """the prevalence route's nights dark per outage before its report or find (dark share at the rounds over the
    outage rate) and its outage rate per light-night, by district."""
    ev = W["ev"]; ga = W["ga"]; t0 = T - int(365.25 * years)
    dbar = np.zeros(ND); rate = np.zeros(ND)
    for g in range(ND):
        sel = (ga == g) & ~W["mon"]
        mm = (ev[:, 3] < 2) & (ga[ev[:, 0]] == g) & (ev[:, 2] >= t0)
        visits = W["insp"][sel, t0:T].sum(); finds = (mm & (ev[:, 3] == 0)).sum()
        rate[g] = mm.sum() / (sel.sum() * (T - t0))
        dbar[g] = finds / max(visits, 1) / max(rate[g], 1e-9)
    return dbar, rate


def simple_rates(W, t_from=0, lit_only=True, season=True):
    """outages per light-night by structure counted straight from the fault log over the record (a rival to the
    spells' joint fit): the logged outages over the lit light-nights (or all light-nights), with or without the winter
    excess fitted as a cosine."""
    ev = W["ev"]; um = (ev[:, 3] < 2) & (ev[:, 2] >= t_from); ga = W["ga"]
    un = ~W["mon"]
    expo = np.zeros(W["NA"])
    expo[un] = T - t_from
    if lit_only:
        for k, s, d, kind, r in ev[um]:
            expo[k] -= max(0, min(r, T) - max(d, t_from))
    out = []
    for b in (True, False):
        m = un & (W["buoy"] == b)
        n = (um & (W["buoy"][ev[:, 0]] == b)).sum()
        out.append(n / expo[m].sum())
    lb, lc = math.log(out[0]), math.log(out[1])
    amp = 0.0
    if season:
        wd = WIN[ev[um, 2]]
        amp = float(np.clip(wd.mean() / max((WIN[t_from:T] ** 2).mean(), 1e-9), -0.9, 0.9))
    return np.array([lb, lc, amp, 0.0, 0.0])


# ------------------------------------------------------------------ the monitored lights' own logged outages
def monout(W):
    """lamp and controller faults the telemetry logs: the record's dark hours per monitored light-year, by district."""
    ev = W["ev"]; ga = W["ga"]; m2 = ev[:, 3] == 2
    h = hours(ev[:, 2], ev[:, 4])
    out = np.zeros(W["NA"])
    for g in range(ND):
        m = m2 & (ga[ev[:, 0]] == g); sel = (ga == g) & W["mon"]
        out[sel] = h[m].sum() / (sel.sum() * YEARS) * (FW / 365.25)
    return out


def monout_truth(W):
    rng = np.random.default_rng(1)
    ew = {g: np.mean(np.round(rng.gamma(2.0, (D[g][13] - 1) / 2.0, 200000))) for g in range(ND)}
    H = HD[T:T + FW]
    e = np.array([ew[g] for g in W["ga"]])
    return np.where(W["mon"], (W["lamt"][:, T:T + FW] * H[None, :]).sum(1) * (1 + e), 0.0)


def fault_nights(W):
    """(lantern, night) True on every night of a lamp or controller fault, from the night it was logged to the night
    before it cleared (the telemetry's FAULT nights; MS-04 3.1 counts each such hour of darkness once, as the fault's)."""
    if "_fault" not in W:
        mk = W["mk"]; pos = {int(k): i for i, k in enumerate(mk)}
        f = np.zeros((len(mk), T), bool)
        for k, s, d, kind, rep in W["ev"]:
            if kind == 2:
                f[pos[int(k)], int(d):min(int(rep), T)] = True
        W["_fault"] = f
    return W["_fault"]


def fault_cover(W):
    """each lantern's chance that a night of the forward year is already a fault night: the world's own onset rate on
    each of the nights before it, times the chance a fault begun then is still open (its repair wait)."""
    rng = np.random.default_rng(1)
    mk = W["mk"]; gm = W["ga"][mk]; K = 60
    sv = np.zeros((ND, K))
    for g in range(ND):
        w = np.round(rng.gamma(2.0, (D[g][13] - 1) / 2.0, 200000))
        sv[g] = [(w >= k).mean() for k in range(K)]          # a fault begun k nights back still open
    lam = W["lamt"][mk]
    p = np.zeros((len(mk), FW))
    for k in range(K):
        p += lam[:, T - k:T - k + FW] * sv[gm, k][:, None]
    return np.clip(p, 0.0, 1.0)


# ------------------------------------------------------------------ S2: what LIT means on a lantern in battery-save
def s2_fade(W, i, cut=(12.70, 12.32)):
    """capacity by age from the nights the lantern ran at full intensity all night (dusk and dawn volts above the
    adjustable range): the overnight drop is the night's draw over capacity, capacity falling exponentially."""
    Vd, Vn = W["Vd_obs"][i], W["Vn_obs"][i]; L = W["L"][i]
    full = (Vd >= cut[0]) & (Vn >= cut[1])
    dv = (Vd - Vn)[full]; x = (VS * (L + A_AIS) * HD[:T] / 12.0)[full]; t = (np.arange(T) / 365.25)[full]
    best = None
    for b in np.arange(-0.15, 0.0201, 0.0025):
        z = x * np.exp(-b * t); ea = (z * dv).sum() / (z * z).sum(); s = ((dv - z * ea) ** 2).sum()
        if best is None or s < best[0]:
            best = (s, -np.log(ea), b)
    for b in np.arange(best[2] - 0.0025, best[2] + 0.00251, 0.0001):
        z = x * np.exp(-b * t); ea = (z * dv).sum() / (z * z).sum(); s = ((dv - z * ea) ** 2).sum()
        if s < best[0]:
            best = (s, -np.log(ea), b)
    return best[1], best[2], best[0], int(full.sum())


def s2_fade_lin(W, i, cut=(12.70, 12.32)):
    """the same nights, capacity falling in a straight line with age (Gauss-Newton from the exponential fit)."""
    Vd, Vn = W["Vd_obs"][i], W["Vn_obs"][i]; L = W["L"][i]
    full = (Vd >= cut[0]) & (Vn >= cut[1])
    dv = (Vd - Vn)[full]; x = (VS * (L + A_AIS) * HD[:T] / 12.0)[full]; t = (np.arange(T) / 365.25)[full]
    a, b, _, _ = s2_fade(W, i, cut)
    c0, c1 = math.exp(a), math.exp(a) * b
    for _ in range(30):
        C = c0 + c1 * t; r = dv - x / C
        J = np.stack([-x / C ** 2, -x * t / C ** 2], 1)
        step = np.linalg.lstsq(J, r, rcond=None)[0]      # Gauss-Newton on dv = x / (c0 + c1 age)
        c0, c1 = c0 + step[0], c1 + step[1]
        if np.abs(step).max() < 1e-9:
            break
    return c0, c1, float(((dv - x / (c0 + c1 * t)) ** 2).sum()), int(full.sum())


def _yield_days(W, i, Ct, vmax):
    """the day's charge (dawn to the next dusk, at the night's capacity, plus the controller's daytime draw) on days
    that could not have filled: judged from the previous dusk volts, the night's draw in battery-save and the panel at
    1.6 times the lamp on the day's insolation, so the selection never reads the day's own two readings."""
    Vd, Vn = W["Vd_obs"][i], W["Vn_obs"][i]; G = W["G"][:T]; L = W["L"][i]
    a = A_AIS * (24 - HD[2:T]) / 12.0
    gain = (Vd[2:] - Vn[1:-1]) * Ct[2:] / VS + a
    reach = Vd[1:-1] - VS * (DIM * L + A_AIS) * HD[1:T - 1] / 12.0 / Ct[1:-1] + VS * (1.6 * L * G[2:] - a) / Ct[2:]
    m = (reach <= vmax) & (G[2:] > 0.3)
    return gain, G[2:], m


def s2_yield(W, i, Ct, vmax=12.72):
    gain, g, m = _yield_days(W, i, Ct, vmax)
    if m.sum() < 40:
        return np.nan
    return (gain[m] * g[m]).sum() / (g[m] ** 2).sum()


def s2_yield_median(W, i, Ct, vmax=12.72):
    """the yield as the median ratio of the day's charge to its exposure, on the same days as s2_yield."""
    gain, g, m = _yield_days(W, i, Ct, vmax)
    if m.sum() < 40:
        return np.nan
    return float(np.median(gain[m] / g[m]))


def s2_yield_outcome(W, i, Ct, cut=12.65):
    """a wrong approach: the yield fitted on days chosen by their own next dusk reading (under cut), which selects
    the days on the charge it is meant to measure; (yield, standard error)."""
    Vd, Vn = W["Vd_obs"][i], W["Vn_obs"][i]; G = W["G"][:T]
    a = A_AIS * (24 - HD[2:T]) / 12.0
    gain = (Vd[2:] - Vn[1:-1]) * Ct[2:] / VS + a; g = G[2:]
    m = (Vd[2:] < cut) & (g > 0.3)
    if m.sum() < 3:
        return np.nan, np.nan
    y = (gain[m] * g[m]).sum() / (g[m] ** 2).sum(); r = gain[m] - y * g[m]
    return float(y), math.sqrt((r @ r) / (m.sum() - 1) / (g[m] ** 2).sum())


def panel_rating(W):
    """the register's panel rating, W (the lantern's yield over 0.05, to the nearest 5 W)."""
    return np.round(W["Y"] / 0.05 / 5.0) * 5


def s2_yield_perw(W, P, vmax=12.72):
    """one yield per watt of panel rating for the fleet, least squares on every lantern's days that could not have
    filled; with the F test of that one figure against each lantern's own yield on the same days."""
    pw = panel_rating(W); num = den = 0.0; sse_r_parts = []; sse_u = 0.0; n = 0; k = 0
    for i in range(len(W["mk"])):
        gain, g, m = _yield_days(W, i, P["Crec"][i], vmax)
        if m.sum() < 40:
            continue
        x = pw[i] * g[m]; num += (gain[m] * x).sum(); den += (x * x).sum()
        yi = (gain[m] * g[m]).sum() / (g[m] ** 2).sum()
        sse_u += ((gain[m] - yi * g[m]) ** 2).sum(); n += int(m.sum()); k += 1
        sse_r_parts.append((gain[m], x))
    eta = num / den
    sse_r = sum(((gq - eta * xq) ** 2).sum() for gq, xq in sse_r_parts)
    F = ((sse_r - sse_u) / (k - 1)) / (sse_u / (n - k))
    return float(eta), float(F), k - 1, n - k


def s2_capacity_logfit(W, i, cut=(12.70, 12.32)):
    """a refused rebuild: capacity from a straight line in the log of the overnight drop on the full LIT nights
    (drops above zero only); returns the capacity over the record and its forward year, and the mean residual of the
    drops it predicts on its own fitting nights with that mean's standard error."""
    Vd, Vn = W["Vd_obs"][i], W["Vn_obs"][i]; L = W["L"][i]
    lit = ~fault_nights(W)[i] & (W["off"][i] <= 0)
    full = (Vd >= cut[0]) & (Vn >= cut[1]) & lit & ((Vd - Vn) > 0)
    x = VS * (L + A_AIS) * HD[:T] / 12.0; t = np.arange(T + FW) / 365.25
    b = np.linalg.lstsq(np.c_[np.ones(full.sum()), t[:T][full]], np.log((Vd - Vn)[full] / x[full]), rcond=None)[0]
    C = np.exp(-(b[0] + b[1] * t))
    f2 = (Vd >= cut[0]) & (Vn >= cut[1]) & lit
    r = (Vd - Vn)[f2] - x[f2] / C[:T][f2]
    return C[:T], C[T:], float(r.mean()), float(r.std(ddof=1) / math.sqrt(len(r)))


def s2_thresholds(W, i, Ct, step=0.01, vcut=12.75):
    """the battery-save and restore pair that best reproduces the overnight drops, the lantern replayed reading by
    reading on its own dusk volts, over the datasheet's adjustable range (a 0.02 V grid is the even pairs of the
    0.01 V grid)."""
    memo = W.setdefault("_thr", {})
    key = (int(i), float(vcut), hash(np.asarray(Ct, float).tobytes()))
    if key not in memo:
        memo[key] = _thr_sse(W, i, Ct, vcut)
    d, r, sse = memo[key]
    if step != 0.01:
        k = int(round(step * 100))
        ev = (np.round(d * 100) % k == 0) & (np.round(r * 100) % k == 0)
        d, r, sse = d[ev], r[ev], sse[ev]
    j = int(np.argmin(sse))
    return d[j], r[j], sse[j], sse


def _thr_sse(W, i, Ct, vcut, use=None):
    """the overnight drops' squared error for every pair on the grid; with use given, only those nights' drops count
    (the replay still runs through every night)."""
    Vd, Vn = W["Vd_obs"][i], W["Vn_obs"][i]; L = W["L"][i]; H = HD[:T]; step = 0.01
    use = np.ones(T, bool) if use is None else use
    rf = VS * (L + A_AIS) / (12 * Ct); rd = VS * (DIM * L + A_AIS) / (12 * Ct)
    gd, gr = np.meshgrid(np.round(np.arange(RANGE[0][0], RANGE[0][1] + 1e-6, step), 2),
                         np.round(np.arange(RANGE[1][0], RANGE[1][1] + 1e-6, step), 2), indexing="ij")
    ok = gr >= gd + HYST - 1e-9
    d = gd[ok]; r = gr[ok]
    st = np.zeros(len(d), int); sse = np.zeros(len(d))
    # a dusk at or over the top of the restore range: every pair restores and runs the night at full intensity
    hi = Vd >= RANGE[1][1]
    assert np.all((Vd[hi] - RANGE[0][1]) / rf[hi] >= H[hi])
    m = hi & (Vd < vcut) & use
    const = float((((Vd - Vn) - H * rf)[m] ** 2).sum())
    for t in np.where(~hi)[0]:
        if t > 0 and hi[t - 1]:
            st[:] = 0
        v = Vd[t]
        st = np.where(v >= r, 0, np.where(v < d, 1, st))
        fh = np.where(st == 0, np.minimum(H[t], np.maximum(0.0, v - d) / rf[t]), 0.0)
        dh = H[t] - fh
        if v < vcut and use[t]:
            sse += ((Vd[t] - Vn[t]) - (fh * rf[t] + dh * rd[t])) ** 2
        st = np.where(dh > 1e-9, 1, st)
    sse += const
    return d, r, sse


def s2_pooled_pair(W, P, step=0.01, vcut=12.75):
    """the calibrated route's S2: one battery-save and restore pair for the fleet, fitted on the overnight drops of
    every lantern that ran low at once (each at its own fitted capacity)."""
    tot = None
    for i in np.where(P["low"])[0]:
        _, _, _, sse = s2_thresholds(W, i, P["Crec"][i], step, vcut)
        tot = sse if tot is None else tot + sse
    gd, gr = np.meshgrid(np.round(np.arange(RANGE[0][0], RANGE[0][1] + 1e-6, step), 2),
                         np.round(np.arange(RANGE[1][0], RANGE[1][1] + 1e-6, step), 2), indexing="ij")
    ok = gr >= gd + HYST - 1e-9
    j = int(np.argmin(tot))
    return gd[ok][j], gr[ok][j]


def s2_fit(W, cut=(12.70, 12.32), vmax=12.72, step=0.01, form="exp", vcut=12.75):
    mk = W["mk"]; M = len(mk)
    P = dict(Cf=np.zeros((M, FW)), Crec=np.zeros((M, T)), Y=np.zeros(M), thd=np.full(M, FACT[0]),
             thr=np.full(M, FACT[1]), low=np.zeros(M, bool), b=np.zeros(M), sse_fade=np.zeros(M), nfull=np.zeros(M, int),
             sse_thr=np.full(M, np.nan))
    tt = np.arange(T + FW) / 365.25
    for i in range(M):
        if form == "lin":
            c0, c1, s, n = s2_fade_lin(W, i, cut)
            C = c0 + c1 * tt
        else:
            a, b, s, n = s2_fade(W, i, cut)
            C = np.exp(a + b * tt); P["b"][i] = b
        P["Crec"][i] = C[:T]; P["Cf"][i] = C[T:]; P["sse_fade"][i] = s; P["nfull"][i] = n
        y = s2_yield(W, i, P["Crec"][i], vmax)
        P["Y"][i] = 3.0 * W["L"][i] if np.isnan(y) else y
        P["low"][i] = W["Vn_obs"][i].min() < RANGE[0][1]      # dawn volts ever under the top of the battery-save range
        if P["low"][i]:
            d, r, s, _ = s2_thresholds(W, i, P["Crec"][i], step, vcut)
            P["thd"][i], P["thr"][i], P["sse_thr"][i] = d, r, s
    P["soc0"] = np.clip((W["Vn_obs"][:, T - 1] - V0) / VS, 0, 1)
    return P


def s2_seasons(W, P, thd=None, thr=None):
    """battery-save and dark hours per lantern in the forward year, replayed from the last state over each climate
    season of the station's record (rows: seasons 1965-66 .. 2026-27)."""
    d = P["thd"] if thd is None else thd; r = P["thr"] if thr is None else thr
    M = len(d); S = len(CLIMIDX)
    st0 = np.where(W["Vd_obs"][:, T - 1] >= r, 0, 1)
    tl = lambda v: np.tile(v, S)
    ds, os_, _, _ = battery_run(np.tile(P["Cf"], (S, 1)), tl(P["Y"]), tl(W["L"]), tl(d), tl(r),
                                np.repeat(W["Gall"][CLIMIDX], M, axis=0), HD[T:T + FW], tl(P["soc0"]), tl(st0), store=False)
    return (ds + os_).reshape(S, M)


def s2_truth(W):
    """the forward year's battery-save and dark hours per lantern at its true capacity, yield and pair, replayed over
    the station record's seasons (the authority's assessment standard)."""
    M = len(W["mk"]); S = len(CLIMIDX); tl = lambda v: np.tile(v, S)
    wt = np.tile(1.0 - fault_cover(W), (S, 1))            # an hour inside a fault is the fault's, counted once
    ds, os_, _, _ = battery_run(np.tile(W["Ct"][:, T:T + FW], (S, 1)), tl(W["Y"]), tl(W["L"]), tl(W["thd"]), tl(W["thr"]),
                                np.repeat(W["Gall"][CLIMIDX], M, axis=0), HD[T:T + FW], tl(W["soc_end"]), tl(W["st_end"]),
                                store=False, wt=wt)
    return (ds + os_).reshape(S, M).mean(0)


def s2_spread(W, P, H0):
    """each lantern's forward hours: the variance its fitted yield, capacity and battery-save pair carry (delta method
    on the yield's and the capacity's standard errors; the pair at either end of its 90 per cent interval on the
    overnight drops)."""
    M = len(W["mk"])
    Q = dict(P); Q["Y"] = P["Y"] * 1.01
    dY = (s2_seasons(W, Q).mean(0) - H0) / 0.01
    Q = dict(P); Q["Cf"] = P["Cf"] * 1.01
    dC = (s2_seasons(W, Q).mean(0) - H0) / 0.01
    sy = np.zeros(M); sc = np.zeros(M)
    dhi, rhi, dlo, rlo = P["thd"].copy(), P["thr"].copy(), P["thd"].copy(), P["thr"].copy()
    gd, gr = np.meshgrid(np.round(np.arange(RANGE[0][0], RANGE[0][1] + 1e-6, 0.01), 2),
                         np.round(np.arange(RANGE[1][0], RANGE[1][1] + 1e-6, 0.01), 2), indexing="ij")
    okm = gr >= gd + HYST - 1e-9; dd = gd[okm]; rr = gr[okm]
    for i in range(M):
        y = s2_yield(W, i, P["Crec"][i])
        if not np.isnan(y):
            sy[i] = yield_se(W, i, P["Crec"][i]) / y
        if P["low"][i]:
            a_, b_, _, _ = s2_fade(W, i, (12.70, 12.32))
            sc[i] = fade_se(W, i, (12.70, 12.32), a_, b_)
            _, _, smin, sse = s2_thresholds(W, i, P["Crec"][i], 0.01)
            nlow = int((W["Vd_obs"][i] < 12.75).sum())
            adm = nlow * np.log(sse / smin) <= 2.71
            lev = dd + 2.3 * rr
            jh = np.where(adm)[0][np.argmax(lev[adm])]; jl = np.where(adm)[0][np.argmin(lev[adm])]
            dhi[i], rhi[i], dlo[i], rlo[i] = dd[jh], rr[jh], dd[jl], rr[jl]
    Hh = s2_seasons(W, P, dhi, rhi).mean(0); Hl = s2_seasons(W, P, dlo, rlo).mean(0)
    var = (dY * sy) ** 2 + (dC * sc) ** 2 + ((Hh - Hl) / (2 * 1.645)) ** 2
    gm = W["ga"][W["mk"]]
    shift = np.zeros(M)
    for g in range(ND):
        m = gm == g
        sd = math.sqrt(var[m].sum())
        if sd > 0:
            shift[m] = 1.645 * var[m] / sd
    return shift, {"sy": sy, "sc": sc, "pair_hi": (dhi, rhi), "pair_lo": (dlo, rlo), "var": var}


def s2_record_dims(W, P, thd, thr):
    """the pair replayed on the recorded dusk volts: battery-save hours per lantern-year over the record."""
    Vd = W["Vd_obs"]; M = Vd.shape[0]; H = HD[:T]
    rf = VS * (W["L"] + A_AIS)[:, None] / (12 * P["Crec"])
    st = np.zeros(M, int); tot = np.zeros(M)
    for t in range(T):
        v = Vd[:, t]
        st = np.where(v >= thr, 0, np.where(v < thd, 1, st))
        fh = np.where(st == 0, np.minimum(H[t], np.maximum(0.0, v - thd) / rf[:, t]), 0.0)
        dh = H[t] - fh
        tot += dh
        st = np.where(dh > 1e-9, 1, st)
    return tot / YEARS * (FW / 365.25)


def s2_logged(W):
    """the dark hours the telemetry logged (low-voltage disconnects), per lantern-year."""
    return W["off"].sum(1) / YEARS * (FW / 365.25)


def s2_cutoff(W, c):
    """a filter in place of the replay: every night whose dawn volts fall below c counted in battery-save all night."""
    return (W["Vn_obs"] < c).astype(float) @ HD[:T] / YEARS * (FW / 365.25)


def s2_window(W, P, thd, thr):
    """battery-save hours per lantern in the year just ended, the pair replayed on the recorded dusk volts at the
    fitted capacity (the golden's reading of the record): on an LVD night the battery-save hours before the disconnect,
    on a FAULT night none (the fault's logged hours already hold every hour of that night's darkness)."""
    Vd = W["Vd_obs"]; M = Vd.shape[0]; H = HD[:T]; fn = fault_nights(W)
    rf = VS * (W["L"] + A_AIS)[:, None] / (12 * P["Crec"])
    st = np.zeros(M, int); tot = np.zeros(M)
    for t in range(T):
        v = Vd[:, t]
        st = np.where(v >= thr, 0, np.where(v < thd, 1, st))
        fh = np.where(st == 0, np.minimum(H[t], np.maximum(0.0, v - thd) / rf[:, t]), 0.0)
        dh = H[t] - fh
        if t >= T0:
            tot += np.where(fn[:, t], 0.0, np.maximum(dh - W["off"][:, t], 0.0))
        st = np.where(dh > 1e-9, 1, st)
    return tot


def mon_window_fixed(W):
    """the year just ended's logged hours on the monitored lights: lamp and controller faults and low-voltage
    disconnects (both in the telemetry), per aid."""
    ev = W["ev"]; out = np.zeros(W["NA"])
    for k, s, d, kind, r in ev[ev[:, 3] == 2]:
        a, b = max(s, T0), min(r, T)
        if b > a:
            out[k] += CUMH[b] - CUMH[a]
    out[W["mk"]] += (W["off"][:, T0:T] * ~fault_nights(W)[:, T0:T]).sum(1)
    return out


def s1_perdist_fit(W, x):
    """K5: a constant nightly report chance per district, no traffic link (the outage rate held at the golden's),
    fitted district by district."""
    S = segments(W)
    pd = np.zeros(ND)
    for g in range(ND):
        Sg = segments(W, dist=g)
        def f(u):
            th = list(x[:5]) + [0.0] * ND
            th[5 + g] = u
            return s1_nll(th, Sg, "perdist")
        lo, hi = -9.0, 3.0
        for _ in range(60):                           # golden-section search on the logit
            m1 = hi - 0.618 * (hi - lo); m2 = lo + 0.618 * (hi - lo)
            if f(m1) < f(m2):
                hi = m2
            else:
                lo = m1
        pd[g] = 0.5 * (lo + hi)
    return np.concatenate([np.asarray(x[:5]), pd])


# ================================================================== assembling the figures
def per_aid(W, v):
    out = np.zeros(W["NA"]); out[W["mk"]] = v
    return out


def district(W, hours_aid):
    ga = W["ga"]
    return np.array([100 * hours_aid[ga == g].sum() / ((ga == g).sum() * DEN) for g in range(ND)])


def short(W, unmon, mon_s2, mo, adj=True):
    """each district's expected unavailability in 2027-28 less its category target, percentage points (a lantern's
    battery-save hours on the year's darkness outside its expected fault hours, as monh in core)."""
    if adj:
        mon_s2 = mon_s2 * (1.0 - mo[W["mk"]] / DEN)
    return district(W, unmon + mo + per_aid(W, mon_s2)) - TARGET


def chi2_sf1(x):
    return math.erfc(math.sqrt(max(x, 0) / 2))


def drop_ratio_slice(W, P, thd, thr):
    """S2's falsification: the overnight drop over the full-intensity drop the fitted capacity gives, predicted by a
    pair replayed on the recorded dusk volts and observed, on nights whose dusk volts sit between 12.30 and 12.44
    with no dusk at 12.62 or over since the last dawn under 12.20; the spread of its mean across the two depots."""
    Vd, Vn = W["Vd_obs"], W["Vn_obs"]; H = HD[:T]; M = Vd.shape[0]
    rf = VS * (W["L"] + A_AIS)[:, None] / (12 * P["Crec"]); rd = VS * (DIM * W["L"] + A_AIS)[:, None] / (12 * P["Crec"])
    st = np.zeros(M, int); armed = np.zeros(M, bool)
    keys = sorted(set(W["dep"]))
    obs = {k: [] for k in keys}; pred = {k: [] for k in keys}
    for t in range(T):
        v = Vd[:, t]
        st = np.where(v >= thr, 0, np.where(v < thd, 1, st))
        fh = np.where(st == 0, np.minimum(H[t], np.maximum(0.0, v - thd) / rf[:, t]), 0.0)
        dh = H[t] - fh
        on = armed & (v >= 12.30) & (v <= 12.44) & P["low"]
        for i in np.where(on)[0]:
            full = rf[i, t] * H[t]
            obs[W["dep"][i]].append((Vd[i, t] - Vn[i, t]) / full)
            pred[W["dep"][i]].append((fh[i] * rf[i, t] + dh[i] * rd[i, t]) / full)
        st = np.where(dh > 1e-9, 1, st)
        armed = np.where(v >= 12.62, False, armed) | (Vn[:, t] < 12.20)
    use = [k for k in keys if len(obs[k]) >= 5]
    o = float(np.std([np.mean(obs[k]) for k in use])); p = float(np.std([np.mean(pred[k]) for k in use]))
    return o, p, sum(len(obs[k]) for k in use), len(use)


def hessian(f, x, h=None):
    x = np.asarray(x, float); n = len(x); h = np.full(n, 1e-3) if h is None else h
    H = np.zeros((n, n)); f0 = f(x)
    for i in range(n):
        for j in range(i, n):
            ei = np.eye(n)[i] * h[i]; ej = np.eye(n)[j] * h[j]
            if i == j:
                H[i, i] = (f(x + ei) - 2 * f0 + f(x - ei)) / h[i] ** 2
            else:
                H[i, j] = H[j, i] = (f(x + ei + ej) - f(x + ei - ej) - f(x - ei + ej) + f(x - ei - ej)) / (4 * h[i] * h[j])
    return H


def chi2_sf(x, k):
    """upper tail of chi-square with k degrees of freedom (series for even k, Wilson-Hilferty otherwise)."""
    if x <= 0:
        return 1.0
    if k % 2 == 0:
        return math.exp(-x / 2) * sum((x / 2) ** i / math.factorial(i) for i in range(k // 2))
    z = ((x / k) ** (1 / 3) - (1 - 2 / (9 * k))) / math.sqrt(2 / (9 * k))
    return 0.5 * math.erfc(z / math.sqrt(2))


def fade_se(W, i, cut, a, b, v=None):
    """the standard error of log capacity at the start of the forward year, from the fade fit's own residuals."""
    Vd, Vn = W["Vd_obs"][i], W["Vn_obs"][i]; L = W["L"][i]
    full = (Vd >= cut[0]) & (Vn >= cut[1])
    dv = (Vd - Vn)[full]; x = (VS * (L + A_AIS) * HD[:T] / 12.0)[full]; t = (np.arange(T) / 365.25)[full]
    pred = x * np.exp(-a - b * t); r = dv - pred
    J = np.stack([-pred, -pred * t], 1)
    cov = (r @ r) / (len(r) - 2) * np.linalg.inv(J.T @ J)
    v = np.array([1.0, T / 365.25]) if v is None else np.asarray(v, float)
    return math.sqrt(v @ cov @ v)


def yield_se(W, i, Ct, vmax=12.72):
    gain, g, m = _yield_days(W, i, Ct, vmax)
    y = (gain[m] * g[m]).sum() / (g[m] ** 2).sum()
    r = gain[m] - y * g[m]
    return math.sqrt((r @ r) / (m.sum() - 1) / (g[m] ** 2).sum())


def pair_ends(W, P):
    """each low lantern's battery-save pair at the two ends of its 90 per cent interval on the overnight drops: of the
    pairs the drops admit (2.71 on the likelihood ratio), the one that gives the most battery-save and the one that
    gives the least (as s2_spread)."""
    dhi, rhi, dlo, rlo = P["thd"].copy(), P["thr"].copy(), P["thd"].copy(), P["thr"].copy()
    gd, gr = np.meshgrid(np.round(np.arange(RANGE[0][0], RANGE[0][1] + 1e-6, 0.01), 2),
                         np.round(np.arange(RANGE[1][0], RANGE[1][1] + 1e-6, 0.01), 2), indexing="ij")
    okm = gr >= gd + HYST - 1e-9; dd = gd[okm]; rr = gr[okm]
    lev = dd + 2.3 * rr
    for i in np.where(P["low"])[0]:
        _, _, smin, sse = s2_thresholds(W, i, P["Crec"][i], 0.01)
        nlow = int((W["Vd_obs"][i] < 12.75).sum())
        adm = nlow * np.log(sse / smin) <= 2.71
        jh = np.where(adm)[0][np.argmax(lev[adm])]; jl = np.where(adm)[0][np.argmin(lev[adm])]
        dhi[i], rhi[i], dlo[i], rlo[i] = dd[jh], rr[jh], dd[jl], rr[jl]
    return (dhi, rhi), (dlo, rlo)


def core(seed=SEED, quick=False):
    t0 = time.time()
    W = world(seed)
    o = {"seed": seed, "W": W}
    ga, mon = W["ga"], W["mon"]
    LKG = lkg_of(W)
    mo = monout(W); mo_t = monout_truth(W)
    o["mo"] = mo
    # ---------------------------------------------------------------- S1
    fits = {}
    for model in ("golden", "catfac", "pooled_r", "no_season"):
        fits[model] = s1_fit(W, model)
    t21 = int((np.datetime64("2021-10-01") - REC0).astype(int)); t25 = int((np.datetime64("2025-10-01") - REC0).astype(int))
    fits["late"] = s1_fit(W, "golden", t21)
    fits["early"] = s1_fit(W, "golden", 0, None, t25)
    xg = fits["golden"][0]
    o["fits"] = fits
    starts = [fits["golden"]]
    if not quick:
        starts.append(s1_fit(W, "golden", 0, x0=[math.log(0.2 / 365), math.log(0.6 / 365), 0.0, -2.5, 0.5]))
    o["start_spread"] = [s1_forward(W, x).sum() for x, v in starts]
    o["start_nll"] = [v for x, v in starts]
    S_all = segments(W)
    Hs = hessian(lambda th: s1_nll(th, S_all), xg, np.array([0.02, 0.02, 0.02, 0.02, 0.05]))
    cov = np.linalg.inv(Hs)
    prof = []
    for k in range(5):
        for sgn in (-1, 1):
            xk = xg + sgn * 1.645 * cov[:, k] / math.sqrt(cov[k, k])
            prof.append((k, sgn, xk, 2 * (s1_nll(xk, S_all) - fits["golden"][1])))
    o["prof"] = [(k, sgn, lr) for k, sgn, xk, lr in prof]
    s1g = s1_forward(W, xg)
    s1t = s1_truth(W)
    conv = {m: s1_convention(W, LKG, m) for m in ("face", "lkg", "mid", "mixed", "finds")}
    prev = {y: s1_prevalence(W, LKG, y) for y in (2, 3, 4, 8)}
    xpd = s1_perdist_fit(W, xg)
    s1pd = s1_perdist_forward(W, xpd)
    prorata = {f: s1_convention(W, LKG, "prorata", f) for f in np.round(np.arange(0.05, 0.951, 0.05), 2)}
    adm1 = []
    lr = 2 * (fits["golden"][1] - fits["catfac"][1]); adm1.append(("outage rate with a Category 3 factor (freer)", lr, chi2_sf(lr, 1), chi2_sf(lr, 1) > 0.05 or True))
    lr = 2 * (fits["pooled_r"][1] - fits["golden"][1]); adm1.append(("one report chance for pilots and other traffic (pooled)", lr, chi2_sf(lr, 1), chi2_sf(lr, 1) > 0.05))
    lr = 2 * (fits["no_season"][1] - fits["golden"][1]); adm1.append(("no winter excess (pooled)", lr, chi2_sf(lr, 1), chi2_sf(lr, 1) > 0.05))
    phase, phase_c, phase_w = {}, {}, {}
    for sh in (-15, 15):
        xs, vs, fs, cs, ws = s1_phase_fit(W, sh, xg)
        lr = 2 * (vs - fits["golden"][1]); phase[sh] = fs; phase_c[sh] = cs; phase_w[sh] = ws
        adm1.append(("winter excess peaking 15 nights %s" % ("earlier" if sh < 0 else "later"), lr, chi2_sf(lr, 1), chi2_sf(lr, 1) > 0.05))
    for lab, key, tf, tt in (("fit on 2021-10 to 2027-09 only", "late", t21, T), ("fit on 2019-10 to 2025-09 only", "early", 0, t25)):
        Ssub = segments(W, tf, tt)
        lr = 2 * (s1_nll(xg, Ssub) - fits[key][1])
        adm1.append((lab, lr, chi2_sf(lr, 5), chi2_sf(lr, 5) > 0.05))
    worst = max(r[2] for r in o["prof"]); adm1.append(("each fitted rate at either end of its 90 per cent interval", worst, chi2_sf(worst, 1), chi2_sf(worst, 1) > 0.05))
    def year_t(g, k):
        a = W["Ng"][g, T - 365:T]; b = W["Ng"][g, T - 365 * (k + 1):T - 365 * k]
        return abs(a.mean() - b.mean()) / math.sqrt(a.var() / len(a) + b.var() / len(b))
    for months in (24, 36, 96):
        k = months // 12
        tmax = max(year_t(g, j) for g in range(ND) for j in range(1, k))
        adm1.append(("traffic from the last %d months" % months, tmax, None, tmax < 2.77))
    h6 = max(abs(W["Ng"][g, T - 183:T].mean() - W["Ng"][g, T - 365:T - 183].mean()) /
             math.sqrt(W["Ng"][g, T - 183:T].var() / 183 + W["Ng"][g, T - 365:T - 183].var() / 182) for g in range(ND))
    adm1.append(("traffic from the last 6 months", h6, None, h6 < 2.77))
    t3 = T - int(3 * 365.25)
    ev = W["ev"]; rep = ev[:, 3] == 1; wt = 0.0
    for g in range(ND):
        m = rep & (ga[ev[:, 0]] == g); w = ev[m, 4] - ev[m, 2] - 1; late = ev[m, 2] >= t3
        if late.sum() > 2 and (~late).sum() > 2:
            wt = max(wt, abs(w[late].mean() - w[~late].mean()) / math.sqrt(w[late].var() / late.sum() + w[~late].var() / (~late).sum() + 1e-9))
    adm1.append(("repair waits from the last 3 years", wt, None, wt < 2.77))
    fi = ev[:, 3] == 0; late = ev[:, 2] >= t3
    a1, n1 = (ev[fi & late, 4] == ev[fi & late, 2]).sum(), (fi & late).sum(); a0, n0 = (ev[fi & ~late, 4] == ev[fi & ~late, 2]).sum(), (fi & ~late).sum()
    pp = (a1 + a0) / (n1 + n0); zf = abs(a1 / n1 - a0 / n0) / math.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n0))
    adm1.append(("repaired-on-the-spot share from the last 3 years", zf, None, zf < 1.96))
    FE = "the chance per passage with a district factor (fitted within each district)"
    fits["distfe"] = s1_fit_distfe(W, xg)
    lr = 2 * (fits["golden"][1] - fits["distfe"][1]); adm1.append((FE, lr, chi2_sf(lr, ND - 1), chi2_sf(lr, ND - 1) > 0.05))
    o["adm1"] = adm1
    ok = {r[0]: r[3] for r in adm1}
    fitset = [("golden", xg)]; fitnames = ["the golden's joint fit"]
    if ok["outage rate with a Category 3 factor (freer)"]:
        fitset.append(("catfac", fits["catfac"][0])); fitnames.append("a Category 3 factor on the outage rate")
    if ok["fit on 2021-10 to 2027-09 only"]:
        fitset.append(("golden", fits["late"][0])); fitnames.append("the joint fit on 2021-10 to 2027-09 only")
    if ok["fit on 2019-10 to 2025-09 only"]:
        fitset.append(("golden", fits["early"][0])); fitnames.append("the joint fit on 2019-10 to 2025-09 only")
    if ok[FE]:
        fitset.append(("distfe", fits["distfe"][0])); fitnames.append(FE)
    if ok["each fitted rate at either end of its 90 per cent interval"]:
        fitset += [("golden", xk) for k, sgn, xk, lr in prof]
        fitnames += ["input %d at the %s end of its interval" % (k, "low" if sgn < 0 else "high") for k, sgn, xk, lr in prof]
    # each district's own forecast at either end of its 90 per cent interval: the fitted inputs moved together along
    # the direction that moves that district's unmonitored hours most (delta method on the fit's covariance)
    base = s1_forward(W, xg)
    J = np.zeros((ND, 5))
    for k in range(5):
        h = 0.02 * math.sqrt(cov[k, k])
        xk = xg.copy(); xk[k] += h
        fk = s1_forward(W, xk)
        J[:, k] = [(fk[(ga == g) & ~mon].sum() - base[(ga == g) & ~mon].sum()) / h for g in range(ND)]
    fends = []
    for g in range(ND):
        v = float(J[g] @ cov @ J[g])
        if v <= 0:
            continue
        dvec = cov @ J[g] / math.sqrt(v)
        for sgn in (-1, 1):
            fends.append(xg + sgn * 1.645 * dvec)
    o["fend_lr"] = max(2 * (s1_nll(xk, S_all) - fits["golden"][1]) for xk in fends)
    fitset += [("golden", xk) for xk in fends]
    fitnames += ["a district's forecast at an end of its interval"] * len(fends)
    o["fitnames"] = fitnames
    months_ok = [12] + [m for m in (24, 36, 96) if ok["traffic from the last %d months" % m]] + ([6] if ok["traffic from the last 6 months"] else [])
    waits_ok = [0] + ([t3] if ok["repair waits from the last 3 years"] else [])
    pfix_ok = [0] + ([t3] if ok["repaired-on-the-spot share from the last 3 years"] else [])
    fitlab = ["golden"] + (["catfac"] if len(fitset) > 1 and fitset[1][0] == "catfac" else [])
    s1fam, s1lab = [], []
    for j, (model, x) in enumerate(fitset):
        for mth in months_ok:
            for wf in waits_ok:
                for pf in pfix_ok:
                    s1fam.append(s1_forward(W, x, model, mth, wf, pf)); s1lab.append((j, model, mth, wf > 0, pf > 0))
    nph = 0
    for sh, fs in phase.items():
        if ok["winter excess peaking 15 nights %s" % ("earlier" if sh < 0 else "later")]:
            s1fam.append(fs); s1lab.append((len(fitset) + nph, "phase %+d" % sh, 12, False, False)); nph += 1
    o["s1fam"], o["s1lab"] = s1fam, s1lab
    o["s1fam_n"] = (len(fitset), months_ok, len(waits_ok), len(pfix_ok), len(s1fam))
    # ---------------------------------------------------------------- S2
    P = s2_fit(W)
    sea = s2_seasons(W, P); s2g = sea.mean(0)
    s2t = s2_truth(W)
    shift2, o['s2unc'] = s2_spread(W, P, s2g)
    M = len(W["mk"])
    s2fac = s2_seasons(W, P, np.full(M, FACT[0]), np.full(M, FACT[1])).mean(0)
    s2top = s2_seasons(W, P, np.full(M, RANGE[0][1]), np.full(M, RANGE[1][1])).mean(0)
    s2zero = s2_logged(W)
    s2rec = s2_record_dims(W, P, P["thd"], P["thr"])
    s2cut = {c: s2_cutoff(W, c) + s2_logged(W) for c in np.round(np.arange(11.90, 12.401, 0.05), 2)}
    adm2 = []
    low = P["low"]
    adm2.append(("climate seasons other than the station's full record", None, None, False))   # the standard names 1965-66 to 2026-27
    adm2.append(("each district's battery-save hours at either end of its 90 per cent interval", 2.71, 0.10, True))
    cfg = {}
    for cut in ((12.70, 12.32), (12.75, 12.40)):
        for form in ("exp", "lin"):
            cfg[(cut, form)] = P if (cut, form) == ((12.70, 12.32), "exp") else s2_fit(W, cut=cut, form=form)
    Pstrict = cfg[((12.75, 12.40), "exp")]; Plin = cfg[((12.70, 12.32), "lin")]
    zc = 0.0
    for i in np.where(low)[0]:
        a1_, b1_, _, _ = s2_fade(W, i, (12.70, 12.32)); a2_, b2_, _, _ = s2_fade(W, i, (12.75, 12.40))
        d_ = (a2_ + b2_ * T / 365.25) - (a1_ + b1_ * T / 365.25)
        zc = max(zc, abs(d_) / fade_se(W, i, (12.75, 12.40), a2_, b2_))
    adm2.append(("full nights cut at 12.75 and 12.40 V", zc, None, zc < 1.96))
    llr = np.abs(P["nfull"][low] * np.log(Plin["sse_fade"][low] / P["sse_fade"][low])).max()
    adm2.append(("capacity falling in a straight line", llr, None, llr < 3.84))
    zr = 0.0
    for i in np.where(low)[0]:
        a_, b_, _, _ = s2_fade(W, i, (12.70, 12.32))
        h_ = (T / 2) / 365.25        # the record's middle to the forward year's start
        zr = max(zr, abs(b_) * h_ / fade_se(W, i, (12.70, 12.32), a_, b_, [0.0, h_]))
    adm2.append(("the record's own level of battery-save hours carried forward", zr, None, zr < 1.96))
    zy = 0.0
    for i in np.where(low)[0]:
        y2 = s2_yield(W, i, P["Crec"][i], 12.65)
        zy = max(zy, abs(y2 - P["Y"][i]) / yield_se(W, i, P["Crec"][i], 12.65))
    adm2.append(("yield from days that could not have passed 12.65 V", zy, None, zy < 1.96))
    worst = 0.0; best02 = {}
    for i in np.where(low)[0]:
        _, _, s01, sse = s2_thresholds(W, i, P["Crec"][i], 0.01)
        gd, gr = np.meshgrid(np.round(np.arange(RANGE[0][0], RANGE[0][1] + 1e-6, 0.01), 2), np.round(np.arange(RANGE[1][0], RANGE[1][1] + 1e-6, 0.01), 2), indexing="ij")
        okm = gr >= gd + HYST - 1e-9; dd = gd[okm]; rr = gr[okm]
        ev2 = (np.round(dd * 100) % 2 == 0) & (np.round(rr * 100) % 2 == 0)
        nlow = int((W["Vd_obs"][i] < 12.75).sum())
        worst = max(worst, nlow * math.log(sse[ev2].min() / s01))
    adm2.append(("battery-save pair on a 0.02 V grid", worst, None, worst < 5.99))
    # the judge's pass 1 rivals. (a) the pair fitted on LIT nights only (FAULT and LVD nights out, where the drop model
    # has no disconnect term), at the golden's dusk cut and at 12.70 V: admitted when the golden's own pair sits inside
    # the LIT-only fit's 95 per cent region (2 df) on every low lantern
    fn = fault_nights(W); lvdn = W["off"] > 0; rx = {}
    Plit = {}
    for vc in (12.75, 12.70):
        Q = dict(P); Q["thd"] = P["thd"].copy(); Q["thr"] = P["thr"].copy(); wl = 0.0
        for i in np.where(low)[0]:
            use = ~fn[i] & ~lvdn[i]
            d_, r_, sse_ = _thr_sse(W, i, P["Crec"][i], vc, use)
            j = int(np.argmin(sse_)); Q["thd"][i], Q["thr"][i] = d_[j], r_[j]
            jg = int(np.where((np.abs(d_ - P["thd"][i]) < 1e-6) & (np.abs(r_ - P["thr"][i]) < 1e-6))[0][0])
            wl = max(wl, int(((W["Vd_obs"][i] < vc) & use).sum()) * math.log(sse_[jg] / sse_[j]))
        Plit[vc] = Q
        rx["lit pairs changed %.2f" % vc] = int(((Q["thd"] != P["thd"]) | (Q["thr"] != P["thr"])).sum())
        adm2.append(("battery-save pair fitted on LIT nights only, dusk under %.2f V" % vc, wl, None, wl < 5.99))
    # (b) the yield as the median ratio of the day's charge to its exposure on the same days: admitted unless the
    # fleet's mean ratio of the two yields departs from one (a t test across lanterns)
    Ymed = np.array([s2_yield_median(W, i, P["Crec"][i]) for i in range(M)])
    okm_ = ~np.isnan(Ymed); rr_ = Ymed[okm_] / P["Y"][okm_]
    zm = abs(rr_.mean() - 1) / (rr_.std(ddof=1) / math.sqrt(okm_.sum()))
    Ymed = np.where(okm_, Ymed, P["Y"])
    rx["median ratio"] = (float(np.median(rr_)), float(np.percentile(rr_, 5)), float(np.percentile(rr_, 95)), float(rr_.mean()))
    adm2.append(("yield as the median ratio of the day's charge to its exposure", zm, None, zm < 1.96))
    # (c) one yield per watt of panel rating for the fleet: refused when the F test of the one figure against each
    # lantern's own yield on the same days refuses it at 5 per cent
    eta, Fw, df1, df2 = s2_yield_perw(W, P)
    pF = chi2_sf(Fw * df1, df1)
    rx["per W"] = (eta, Fw, df1, df2, pF)
    adm2.append(("one yield per watt of panel rating for the fleet", Fw, pF, pF > 0.05))
    # (d) a wrong approach: the yield on days chosen by their own next dusk under 12.65 V (selected on the outcome),
    # refused by the median ratio's test: the fleet's mean ratio to the golden's yield departs from one
    yo = [s2_yield_outcome(W, i, P["Crec"][i]) for i in range(M)]
    Yout = np.array([y for y, e in yo])
    ro_ = Yout[~np.isnan(Yout)] / P["Y"][~np.isnan(Yout)]
    zo = abs(ro_.mean() - 1) / (ro_.std(ddof=1) / math.sqrt(len(ro_)))
    rx["outcome"] = (float(np.median(ro_)), float(np.percentile(ro_, 5)), float(ro_.min()), float(ro_.mean()), len(ro_))
    Yout = np.where(np.isnan(Yout), P["Y"], Yout)
    adm2.append(("yield on days chosen by their own next dusk under 12.65 V", zo, None, zo < 1.96))
    # (e) the capacity from a straight line in the log of the drop (the judge's replay): refused when the drops it
    # predicts on its own full nights miss the drops observed (the worst low lantern's mean residual, in its errors)
    Clog_rec = np.zeros_like(P["Crec"]); Clog_f = np.zeros_like(P["Cf"]); zl = 0.0; resid = []
    for i in range(M):
        Clog_rec[i], Clog_f[i], mr, se = s2_capacity_logfit(W, i)
        resid.append(mr)
        if low[i]:
            zl = max(zl, abs(mr) / se)
    rx["logcap"] = (float(np.median(Clog_rec[:, -1] / P["Crec"][:, -1])), float(np.median(resid)))
    adm2.append(("capacity from a straight line in the log of the overnight drop", zl, None, zl < 1.96))
    # (f) the judge's pass 2 rival: a lantern the record never took under the top of the battery-save range shows no
    # pair of its own; the golden gives it the maker's setting, the rival its own depot's median fitted pair. No
    # reading of the record can refuse either (those lanterns never crossed), so the rival is admitted and banded.
    Pdm = dict(P); Pdm["thd"] = P["thd"].copy(); Pdm["thr"] = P["thr"].copy()
    for dp in sorted(set(W["dep"])):
        ml = low & (W["dep"] == dp); mu = ~low & (W["dep"] == dp)
        if ml.any():
            Pdm["thd"][mu] = np.median(P["thd"][ml]); Pdm["thr"][mu] = np.median(P["thr"][ml])
    rx["depot median for the unseen"] = int((~low).sum())
    adm2.append(("lanterns never under 12.30 V at their depot's median fitted pair", None, None, True))
    o["rx"] = rx
    o["adm2"] = adm2
    ok2 = {r[0]: r[3] for r in adm2}
    o["adm1"], o["adm2"] = adm1, adm2
    cuts = [(12.70, 12.32)] + ([(12.75, 12.40)] if ok2["full nights cut at 12.75 and 12.40 V"] else [])
    forms = ["exp"] + (["lin"] if ok2["capacity falling in a straight line"] else [])
    vmaxs = [12.72] + ([12.65] if ok2["yield from days that could not have passed 12.65 V"] else [])
    steps = [0.01] + ([0.02] if ok2["battery-save pair on a 0.02 V grid"] else [])
    ends = [0, -1, 1]
    s2fam, s2lab = [], []
    cfgP = {}
    for cut in cuts:
        for form in forms:
            base = cfg[(cut, form)]
            for vmax in vmaxs:
                for step in steps:
                    if vmax == 12.72 and step == 0.01:
                        Pq = base
                    else:
                        Pq = dict(base); Pq["Y"] = base["Y"].copy(); Pq["thd"] = base["thd"].copy(); Pq["thr"] = base["thr"].copy()
                        if vmax != 12.72:
                            for i in range(M):
                                y = s2_yield(W, i, base["Crec"][i], vmax)
                                Pq["Y"][i] = 3.0 * W["L"][i] if np.isnan(y) else y
                        if step != 0.01:
                            for i in np.where(base["low"])[0]:
                                d, r, _, _ = s2_thresholds(W, i, base["Crec"][i], step)
                                Pq["thd"][i], Pq["thr"][i] = d, r
                    cfgP[(cut, form, vmax, step)] = Pq
                    hq = s2_seasons(W, Pq).mean(0)
                    for e in ends:
                        s2fam.append(np.maximum(hq + e * shift2, 0.0)); s2lab.append((cut, form, vmax, step, e))
    # the judge's admitted rivals on the base configuration, each at the fit and at either end of its interval
    s2x = []
    for vc in (12.75, 12.70):
        if ok2["battery-save pair fitted on LIT nights only, dusk under %.2f V" % vc]:
            s2x.append(("pair fitted on LIT nights only, dusk under %.2f V" % vc, Plit[vc]))
    if ok2["yield as the median ratio of the day's charge to its exposure"]:
        Pm = dict(P); Pm["Y"] = Ymed; s2x.append(("yield as the median ratio of charge to exposure", Pm))
    if ok2["one yield per watt of panel rating for the fleet"]:
        Pw = dict(P); Pw["Y"] = eta * panel_rating(W); s2x.append(("one yield per watt of panel rating", Pw))
    if ok2["lanterns never under 12.30 V at their depot's median fitted pair"]:
        s2x.append(("lanterns never under 12.30 V at their depot's median pair", Pdm))
    for lab_, Pq in s2x:
        hq = s2_seasons(W, Pq).mean(0)
        for e in ends:
            s2fam.append(np.maximum(hq + e * shift2, 0.0)); s2lab.append("%s, %s" % (lab_, {0: "fitted", -1: "low end", 1: "high end"}[e]))
    o["s2x"] = [l for l, _ in s2x]
    o["s2fam"], o["s2lab"] = s2fam, s2lab
    o["s2fam_n"] = (len(cuts), len(forms), len(vmaxs), len(steps), len(ends), len(s2fam))
    # ---------------------------------------------------------------- the three steps' figures on every route
    # R1: hours of darkness per unmonitored outage beginning in 2027-28 (by district), and the hours the unmonitored
    # lights were dark in the year just ended. R2: the monitored lights' unavailable hours in 2027-28 and in the year
    # just ended. R3: the outages the unmonitored lights will have in 2027-28 (by district), and the outage rate of a
    # beacon and of a buoy per lit year. The district figures (percentage points over target) are the Combine.
    dsum = lambda v, sel: np.array([v[(ga == g) & sel].sum() for g in range(ND)])
    um_ = ~mon
    T0w = CUMH[T] - CUMH[T0]
    # R3 and R1 on the golden's fit and on every admitted refit (the count and the year just ended do not depend on
    # the traffic window, the repair waits or the spot-repair share)
    cnt_fit = [dsum(s1_count(W, x, model), um_) for model, x in fitset]
    win_fit = [dsum(s1_window(W, x, model, LKG), um_) for model, x in fitset]
    for sh in phase:
        if ok["winter excess peaking 15 nights %s" % ("earlier" if sh < 0 else "later")]:
            cnt_fit.append(dsum(phase_c[sh], um_)); win_fit.append(dsum(phase_w[sh], um_))
    o["cnt_fit"], o["win_fit"] = cnt_fit, win_fit
    rates_fit = []
    for model, x in fitset:
        rates_fit.append(np.array([math.exp(x[1]), math.exp(x[0])]) * 365.25)
    # the fault log counted straight (outages over lit or all light-nights, the whole record or the last three years)
    simple = {}
    for lab, tf, lit in (("simple, lit nights, whole record", 0, True), ("simple, all nights, whole record", 0, False),
                         ("simple, lit nights, last 3 years", t3, True), ("simple, all nights, last 3 years", t3, False)):
        xs_ = simple_rates(W, tf, lit)
        simple[lab] = xs_
        cnt_fit.append(dsum(s1_count(W, xs_), um_)); rates_fit.append(np.array([math.exp(xs_[1]), math.exp(xs_[0])]) * 365.25)
    o["simple"] = simple
    # what a run files for R3 by reading the fault log's own counts: last year's logged outages, and the record's
    # logged outages a year
    evu = W["ev"][W["ev"][:, 3] < 2]
    o["r3_wrong"] = {"last year's logged outages": np.array([((ga[evu[:, 0]] == g) & (evu[:, 2] >= T0)).sum() for g in range(ND)], float),
                     "the record's logged outages a year": np.array([(ga[evu[:, 0]] == g).sum() for g in range(ND)], float) / YEARS * (FW / 365.25)}
    # the count on the nights a light is lit (an outage cannot begin on a light already dark): each light's
    # expected outages less its expected dark share of the year's hours of darkness
    cnt_fit.append(dsum(s1_count(W, xg) * (1 - s1g / DEN), um_))
    cnt_g = cnt_fit[0]; cnt_t = dsum(W["lamt"][:, T:T + FW].sum(1), um_)
    o["cnt_noplan"] = dsum(s1_count(W, xg, plan=False), um_)
    mdt_fam = np.array([dsum(v, um_) / cnt_fit[lab[0]] for v, lab in zip(s1fam, s1lab)])
    R = {}

    def put(key, mdt, win, mon_f, mon_w, cnt=None, rates=None):
        R[key] = {"mdt": np.asarray(mdt, float), "win": np.asarray(win, float), "mon": np.asarray(mon_f, float),
                  "monw": np.asarray(mon_w, float), "cnt": cnt_g if cnt is None else cnt,
                  "rates": rates_fit[0] if rates is None else rates}
    monfix = mon_window_fixed(W)
    # an hour of darkness is unavailable once (MS-04 3.1): the expected fault hours already hold every hour of the
    # nights a fault is open, so a lantern's battery-save and disconnect hours are taken on the rest of the year's
    # darkness only (scaled by one less its expected fault share of the year's hours of darkness); the truth's own
    # forward hours carry the exact night-by-night overlap (s2_truth), so it is not scaled again
    monh = lambda v2, m=mo, adj=True: dsum(m + per_aid(W, v2 * (1.0 - m[W["mk"]] / DEN) if adj else v2), mon)
    monw = lambda v2: dsum(monfix + per_aid(W, v2), mon)
    cvw = {m: dsum(s1_window_conv(W, LKG, m), um_) for m in ("face", "lkg", "mid", "mixed", "finds")}
    cvm = {m: s1_mdt_conv(W, LKG, m) for m in ("face", "lkg", "mid", "mixed", "finds")}
    prevp = {y: s1_prev_parts(W, y) for y in (2, 3, 4, 8)}
    nun = np.array([((ga == g) & um_).sum() for g in range(ND)])
    prev_m = {y: cvm["face"] + prevp[y][0] * DEN / FW for y in prevp}
    prev_w = {y: cvw["face"] + prevp[y][1] * prevp[y][0] * nun * T0w for y in prevp}
    mdt_g = dsum(s1g, um_) / cnt_g
    win_g = win_fit[0]
    win_t = dsum(s1_window_oracle(W), um_)
    o["win_realized"] = dsum(s1_window_realized(W), um_)
    s2w_g = s2_window(W, P, P["thd"], P["thr"])
    M = len(W["mk"])
    pw = lambda d_, r_: monw(s2_window(W, P, np.full(M, d_), np.full(M, r_)))
    mon_g, monw_g = monh(s2g), monw(s2w_g)
    zero_f, zero_w = monh(s2zero), dsum(monfix, mon)
    put("truth", dsum(s1t, um_) / cnt_t, win_t, monh(s2t, mo_t, False),
        dsum(monfix + per_aid(W, (W["dim"][:, T0:T] * ~fault_nights(W)[:, T0:T]).sum(1)), mon),
        cnt_t, np.array(LAM))
    put("golden", mdt_g, win_g, mon_g, monw_g)
    put("S1", cvm["face"], cvw["face"], mon_g, monw_g)
    put("S2", mdt_g, win_g, zero_f, zero_w)
    put("S1+S2", cvm["face"], cvw["face"], zero_f, zero_w)
    put("rigorous", cvm["mixed"], cvw["mixed"], monh(s2fac), pw(*FACT))
    put("generous", cvm["lkg"], cvw["lkg"], monh(s2top), pw(RANGE[0][1], RANGE[1][1]))
    pd_, pr_ = s2_pooled_pair(W, P)
    o["pooled_pair"] = (pd_, pr_)
    s2pool = s2_seasons(W, P, np.full(M, pd_), np.full(M, pr_)).mean(0)
    put("calibrated", prev_m[3], prev_w[3], monh(s2pool), pw(pd_, pr_))
    put("hedge", cvm["face"], cvw["face"], zero_f, zero_w)
    cutw = lambda c: dsum(monfix + per_aid(W, (W["Vn_obs"][:, T0:T] < c).astype(float) @ HD[T0:T]), mon)
    put("cutoff", cvm["finds"], cvw["finds"], monh(s2cut[12.10]), cutw(12.10))
    put("one_fact_S1", cvm["mid"], cvw["mid"], mon_g, monw_g)
    put("one_fact_S2", mdt_g, win_g, monh(s2fac), pw(*FACT))
    put("over_S1", cvm["lkg"], cvw["lkg"], mon_g, monw_g)
    put("over_S2", mdt_g, win_g, monh(s2top), pw(RANGE[0][1], RANGE[1][1]))
    xpd_c = dsum(s1_count(W, xpd), um_)
    put("k5", dsum(s1pd, um_) / xpd_c, dsum(s1_window(W, xpd, "perdist", LKG), um_), monh(s2rec), monw_g)
    s1rm = s1_forward_recmean(W, xg)
    hw = {"S1 won, S2 at the maker's setting": (mdt_g, win_g, monh(s2fac), pw(*FACT)),
          "S1 won, S2 as one fitted pair for the fleet": (mdt_g, win_g, monh(s2pool), pw(pd_, pr_)),
          "S2 won, S1 dated half way": (cvm["mid"], cvw["mid"], mon_g, monw_g),
          "S2 won, S1 by prevalence over incidence": (prev_m[3], prev_w[3], mon_g, monw_g),
          "S2 won, S1 as a constant report chance per district": (R["k5"]["mdt"], R["k5"]["win"], mon_g, monw_g),
          "S2 won, S1 on the record's mean traffic": (dsum(s1rm, um_) / cnt_g, win_g, mon_g, monw_g),
          "S1 won, S2 pair right and the record's level carried forward": (mdt_g, win_g, monh(s2rec), monw_g)}
    for k, v in hw.items():
        put("hw:" + k, *v)
    o["hw_keys"] = list(hw)
    # the run routes' further settings (every share, strength, cut or single pair a run could choose), each with the
    # route's own handling of the other stump
    famr = {}
    for y in (2, 4, 8):
        famr["calibrated:prevalence over the last %d years" % y] = (prev_m[y], prev_w[y], monh(s2pool), pw(pd_, pr_))
    for h in np.round(np.arange(0.1, 0.91, 0.1), 1):
        famr["hedge:%d per cent of the full correction" % round(100 * h)] = (
            cvm["face"] + h * (cvm["lkg"] - cvm["face"]), cvw["face"] + h * (cvw["lkg"] - cvw["face"]),
            zero_f + h * (monh(s2top) - zero_f), zero_w + h * (pw(RANGE[0][1], RANGE[1][1]) - zero_w))
    for c, v in s2cut.items():
        famr["cutoff:dawn volts under %.2f" % c] = (cvm["finds"], cvw["finds"], monh(v), cutw(c))
    for f in np.round(np.arange(0.05, 0.951, 0.05), 2):
        famr["generous:S1 a share %.2f of the interval" % f] = (s1_mdt_conv(W, LKG, "prorata", f),
                                                               dsum(s1_window_conv(W, LKG, "prorata", f), um_),
                                                               monh(s2top), pw(RANGE[0][1], RANGE[1][1]))
    o["upair"] = {}
    for dd in np.round(np.arange(RANGE[0][0], RANGE[0][1] + 1e-6, 0.10), 2):
        for rr in np.round(np.arange(RANGE[1][0], RANGE[1][1] + 1e-6, 0.10), 2):
            if rr >= dd + HYST - 1e-9:
                v = s2_seasons(W, P, np.full(M, dd), np.full(M, rr)).mean(0)
                o["upair"][(dd, rr)] = v
                famr["cutoff:one pair for every lantern, %.2f and %.2f V" % (dd, rr)] = (cvm["finds"], cvw["finds"], monh(v), pw(dd, rr))
    famr["hedge:K5 constant report chance and the record's level"] = (R["k5"]["mdt"], R["k5"]["win"], R["k5"]["mon"], R["k5"]["monw"])
    for k, v in famr.items():
        put(k, *v)
    o["famr_keys"] = list(famr)
    # K4's single strengths: one stump's free setting with the other stump golden
    k4 = {}
    for f in np.round(np.arange(0.05, 0.951, 0.05), 2):
        k4["S1 placed a share %.2f of the interval back" % f] = (famr["generous:S1 a share %.2f of the interval" % f][0], mon_g)
    for h in np.round(np.arange(0.1, 0.91, 0.1), 1):
        k4["both corrections at %d per cent" % round(100 * h)] = (famr["hedge:%d per cent of the full correction" % round(100 * h)][0],
                                                                famr["hedge:%d per cent of the full correction" % round(100 * h)][2])
    for (dd, rr), v in o["upair"].items():
        k4["one pair for every lantern, %.2f and %.2f V" % (dd, rr)] = (mdt_g, monh(v))
    o["k4"] = k4
    # the variant batteries of the step figures
    S2cfg = []
    for cut in cuts:
        for form in forms:
            for vmax in vmaxs:
                for step in steps:
                    S2cfg.append(cfgP[(cut, form, vmax, step)])
    monw_fam = []
    for Pq in S2cfg:
        hi_, lo_ = pair_ends(W, Pq)
        for d_, r_ in ((Pq["thd"], Pq["thr"]), hi_, lo_):
            monw_fam.append(monw(s2_window(W, Pq, d_, r_)))
    monw_x = []
    for vc in (12.75, 12.70):
        if ok2["battery-save pair fitted on LIT nights only, dusk under %.2f V" % vc]:
            monw_fam.append(monw(s2_window(W, P, Plit[vc]["thd"], Plit[vc]["thr"])))
            monw_x.append("pair fitted on LIT nights only, dusk under %.2f V" % vc)
    if ok2["lanterns never under 12.30 V at their depot's median fitted pair"]:
        monw_fam.append(monw(s2_window(W, P, Pdm["thd"], Pdm["thr"])))
        monw_x.append("lanterns never under 12.30 V at their depot's median pair")
    # the refused rivals' figures, kept for the note's fork table
    Pl = dict(P); Pl["Crec"] = Clog_rec; Pl["Cf"] = Clog_f
    o["rx_fig"] = {"log capacity, year just ended": monw(s2_window(W, Pl, P["thd"], P["thr"])),
                   "log capacity, 2027-28": monh(s2_seasons(W, Pl).mean(0)),
                   "outcome-selected yield, 2027-28": monh(s2_seasons(W, dict(P, Y=Yout)).mean(0)),
                   "one yield per watt, 2027-28": monh(s2_seasons(W, dict(P, Y=eta * panel_rating(W))).mean(0)),
                   "median-ratio yield, 2027-28": monh(s2_seasons(W, dict(P, Y=Ymed)).mean(0)),
                   "LIT-only pair 12.70, year just ended": monw(s2_window(W, P, Plit[12.70]["thd"], Plit[12.70]["thr"])),
                   "LIT-only pair 12.70, 2027-28": monh(s2_seasons(W, P, Plit[12.70]["thd"], Plit[12.70]["thr"]).mean(0)),
                   "depot median for the unseen, year just ended": monw(s2_window(W, P, Pdm["thd"], Pdm["thr"])),
                   "depot median for the unseen, 2027-28": monh(s2_seasons(W, Pdm).mean(0))}
    o["fam_lab"] = {"cnt": o["fitnames"] + ["phase %+d" % sh for sh in phase if ok["winter excess peaking 15 nights %s" % ("earlier" if sh < 0 else "later")]] + list(simple) + ["the count on the nights a light is lit"],
                    "rates": o["fitnames"] + list(simple), "win": list(o["fitnames"]),
                    "mdt": ["%s, traffic %d months%s%s" % (o["fitnames"][lab[0]] if lab[0] < len(o["fitnames"]) else lab[1], lab[2],
                                                           ", waits from 3 years" if lab[3] else "", ", spot share from 3 years" if lab[4] else "") for lab in s1lab],
                    "mon": [l if isinstance(l, str) else "cut %s, %s, yield ceiling %.2f, step %.2f, %s" % (l[0], l[1], l[2], l[3], {0: "fitted", -1: "low end", 1: "high end"}[l[4]]) for l in s2lab],
                    "monw": ["cut %s, %s, yield ceiling %.2f, step %.2f, %s" % (c[0], c[1], c[2], c[3], e) for c in [(cut, form, vmax, step) for cut in cuts for form in forms for vmax in vmaxs for step in steps] for e in ("fitted pair", "pair at the high end", "pair at the low end")] + monw_x}
    o["fam"] = {"mdt": mdt_fam, "win": np.array(win_fit), "mon": np.array([monh(v) for v in s2fam]),
                "monw": np.array(monw_fam), "cnt": np.array(cnt_fit), "rates": np.array(rates_fit)}
    # step 3's district counts are the two rates carried through each district's lit exposure, so their bands hold
    # the counts the golden's exposure gives at the corners of the rates' own bands (both rates at the low end of
    # their bands, both at the high end; a count rises with either rate, so every rate pair inside the rates' bands
    # gives counts inside the counts' bands, and a run that lands the rates is not failed on the counts)
    rfam = np.vstack([o["fam"]["rates"], np.asarray(rates_fit[0])[None, :]])
    rlo, rhi = rfam.min(0), rfam.max(0); rw = rhi - rlo
    rlo, rhi = rlo - corelib.BAND_ROOM * rw, rhi + corelib.BAND_ROOM * rw
    o["cnt_corners"] = np.array([dsum(s1_count(W, np.array([math.log(rb[1] / 365.25), math.log(rb[0] / 365.25)] + list(xg[2:5]))), um_)
                                 for rb in (rlo, rhi)])
    o["rate_band"] = (rlo, rhi)
    o["R"] = R
    aids = np.array([(ga == g).sum() for g in range(ND)])
    o["aids"] = aids
    o["combine"] = lambda r: 100 * (r["cnt"] * r["mdt"] + r["mon"]) / (aids * DEN) - TARGET
    F = {k: o["combine"](v) for k, v in R.items()}
    F["truth"] = short(W, s1t, s2t, mo_t, False)
    o["F"] = F
    xfe = fits["distfe"][0]; cfe = dsum(s1_count(W, xfe, "distfe"), um_)
    o["fe"] = {"x": xfe, "cnt": cfe, "mdt": dsum(s1_forward(W, xfe, "distfe"), um_) / cfe,
               "win": dsum(s1_window(W, xfe, "distfe", LKG), um_)}
    o["fe"]["F"] = o["combine"](dict(R["golden"], mdt=o["fe"]["mdt"], cnt=cfe))
    # the judge's call-mover on step 1 (one report chance for pilot and general passages alike) and the refused step 2
    # rivals' calls, each with the other steps golden (the note's wrong approaches)
    xpo = fits["pooled_r"][0]; cpo = dsum(s1_count(W, xpo, "pooled_r"), um_)
    o["pooled"] = {"mdt": dsum(s1_forward(W, xpo, "pooled_r"), um_) / cpo, "cnt": cpo}
    o["pooled"]["F"] = o["combine"](dict(R["golden"], mdt=o["pooled"]["mdt"], cnt=cpo))
    o["rx_F"] = {k: o["combine"](dict(R["golden"], mon=v)) for k, v in o["rx_fig"].items() if "2027-28" in k}
    o["parts"] = {"s1g": s1g, "s1t": s1t, "s2g": s2g, "s2t": s2t, "mo": mo, "mo_t": mo_t, "s2fac": s2fac, "s2top": s2top, "P": P}
    o["famF"] = np.array([short(W, a, b, mo) for a in s1fam for b in s2fam] +
                         [100 * (c * mdt_g + mon_g) / (aids * DEN) - TARGET for c in cnt_fit[len(fitset):]])
    o["fal"] = {name: drop_ratio_slice(W, P, d, r) for name, (d, r) in (
        ("golden", (P["thd"], P["thr"])), ("the maker's setting", (np.full(M, FACT[0]), np.full(M, FACT[1]))),
        ("no battery-save", (np.full(M, 0.0), np.full(M, 0.0))),
        ("one pair for every lantern at the fleet's median fitted pair", (np.full(M, float(np.median(P["thd"][P["low"]]))), np.full(M, float(np.median(P["thr"][P["low"]]))))),
        ("the top of the range", (np.full(M, RANGE[0][1]), np.full(M, RANGE[1][1]))))}
    # the two old components, kept for the K rows: North Arm's unmonitored dark hours and East Passage's monitored
    # unavailable hours in 2027-28
    na = NAMES.index("North Arm"); ep = NAMES.index("East Passage")
    c1 = lambda r: r["cnt"][na] * r["mdt"][na]
    c2 = lambda r: r["mon"][ep]
    C1 = {k: c1(v) for k, v in R.items()}; C2 = {k: c2(v) for k, v in R.items()}
    C1["truth"] = dsum(s1t, um_)[na]; C2["truth"] = monh(s2t, mo_t, False)[ep]
    C1["family"] = [float(dsum(a, um_)[na]) for a in s1fam]
    C2["family"] = [float(monh(b)[ep]) for b in s2fam]
    C1["rule"] = {"the report or the find": C1["S1"], "half way": C1["one_fact_S1"], "the last known good": C1["over_S1"],
                  "finds half way, reports as logged": C1["rigorous"], "finds from the last known good, reports as logged": C1["cutoff"]}
    mid = (round(sum(RANGE[0]) / 2, 2), round(sum(RANGE[1]) / 2, 2))
    C2["rule"] = {"the maker's setting": C2["one_fact_S2"], "the top of the range": C2["over_S2"],
                  "dawn volts under 12.00": monh(s2cut[12.0])[ep], "dawn volts under 12.10": monh(s2cut[12.1])[ep],
                  "dawn volts under 12.30": monh(s2cut[12.3])[ep],
                  "the middle of the range": monh(s2_seasons(W, P, np.full(M, mid[0]), np.full(M, mid[1])).mean(0))[ep]}
    C1["hedge_fam"] = {h: c1(R["hedge:%d per cent of the full correction" % round(100 * h)]) for h in np.round(np.arange(0.1, 0.91, 0.1), 1)}
    C2["hedge_fam"] = {h: c2(R["hedge:%d per cent of the full correction" % round(100 * h)]) for h in np.round(np.arange(0.1, 0.91, 0.1), 1)}
    o["C1"], o["C2"] = C1, C2
    o["start_c1"] = [float(dsum(s1_forward(W, x), um_)[na]) for x, v in starts]
    xr, vr = s1_fit(W, "golden", x0=list(xg))
    o["restart_gap"] = abs(vr - fits["golden"][1])
    o["K1"] = k1_controls(W, P)
    o["xpd"] = xpd
    o["secs"] = time.time() - t0
    return o




def k1_controls(W, P):
    """K1: the groups that carry each stump's exposure without its contribution, and what their comparison reads.
    S1: North Arm's monitored lights fail the same way and are seen the night they fail; the difference in logged
    dark hours per light-year against its unmonitored lights, over its unmonitored lights, is what the comparison
    attributes to being unmonitored. S2: East Passage's lanterns that never ran low share its telemetry; the
    difference in logged dark hours against those that did, over those that did, is what the comparison attributes
    to running low."""
    ev = W["ev"]; ga = W["ga"]; h = hours(ev[:, 2], ev[:, 4])
    na = NAMES.index("North Arm"); ep = NAMES.index("East Passage")
    un = (ga == na) & ~W["mon"]; mn = (ga == na) & W["mon"]
    e_un = (ev[:, 3] < 2) & un[ev[:, 0]]; e_mn = (ev[:, 3] == 2) & mn[ev[:, 0]]
    per_un = h[e_un].sum() / (un.sum() * YEARS); per_mn = h[e_mn].sum() / (mn.sum() * YEARS)
    s1 = (per_un - per_mn) * un.sum() * (FW / 365.25)
    gm = ga[W["mk"]] == ep
    lg = s2_logged(W)
    lo = gm & P["low"]; hi_ = gm & ~P["low"]
    s2 = (lg[lo].mean() - (lg[hi_].mean() if hi_.any() else 0.0)) * lo.sum()
    return {"S1": float(s1), "S2": float(s2)}


# ================================================================== the spec, the K rows, the sweep
# The three independent steps and their graded figures. Each per-district figure is one rubric item, "at least
# GRADE_N of the nine districts inside their bands" (the audit's C1 rule 1 merges dependent figures into one item),
# carried to corelib as the number of districts a route lands; the two outage rates are one item of two figures.
GRADE_N = 7
GRADE = {"cnt": 8}      # step 3's counts follow the two rates, so their bands hold every in-band rate pair's counts
                        # (cnt_corners); graded on eight of nine so the fault log's own yearly count does not land them
FIGS = (("R1", "mdt", "R1 hours dark per unmonitored outage beginning in 2027-28"),
        ("R1", "win", "R1 hours the unmonitored lights were dark, October 2026 to September 2027"),
        ("R2", "mon", "R2 hours the monitored lanterns are unavailable in 2027-28"),
        ("R2", "monw", "R2 hours the monitored lanterns were unavailable, October 2026 to September 2027"),
        ("R3", "cnt", "R3 outages on unmonitored lights in 2027-28"))
RATES = ("R3 outages per lit year, fixed beacon", "R3 outages per lit year, floating buoy")
STEPS = {"R1": {"title": "how long an unmonitored outage leaves the light dark (when it went dark)", "stumps": ["S1"]},
         "R2": {"title": "the hours a monitored lantern is unavailable (what LIT means in battery-save)", "stumps": ["S2"]},
         "R3": {"title": "how often the unmonitored lights fail, beacon and buoy, with the works plan", "stumps": []}}


def ranges(o):
    """each per-district figure's band (the family's range and a quarter of its width each side) and the range a
    grader earns (the band stretched 1.5 about the golden, never under 3 per cent of the value each side)."""
    out = {}
    for step, key, fid in FIGS:
        g = o["R"]["golden"][key]; f = o["fam"][key]
        lo = np.minimum(f.min(0), g); hi = np.maximum(f.max(0), g); w = hi - lo
        ua, ub = lo - corelib.BAND_ROOM * w, hi + corelib.BAND_ROOM * w
        if key == "cnt" and "cnt_corners" in o:
            ua = np.minimum(ua, o["cnt_corners"].min(0)); ub = np.maximum(ub, o["cnt_corners"].max(0))
        a = np.minimum(g - corelib.NEAR_MISS * (g - ua), g - corelib.BAND_FLOOR * np.abs(g))
        b = np.maximum(g + corelib.NEAR_MISS * (ub - g), g + corelib.BAND_FLOOR * np.abs(g))
        out[key] = (ua, ub, a, b)
    return out


def landed(o, r, rg=None):
    """the figures a route files, as the rubric reads them: per step figure the districts inside their earned range,
    and the two outage rates."""
    rg = rg or ranges(o)
    v = {fid: float(((r[key] >= rg[key][2]) & (r[key] <= rg[key][3])).sum()) for step, key, fid in FIGS}
    v[RATES[0]], v[RATES[1]] = float(r["rates"][0]), float(r["rates"][1])
    return v


def build_spec(o):
    F, R = o["F"], o["R"]
    rg = ranges(o)
    mp = lambda v: {n: float(v[j]) for j, n in enumerate(NAMES)}
    lv = {k: landed(o, R[k], rg) for k in R}
    members = {n: {"truth": float(F["truth"][j]), "golden": float(F["golden"][j]),
                   "family": [float(x) for x in o["famF"][:, j]],
                   "routes": {"direct": float(F["S1+S2"][j]), "rigorous": float(F["rigorous"][j])}}
               for j, n in enumerate(NAMES)}
    own = lambda k, step: {fid: lv[k][fid] for st, key, fid in FIGS if st == step}
    stumps = {
        "S1": {"axis": "when", "opens": "North Arm",
               "said_out_loud": "an unmonitored light's outage is logged from the report or the inspection that found "
                                "it, not from the night it went dark",
               "steps_left": 4, "precedents": ["N20", "N11", "L04", "L43"], "sides": {"over": mp(F["over_S1"])},
               "one_fact_shortcut": {"members": mp(F["one_fact_S1"]), "figures": own("one_fact_S1", "R1")}},
        "S2": {"axis": "what", "opens": "East Passage",
               "said_out_loud": "a monitored lantern logs LIT while it runs in battery-save at 40 per cent of its "
                                "rated intensity",
               "steps_left": 4, "precedents": ["N46", "L04", "L56", "L63", "L57"], "sides": {"over": mp(F["over_S2"])},
               "one_fact_shortcut": {"members": mp(F["one_fact_S2"]), "figures": own("one_fact_S2", "R2")}}}
    fo = o["fal"]
    fal = {"check": "the overnight drop over the full-intensity drop on nights whose dusk volts sit between 12.30 "
                    "and 12.44 V since a dawn under 12.20 V, the spread of its mean across the two depots",
           "observes_target": False, "truth": float(fo["golden"][0]), "golden": float(fo["golden"][1]),
           "rivals": {k: float(v[1]) for k, v in fo.items() if k != "golden"}}
    rr = {k: mp(F[k]) for k in ("generous", "calibrated", "hedge", "cutoff")}
    rr.update({k: mp(F[k]) for k in o["famr_keys"]})
    routes = ("rigorous", "generous", "calibrated", "hedge", "cutoff", "k5")
    figures = []
    for step, key, fid in FIGS:
        gn = GRADE.get(key, GRADE_N)
        figures.append({"id": fid, "step": step, "sentence": fid, "golden": float(ND),
                        "family": [float(ND)] * len(o["fam"][key]),
                        "band": [gn + 1.0 / 3.0, float(ND)],
                        "lattice": {k: lv[k][fid] for k in ("S1", "S2", "S1+S2")},
                        "routes": {k: lv[k][fid] for k in routes}})
    for i, fid in enumerate(RATES):
        figures.append({"id": fid, "step": "R3", "sentence": "R3 outages per lit year", "golden": float(R["golden"]["rates"][i]),
                        "family": [float(x) for x in o["fam"]["rates"][:, i]],
                        "lattice": {k: lv[k][fid] for k in ("S1", "S2", "S1+S2")},
                        "routes": {k: lv[k][fid] for k in routes}})
    return {"task": "task33", "call": "top_k", "k": 2, "rubric": "v6", "steps": STEPS, "members": members,
            "stumps": stumps, "lattice": {k: mp(F[k]) for k in ("S1", "S2", "S1+S2")}, "falsification": fal,
            "run_routes": rr, "figures": figures}


def price(spec, o, key, per_entity=False, r=None):
    """(v6 score, the call right) for a route of o["R"] (or a route r given whole): the rubric's items as corelib
    grades them, or each district its own item (per_entity, the sensitivity)."""
    F, R = o["F"], o["R"]
    lat = {corelib._key(k.split("+")): v for k, v in spec["lattice"].items()}
    figs, _ = corelib._figures(spec, lat)
    steps = corelib._steps(spec); shares = corelib._shares(steps)
    gc = corelib._calls(spec, {m: spec["members"][m]["golden"] for m in spec["members"]})
    r = R[key] if r is None else r
    pp = F[key] if key is not None else 100 * (r["cnt"] * r["mdt"] + r["mon"]) / (o["aids"] * DEN) - TARGET
    right = corelib._calls(spec, {n: float(pp[j]) for j, n in enumerate(NAMES)}) == gc
    vals = landed(o, r)
    if not per_entity:
        return corelib._score_v6(figs, shares, right, lambda f: vals[f["id"]]), right
    rg = ranges(o); e = corelib.V6_BLOCKS["instruction"] + (corelib.V6_BLOCKS["recommendation"] if right else 0.0)
    for k, share in shares.items():
        items = [vals[fid] / ND for st, key_, fid in FIGS if st == k] * ND
        if k == "R3":
            rf = [f for f in figs if f["id"] in RATES]
            items.append(float(all(corelib._earned_v6(f, vals[f["id"]]) for f in rf)))
        e += share * sum(items) / len(items)
    return e, right


def k_rows(o, spec):
    F, R = o["F"], o["R"]; C1, C2 = o["C1"], o["C2"]; rows = []
    def er(C):
        fam = list(C["family"]); g = C["golden"]
        lo, hi = min(fam + [g]), max(fam + [g]); w = hi - lo
        return g - 1.5 * (g - (lo - 0.25 * w)), g + 1.5 * (hi + 0.25 * w - g)
    e1, e2 = er(C1), er(C2)
    inn = lambda x, e: e[0] <= x <= e[1]
    call = lambda v: tuple(sorted(np.argsort(-v)[:2]))
    gc = call(F["golden"])
    k1 = o["K1"]
    rows.append(("K1 control groups read neither stump's quantity", not inn(k1["S1"], e1) and not inn(k1["S2"], e2),
                 "North Arm's monitored lights against its unmonitored (the same outages, seen the night they fail) read "
                 "its unmonitored dark hours in 2027-28 as %.0f h (earned %.0f to %.0f); East Passage's lanterns that "
                 "never ran low against those that did read its monitored unavailable hours as %.0f h (earned %.0f to "
                 "%.0f)" % (k1["S1"], e1[0], e1[1], k1["S2"], e2[0], e2[1])))
    lv = {k: landed(o, R[k]) for k in ("S1", "over_S1", "S2", "over_S2")}
    rg = ranges(o)
    side = lambda k, key: int(np.sign(np.median(R[k][key] - R["golden"][key])))
    r1 = [fid for st, key, fid in FIGS if st == "R1"]; r2 = [fid for st, key, fid in FIGS if st == "R2"]
    ok2 = (C1["S1"] < e1[0] and C1["over_S1"] > e1[1] and C2["S2"] < e2[0] and C2["over_S2"] > e2[1] and
           all(lv[k][f] < GRADE_N for k in ("S1", "over_S1") for f in r1) and
           all(lv[k][f] < GRADE_N for k in ("S2", "over_S2") for f in r2) and
           side("S1", "mdt") < 0 < side("over_S1", "mdt") and side("S2", "mon") < 0 < side("over_S2", "mon"))
    rows.append(("K2 each stump misses on both sides", ok2,
                 "S1 lost lands R1 on %d and %d districts, below; over-corrected (from the last known good) on %d and %d, "
                 "above; North Arm %.0f and %.0f h against %.0f to %.0f. S2 lost lands R2 on %d and %d, below; at the "
                 "top of the range on %d and %d, above; East Passage %.0f and %.0f h against %.0f to %.0f" % (
                     lv["S1"][r1[0]], lv["S1"][r1[1]], lv["over_S1"][r1[0]], lv["over_S1"][r1[1]], C1["S1"], C1["over_S1"],
                     e1[0], e1[1], lv["S2"][r2[0]], lv["S2"][r2[1]], lv["over_S2"][r2[0]], lv["over_S2"][r2[1]],
                     C2["S2"], C2["over_S2"], e2[0], e2[1])))
    land1 = [k for k, v in C1["rule"].items() if inn(v, e1)]; land2 = [k for k, v in C2["rule"].items() if inn(v, e2)]
    both = [h for h in C1["hedge_fam"] if inn(C1["hedge_fam"][h], e1) and inn(C2["hedge_fam"][h], e2)]
    rows.append(("K3 rules of thumb miss each stump's quantity", not land1 and not land2 and not both,
                 "North Arm at %s; East Passage at %s; %s" % (
                     ", ".join("%s %.0f" % kv for kv in C1["rule"].items()), ", ".join("%s %.0f" % kv for kv in C2["rule"].items()),
                     ("lands: " + ", ".join(land1 + land2)) if (land1 or land2) else "every setting misses") +
                 ("; a hedge lands both at %s" % both if both else "; no hedge strength lands both")))
    aids, cnt_g = o["aids"], R["golden"]["cnt"]
    pp = lambda mdt, mon: 100 * (cnt_g * mdt + mon) / (aids * DEN) - TARGET
    fams = {"S1 placed a share f of the interval back, S2 right": [k for k in o["k4"] if k.startswith("S1 placed")],
            "both corrections at a fraction h": [k for k in o["k4"] if k.startswith("both corrections")],
            "one pair for every lantern, S1 right": [k for k in o["k4"] if k.startswith("one pair")]}
    hits = {lab: [k for k in ks if call(pp(*o["k4"][k])) == gc] for lab, ks in fams.items()}
    rows.append(("K4 no single strength files the call", not any(hits.values()),
                 "; ".join("%s: %d settings, %d file the call%s" % (lab, len(fams[lab]), len(hits[lab]),
                                                                  (" (" + ", ".join(hits[lab][:3]) + ")") if hits[lab] else "")
                           for lab in fams)))
    s5, r5 = price(spec, o, "k5")
    rows.append(("K5 the best simple estimator", not r5 and s5 <= corelib.TWO_LOST_MAX,
                 "a constant report chance per district and the record's battery-save level carried forward files %s "
                 "and earns %.0f on the v6 rubric" % (", ".join(NAMES[j] for j in call(F["k5"])), s5)))
    info, bad, tl = [], [], landed(o, R["truth"])
    for step, key, fid in FIGS:
        ua, ub = rg[key][0], rg[key][1]; t = R["truth"][key]
        miss = [NAMES[j] for j in range(ND) if not (ua[j] <= t[j] <= ub[j])]
        if ND - len(miss) < GRADE.get(key, GRADE_N):
            bad.append("%s: %d of %d districts inside" % (fid, ND - len(miss), ND))
        elif miss:
            info.append("%s %s: %s outside its band, %d of %d inside" % (step, key, ", ".join(miss), ND - len(miss), ND))
    lat = {corelib._key(k.split("+")): v for k, v in spec["lattice"].items()}
    figs, _ = corelib._figures(spec, lat)
    for f in figs:
        if f["id"] in RATES and not (f["band"][0] <= tl[f["id"]] <= f["band"][1]):
            bad.append("%s %.3f outside %.3f to %.3f" % (f["id"], tl[f["id"]], f["band"][0], f["band"][1]))
    out = bad + info
    rows.append(("K6 every truth inside its band", not bad,
                 "the world's own figures earn every item (seven or more of nine districts inside each band, the rates "
                 "inside theirs); %s; the S1 fit from two starts lands North Arm's dark hours "
                 "%s; a restart from the optimum moves the fit's log-likelihood by %.2g; the year just ended is graded on "
                 "the posterior at the world's own rates (the hours realized: %s)" % (
                     "; ".join(out) or "every district inside its band",
                     " and ".join("%.0f" % x for x in o["start_c1"]), o["restart_gap"],
                     " ".join("%.0f" % x for x in o["win_realized"]))))
    rows.append(("K7 members", 6 <= len(NAMES) <= 10, "%d districts" % len(NAMES)))
    rows.append(("K8 S1 identified by", True,
                 "the inspections that found a light dark or lit, against the traffic logged each night it could have "
                 "been reported, give the report chance per passage; every two-group comparison logs both groups from "
                 "the report, so the nights before it are missing on both sides"))
    rows.append(("K8 S2 identified by", True,
                 "each lantern's overnight drop falls to the battery-save draw below its setting and recovers past its "
                 "restore, given the capacity fitted on its full nights; both depots log LIT either way, so no "
                 "comparison of logged hours sees the setting"))
    hw = []
    for k in ["hw:" + x for x in o["hw_keys"]] + ["one_fact_S1", "one_fact_S2", "hedge:50 per cent of the full correction"]:
        s, r = price(spec, o, k)
        hw.append((k.replace("hw:", ""), s, r))
    rows.append(("K halfway routes miss the call", not any(r for _, _, r in hw),
                 "; ".join("%s: %s call, %.0f" % (lab, "right" if r else "wrong", s) for lab, s, r in hw)))
    return rows


def _seed_line(seed):
    o = core(seed)
    spec = build_spec(o)
    rows, level = corelib.check(spec)
    kr = k_rows(o, spec)
    F = o["F"]; gi = list(np.argsort(-F["golden"])[:2]); oth = [j for j in range(ND) if j not in gi]
    marg = (o["famF"][:, gi].min(1) - o["famF"][:, oth].max(1)).min()
    fails = [r[0] for r in rows if r[1] == "FAIL"] + [r[0] for r in kr if not r[1]]
    pr = {k: price(spec, o, k)[0] for k in ("S1+S2", "rigorous", "generous", "calibrated", "hedge", "cutoff", "k5")}
    tc = tuple(sorted(np.argsort(-F["truth"])[:2])) == tuple(sorted(gi))
    gname = ", ".join(NAMES[j] for j in sorted(gi))
    return seed, level, fails, marg, pr, o["secs"], gname, tc


def sweep(seeds=range(11, 19)):
    """a report, not a gate: the core on eight seeds, each line its level, the call, the nearest approach under the
    family, the v6 prices and the rows that fail."""
    import multiprocessing as mp_
    with mp_.Pool(4) as pool:
        res = pool.map(_seed_line, list(seeds))
    calls = {}
    for seed, level, fails, marg, pr, secs, gname, tc in res:
        calls[gname] = calls.get(gname, 0) + 1
        print("seed %d  %s  call %s (truth %s)  nearest approach %.3f  %s  (%.0f s)%s" % (
            seed, ("level %d" % level) if level else "FAIL", gname, "same" if tc else "differs", marg,
            ", ".join("%s %.0f" % kv for kv in pr.items()), secs, ("  failing: " + "; ".join(fails)) if fails else ""))
    ok = sum(1 for r in res if r[1] and not r[2])
    print("SWEEP %d of %d seeds pass every row; calls: %s" % (ok, len(res), "; ".join("%s on %d" % kv for kv in calls.items())))
    return calls


def print_tables(o, spec):
    """the world's counts, the admission tests of the battery, each step's figures with their bands, and what each
    route files and earns (the note copies these)."""
    W = o["W"]; ev = W["ev"]; um = ev[:, 3] < 2
    print("World: %d aids, %d unmonitored lights and %d monitored lanterns (%d with a panel-to-draw ratio under 1.5, "
          "%d with a battery-save night in the record); %d unmonitored outages in the record (%d reported, %d found at "
          "a round), %d lantern faults; %d lantern nights; works plan: %d of %s's unmonitored buoys piled as beacons "
          "from %s" % (
              W["NA"], int((~W["mon"]).sum()), int(W["mon"].sum()), int((W["ratio"] < 1.5).sum()),
              int((W["dim"] > 0).any(1).sum()), int(um.sum()), int((ev[:, 3] == 1).sum()), int((ev[:, 3] == 0).sum()),
              int((ev[:, 3] == 2).sum()), int(W["mon"].sum()) * T, int(W["conv"].sum()), WORKS[0], WORKS[2]))
    print("Battery: %d S1 conventions crossed with %d S2 conventions; step families: %s" % (
        len(o["s1fam"]), len(o["s2fam"]), ", ".join("%s %d" % (k, len(v)) for k, v in o["fam"].items())))
    print("Battery admissions (a rebuild is admitted unless its own test refuses it)")
    for lab, rows in (("S1", o["adm1"]), ("S2", o["adm2"])):
        for name, stat, p, ok in rows:
            print("  %s  %-62s %s  %s" % (lab, name[:62], ("stat %.2f" % stat) if stat is not None else "         ",
                                          "admitted" if ok else "refused"))
    R, F = o["R"], o["F"]; rg = ranges(o)
    print("\nStep figures by district: golden [band] truth")
    for step, key, fid in FIGS:
        print("  " + fid)
        for j, n in enumerate(NAMES):
            print("    %-16s %10.1f  [%10.1f %10.1f]  earned %10.1f to %10.1f  truth %10.1f" % (
                n, R["golden"][key][j], rg[key][0][j], rg[key][1][j], rg[key][2][j], rg[key][3][j], R["truth"][key][j]))
    lat = {corelib._key(k.split("+")): v for k, v in spec["lattice"].items()}
    figs, _ = corelib._figures(spec, lat)
    for f in figs:
        if f["id"] in RATES:
            print("  %s %.3f [%.3f %.3f] truth %.3f" % (f["id"], f["golden"], f["band"][0], f["band"][1],
                                                         R["truth"]["rates"][RATES.index(f["id"])]))
    print("  the works plan moves Outer Banks' 2027-28 outages from %.1f to %.1f" % (
        o["cnt_noplan"][NAMES.index(WORKS[0])], R["golden"]["cnt"][NAMES.index(WORKS[0])]))
    if "cnt_corners" in o:
        rlo, rhi = o["rate_band"]
        print("  R3 counts at the rates' band corners (beacon %.3f, buoy %.3f / beacon %.3f, buoy %.3f), each inside its "
              "district's band: %s" % (rlo[0], rlo[1], rhi[0], rhi[1], ", ".join(
                  "%s %.1f to %.1f" % (n[:12], o["cnt_corners"][0][j], o["cnt_corners"][1][j]) for j, n in enumerate(NAMES))))
        # run 1's rates (beacon 0.4818, buoy 0.6781, both inside their bands) through the golden's exposure
        W = o["W"]; xg = o["fits"]["golden"][0]
        x1 = np.array([math.log(0.6781 / 365.25), math.log(0.4818 / 365.25)] + list(xg[2:5]))
        c1 = s1_count(W, x1); c1 = np.array([c1[(W["ga"] == g) & ~W["mon"]].sum() for g in range(ND)])
        inside = (c1 >= rg["cnt"][2]) & (c1 <= rg["cnt"][3])
        print("  R3 counts at run 1's rates (beacon 0.4818, buoy 0.6781) land %d of %d districts: %s" % (
            inside.sum(), ND, ", ".join("%s %.1f" % (n[:12], c1[j]) for j, n in enumerate(NAMES))))
    print("\nDistrict figures (the Combine, percentage points over target; not graded), what each route lands of "
          "each step figure (districts of %d), its v6 score and its call" % ND)
    keys = ["truth", "golden", "S1", "S2", "S1+S2", "rigorous", "generous", "calibrated", "hedge", "cutoff", "k5",
            "one_fact_S1", "one_fact_S2", "over_S1", "over_S2"] + ["hw:" + k for k in o["hw_keys"]]
    print("%-22s" % "" + " ".join("%6s" % n[:6] for n in NAMES) + "   R1a R1b R2a R2b R3n  rates  v6  ent  call")
    for k in keys:
        v = F[k]; lv = landed(o, R[k])
        s, r = price(spec, o, k); se, _ = price(spec, o, k, per_entity=True)
        rf = all(corelib._earned_v6(f, lv[f["id"]]) for f in figs if f["id"] in RATES)
        lab = k.replace("hw:", "hw ")[:22]
        print("%-22s" % lab + " ".join("%6.2f" % x for x in v) + "   %3.0f %3.0f %3.0f %3.0f %3.0f  %5s %3.0f %4.0f  %s" % (
            tuple(lv[fid] for _, _, fid in FIGS) + ("yes" if rf else "no", s, se,
                                                    ", ".join(NAMES[t] for t in sorted(np.argsort(-v)[:2])))))
    print("\nAlternative paths: valid routes (variants of the battery, inside every band) and wrong approaches, by district")
    names6 = " ".join("%8s" % n[:8] for n in NAMES)
    def pick(key, sub):
        return next(i for i, l in enumerate(o["fam_lab"][key]) if sub in l)
    valid = (("mdt", "the joint fit on 2021-10 to 2027-09 only, traffic 12 months"), ("mdt", "the golden's joint fit, traffic 12 months, waits from 3 years"),
             ("win", "the joint fit on 2021-10 to 2027-09 only"), ("win", "a Category 3 factor"),
             ("mon", "(12.75, 12.4), exp, yield ceiling 12.72, step 0.01, fitted"), ("mon", "(12.7, 12.32), exp, yield ceiling 12.65, step 0.01, fitted"),
             ("monw", "(12.75, 12.4), exp, yield ceiling 12.72, step 0.01, fitted pair"), ("monw", "(12.7, 12.32), exp, yield ceiling 12.65, step 0.01, fitted pair"),
             ("cnt", "simple, lit nights, whole record"), ("cnt", "the count on the nights a light is lit"), ("cnt", "the joint fit on 2021-10 to 2027-09 only"))
    print("  %-70s %s  in band" % ("", names6))
    for key, sub in valid:
        i = pick(key, sub); v = o["fam"][key][i]
        print("  %-5s %-64s %s  %d" % (key, o["fam_lab"][key][i][:64], " ".join("%8.1f" % x for x in v), ((v >= rg[key][2]) & (v <= rg[key][3])).sum()))
    for sub in ("simple, lit nights, whole record", "the joint fit on 2021-10 to 2027-09 only"):
        i = pick("rates", sub)
        print("  rates %-64s beacon %.3f, buoy %.3f" % (sub, o["fam"]["rates"][i][0], o["fam"]["rates"][i][1]))
    wrong = [("mdt", "the monthly return read raw", R["S1+S2"]["mdt"]), ("win", "the monthly return read raw", R["S1+S2"]["win"]),
             ("mon", "the monthly return read raw", R["S1+S2"]["mon"]), ("monw", "the monthly return read raw", R["S1+S2"]["monw"]),
             ("mdt", "a survival model of time to report, by district", R["rigorous"]["mdt"]), ("win", "a survival model of time to report, by district", R["rigorous"]["win"]),
             ("mon", "the maker's setting on every lantern", R["one_fact_S2"]["mon"]), ("monw", "the maker's setting on every lantern", R["one_fact_S2"]["monw"])]
    wrong += [("cnt", k, v) for k, v in o["r3_wrong"].items()] + [("cnt", "the fitted rates with no works plan", o["cnt_noplan"])]
    for key, lab, v in wrong:
        print("  %-5s %-64s %s  %d" % (key, "wrong: " + lab, " ".join("%8.1f" % x for x in v), ((v >= rg[key][2]) & (v <= rg[key][3])).sum()))
    print("\nSteps left out alone and in pairs (step 1: outages dated from the report or the find; step 2: LIT counted lit; "
          "step 3: last year's logged outages in place of the expected count), the district figures and the call")
    lyc = o["r3_wrong"]["last year's logged outages"]
    out3 = lambda r: dict(r, cnt=lyc, rates=np.array([np.nan, np.nan]))
    for lab, r in (("step 1 left out", R["S1"]), ("step 2 left out", R["S2"]), ("step 3 left out", out3(R["golden"])),
                   ("steps 1 and 2 left out", R["S1+S2"]), ("steps 1 and 3 left out", out3(R["S1"])),
                   ("steps 2 and 3 left out", out3(R["S2"])), ("all three left out", out3(R["S1+S2"]))):
        v = 100 * (r["cnt"] * r["mdt"] + r["mon"]) / (o["aids"] * DEN) - TARGET; lv = landed(o, r)
        s_, _ = price(spec, o, None, r=r)
        print("%-24s" % lab + " ".join("%6.2f" % x for x in v) + "   %s  %3.0f  %s" % (
            " ".join("%1.0f" % lv[fid] for _, _, fid in FIGS), s_, ", ".join(NAMES[t] for t in sorted(np.argsort(-v)[:2]))))
    print_repair(o, spec)
    fam = o["famF"]
    print("%-22s" % "family lo" + " ".join("%6.2f" % x for x in fam.min(0)))
    print("%-22s" % "family hi" + " ".join("%6.2f" % x for x in fam.max(0)))
    gi = list(np.argsort(-F["golden"])[:2]); oth = [j for j in range(ND) if j not in gi]
    print("%d variants; the call's nearest approach under the family %.3f points" % (
        len(fam), (fam[:, gi].min(1) - fam[:, oth].max(1)).min()))
    print()


def print_repair(o, spec):
    """the determinism judge's pass 1 (2026-12-08), answered in figures: the district fit on step 1, the fault-night
    rule, the step 2 rivals, persistence and the hurried routes against the re-derived ranges."""
    R, F, rx = o["R"], o["F"], o["rx"]; rg = ranges(o); fe = o["fe"]
    row = lambda lab, v, f="%8.1f": print("  %-44s %s" % (lab[:44], " ".join(f % x for x in v)))
    print("\nRepair of pass 1: figures by district")
    print("  %-44s %s" % ("", " ".join("%8s" % n[:8] for n in NAMES)))
    lg = lambda a: 1 / (1 + np.exp(-np.asarray(a, float)))
    row("S1 district factor: general chance", lg(fe["x"][5:5 + ND]), "%8.4f")
    print("  S1 district factor: pilot chance %.4f (joint fit %.4f, general %.4f)" % (
        lg(fe["x"][4]), lg(o["fits"]["golden"][0][4]), lg(o["fits"]["golden"][0][3])))
    row("S1 district factor: hours an outage", fe["mdt"]); row("S1 district factor: year just ended", fe["win"])
    row("S1 district factor: Combine (golden S2, R3)", fe["F"], "%8.3f")
    j2 = np.argsort(-fe["F"])[:3]
    print("  S1 district factor files %s and %s (%.3f, %.3f); third %s %.3f, margin %.3f" % (
        NAMES[j2[0]], NAMES[j2[1]], fe["F"][j2[0]], fe["F"][j2[1]], NAMES[j2[2]], fe["F"][j2[2]], fe["F"][j2[1]] - fe["F"][j2[2]]))
    for k_, v in o["rx_fig"].items():
        row(k_, v)
    row("S1 one pooled report chance: hours an outage", o["pooled"]["mdt"])
    def top(lab, v):
        j = np.argsort(-v)[:3]
        print("  %-44s files %s and %s (%.3f, %.3f); third %s %.3f, margin %.3f" % (
            lab[:44], NAMES[j[0]], NAMES[j[1]], v[j[0]], v[j[1]], NAMES[j[2]], v[j[2]], v[j[1]] - v[j[2]]))
    top("S1 one pooled report chance", o["pooled"]["F"])
    for k_, v in o["rx_F"].items():
        top(k_, v)
    print("  LIT-only pairs: %d lanterns change at 12.75 V, %d at 12.70 V" % (rx["lit pairs changed 12.75"], rx["lit pairs changed 12.70"]))
    print("  median-ratio yield over the golden's: median %.4f, 5th %.4f, 95th %.4f, mean %.4f" % rx["median ratio"])
    print("  one yield per watt of panel rating %.4f; F %.1f on %d and %d df (p %.2g)" % rx["per W"])
    print("  outcome-selected yield over the golden's: median %.3f, 5th %.3f, least %.3f, mean %.3f (%d lanterns)" % rx["outcome"])
    print("  log-drop capacity over the golden's at the record's end: median %.4f; median mean residual of its drops %.4f V" % rx["logcap"])
    # persistence: the year just ended carried forward as the 2027-28 figure, against the earned 2027-28 ranges
    a, b = rg["mon"][2], rg["mon"][3]; pv = R["golden"]["monw"]
    ins = (pv >= a) & (pv <= b)
    print("  persistence (the year just ended as 2027-28) lands %d of %d: %s" % (ins.sum(), ND, "; ".join(
        "%s %.0f %s" % (NAMES[j], min(abs(pv[j] - a[j]), abs(pv[j] - b[j])), ("in" if ins[j] else ("under" if pv[j] < a[j] else "over")))
        for j in range(ND))))
    # the hurried routes: landed counts and the nearest approach to an earned edge
    for k_, keys in (("S1", ("mdt", "win")), ("S2", ("mon", "monw")), ("one_fact_S2", ("mon", "monw"))):
        for key in keys:
            v = R[k_][key]; a, b = rg[key][2], rg[key][3]; inn = (v >= a) & (v <= b)
            near = sorted(((min(abs(v[j] - a[j]), abs(v[j] - b[j])), NAMES[j], bool(inn[j])) for j in range(ND)))[:4]
            print("  %-12s %-5s lands %d of %d; nearest: %s" % (k_, key, inn.sum(), ND, ", ".join(
                "%s %.0f %s" % (n, d, "in" if i else "out") for d, n, i in near)))
    fo = o["fal"]
    print("  slice (dusk 12.30 to 12.44 V, armed by a dawn under 12.20 V, disarmed by a dusk at 12.62 V or over, low lanterns,"
          " every status): %d nights; the depots' mean drop ratios differ by %.4f observed (twice the spread corelib reads),"
          " %.4f under the golden's pairs, %.4f under the maker's" % (
              fo["golden"][2], 2 * fo["golden"][0], 2 * fo["golden"][1], 2 * fo["the maker's setting"][1]))
    gi = list(np.argsort(-F["golden"])[:2]); oth = [j for j in range(ND) if j not in gi]
    fam = o["famF"]; gap = fam[:, gi].min(1) - fam[:, oth].max(1); k = int(np.argmin(gap))
    s1n, s2n = len(o["s1fam"]), len(o["s2fam"])
    lab = ("step 1: %s; step 2: %s" % (o["fam_lab"]["mdt"][k // s2n], o["fam_lab"]["mon"][k % s2n])) if k < s1n * s2n else "a step 3 count"
    print("  nearest approach %.3f at %s" % (gap[k], lab))


def main():
    if "--sweep" in sys.argv:
        calls = sweep()
        sys.exit(0 if max(calls.values()) * 2 > sum(calls.values()) else 1)
    o = core(SEED)
    spec = build_spec(o)
    kr = k_rows(o, spec)
    print_tables(o, spec)
    for name, ok, detail in kr:
        print("%-4s  %-44s %s" % ("PASS" if ok else "FAIL", name, detail))
    print()
    rc = corelib.run(spec)
    kfail = sum(1 for r in kr if not r[1])
    if kfail:
        print("K FAIL: %d K rows fail" % kfail)
    sys.exit(rc or (1 if kfail else 0))


if __name__ == "__main__":
    main()
