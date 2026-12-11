#!/usr/bin/env python3
"""task33 core, architecture 3: Lorne Firth Council's flood-alert load in 2027, town by town.

The council's flood warning service alerts eight towns from three instruments: tide gauges (an alert tide is a high
water that reaches the town's alert level), river gauges (an alert flood is a town peak at or above the warning flow)
and tipping-bucket rain gauges (an alert storm is a storm whose wettest 60 minutes reach the town's surface-water
threshold). A town expected to take 8.0 or more alerts in 2027, all three kinds together, joins the Frequent Alert
Programme (flood wardens and property protection). The 2027 load is a forward figure no record holds.

Three independent steps, all hard (level 5, profile pairs: no single short route moves the call, any two do):
  R1 coastal (S1, against): the 2027 tide at Brackley Quay, Carran and Dunlin Bay, inside the firth whose shipping
     channel the port dredged in 2021 to 2023, let silt up in 2024 to 2026 and dredges back to 11.5 m in April 2027
     (the tidal range grows with depth). The hydrographic office's 2027 tables (its 2022 analysis), a harmonic analysis
     of the latest year and the observed count since 2022 all carry a shallower channel than 2027's; the golden fits
     each quarter's nodal-corrected amplitude against the surveyed depth and reads it at the 2027 dredging plan.
  R2 river (S2, who): Brackley Quay's and Elmsford's gauges started in 2019 (eight dry years); the 40-year upstream gauge
     carries the history. An ordinary regression of town peaks on upstream peaks shrinks the extended floods and keeps
     only the storms the upstream gauge saw; the golden extends the paired floods with a variance-keeping line (MOVE.1)
     and adds the town's own tributary floods (town peaks with no upstream peak) at their own rate and size.
  R3 surface water (S3, what): each tipping bucket loses water while it tips, more at high intensity and more as its
     pivot wears. The tips at 0.2 mm or the maker's new-bucket correction understate the wettest hour; the field checks
     (monthly since 2022) held as one loss for the whole record overstate it; the golden runs each gauge's loss from
     the maker's new-bucket figure at installation along the wear its checks show, minute by minute.
Each step owns two graded figures (its alert count at two towns); the town total combines the three and is not graded.

`python3 core.py` prints the core and ends on corelib. Arithmetic on the world's own arrays: nothing reads a prompt.
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"), "/home/user/sulphur/.claude/skills/stumping"):
    if os.path.exists(os.path.join(p, "corelib.py")):
        sys.path.insert(0, p)
        break
import corelib  # noqa: E402

SEED = 33
LINE = 8.0
NAMES = {"A": "Arnmouth", "B": "Brackley Quay", "C": "Carran", "D": "Dunlin Bay", "E": "Elmsford",
         "F": "Fennick", "G": "Glenarrow", "H": "Hallowmoss"}
TOWNS = sorted(NAMES)


def rng(*k):
    return np.random.default_rng([SEED] + list(k))


# =====================================================================================================  coastal
CYCLE_H = 12.4206012
YR = 365.2425
REC0, REC1, FWD = 2012.0, 2027.0, 2027.0          # tide gauges 2012 to 2026; the forward year 2027
OFFICE0, OFFICE1 = 2022.0, 2023.0                 # the hydrographic office's 2027 tables: constants from its 2022 analysis
COAST = {
    #     amplitude, depth response per m, surge scale, relative sea-level trend m/yr, MSL 2020
    "A": dict(a=2.05, gam=0.0, sc=1.20, tr=0.0040, m0=0.08, deep=False, target=10.0),
    "B": dict(a=1.85, gam=0.012, sc=1.00, tr=0.0055, m0=0.10, deep=True, target=4.75),
    "C": dict(a=2.10, gam=0.010, sc=1.08, tr=0.0050, m0=0.11, deep=True, target=5.6),
    "D": dict(a=1.70, gam=0.010, sc=0.92, tr=0.0032, m0=0.07, deep=True, target=5.0),
}
# the port's channel: maintained depth (m below chart datum) after each autumn campaign; siltation between them
CAMPAIGNS = [(2021.75, 9.0), (2022.75, 10.2), (2023.75, 11.5)]   # the capital dredge, then no maintenance 2024-26
PLAN_2027 = [(2027.30, 11.5)]                     # the 2027 plan: the maintenance dredge back to 11.5 m in April
DESIGN_DEPTH = 13.5                               # the programme's final design depth (2029 phase)
D_BASE, SILT = 8.0, 0.70                          # pre-programme depth; siltation m per year after a campaign


def depth(t, plan=True):
    t = np.asarray(t, float)
    d = np.full(t.shape, D_BASE)
    last = np.full(t.shape, 1990.0)
    for (tc, dc) in CAMPAIGNS + (PLAN_2027 if plan else []):
        hit = t >= tc
        d = np.where(hit, dc, d)
        last = np.where(hit, tc, last)
    return d - np.where(last > 2000, SILT * (t - last), 0.0)


def nodal(t):
    return 1.0004 - 0.0373 * np.cos(2 * np.pi * (t - 2025.1) / 18.613)


def shape(t, c):
    """the HW height per metre of amplitude, the M2 nodal factor on the whole pattern: spring-neap, perigee, the
    declinational (diurnal) inequality between alternate high waters."""
    sn = np.cos(2 * np.pi * t * YR / 14.7653)
    pg = np.cos(2 * np.pi * t * YR / 27.5546 + 0.7)
    dec = np.cos(2 * np.pi * t * YR / 13.6608 + 1.1)
    return nodal(t) * (1.0 + 0.30 * sn + 0.08 * pg + 0.10 * np.where(c % 2 == 0, 1.0, -1.0) * dec)


def hw_basis(t, c, extra=False):
    """the solver's harmonic basis for the high waters: spring-neap, anomalistic month and the declinational
    inequality (alternate high waters), each as a cosine and a sine; with extra, annual and semi-annual terms."""
    days = (np.asarray(t, float) - 2000.0) * YR
    sn, pg, dc = 2 * np.pi * days / 14.7653, 2 * np.pi * days / 27.5546, 2 * np.pi * days / 13.6608
    par = np.where(np.asarray(c) % 2 == 0, 1.0, -1.0)
    cols = [np.ones_like(days), np.cos(sn), np.sin(sn), np.cos(pg), np.sin(pg), par * np.cos(dc), par * np.sin(dc)]
    if extra:
        yr = 2 * np.pi * (np.asarray(t, float) - 2000.0)
        cols += [np.cos(yr), np.sin(yr), np.cos(2 * yr), np.sin(2 * yr)]
    return np.stack(cols, 1)


PRE = 2021.75                                     # the capital dredge's first campaign


def fit_pattern(w, msl, form="fit", iters=6):
    """the high-water pattern a harmonic analysis of the record identifies: (HW - MSL) over the M2 nodal factor on
    the basis, each calendar quarter's amplitude scaling it, the two fitted in turn; normalised to a unit mean.
    form fit: the whole record; pre: the years before the programme; extra: with annual and semi-annual terms."""
    extra = form == "extra"
    nf = nodal(T_REC)
    y = (w["hw"] - msl(T_REC)) / nf
    X = hw_basis(T_REC, C_REC, extra)
    q = np.floor(T_REC * 4) / 4
    uq, inv = np.unique(q, return_inverse=True)
    m = (T_REC < PRE) if form == "pre" else np.ones(T_REC.size, bool)
    A = np.array([y[inv == i].mean() for i in range(uq.size)])
    for _ in range(iters):
        cf, *_ = np.linalg.lstsq(X[m], (y / A[inv])[m], rcond=None)
        cf = cf / cf[0]
        shp = X @ cf
        A = np.array([np.dot(y[inv == i], shp[inv == i]) / np.dot(shp[inv == i], shp[inv == i])
                      for i in range(uq.size)])
    return cf, (lambda t, c: nodal(t) * (hw_basis(t, c, extra) @ cf))


def hw_pattern(w, msl, form="fit"):
    """the pattern as a function of (time, cycle): exact is the world's own (the office's harmonic constants)."""
    if form == "exact":
        return shape
    key = (form, round(float(msl(2020.0)), 10), round(float(msl(2021.0)), 10))
    cache = w.setdefault("_pat", {})
    if key not in cache:
        cache[key] = fit_pattern(w, msl, form)
    return cache[key][1]


def spring_neap_ratio(w, form="fit"):
    cf = fit_pattern(w, msl_fit(w), form)[0]
    return float(math.hypot(cf[1], cf[2]))


def cycles(t0, t1):
    n0 = int(math.ceil((t0 - 2000.0) * YR * 24 / CYCLE_H))
    n1 = int(math.floor((t1 - 2000.0) * YR * 24 / CYCLE_H))
    c = np.arange(n0, n1)
    return c, 2000.0 + c * CYCLE_H / 24.0 / YR


def winter(t):
    m = ((t - np.floor(t)) * 12).astype(int)      # 0 = January
    return (m <= 2) | (m >= 9)                     # October to March


def surges(r, t, sc):
    w = winter(t)
    sig = np.where(w, 0.135, 0.070) * sc
    p = np.where(w, 0.055, 0.012)
    s = sig * r.standard_normal(t.size)
    storm = r.random(t.size) < p
    s = s + storm * r.exponential(0.27, t.size) * sc
    return s


def mean_surge(t, sc):
    """the season's mean surge: the storms' set-up (the ordinary surge averages to nothing)."""
    return np.where(winter(t), 0.055, 0.012) * 0.27 * sc


C_REC, T_REC = cycles(REC0, REC1)
C_FWD, T_FWD = cycles(FWD, FWD + 1.0)
W_FWD = winter(T_FWD)


def coastal_world():
    W = {}
    for k, p in COAST.items():
        r = rng(1, ord(k))
        G = (1.0 + p["gam"] * (depth(T_REC) - D_BASE)) if p["deep"] else np.ones(T_REC.size)
        H = p["a"] * G * shape(T_REC, C_REC)
        msl = p["m0"] + p["tr"] * (T_REC - 2020.0)
        s = surges(r, T_REC, p["sc"])
        hw = msl + H + s + 0.008 * r.standard_normal(T_REC.size)
        # monthly mean sea level as the gauge's hourly record gives it: the month's mean surge (the storm season's
        # set-up) and a month's noise ride on the trend
        months = np.arange(int(REC0 * 12), int(REC1 * 12)) / 12.0 + 1 / 24.0
        mm = (p["m0"] + p["tr"] * (months - 2020.0) + mean_surge(months, p["sc"])
              + 0.035 * r.standard_normal(months.size))
        # the truth of 2027
        Gf = (1.0 + p["gam"] * (depth(T_FWD) - D_BASE)) if p["deep"] else np.ones(T_FWD.size)
        Hf = p["a"] * Gf * shape(T_FWD, C_FWD)
        mf = p["m0"] + p["tr"] * (T_FWD - 2020.0)
        big = rng(11, ord(k))
        tw = np.concatenate([np.full(400000, 2020.0 + 0.05), np.full(400000, 2020.55)])   # January, July
        sb = surges(big, tw, p["sc"])
        W[k] = dict(H=H, msl=msl, s=s, hw=hw, months=months, mm=mm, Hf=Hf, mf=mf,
                    sbw=np.sort(sb[:400000]), sbs=np.sort(sb[400000:]))
        W[k]["tab"] = office_tables(k, W[k])
    return W


TAB_OFF = {"A": 2.71, "B": 2.94, "C": 3.08, "D": 2.43}   # chart datum: the predictions file gives heights above it
TAB_DP = 2                                                 # to the centimetre (the office's predictions file)


def office_tables(k, w):
    """the hydrographic office's 2027 predicted high waters, in the gauge record's datum, as the tables print them:
    its 2022 analysis (the amplitude of 2022 on its full harmonic constants) on 2027's astronomy, to the centimetre."""
    msl = msl_fit(w)
    a = office_amp(w, msl)
    h = msl(T_FWD) + a * shape(T_FWD, C_FWD)
    return np.round((h + TAB_OFF[k]) * 10.0 ** TAB_DP) / 10.0 ** TAB_DP - TAB_OFF[k]


