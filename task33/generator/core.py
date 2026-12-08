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

Two stumps, level 4: S1 when an unmonitored light went dark (opens North Arm), S2 what LIT means on a lantern in
battery-save (opens East Passage). `python3 core.py` prints the core; `python3 core.py --sweep` runs seeds 11 to 18.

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


def insolation(rng, doy):
    n = len(doy)
    mu = 4.05 - 2.55 * np.cos(2 * np.pi * (doy - 171) / 365.25)
    z = np.zeros(n); e = rng.normal(0, 1, n); z[0] = e[0]
    for t in range(1, n):
        z[t] = 0.62 * z[t - 1] + 0.78 * e[t]
    return np.round(mu * np.exp(0.32 * z - 0.05), 2)


def battery_run(C, Y, L, thd, thr, G, H, soc0=None, state0=None, store=True):
    """night by night: dusk volts, dawn volts, battery-save hours and dark hours; C and G are (m,) or (m, n) and (n,)
    or (m, n). With store False only each row's battery-save and dark hours in total come back."""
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
        else:
            dsum += dm; osum += of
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
    ga, mon, buoy, q, ratio, lamt, pdet, insp, wmean = [], [], [], [], [], [], [], [], []
    mu_g = np.zeros((ND, NN)); mu_p = np.zeros((ND, NN)); Ng = np.zeros((ND, NN), int); Np = np.zeros((ND, NN), int)
    ev, seg = [], []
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
    W.update(ga=ga, mon=mon, buoy=buoy, q=q, NA=len(ga), mu_g=mu_g, mu_p=mu_p, Ng=Ng, Np=Np, insp=np.vstack(insp),
             ev=np.array(ev), seg=np.array(seg), wmean=np.array(wmean, float), lamt=np.vstack(lamt))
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


def s1_phase_fit(W, shift, x0):
    """the golden's fit and forecast with the winter excess peaking `shift` nights later than midwinter."""
    global WIN
    old, cache = WIN, W.pop("_seg", None)
    WIN = np.cos(2 * np.pi * (DOYALL[OFF:] - 171 - shift) / 365.25)
    try:
        x, v = s1_fit(W, "golden", x0=list(x0))
        f = s1_forward(W, x)
    finally:
        WIN = old
        W.pop("_seg", None)
        if cache is not None:
            W["_seg"] = cache
    return x, v, f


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


def s1_forward(W, x, model="golden", months=12, wait_from=0, pfix_from=0):
    ga = W["ga"]; J = NN - T
    lb, lc, amp, ag, ap = x[:5]
    rg = 0.5 * (1 + math.tanh(ag / 2)); rp = 0.5 * (1 + math.tanh(ap / 2))
    if model == "pooled_r":
        rp = rg
    if model == "no_season":
        amp = 0.0
    lnq = np.log1p(-rg) * W["Ng"][:, :T] + np.log1p(-rp) * W["Np"][:, :T]
    if months >= 12:
        k = months // 12
        lf = np.mean([lnq[:, BACK[i]] for i in range(1, k + 1)], 0)
    else:
        lf = np.repeat(lnq[:, T - int(round(months * 30.44)):].mean(1, keepdims=True), J, 1)
    p = 1 - np.exp(lf[ga])
    lam0 = np.where(W["buoy"], math.exp(lb), math.exp(lc))
    if model == "catfac":
        lam0 = lam0 * np.where(np.array([D[g][1] > 2 for g in range(ND)])[ga], math.exp(x[5]), 1.0)
    lam = lam0[:, None] * (1 + amp * WIN[None, T:])
    tot = fwd_dark(p, W["insp"][:, T:], lam, waits(W, wait_from)[ga], pfix_of(W, pfix_from))
    return np.where(W["mon"], 0.0, tot)