def office_amp(w, msl):
    tq, aq = quarter_amps(w, msl, 4, "exact")
    return float(np.mean(aq[(tq >= OFFICE0) & (tq < OFFICE1)]))


def surv_emp(sorted_s, x, tail=0.97):
    """P(s >= x) from a sorted sample, with an exponential tail past its 97th percentile."""
    n = sorted_s.size
    q = sorted_s[int(tail * n)]
    beta = max(np.mean(sorted_s[sorted_s > q] - q), 1e-3)
    p = 1.0 - np.searchsorted(sorted_s, x, side="left") / n
    return np.where(x > q, (1 - tail) * np.exp(-(x - q) / beta), p)


def alert_level(k, W):
    """the street level that alerts: set so the world's 2027 expectation is the town's coastal target."""
    w = W[k]
    lo, hi = 0.0, 5.0
    for _ in range(60):
        A = 0.5 * (lo + hi)
        e = coastal_truth(w, A)
        lo, hi = (A, hi) if e > COAST[k]["target"] else (lo, A)
    return round(0.5 * (lo + hi), 2)


def coastal_truth(w, A):
    x = A - w["mf"] - w["Hf"]
    return float(np.sum(np.where(W_FWD, surv_emp(w["sbw"], x), surv_emp(w["sbs"], x))))


# ---- estimators on what the gauges, the office tables and the depth surveys hold
def msl_fit(w, last=None):
    m, y = w["months"], w["mm"]
    if last:
        sel = m >= REC1 - last
        m, y = m[sel], y[sel]
    b, a = np.polyfit(m - 2020.0, y, 1)
    return lambda t: a + b * (t - 2020.0)


def quarter_amps(w, msl, per=4, pat="fit"):
    """each period's analysis: the amplitude that fits (HW - MSL) on the high-water pattern the record identifies."""
    q = np.floor(T_REC * per) / per
    sh = hw_pattern(w, msl, pat)(T_REC, C_REC)
    y = w["hw"] - msl(T_REC)
    uq = np.unique(q)
    amps = np.array([np.sum(y[q == u] * sh[q == u]) / np.sum(sh[q == u] ** 2) for u in uq])
    return uq + 0.5 / per, amps


def survey_depth(t):
    """the half-yearly hydrographic surveys average to the maintained depth of the quarter."""
    return depth(t, plan=False)


def tide_model(w, kind, per=4, form="linear", since=None, msl=None, pat="fit"):
    """returns (amplitude path on the record's cycles, amplitude path on 2027's cycles)."""
    msl = msl or msl_fit(w)
    tq, aq = quarter_amps(w, msl, per, pat)
    if kind == "office":         # the office's 2027 tables: the constants of its 2022 analysis, held for every year
        a = float(np.mean(aq[(tq >= OFFICE0) & (tq < OFFICE1)]))
        return np.full(T_REC.size, a), np.full(T_FWD.size, a)
    if kind == "const":          # an open-coast gauge: one analysis of the whole record
        a = float(np.mean(aq))
        return np.full(T_REC.size, a), np.full(T_FWD.size, a)
    if kind == "latest":         # a harmonic analysis of the latest year, held for 2027
        a = float(np.mean(aq[tq >= REC1 - 1.0]))
        return np.interp(T_REC, tq, aq), np.full(T_FWD.size, a)
    if kind == "window":         # the analysis on the window since a cut, held for 2027
        a = float(np.mean(aq[tq >= since]))
        return np.interp(T_REC, tq, aq), np.full(T_FWD.size, a)
    # the golden: amplitude against the surveyed depth, read at the 2027 plan (or a stated depth)
    dq = survey_depth(tq)
    sel = tq >= (since or 0)
    if form == "linear":
        X = dq
    elif form == "log":
        X = np.log(dq)
    else:
        X = dq
    if form == "quad":
        cf = np.polyfit(X[sel], aq[sel], 2)
        f = lambda d: np.polyval(cf, d)
    else:
        b, a0 = np.polyfit(X[sel], aq[sel], 1)
        f = (lambda d: a0 + b * np.log(d)) if form == "log" else (lambda d: a0 + b * d)
    if kind == "design":
        return f(survey_depth(T_REC)), np.full(T_FWD.size, float(f(DESIGN_DEPTH)))
    return f(survey_depth(T_REC)), f(depth(T_FWD))


def coastal_est(w, A, kind="golden", per=4, form="linear", since=None, tail=0.97, season="std",
                mslw=None, surge_ref=None, pat="fit", fwd="tables"):
    """pat: the record's high-water pattern (fitted on the whole record, before the programme, or with seasonal
    terms); fwd: 2027's high-water pattern, the office's tables rescaled from the office's 2022 amplitude to the
    amplitude the route reads for 2027 (tables), or the record's fitted pattern carried forward (fit)."""
    msl = msl_fit(w, mslw)
    P = hw_pattern(w, msl, pat)
    arec, afwd = tide_model(w, kind, per, form, since, msl, pat)
    if surge_ref is not None:
        arec = surge_ref
    s = w["hw"] - msl(T_REC) - arec * P(T_REC, C_REC)
    if fwd == "tables":
        tq, aq = quarter_amps(w, msl, per, pat)
        a_off = float(np.mean(aq[(tq >= OFFICE0) & (tq < OFFICE1)]))
        Hf = afwd / a_off * (w["tab"] - msl(T_FWD))
    else:
        Hf = afwd * P(T_FWD, C_FWD)
    wr = winter(T_REC) if season == "std" else (lambda t: ((((t - np.floor(t)) * 12).astype(int) <= 1)
                                                         | (((t - np.floor(t)) * 12).astype(int) >= 10)))(T_REC)
    sw, ss = np.sort(s[wr]), np.sort(s[~wr])
    x = A - msl(T_FWD) - Hf
    wf = W_FWD if season == "std" else (lambda t: ((((t - np.floor(t)) * 12).astype(int) <= 1)
                                                 | (((t - np.floor(t)) * 12).astype(int) >= 10)))(T_FWD)
    return float(np.sum(np.where(wf, surv_emp(sw, x, tail), surv_emp(ss, x, tail))))


def coastal_direct(w, A, years=5):
    sel = T_REC >= REC1 - years
    return float(np.sum(w["hw"][sel] >= A)) / years


# =====================================================================================================  river
RIVER = {
    #   slope on upstream, town noise, frontal events/yr, tributary events/yr, their mean and spread, target
    "B": dict(beta=0.80, se=0.26, lf=6.0, lc=3.4, mc=0.15, sc=0.45, target=3.6),
    "E": dict(beta=0.90, se=0.30, lf=7.0, lc=2.8, mc=0.10, sc=0.45, target=6.0),
    "F": dict(beta=0.85, se=0.28, lf=6.0, lc=1.5, mc=0.00, sc=0.40, target=2.3),
    "H": dict(beta=0.95, se=0.25, lf=8.0, lc=2.0, mc=0.05, sc=0.40, target=8.6),
}
SX = 0.50                       # upstream peaks, log units about their long-run mean
Y0, Y1, OV0 = 1987, 2027, 2019  # the upstream record; the town gauges at B and E from 2019
DRY = (0.62, -0.18)             # 2021 to 2026: fewer frontal floods and smaller (rate factor, log shift)


def river_world():
    W = {}
    for k, p in RIVER.items():
        r = rng(2, ord(k))
        ev = []
        for y in range(Y0, Y1):
            dry = y >= OV0
            n = r.poisson(p["lf"] * (DRY[0] if dry else 1.0))
            x = SX * r.standard_normal(n) + (DRY[1] if dry else 0.0)
            yy = p["beta"] * x + p["se"] * r.standard_normal(n)
            for a, b in zip(x, yy):
                ev.append((y, 1, a, b))
            nc = r.poisson(p["lc"] * (0.9 if dry else 1.0))
            for b in p["mc"] + p["sc"] * r.standard_normal(nc):
                ev.append((y, 0, np.nan, b))
        ev = np.array(ev, float)
        W[k] = dict(year=ev[:, 0], fr=ev[:, 1] == 1, x=ev[:, 2], y=ev[:, 3])
    return W


def river_truth(k, w_level):
    p = RIVER[k]
    nd = Y1 - OV0
    lf = p["lf"] * ((Y1 - Y0 - nd) + nd * DRY[0]) / (Y1 - Y0)
    sd = math.sqrt(p["beta"] ** 2 * SX ** 2 + p["se"] ** 2)
    # the long-run mixture of normal and dry years
    pn = 0.5 * math.erfc((w_level - 0.0) / sd / math.sqrt(2))
    pd = 0.5 * math.erfc((w_level - p["beta"] * DRY[1]) / sd / math.sqrt(2))
    wn, wd = (Y1 - Y0 - nd) * p["lf"], nd * p["lf"] * DRY[0]
    fr = lf * (wn * pn + wd * pd) / (wn + wd)
    lc = p["lc"] * ((Y1 - Y0 - nd) + nd * 0.9) / (Y1 - Y0)
    pc = 0.5 * math.erfc((w_level - p["mc"]) / p["sc"] / math.sqrt(2))
    return fr + lc * pc