def s1_forward_recmean(W, x):
    """the golden's fitted report chances projected on the whole record's mean traffic in place of last season's."""
    ga = W["ga"]; J = NN - T
    lb, lc, amp, ag, ap = x[:5]
    rg = 0.5 * (1 + math.tanh(ag / 2)); rp = 0.5 * (1 + math.tanh(ap / 2))
    lnq = np.log1p(-rg) * W["Ng"][:, :T] + np.log1p(-rp) * W["Np"][:, :T]
    p = 1 - np.exp(np.repeat(lnq.mean(1, keepdims=True), J, 1)[ga])
    lam = np.where(W["buoy"], math.exp(lb), math.exp(lc))[:, None] * (1 + amp * WIN[None, T:])
    tot = fwd_dark(p, W["insp"][:, T:], lam, waits(W)[ga], pfix_of(W))
    return np.where(W["mon"], 0.0, tot)


def s1_perdist_forward(W, x):
    ga = W["ga"]; J = NN - T
    pd = 1 / (1 + np.exp(-np.asarray(x[5:])))
    p = np.repeat(pd[ga][:, None], J, 1)
    lam = np.where(W["buoy"], math.exp(x[0]), math.exp(x[1]))[:, None] * (1 + x[2] * WIN[None, T:])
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


def _thr_sse(W, i, Ct, vcut):
    Vd, Vn = W["Vd_obs"][i], W["Vn_obs"][i]; L = W["L"][i]; H = HD[:T]; step = 0.01
    rf = VS * (L + A_AIS) / (12 * Ct); rd = VS * (DIM * L + A_AIS) / (12 * Ct)
    gd, gr = np.meshgrid(np.round(np.arange(RANGE[0][0], RANGE[0][1] + 1e-6, step), 2),
                         np.round(np.arange(RANGE[1][0], RANGE[1][1] + 1e-6, step), 2), indexing="ij")
    ok = gr >= gd + HYST - 1e-9
    d = gd[ok]; r = gr[ok]
    st = np.zeros(len(d), int); sse = np.zeros(len(d))
    # a dusk at or over the top of the restore range: every pair restores and runs the night at full intensity
    hi = Vd >= RANGE[1][1]
    assert np.all((Vd[hi] - RANGE[0][1]) / rf[hi] >= H[hi])
    m = hi & (Vd < vcut)
    const = float((((Vd - Vn) - H * rf)[m] ** 2).sum())
    for t in np.where(~hi)[0]:
        if t > 0 and hi[t - 1]:
            st[:] = 0
        v = Vd[t]
        st = np.where(v >= r, 0, np.where(v < d, 1, st))
        fh = np.where(st == 0, np.minimum(H[t], np.maximum(0.0, v - d) / rf[t]), 0.0)
        dh = H[t] - fh
        if v < vcut:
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
    ds, os_, _, _ = battery_run(np.tile(W["Ct"][:, T:T + FW], (S, 1)), tl(W["Y"]), tl(W["L"]), tl(W["thd"]), tl(W["thr"]),
                                np.repeat(W["Gall"][CLIMIDX], M, axis=0), HD[T:T + FW], tl(W["soc_end"]), tl(W["st_end"]), store=False)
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