def warn_level(k):
    lo, hi = -1.0, 3.0
    for _ in range(60):
        m = 0.5 * (lo + hi)
        lo, hi = (m, hi) if river_truth(k, m) > RIVER[k]["target"] else (lo, m)
    return round(0.5 * (lo + hi), 3)


def _pnorm_ge(w, m, s):
    return 0.5 * math.erfc((w - m) / s / math.sqrt(2))


def river_est(w, wl, kind="golden", tail="normal", local="normal", overlap=None):
    """the 2027 expected alert floods at a town gauge from the 40-year upstream record."""
    yrs = Y1 - Y0
    ov = w["year"] >= (overlap or OV0)
    fr = w["fr"]
    xo, yo = w["x"][ov & fr], w["y"][ov & fr]
    xl = w["x"][fr & ~ov]
    if kind in ("long",):           # a long-record gauge: its own 40 years
        ys = w["y"][fr]
        rate_f = ys.size / yrs
        m, s = float(np.mean(ys)), float(np.std(ys, ddof=1))
        frn = rate_f * _pnorm_ge(wl, m, s) if tail == "normal" else float(np.sum(ys >= wl)) / yrs
        yc = w["y"][~fr]
        cn = (yc.size / yrs) * _pnorm_ge(wl, float(np.mean(yc)), float(np.std(yc, ddof=1))) if local == "normal" else float(np.sum(yc >= wl)) / yrs
        return frn + cn
    if kind == "direct":            # the town gauge's own years
        nyr = Y1 - (overlap or OV0)
        return float(np.sum(w["y"][ov] >= wl)) / nyr
    mx, sx_ = float(np.mean(xo)), float(np.std(xo, ddof=1))
    my, sy = float(np.mean(yo)), float(np.std(yo, ddof=1))
    rho = float(np.corrcoef(xo, yo)[0, 1])
    b_ols = rho * sy / sx_
    res = float(np.std(yo - (my + b_ols * (xo - mx)), ddof=2))
    if kind in ("golden", "move_paired", "over"):
        sy_use = sy
        if kind == "over":          # the town's whole spread (tributary floods included) on the paired line
            sy_use = float(np.std(w["y"][ov], ddof=1))
        yl = my + (sy_use / sx_) * (xl - mx)
    elif kind == "move2":           # MOVE.2: moments of the extended record matched to the long upstream record
        xa = np.concatenate([xo, xl])
        mya = my + rho * sy / sx_ * (np.mean(xa) - mx)
        sya = math.sqrt(max(sy ** 2 + rho ** 2 * sy ** 2 / sx_ ** 2 * (np.var(xa, ddof=1) - sx_ ** 2), 1e-6))
        yl = mya + sya / float(np.std(xa, ddof=1)) * (xl - float(np.mean(xa)))
    elif kind in ("ols", "ols_noise", "ols_local"):
        yl = my + b_ols * (xl - mx)
    else:
        raise ValueError(kind)
    ye = np.concatenate([yo, yl])
    rate_f = ye.size / yrs
    if kind in ("ols_noise",):      # regression with its residual spread integrated
        frn = float(np.mean([_pnorm_ge(wl, v, res) for v in yl])) * yl.size / yrs + float(np.sum(yo >= wl)) / yrs
    elif kind == "bvn":
        frn = 0.0
    elif tail == "normal":
        frn = rate_f * _pnorm_ge(wl, float(np.mean(ye)), float(np.std(ye, ddof=1)))
    else:
        frn = float(np.sum(ye >= wl)) / yrs
    if kind in ("ols", "ols_noise", "move_paired"):
        return frn
    yc = w["y"][ov & ~fr]
    nyr = Y1 - (overlap or OV0)
    if local == "normal":
        cn = (yc.size / nyr) * _pnorm_ge(wl, float(np.mean(yc)), float(np.std(yc, ddof=1)))
    else:
        cn = float(np.sum(yc >= wl)) / nyr
    return frn + cn


# =====================================================================================================  surface water
PLUV = {
    #   storms/yr, median peak mm/h, install year, new-gauge loss k0 (per mm/h), wear per year, target alerts/yr
    "A": dict(nu=14, ip=34, inst=2019.4, k0=0.00103, wr=0.00020, target=1.25),
    "B": dict(nu=16, ip=36, inst=2016.6, k0=0.0010, wr=0.00022, target=1.45),
    "C": dict(nu=22, ip=44, inst=2008.3, k0=0.00098, wr=0.00034, target=5.0),     # inst: the pivot's last renewal
    "D": dict(nu=15, ip=35, inst=2018.1, k0=0.0010, wr=0.00020, target=1.5),
    "E": dict(nu=24, ip=46, inst=2009.7, k0=0.00104, wr=0.00036, target=5.1),
    "F": dict(nu=21, ip=42, inst=2021.2, k0=0.0010, wr=0.00024, target=4.4),
    "G": dict(nu=18, ip=40, inst=2020.5, k0=0.00101, wr=0.00026, target=2.4),
    "H": dict(nu=14, ip=33, inst=2017.8, k0=0.00097, wr=0.00022, target=1.1),
}
K_MAKER = 0.0010                 # the maker's manual: the loss of a new bucket per mm/h
CHK0 = 2022.0                    # the 2022 maintenance contract: a monthly dynamic field check at every gauge
P0, P1 = 2012, 2027
NMIN = 180


def kpath(p, t):
    """the bucket's loss per mm/h: the new-bucket loss at the pivot's renewal, then wear (yearly pivots before it)."""
    return p["k0"] + p["wr"] * np.maximum(t - p["inst"], 0.0)


def storms(r, p, nyears, t0):
    n = r.poisson(p["nu"] * nyears)
    t = t0 + nyears * r.random(n)
    ipk = p["ip"] * np.exp(0.42 * r.standard_normal(n))
    tau = r.uniform(6.0, 22.0, n)
    bg = r.uniform(1.0, 4.0, n)
    tc = r.uniform(60.0, 120.0, n)
    mm = np.arange(NMIN)[None, :]
    I = ipk[:, None] * np.exp(-np.abs(mm - tc[:, None]) / tau[:, None]) + bg[:, None]       # mm/h, minute by minute
    return t, I


def max60(d):
    c = np.concatenate([np.zeros((d.shape[0], 1)), np.cumsum(d, axis=1)], axis=1)
    return np.max(c[:, 60:] - c[:, :-60], axis=1)


TIP = 0.2                        # mm a tip


def tip_times(rec_row):
    """the logger's record of one storm: each tip's time in minutes from the storm's first minute, to the second.
    The bucket starts the storm empty; rain falls evenly within a minute; a tip is the moment the recorded depth
    reaches the next multiple of 0.2 mm."""
    c1 = np.cumsum(rec_row)
    c0 = c1 - rec_row
    n = int(np.floor(c1[-1] / TIP + 1e-9))
    if n == 0:
        return np.zeros(0)
    lv = TIP * np.arange(1, n + 1)
    m = np.searchsorted(c1, lv - 1e-12)                          # the minute in which each level is reached
    frac = (lv - c0[m]) / np.maximum(rec_row[m], 1e-12)
    return np.round((m + np.clip(frac, 0.0, 1.0)) * 60.0) / 60.0


def minutes_from_tips(tt, nmin=NMIN):
    """the reader's rebuild: each tip's 0.2 mm spread evenly over the interval since the previous tip; the first tip
    of a storm (six hours or more after the previous one) counts in its own minute."""
    out = np.zeros(nmin)
    if tt.size == 0:
        return out
    out[min(int(np.floor(tt[0])), nmin - 1)] += TIP
    if tt.size > 1:
        edges = np.arange(nmin + 1, dtype=float)
        G = np.interp(edges, tt, TIP * np.arange(1, tt.size + 1))
        out += np.diff(G)
    return out


def minutes_binned(tt, nmin=NMIN):
    """the minute-binned rival: 0.2 mm for each tip in the minute it falls in."""
    out = np.zeros(nmin)
    for x in tt:
        out[min(int(np.floor(x)), nmin - 1)] += TIP
    return out


def pluvial_world():
    W = {}
    for k, p in PLUV.items():
        r = rng(3, ord(k))
        t, I = storms(r, p, P1 - P0, P0)
        d = I / 60.0
        kk = kpath(p, t)[:, None]
        rec_true = d / (1.0 + kk * I)                                # what the bucket catches, minute by minute
        tips = [tip_times(row) for row in rec_true]                  # the logger's tip times, storm by storm
        rec = np.array([minutes_from_tips(tt) for tt in tips])       # the minutes rebuilt from the tip times
        rec_bin = np.array([minutes_binned(tt) for tt in tips])
        chk_t = np.arange(CHK0, P1, 1 / 12.0) + r.uniform(0, 1 / 15.0, int(round((P1 - CHK0) * 12)))   # monthly from 2022
        chk_i = r.uniform(20.0, 150.0, chk_t.size)
        chk_v = 0.2 * (1.0 + kpath(p, chk_t) * chk_i) * (1.0 + 0.012 * r.standard_normal(chk_t.size))
        big = rng(13, ord(k))
        tb, Ib = storms(big, p, 300, P0)
        W[k] = dict(t=t, true60=max60(d), rec=rec, rec_bin=rec_bin, rec_true=rec_true, chk_t=chk_t, chk_i=chk_i,
                    chk_v=chk_v, d=d, big60=max60(Ib / 60.0))
    return W


def pluv_level(k, W):
    """the surface-water threshold that sets the world's 2027 expectation at the town's target."""
    b = np.sort(W[k]["big60"])
    n_per_year = b.size / 300.0
    want = PLUV[k]["target"] / n_per_year
    return round(float(np.quantile(b, 1 - want)), 1)


def pluv_truth(k, W, T):
    return float(np.sum(W[k]["big60"] >= T)) / 300.0


def fit_k(w, p, form="linear", since=None):
    """each gauge's loss and its wear from its own field checks."""
    age = np.maximum(w["chk_t"] - p["inst"], 0.0)
    yv = w["chk_v"] / 0.2 - 1.0
    i = w["chk_i"]
    sel = np.ones(age.size, bool) if since is None else (w["chk_t"] >= since)
    if form == "anchored":       # the golden: the maker's new-bucket loss at installation, the wear from the checks
        z = (yv - K_MAKER * i)[sel]
        xx = (i * age)[sel]
        wr = float(np.sum(z * xx) / np.sum(xx * xx))
        return lambda t: K_MAKER + wr * np.maximum(t - p["inst"], 0.0)
    if form == "anch_exp":       # the same anchor, the wear compounding
        kk = np.log(np.maximum(yv / i, 1e-5) / K_MAKER)[sel]
        b = float(np.sum(kk * age[sel]) / np.sum(age[sel] ** 2))
        return lambda t: K_MAKER * np.exp(b * np.maximum(t - p["inst"], 0.0))
    if form == "linear":
        X = np.stack([i, i * age], 1)[sel]
        cf, *_ = np.linalg.lstsq(X, yv[sel], rcond=None)
        return lambda t: cf[0] + cf[1] * np.maximum(t - p["inst"], 0.0)
    if form == "exp":
        kk = np.log(np.maximum(yv / i, 1e-5))[sel]
        b, a = np.polyfit(age[sel], kk, 1)
        return lambda t: np.exp(a + b * np.maximum(t - p["inst"], 0.0))
    if form == "mean":
        kbar = float(np.sum((yv * i)[sel]) / np.sum((i * i)[sel]))
        return lambda t: np.full(np.shape(t), kbar)
    if form == "latest":
        kl = float(np.median((yv / i)[-12:]))
        return lambda t: np.full(np.shape(t), kl)
    raise ValueError(form)


def correct_minutes(rec, kt, grain=1):
    """invert the tip loss: rec = d / (1 + k * 60 d)  so  d = rec / (1 - 60 k rec)."""
    if grain > 1:
        n = rec.shape[1] // grain
        rr = rec[:, :n * grain].reshape(rec.shape[0], n, grain).sum(axis=2)
        dd = rr / np.maximum(1.0 - 60.0 / grain * kt * rr, 0.2)
        return np.repeat(dd / grain, grain, axis=1)
    return rec / np.maximum(1.0 - 60.0 * kt * rec, 0.2)


def rate_over(v, T, years, tail="exp", u_frac=0.55):
    if tail == "emp":
        return float(np.sum(v >= T)) / years
    u = u_frac * T
    ex = v[v >= u] - u
    lam = ex.size / years
    beta = max(float(np.mean(ex)), 1e-3)
    return lam * math.exp(-(T - u) / beta)


def pluv_est(w, p, T, kind="golden", form="anchored", tail="exp", grain=1, u_frac=0.55, kfix=None, cut=None):
    yrs = P1 - P0
    if kind == "nominal":
        v = max60(w["rec"])
    elif kind == "maker":
        v = max60(correct_minutes(w["rec"], K_MAKER))
    elif kind == "fixed":
        v = max60(correct_minutes(w["rec"], kfix))
    elif kind == "cutoff":       # the maker's correction applied only to minutes above a cut intensity
        rec = w["rec"]
        hot = rec * 60.0 >= cut
        v = max60(np.where(hot, correct_minutes(rec, K_MAKER), rec))
    elif kind == "hourly":       # each gauge's mean loss applied to the wettest hour as if it fell evenly
        kt = fit_k(w, p, "mean")(w["t"])
        r60 = max60(w["rec"])
        v = r60 / np.maximum(1.0 - kt * r60, 0.2)
    else:
        kt = fit_k(w, p, form)(w["t"])[:, None]
        v = max60(correct_minutes(w["rec"], kt, grain))
    return rate_over(v, T, yrs, tail, u_frac)


GOLD3 = dict(kind="golden", form="anchored")