def short(W, unmon, mon_s2, mo):
    """each district's expected unavailability in 2027-28 less its category target, percentage points."""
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
    phase = {}
    for sh in (-15, 15):
        xs, vs, fs = s1_phase_fit(W, sh, xg)
        lr = 2 * (vs - fits["golden"][1]); phase[sh] = fs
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
    o["adm1"] = adm1
    ok = {r[0]: r[3] for r in adm1}
    fitset = [("golden", xg)]
    if ok["outage rate with a Category 3 factor (freer)"]:
        fitset.append(("catfac", fits["catfac"][0]))
    if ok["fit on 2021-10 to 2027-09 only"]:
        fitset.append(("golden", fits["late"][0]))
    if ok["fit on 2019-10 to 2025-09 only"]:
        fitset.append(("golden", fits["early"][0]))
    if ok["each fitted rate at either end of its 90 per cent interval"]:
        fitset += [("golden", xk) for k, sgn, xk, lr in prof]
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
    for sh, fs in phase.items():
        if ok["winter excess peaking 15 nights %s" % ("earlier" if sh < 0 else "later")]:
            s1fam.append(fs); s1lab.append((len(fitset), "phase %+d" % sh, 12, False, False))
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
    o["adm2"] = adm2
    ok2 = {r[0]: r[3] for r in adm2}
    o["adm1"], o["adm2"] = adm1, adm2
    cuts = [(12.70, 12.32)] + ([(12.75, 12.40)] if ok2["full nights cut at 12.75 and 12.40 V"] else [])
    forms = ["exp"] + (["lin"] if ok2["capacity falling in a straight line"] else [])
    vmaxs = [12.72] + ([12.65] if ok2["yield from days that could not have passed 12.65 V"] else [])
    steps = [0.01] + ([0.02] if ok2["battery-save pair on a 0.02 V grid"] else [])
    ends = [0, -1, 1]
    s2fam, s2lab = [], []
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
                    hq = s2_seasons(W, Pq).mean(0)
                    for e in ends:
                        s2fam.append(np.maximum(hq + e * shift2, 0.0)); s2lab.append((cut, form, vmax, step, e))
    o["s2fam"], o["s2lab"] = s2fam, s2lab
    o["s2fam_n"] = (len(cuts), len(forms), len(vmaxs), len(steps), len(ends), len(s2fam))
    nl = P["low"]
    npair = (float(np.median(P["thd"][nl])), float(np.median(P["thr"][nl])))
    o["fal"] = {name: drop_ratio_slice(W, P, d, r) for name, (d, r) in (
        ("golden", (P["thd"], P["thr"])), ("the maker's setting", (np.full(M, FACT[0]), np.full(M, FACT[1]))),
        ("no battery-save", (np.full(M, 0.0), np.full(M, 0.0))), ("one pair for every lantern at the fleet's median fitted pair", (np.full(M, npair[0]), np.full(M, npair[1]))),
        ("the top of the range", (np.full(M, RANGE[0][1]), np.full(M, RANGE[1][1]))))}
    # ---------------------------------------------------------------- figures on every route
    F = {}
    F["truth"] = short(W, s1t, s2t, mo_t)
    F["golden"] = short(W, s1g, s2g, mo)
    F["S1"] = short(W, conv["face"], s2g, mo)
    F["S2"] = short(W, s1g, s2zero, mo)
    F["S1+S2"] = short(W, conv["face"], s2zero, mo)
    F["direct"] = F["S1+S2"]
    F["rigorous"] = short(W, conv["mixed"], s2fac, mo)
    F["generous"] = short(W, conv["lkg"], s2top, mo)
    pd_, pr_ = s2_pooled_pair(W, P)
    o["pooled_pair"] = (pd_, pr_)
    s2pool = s2_seasons(W, P, np.full(M, pd_), np.full(M, pr_)).mean(0)
    F["calibrated"] = short(W, prev[3], s2pool, mo)
    F["hedge"] = short(W, conv["face"], s2zero, mo)
    F["cutoff"] = short(W, conv["finds"], s2cut[12.10], mo)
    F["one_fact_S1"] = short(W, conv["mid"], s2g, mo)
    F["one_fact_S2"] = short(W, s1g, s2fac, mo)
    F["over_S1"] = short(W, conv["lkg"], s2g, mo)
    F["over_S2"] = short(W, s1g, s2top, mo)
    F["halfway"] = short(W, conv["mid"], s2fac, mo)
    F["k5"] = short(W, s1pd, s2rec, mo)
    fam = {}
    for y in (2, 4, 8):
        fam["calibrated:prevalence over the last %d years" % y] = short(W, prev[y], s2pool, mo)
    for h in np.round(np.arange(0.1, 0.91, 0.1), 1):
        fam["hedge:%d per cent of the full correction" % round(100 * h)] = short(W, conv["face"] + h * (conv["lkg"] - conv["face"]), s2zero + h * (s2top - s2zero), mo)
    for c, v in s2cut.items():
        fam["cutoff:dawn volts under %.2f" % c] = short(W, conv["finds"], v, mo)
    for f, v in prorata.items():
        fam["generous:S1 a share %.2f of the interval" % f] = short(W, v, s2g, mo)
    o["upair"] = {}
    for dd in np.round(np.arange(RANGE[0][0], RANGE[0][1] + 1e-6, 0.10), 2):
        for rr in np.round(np.arange(RANGE[1][0], RANGE[1][1] + 1e-6, 0.10), 2):
            if rr >= dd + HYST - 1e-9:
                v = s2_seasons(W, P, np.full(M, dd), np.full(M, rr)).mean(0)
                o["upair"][(dd, rr)] = v
                fam["cutoff:one pair for every lantern, %.2f and %.2f V" % (dd, rr)] = short(W, s1g, v, mo)
    fam["hedge:K5 constant report chance and the record's level"] = F["k5"]
    s1rm = s1_forward_recmean(W, xg)
    o["hw_parts"] = {"S1 won, S2 at the maker's setting": (s1g, s2fac), "S1 won, S2 as one fitted pair for the fleet": (s1g, s2pool),
                     "S2 won, S1 dated half way": (conv["mid"], s2g), "S2 won, S1 by prevalence over incidence": (prev[3], s2g),
                     "S2 won, S1 as a constant report chance per district": (s1pd, s2g),
                     "S2 won, S1 on the record's mean traffic": (s1rm, s2g)}
    for k, (a, b) in o["hw_parts"].items():
        F["hw:" + k] = short(W, a, b, mo)
    o["partial_routes"] = {"S2 pair right, the record's level carried forward": short(W, s1g, s2rec, mo),
                           "S1 by prevalence, S2 right": short(W, prev[3], s2g, mo)}
    o["fam_routes"] = fam
    o["F"] = F
    o["parts"] = {"s1g": s1g, "s1t": s1t, "s2g": s2g, "s2t": s2t, "mo": mo, "mo_t": mo_t, "s2fac": s2fac, "s2top": s2top, "P": P}
    o["famF"] = np.array([short(W, a, b, mo) for a in s1fam for b in s2fam])
    na = NAMES.index("North Arm"); ep = NAMES.index("East Passage")
    un_na = (ga == na) & ~mon; mon_ep = (ga == ep) & mon
    def c1(v):
        return v[un_na].sum()
    def c2(v2, m=mo):
        return m[mon_ep].sum() + per_aid(W, v2)[mon_ep].sum()
    C1 = {"golden": c1(s1g), "truth": c1(s1t), "S1": c1(conv["face"]), "S2": c1(s1g), "S1+S2": c1(conv["face"]),
          "rigorous": c1(conv["mixed"]), "generous": c1(conv["lkg"]), "calibrated": c1(prev[3]), "hedge": c1(conv["face"]),
          "cutoff": c1(conv["finds"]), "one_fact": c1(conv["mid"]), "over": c1(conv["lkg"]), "k5": c1(s1pd),
          "family": [c1(a) for a in s1fam for b in s2fam]}
    C2 = {"golden": c2(s2g), "truth": c2(s2t, mo_t), "S1": c2(s2g), "S2": c2(s2zero), "S1+S2": c2(s2zero),
          "rigorous": c2(s2fac), "generous": c2(s2top), "calibrated": c2(s2pool), "hedge": c2(s2zero), "cutoff": c2(s2cut[12.10]),
          "one_fact": c2(s2fac), "over": c2(s2top), "k5": c2(s2rec), "family": [c2(b) for a in s1fam for b in s2fam]}
    C1["rule"] = {"the report or the find": c1(conv["face"]), "half way": c1(conv["mid"]), "the last known good": c1(conv["lkg"]),
                  "finds half way, reports as logged": c1(conv["mixed"])}
    C2["rule"] = {"the maker's setting": c2(s2fac), "the top of the range": c2(s2top), "dawn volts under 12.00": c2(s2cut[12.0]),
                  "dawn volts under 12.10": c2(s2cut[12.1]), "dawn volts under 12.30": c2(s2cut[12.3])}
    C2["rec"] = c2(s2rec)
    mid = (round(sum(RANGE[0]) / 2, 2), round(sum(RANGE[1]) / 2, 2))
    s2mid = s2_seasons(W, P, np.full(M, mid[0]), np.full(M, mid[1])).mean(0)
    C1["rule"]["finds from the last known good, reports as logged"] = c1(conv["finds"])
    C2["rule"]["the middle of the range"] = c2(s2mid)
    o["start_c1"] = [c1(s1_forward(W, x)) for x, v in starts]
    xr, vr = s1_fit(W, "golden", x0=list(xg))
    o["restart_gap"] = abs(vr - fits["golden"][1])
    C1["hedge_fam"] = {h: c1(conv["face"] + h * (conv["lkg"] - conv["face"])) for h in np.round(np.arange(0.1, 0.91, 0.1), 1)}
    C2["hedge_fam"] = {h: c2(s2zero + h * (s2top - s2zero)) for h in np.round(np.arange(0.1, 0.91, 0.1), 1)}
    C1["prorata"] = {f: c1(v) for f, v in prorata.items()}
    C1["hw"] = {k: c1(a) for k, (a, b) in o["hw_parts"].items()}
    C2["hw"] = {k: c2(b) for k, (a, b) in o["hw_parts"].items()}
    o["C1"], o["C2"] = C1, C2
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
def build_spec(o):
    F = o["F"]; C1, C2 = o["C1"], o["C2"]
    mp = lambda v: {n: float(v[j]) for j, n in enumerate(NAMES)}
    members = {n: {"truth": float(F["truth"][j]), "golden": float(F["golden"][j]),
                   "family": [float(x) for x in o["famF"][:, j]],
                   "routes": {"direct": float(F["direct"][j]), "rigorous": float(F["rigorous"][j])}}
               for j, n in enumerate(NAMES)}
    stumps = {
        "S1": {"axis": "when", "opens": "North Arm",
               "said_out_loud": "an unmonitored light's outage is logged from the report or the inspection that found "
                                "it, not from the night it went dark",
               "steps_left": 4, "precedents": ["N20", "N11", "L04", "L43"], "sides": {"over": mp(F["over_S1"])},
               "one_fact_shortcut": {"members": mp(F["one_fact_S1"]), "component": float(C1["one_fact"])}},
        "S2": {"axis": "what", "opens": "East Passage",
               "said_out_loud": "a monitored lantern logs LIT while it runs in battery-save at 40 per cent of its "
                                "rated intensity",
               "steps_left": 4, "precedents": ["N46", "L04", "L56", "L63", "L57"], "sides": {"over": mp(F["over_S2"])},
               "one_fact_shortcut": {"members": mp(F["one_fact_S2"]), "component": float(C2["one_fact"])}}}
    fo = o["fal"]
    fal = {"check": "the overnight drop over the full-intensity drop on nights whose dusk volts sit between 12.30 "
                    "and 12.44 V since a dawn under 12.20 V, the spread of its mean across the two depots",
           "observes_target": False, "truth": float(fo["golden"][0]), "golden": float(fo["golden"][1]),
           "rivals": {k: float(v[1]) for k, v in fo.items() if k != "golden"}}
    rr = {k: mp(F[k]) for k in ("generous", "calibrated", "hedge", "cutoff")}
    rr.update({k: mp(v) for k, v in o["fam_routes"].items()})

    def comp(C, fid):
        return {"id": fid, "block": "component", "weight": 1.0, "golden": float(C["golden"]),
                "family": [float(x) for x in C["family"]],
                "lattice": {k: float(C[k]) for k in ("S1", "S2", "S1+S2")},
                "routes": {k: float(C[k]) for k in ("rigorous", "generous", "calibrated", "hedge", "cutoff", "k5")}}
    figures = [comp(C1, "C1 North Arm unmonitored dark hours"), comp(C2, "C2 East Passage monitored unavailable hours")]
    figures += [{"id": n, "block": "ask", "member": n, "weight": 1.0, "ecf": False} for n in NAMES]
    return {"task": "task33", "call": "top_k", "k": 2, "v4_hardened": True, "members": members, "stumps": stumps,
            "lattice": {k: mp(F[k]) for k in ("S1", "S2", "S1+S2")}, "falsification": fal, "run_routes": rr,
            "figures": figures}