# =====================================================================================================  the core
def main():
    CW, RW, PW = coastal_world(), river_world(), pluvial_world()
    AL = {k: alert_level(k, CW) for k in COAST}
    WL = {k: warn_level(k) for k in RIVER}
    TL = {k: pluv_level(k, PW) for k in PLUV}

    def coast(k, **kw):
        if k not in COAST:
            return 0.0
        if not COAST[k]["deep"] and kw.get("kind", "golden") in ("golden", "design"):
            kw = dict(kw, kind="const")       # an open-coast gauge outside the dredged reach: its whole record
        return coastal_est(CW[k], AL[k], **kw)

    def river(k, kind="golden", **kw):
        if k not in RIVER:
            return 0.0
        if k in ("F", "H"):
            return river_est(RW[k], WL[k], "long", **{a: b for a, b in kw.items() if a in ("tail", "local")})
        return river_est(RW[k], WL[k], kind, **kw)

    def pluv(k, kind="golden", **kw):
        return pluv_est(PW[k], PLUV[k], TL[k], kind, **kw)

    truth = {k: (coastal_truth(CW[k], AL[k]) if k in COAST else 0.0) + (river_truth(k, WL[k]) if k in RIVER else 0.0)
             + pluv_truth(k, PW, TL[k]) for k in TOWNS}

    # the three components on each route ---------------------------------------------------------------
    S1K = {"golden": dict(kind="golden"), "hurried": dict(kind="office"), "over": dict(kind="design"),
           "rigorous": dict(kind="latest"), "one_fact": dict(kind="latest")}
    S2K = {"golden": dict(kind="golden"), "hurried": dict(kind="ols"), "over": dict(kind="over"),
           "rigorous": dict(kind="ols_noise"), "one_fact": dict(kind="move_paired")}
    S3K = {"golden": GOLD3, "hurried": dict(kind="nominal"), "over": dict(kind="golden", form="mean"),
           "rigorous": dict(kind="maker"), "one_fact": dict(kind="golden", form="latest")}

    def comps(c1, c2, c3):
        return {k: (coast(k, **c1), river(k, **c2), pluv(k, **c3)) for k in TOWNS}

    def tot(cm):
        return {k: round(sum(v), 4) for k, v in cm.items()}

    G = comps(S1K["golden"], S2K["golden"], S3K["golden"])
    golden = tot(G)

    lat_c = {}
    for n in (1, 2, 3):
        import itertools
        for combo in itertools.combinations(("S1", "S2", "S3"), n):
            lat_c["+".join(combo)] = comps(S1K["hurried" if "S1" in combo else "golden"],
                                           S2K["hurried" if "S2" in combo else "golden"],
                                           S3K["hurried" if "S3" in combo else "golden"])
    over_c = {s: comps(S1K["over" if s == "S1" else "golden"], S2K["over" if s == "S2" else "golden"],
                       S3K["over" if s == "S3" else "golden"]) for s in ("S1", "S2", "S3")}
    rig_c = comps(S1K["rigorous"], S2K["rigorous"], S3K["rigorous"])
    one_c = {s: comps(S1K["one_fact" if s == "S1" else "golden"], S2K["one_fact" if s == "S2" else "golden"],
                      S3K["one_fact" if s == "S3" else "golden"]) for s in ("S1", "S2", "S3")}

    # the variant battery: each defensible rebuild of the golden's conventions, crossed over the steps ----
    V1 = [dict(kind="golden"), dict(kind="golden", form="log"), dict(kind="golden", per=12),
          dict(kind="golden", form="quad"), dict(kind="golden", since=2016.0), dict(kind="golden", tail=0.95),
          dict(kind="golden", tail=0.98), dict(kind="golden", tail=0.99), dict(kind="golden", mslw=10),
          dict(kind="golden", per=12, form="log"), dict(kind="golden", since=2018.0, tail=0.95),
          dict(kind="golden", mslw=8, form="log"),
          # 2027's high-water pattern: the record's own harmonic fit carried forward, beside the office's predictions
          dict(kind="golden", fwd="fit"), dict(kind="golden", pat="pre"), dict(kind="golden", pat="extra"),
          dict(kind="golden", pat="pre", fwd="fit"), dict(kind="golden", pat="extra", fwd="fit", form="log")]
    V2 = [dict(kind="golden"), dict(kind="move2"), dict(kind="golden", tail="emp"), dict(kind="golden", local="emp"),
          dict(kind="move2", local="emp"), dict(kind="golden", tail="emp", local="emp"), dict(kind="move2", tail="emp"),
          dict(kind="golden"), dict(kind="move2"), dict(kind="golden", local="emp"), dict(kind="move2", tail="emp", local="emp"),
          dict(kind="golden", tail="emp")]
    V3 = [GOLD3, dict(kind="golden", form="linear"), dict(GOLD3, tail="emp"),
          dict(GOLD3, grain=2), dict(GOLD3, u_frac=0.5), dict(GOLD3, u_frac=0.6),
          dict(GOLD3, grain=5, tail="emp"), dict(GOLD3, grain=5), dict(kind="golden", form="linear", u_frac=0.5),
          dict(GOLD3, grain=2, tail="emp"), dict(GOLD3, u_frac=0.65), dict(kind="golden", form="linear", tail="emp")]
    fam_c = [comps(V1[i], V2[(i * 5) % 12], V3[(i * 7) % 12]) for i in range(len(V1))]
    fam_c += [comps(V1[i], S2K["golden"], S3K["golden"]) for i in range(1, len(V1))]
    fam_c += [comps(S1K["golden"], V2[i], S3K["golden"]) for i in range(1, 12)]
    fam_c += [comps(S1K["golden"], S2K["golden"], V3[i]) for i in range(1, 12)]

    # printed refusals of rebuilds the battery does not admit
    print("battery refusals:")
    for k in ("B", "E"):
        w = RW[k]
        ov, fr = w["year"] >= OV0, w["fr"]
        xo, yo = w["x"][ov & fr], w["y"][ov & fr]
        b_ols = np.polyfit(xo, yo, 1)[0]
        fit = np.polyval(np.polyfit(xo, yo, 1), w["x"][fr & ~ov])
        print("  %s: ordinary regression's extended floods sd %.3f against the town's paired floods sd %.3f (F %.2f): "
              "refused, it shrinks the spread" % (NAMES[k], float(np.std(fit, ddof=1)), float(np.std(yo, ddof=1)),
                                                   float(np.var(yo, ddof=1) / np.var(fit, ddof=1))))
    for k in ("B", "C"):
        msl = msl_fit(CW[k])
        tq, aq = quarter_amps(CW[k], msl)
        dq = survey_depth(tq)
        r_depth = np.corrcoef(dq, aq)[0, 1]
        sel = tq < 2022.5
        print("  %s: quarterly amplitude against surveyed depth r %.2f; before the programme sd %.4f m; a constant "
              "amplitude refused (the post-2022 quarters sit %.1f sd above it)" % (
                  NAMES[k], r_depth, float(np.std(aq[sel])), float((np.mean(aq[tq > 2025.5]) - np.mean(aq[sel])) / np.std(aq[sel]))))
    for k in ("C", "E"):
        w, p = PW[k], PLUV[k]
        age = np.maximum(w["chk_t"] - p["inst"], 0.0)
        kk = (w["chk_v"] / 0.2 - 1.0) / w["chk_i"]
        b, a = np.polyfit(age, kk, 1)
        print("  %s gauge: field-check loss %.5f per mm/h at installation, wear %.6f per year (maker %.4f): one loss "
              "for the gauge's life refused (slope t %.1f)" % (NAMES[k], a, b, K_MAKER,
                                                             b / (np.std(kk - (a + b * age)) / (np.std(age) * math.sqrt(age.size)))))

    # half-year analyses: a period that holds a dredge campaign mixes two channels under one surveyed depth
    tq2 = np.floor(T_REC * 2) / 2
    straddle = sorted({float(u) for u in np.unique(tq2) for (tc, _d) in CAMPAIGNS if u < tc < u + 0.5})
    print("  half-year tide analyses: %d of the programme's periods hold a campaign (%s); refused, the quarterly "
          "analyses break at every campaign" % (len(straddle), ", ".join("%.2f" % u for u in straddle)))
    # the storm season: October and March surges sit with the winter months, not the summer ones
    for k in ("B", "C"):
        w = CW[k]
        s0 = w["hw"] - msl_fit(w)(T_REC) - tide_model(w, "golden", msl=msl_fit(w))[0] * hw_pattern(w, msl_fit(w))(T_REC, C_REC)
        mo = ((T_REC - np.floor(T_REC)) * 12).astype(int)
        sd = lambda sel: float(np.std(s0[sel]))
        print("  %s skew-surge spread: October and March %.3f m, November to February %.3f m, April to September "
              "%.3f m; a November-to-February season refused" % (NAMES[k], sd((mo == 9) | (mo == 2)),
                                                                   sd((mo <= 1) | (mo >= 10)), sd((mo >= 3) & (mo <= 8))))
    # the wear's shape: a compounding wear against the straight one, through the manual's new-bucket loss or free
    for k in ("C", "E"):
        w, p = PW[k], PLUV[k]
        yv, ii = w["chk_v"] / 0.2 - 1.0, w["chk_i"]
        ss = {f: float(np.sum((yv - fit_k(w, p, f)(w["chk_t"]) * ii) ** 2)) for f in ("anchored", "anch_exp")}
        print("  %s gauge: field checks' squared misfit, straight wear %.4f, compounding wear through the manual's "
              "new-bucket loss %.4f (ratio %.2f); refused" % (NAMES[k], ss["anchored"], ss["anch_exp"],
                                                             ss["anch_exp"] / ss["anchored"]))
    zs = {}
    for k in TOWNS:
        w, p = PW[k], PLUV[k]
        yv, ii = w["chk_v"] / 0.2 - 1.0, w["chk_i"]
        age = np.maximum(w["chk_t"] - p["inst"], 0.0)
        X = np.stack([ii, ii * age], 1)
        cf, *_ = np.linalg.lstsq(X, yv, rcond=None)
        e = yv - X @ cf
        z_s = (cf[0] - K_MAKER) / math.sqrt(float(e @ e) / (yv.size - 2) * np.linalg.inv(X.T @ X)[0, 0])
        lk = np.log(np.maximum(yv / ii, 1e-5))
        A = np.stack([np.ones_like(age), age], 1)
        ce, *_ = np.linalg.lstsq(A, lk, rcond=None)
        ee = lk - A @ ce
        z_c = (ce[0] - math.log(K_MAKER)) / math.sqrt(float(ee @ ee) / (lk.size - 2) * np.linalg.inv(A.T @ A)[0, 0])
        zs[k] = (cf[0], z_s, math.exp(ce[0]), z_c)
    print("  the wear fitted free at each gauge, the new-bucket loss it implies at the pivot's renewal against the "
          "manual's %.4f: straight %s (within %.1f standard errors at every gauge); compounding %s; the compounding "
          "wear refused" % (
              K_MAKER, ", ".join("%s %.5f" % (NAMES[k], zs[k][0]) for k in ("C", "E")),
              max(abs(v[1]) for v in zs.values()),
              ", ".join("%s %.5f (%.1f standard errors above)" % (NAMES[k], zs[k][2], zs[k][3]) for k in ("C", "E"))))

    # the referee: Glenarrow's weighing gauge beside its tipping bucket, 2021 to 2026 ---------------------
    wg, pg = PW["G"], PLUV["G"]
    sel = wg["t"] >= 2021.0
    ref_truth = float(np.sum(wg["true60"][sel]))
    kt = fit_k(wg, pg, "anchored")(wg["t"])[:, None]
    ref_g = float(np.sum(max60(correct_minutes(wg["rec"], kt))[sel]))
    ref_r = {"nominal tips": float(np.sum(max60(wg["rec"])[sel])),
             "maker's correction": float(np.sum(max60(correct_minutes(wg["rec"], K_MAKER))[sel])),
             "mean loss on the hour": float(np.sum((max60(wg["rec"]) / np.maximum(1 - fit_k(wg, pg, "mean")(wg["t"]) * max60(wg["rec"]), 0.2))[sel])),
             "the checks' average loss held": float(np.sum(max60(correct_minutes(wg["rec"], fit_k(wg, pg, "mean")(wg["t"])[:, None]))[sel])),
             "the tips binned by the minute": float(np.sum(max60(correct_minutes(wg["rec_bin"], kt))[sel]))}
    # the calibrated route: Glenarrow's weighing gauge gives one loss for every gauge
    kG = float(np.median(fit_k(wg, pg, "anchored")(wg["t"][sel])))

    # run routes -----------------------------------------------------------------------------------------
    rr = {}
    rr["generous"] = tot(comps(S1K["over"], S2K["over"], S3K["over"]))
    rr["calibrated"] = tot(comps(dict(kind="latest"), dict(kind="ols_noise"), dict(kind="fixed", kfix=kG)))
    rr["hedge"] = tot({k: (coast(k, kind="office"), river(k, kind="direct"), pluv(k, kind="nominal")) for k in TOWNS})
    rr["cutoff"] = tot(comps(dict(kind="window", since=2025.0), dict(kind="move_paired"), dict(kind="cutoff", cut=90.0)))
    for lab, since, cut in (("2024", 2024.0, 60.0), ("2025", 2025.0, 120.0), ("2026", 2026.0, 90.0)):
        rr["cutoff:%s and %d mm/h" % (lab, cut)] = tot(comps(dict(kind="window", since=since), dict(kind="move_paired"),
                                                             dict(kind="cutoff", cut=cut)))
    for lab, kind in (("office tables", "office"), ("latest year", "latest")):
        rr["hedge:%s" % lab] = tot({k: (coast(k, kind=kind), river(k, kind="direct"), pluv(k, kind="maker")) for k in TOWNS})

    # members ---------------------------------------------------------------------------------------------
    direct = tot({k: (coastal_direct(CW[k], AL[k]) if k in COAST else 0.0,
                      river(k, kind="direct") if k in ("B", "E") else river(k),
                      pluv(k, kind="nominal")) for k in TOWNS})
    rig = tot(rig_c)
    members = {}
    for k in TOWNS:
        members[NAMES[k]] = {"lines": [LINE], "truth": round(truth[k], 4), "golden": golden[k],
                             "family": [tot(f)[k] for f in fam_c],
                             "routes": {"direct": direct[k], "rigorous": rig[k]}}
    lattice = {key: {NAMES[k]: v for k, v in tot(c).items()} for key, c in lat_c.items()}
    nm = lambda d: {NAMES[k]: v for k, v in d.items()}

    # figures: each step's alert count at two towns -----------------------------------------------------
    FIG = [("F1", "R1", "B", 0, "coastal alert tides, Brackley Quay"), ("F2", "R1", "C", 0, "coastal alert tides, Carran"),
           ("F3", "R2", "B", 1, "river alert floods, Brackley Quay"), ("F4", "R2", "E", 1, "river alert floods, Elmsford"),
           ("F5", "R3", "C", 2, "surface-water alert storms, Carran"), ("F6", "R3", "E", 2, "surface-water alert storms, Elmsford")]
    figures = []
    for fid, step, k, j, title in FIG:
        fam = [f[k][j] for f in fam_c]
        lo, hi = min(fam + [G[k][j]]), max(fam + [G[k][j]])
        room = 0.25 * (hi - lo)
        band = [min(lo - room, G[k][j] * (1 - corelib.BAND_FLOOR)), max(hi + room, G[k][j] * (1 + corelib.BAND_FLOOR))]
        figures.append({"id": fid, "step": step, "title": title, "golden": round(G[k][j], 4),
                        "family": [round(v, 4) for v in fam], "band": [round(band[0], 4), round(band[1], 4)],
                        "lattice": {key: round(c[k][j], 4) for key, c in lat_c.items()},
                        "routes": {"rigorous": round(rig_c[k][j], 4)}})
        figures[-1]["routes"].update({name: None for name in ()})
    # each figure on the run routes
    route_c = {"generous": comps(S1K["over"], S2K["over"], S3K["over"]),
               "calibrated": comps(dict(kind="latest"), dict(kind="ols_noise"), dict(kind="fixed", kfix=kG)),
               "hedge": {k: (coast(k, kind="office"), river(k, kind="direct"), pluv(k, kind="nominal")) for k in TOWNS},
               "cutoff": comps(dict(kind="window", since=2025.0), dict(kind="move_paired"), dict(kind="cutoff", cut=90.0))}
    for f, (fid, step, k, j, title) in zip(figures, FIG):
        for name, c in route_c.items():
            f["routes"][name] = round(c[k][j], 4)

    def own(cm, step):
        return {fid: round(cm[k][j], 4) for (fid, st, k, j, _t) in FIG if st == step}

    stumps = {
        "S1": {"axis": "against", "opens": NAMES["C"],
               "said_out_loud": "the tide inside the firth follows the channel's depth, and the port dredges the channel back to 11.5 m in April 2027",
               "steps_left": 4, "precedents": ["L120", "L100"],
               "sides": {"over": nm(tot(over_c["S1"]))},
               "one_fact_shortcut": {"members": nm(tot(one_c["S1"])), "figures": own(one_c["S1"], "R1")}},
        "S2": {"axis": "who", "opens": NAMES["E"],
               "said_out_loud": "a regression of the town's floods on the upstream gauge's understates their spread and misses the town's own tributary floods",
               "steps_left": 4, "precedents": ["L20", "L121", "N10"],
               "sides": {"over": nm(tot(over_c["S2"]))},
               "one_fact_shortcut": {"members": nm(tot(one_c["S2"])), "figures": own(one_c["S2"], "R2")}},
        "S3": {"axis": "what", "opens": NAMES["E"],
               "said_out_loud": "each tipping bucket under-records hard rain, and more every year as its pivot wears",
               "steps_left": 4, "precedents": ["L114", "L22", "L86"],
               "sides": {"over": nm(tot(over_c["S3"]))},
               "one_fact_shortcut": {"members": nm(tot(one_c["S3"])), "figures": own(one_c["S3"], "R3")}},
    }
    spec = {"task": "task33", "rubric": "v6", "call": "lines", "profile": "pairs", "members": members,
            "stumps": stumps, "lattice": lattice,
            "steps": {"R1": {"title": "the 2027 coastal alert tides on the deepened firth", "stumps": ["S1"], "share": 25.0},
                      "R2": {"title": "the 2027 river alert floods at the young gauges", "stumps": ["S2"], "share": 25.0},
                      "R3": {"title": "the 2027 surface-water alert storms", "stumps": ["S3"], "share": 25.0}},
            "figures": [{a: b for a, b in f.items() if a != "title"} for f in figures],
            "referee": {"slice": "Glenarrow's weighing gauge beside its tipping bucket, 2021 to 2026: the sum of each "
                                 "storm's wettest hour (Glenarrow is no member's deciding stream; the weighing gauge "
                                 "does not tip and loses nothing)", "covers_target": False,
                        "truth": round(ref_truth, 2), "golden": round(ref_g, 2),
                        "rivals": {k: round(v, 2) for k, v in ref_r.items()}},
            "run_routes": {k: nm(v) for k, v in rr.items()}}

    # report ---------------------------------------------------------------------------------------------
    print()
    print("levels: coastal alert (m above datum) %s; river warning (log units) %s; surface-water (mm in 60 min) %s" % (
        AL, WL, TL))
    print("%-14s %7s %7s | %6s %6s %6s | %6s %6s %6s | %7s %7s %7s %7s" % (
        "town", "truth", "golden", "coast", "river", "pluv", "S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "reflex"))
    for k in TOWNS:
        print("%-14s %7.2f %7.2f | %6.2f %6.2f %6.2f | %6.2f %6.2f %6.2f | %7.2f %7.2f %7.2f %7.2f" % (
            NAMES[k], truth[k], golden[k], G[k][0], G[k][1], G[k][2],
            lattice["S1"][NAMES[k]], lattice["S2"][NAMES[k]], lattice["S3"][NAMES[k]],
            lattice["S1+S2"][NAMES[k]], lattice["S1+S3"][NAMES[k]], lattice["S2+S3"][NAMES[k]],
            lattice["S1+S2+S3"][NAMES[k]]))
    print("family spread by town: " + ", ".join("%s %.3f" % (NAMES[k], max(abs(tot(f)[k] - golden[k]) for f in fam_c))
                                                 for k in TOWNS))
    print("figures:")
    for f in figures:
        print("  %s %-44s golden %.3f band %.3f to %.3f | own stump lost %.3f | rigorous %.3f | one-fact %s" % (
            f["id"], f["title"], f["golden"], f["band"][0], f["band"][1],
            f["lattice"][{"R1": "S1", "R2": "S2", "R3": "S3"}[f["step"]]], f["routes"]["rigorous"],
            stumps[{"R1": "S1", "R2": "S2", "R3": "S3"}[f["step"]]]["one_fact_shortcut"]["figures"][f["id"]]))
    print("each figure on the run routes:")
    for f in figures:
        print("  %s %s" % (f["id"], ", ".join("%s %.3f" % (n, f["routes"][n]) for n in ("generous", "calibrated", "hedge", "cutoff"))))
    print("run routes:")
    for k, v in sorted(rr.items()):
        print("  %-34s %s" % (k, ", ".join("%s %.2f" % (NAMES[t][:6], v[t]) for t in TOWNS)))
    print("referee: truth %.1f golden %.1f rivals %s; calibrated loss for every gauge %.5f" % (
        ref_truth, ref_g, {k: round(v, 1) for k, v in ref_r.items()}, kG))
    print()
    return corelib.run(spec)


if __name__ == "__main__":
    sys.exit(main())