def _earn_range(golden, family):
    lo, hi = min(list(family) + [golden]), max(list(family) + [golden]); w = hi - lo
    return golden - 1.5 * (golden - (lo - 0.25 * w)), golden + 1.5 * (hi + 0.25 * w - golden)


def price(spec, mmap, c1, c2):
    """a route's score on the house rubric and on the v4-ECF rubric: its member figures from mmap, the two
    components from c1 and c2."""
    lat = {corelib._key(k.split("+")): v for k, v in spec["lattice"].items()}
    figs, _ = corelib._figures(spec, lat)
    gc = corelib._calls(spec, {m: spec["members"][m]["golden"] for m in spec["members"]})
    right = corelib._calls(spec, mmap) == gc
    val = lambda f: mmap[f["member"]] if f["member"] is not None else (c1 if f["id"].startswith("C1") else c2)
    return corelib._score(figs, right, val), corelib._score_v4(figs, right, val, apply_ecf=True), right


def k_rows(o, spec):
    F = o["F"]; C1, C2 = o["C1"], o["C2"]; rows = []
    e1 = _earn_range(C1["golden"], C1["family"]); e2 = _earn_range(C2["golden"], C2["family"])
    inn = lambda x, e: e[0] <= x <= e[1]
    gc = tuple(sorted(np.argsort(-F["golden"])[:2]))
    call = lambda v: tuple(sorted(np.argsort(-v)[:2]))
    k1 = o["K1"]
    rows.append(("K1 control groups read neither component", not inn(k1["S1"], e1) and not inn(k1["S2"], e2),
                 "North Arm's monitored lights against its unmonitored (the same outages, seen the night they fail) read "
                 "C1 as %.0f h (earned %.0f to %.0f); East Passage's lanterns that never ran low against those that did "
                 "(the same telemetry) read C2 as %.0f h (earned %.0f to %.0f)" % (k1["S1"], e1[0], e1[1], k1["S2"], e2[0], e2[1])))
    ok2 = C1["S1"] < e1[0] and C1["over"] > e1[1] and C2["S2"] < e2[0] and C2["over"] > e2[1]
    rows.append(("K2 each stump misses on both sides", ok2,
                 "C1 %.0f lost (from the report or find), %.0f over (from the last known good), earned %.0f to %.0f; "
                 "C2 %.0f lost (LIT as lit), %.0f over (the top of the range), earned %.0f to %.0f" % (
                     C1["S1"], C1["over"], e1[0], e1[1], C2["S2"], C2["over"], e2[0], e2[1])))
    land1 = [k for k, v in C1["rule"].items() if inn(v, e1)]; land2 = [k for k, v in C2["rule"].items() if inn(v, e2)]
    both = [h for h in C1["hedge_fam"] if inn(C1["hedge_fam"][h], e1) and inn(C2["hedge_fam"][h], e2)]
    rows.append(("K3 rules of thumb miss each component", not land1 and not land2 and not both,
                 "C1 at %s; C2 at %s; %s" % (
                     ", ".join("%s %.0f" % kv for kv in C1["rule"].items()), ", ".join("%s %.0f" % kv for kv in C2["rule"].items()),
                     ("lands: " + ", ".join(land1 + land2)) if (land1 or land2) else "every setting misses") +
                 ("; a hedge earns both components at %s" % both if both else "; no hedge strength earns both components")))
    fams = {"S1 placed a share f of the interval back": [k for k in o["fam_routes"] if "share" in k and "interval" in k],
            "both corrections at a fraction h": [k for k in o["fam_routes"] if k.startswith("hedge:") and "per cent" in k],
            "one pair for every lantern": [k for k in o["fam_routes"] if "one pair for every lantern" in k]}
    hits = {lab: [k for k in ks if call(o["fam_routes"][k]) == gc] for lab, ks in fams.items()}
    rows.append(("K4 no single strength files the call", not any(hits.values()),
                 "; ".join("%s: %d settings, %d file the call" % (lab, len(fams[lab]), len(hits[lab])) for lab in fams)))
    h5, v5, r5 = price(spec, {n: float(F["k5"][j]) for j, n in enumerate(NAMES)}, C1["k5"], C2["k5"])
    rows.append(("K5 the best simple estimator", not r5 and h5 <= 50 and v5 <= 50,
                 "a constant report chance per district and the record's battery-save level carried forward files %s "
                 "and earns %.0f (house) and %.0f (v4)" % (", ".join(NAMES[j] for j in call(F["k5"])), h5, v5)))
    out = []
    for f in spec["figures"]:
        if f.get("member"):
            m = spec["members"][f["member"]]; g, fam, t = m["golden"], m["family"], m["truth"]
        else:
            g, fam = f["golden"], f["family"]; t = C1["truth"] if f["id"].startswith("C1") else C2["truth"]
        lo, hi = min(fam + [g]), max(fam + [g]); w = hi - lo
        if not (lo - 0.25 * w <= t <= hi + 0.25 * w):
            out.append(f["id"])
    rows.append(("K6 every truth inside its band", not out,
                 ("all %d graded figures" % len(spec["figures"])) + (("; outside: " + ", ".join(out)) if out else "") +
                 "; the S1 fit from two starts lands C1 %s; a restart from the optimum moves the fit's log-likelihood by %.2g" % (
                     " and ".join("%.0f" % x for x in o["start_c1"]), o["restart_gap"])))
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
    for k in o["hw_parts"]:
        h, v, r = price(spec, {n: float(F["hw:" + k][j]) for j, n in enumerate(NAMES)}, C1["hw"][k], C2["hw"][k])
        hw.append((k, h, v, r))
    for lab, mm, c1, c2 in (("each stump's one-step fix (half way, the maker's setting)", F["halfway"], C1["one_fact"], C2["one_fact"]),
                            ("both corrections at half strength", o["fam_routes"]["hedge:50 per cent of the full correction"], C1["hedge_fam"][0.5], C2["hedge_fam"][0.5])):
        h, v, r = price(spec, {n: float(mm[j]) for j, n in enumerate(NAMES)}, c1, c2)
        hw.append((lab, h, v, r))
    rows.append(("K halfway routes priced", all(h <= 50 and v <= 50 for _, h, v, _ in hw),
                 "; ".join("%s: %s call, %.0f house, %.0f v4" % (lab, "right" if r else "wrong", h, v) for lab, h, v, r in hw)))
    return rows


def _seed_line(seed):
    o = core(seed)
    spec = build_spec(o)
    rows, level = corelib.check(spec)
    kr = k_rows(o, spec)
    F = o["F"]; gi = list(np.argsort(-F["golden"])[:2]); oth = [j for j in range(ND) if j not in gi]
    marg = (o["famF"][:, gi].min(1) - o["famF"][:, oth].max(1)).min()
    fails = [r[0] for r in rows if r[1] == "FAIL"] + [r[0] for r in kr if not r[1]]
    e = corelib.earnings(spec)
    C1, C2 = o["C1"], o["C2"]
    ex = {}
    for lab, k, c1, c2 in (("K5", "k5", C1["k5"], C2["k5"]), ("calibrated", "calibrated", C1["calibrated"], C2["calibrated"]),
                           ("maker's setting", "one_fact_S2", C1["golden"], C2["one_fact"])):
        ex[lab] = price(spec, {n: float(F[k][j]) for j, n in enumerate(NAMES)}, c1, c2)[0]
    ex["halfway max"] = max(price(spec, {n: float(F["hw:" + k][j]) for j, n in enumerate(NAMES)}, C1["hw"][k], C2["hw"][k])[0]
                            for k in o["hw_parts"])
    e["earn"].update(ex)
    return seed, level, fails, marg, e["earn"], o["secs"]


def sweep(seeds=range(11, 19)):
    import multiprocessing as mp_
    with mp_.Pool(4) as pool:
        res = pool.map(_seed_line, list(seeds))
    ok = 0
    for seed, level, fails, marg, earn, secs in res:
        ok += bool(level) and not fails
        print("seed %d  %s  nearest battery approach %.3f  %s  (%.0f s)%s" % (
            seed, ("level %d" % level) if level else "FAIL", marg,
            ", ".join("%s %.0f" % (k, v) for k, v in sorted(earn.items())), secs,
            ("  failing: " + "; ".join(fails)) if fails else ""))
    print("SWEEP %d of %d seeds pass" % (ok, len(res)))
    return ok


def print_tables(o, spec):
    """the world's counts, the admission tests of the battery, and the figures each route files (the note copies
    these)."""
    W = o["W"]; ev = W["ev"]; um = ev[:, 3] < 2
    print("World: %d aids, %d unmonitored lights and %d monitored lanterns (%d with a panel-to-draw ratio under 1.5, "
          "%d with a battery-save night in the record); %d unmonitored outages in the record (%d reported, %d found at "
          "a round), %d lantern faults; %d lantern nights" % (
              W["NA"], int((~W["mon"]).sum()), int(W["mon"].sum()), int((W["ratio"] < 1.5).sum()),
              int((W["dim"] > 0).any(1).sum()), int(um.sum()), int((ev[:, 3] == 1).sum()), int((ev[:, 3] == 0).sum()),
              int((ev[:, 3] == 2).sum()), int(W["mon"].sum()) * T))
    print("Battery: %d S1 conventions crossed with %d S2 conventions" % (len(o["s1fam"]), len(o["s2fam"])))
    print("Battery admissions (a rebuild is admitted unless its own test refuses it)")
    for lab, rows in (("S1", o["adm1"]), ("S2", o["adm2"])):
        for name, stat, p, ok in rows:
            print("  %s  %-62s %s  %s" % (lab, name[:62], ("stat %.2f" % stat) if stat is not None else "         ",
                                          "admitted" if ok else "refused"))
    F, C1, C2 = o["F"], o["C1"], o["C2"]
    print("\nFigures (percentage points over target; C1 and C2 in hours)")
    rows = [("truth", F["truth"], C1["truth"], C2["truth"]), ("golden", F["golden"], C1["golden"], C2["golden"])]
    for k in ("S1", "S2", "S1+S2", "rigorous", "generous", "calibrated", "hedge", "cutoff", "k5"):
        rows.append((k, F[k], C1.get(k, np.nan), C2.get(k, np.nan)))
    rows.append(("one_fact_S1", F["one_fact_S1"], C1["one_fact"], C2["golden"]))
    rows.append(("one_fact_S2", F["one_fact_S2"], C1["golden"], C2["one_fact"]))
    pr = o["partial_routes"]
    rows.append(("S2 pair, rec.", pr["S2 pair right, the record's level carried forward"], C1["golden"], C2["rec"]))
    rows.append(("S1 prevalence", pr["S1 by prevalence, S2 right"], C1["calibrated"], C2["golden"]))
    for k in o["hw_parts"]:
        short_lab = {"maker's": "S2 maker", "one fitted": "S2 pooled", "dated half": "S1 half way", "prevalence": "S1 prev",
                     "constant": "S1 constant", "mean traffic": "S1 rec mean"}
        lab = next(v for kk, v in short_lab.items() if kk in k)
        rows.append(("hw " + lab, F["hw:" + k], C1["hw"][k], C2["hw"][k]))
    print("%-14s" % "" + " ".join("%7s" % n[:7] for n in NAMES) + "      C1     C2  house v4  call")
    for lab, v, c1, c2 in rows:
        top = sorted(np.argsort(-v)[:2])
        h, v4, _ = price(spec, {n: float(v[j]) for j, n in enumerate(NAMES)}, c1, c2)
        print("%-14s" % lab + " ".join("%7.2f" % x for x in v) + " %7.0f %6.0f  %5.0f %3.0f  %s" % (
            c1, c2, h, v4, ", ".join(NAMES[t] for t in top)))
    fam = o["famF"]
    print("%-14s" % "family lo" + " ".join("%7.2f" % x for x in fam.min(0)))
    print("%-14s" % "family hi" + " ".join("%7.2f" % x for x in fam.max(0)))
    print("C1 family %.0f to %.0f; C2 family %.0f to %.0f; %d variants" % (min(C1["family"]), max(C1["family"]),
          min(C2["family"]), max(C2["family"]), len(fam)))
    print()


def main():
    if "--sweep" in sys.argv:
        ok = sweep()
        sys.exit(0 if ok >= 6 else 1)
    o = core(SEED)
    spec = build_spec(o)
    kr = k_rows(o, spec)
    print_tables(o, spec)
    for name, ok, detail in kr:
        print("%-4s  %-40s %s" % ("PASS" if ok else "FAIL", name, detail))
    print()
    rc = corelib.run(spec)
    kfail = sum(1 for r in kr if not r[1])
    if kfail:
        print("K FAIL: %d K rows fail" % kfail)
    sys.exit(rc or (1 if kfail else 0))


if __name__ == "__main__":
    main()
