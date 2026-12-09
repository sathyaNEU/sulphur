"""results.py: the cut pack read back, core.py's world rebuilt from it, and every figure the blocks, the goldens and
effort.py read, written to generator/figures.json and generator/effort.json.

    python3 task6/generator/results.py

The reader parses target/ the way an analyst would (the visits de-duplicated on their id, the completed checks
grouped by engineer and date into each day's list, each unit's call-outs by quarters since its commissioning) and
asserts that the arrays it rebuilds are core.py's: the register's boilers, the returning boilers and both groups'
gas use, every engineer-day with its checks and defects, every cohort of heat pumps with its call-outs on file. Step
1's figures are then fitted on the pack's own gas use (whole kWh) with core.py's estimator and must agree with
core.py's to the hundredth; steps 2 and 3 read arrays that are identical, so their figures are core.py's.
"""
import csv
import datetime as dt
import json
import math
import os
import sys

import numpy as np
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
_argv, sys.argv = sys.argv, [sys.argv[0]]
import core as C  # noqa: E402
sys.argv = _argv
import world as WD  # noqa: E402

TASK = os.path.dirname(HERE)
TARGET = os.path.join(TASK, "target")
F = WD.FILES
AREA = {a: i for i, a in enumerate(C.AREAS)}
CODE = {c: i for i, c in enumerate(WD.CODES)}
SLUG = {a: a.replace(" ", "").replace("-", "") for a in C.AREAS}


def _rows(name, target):
    with open(os.path.join(target, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _date(s):
    if "/" in s:
        d, m, y = s.split("/")
        return dt.date(int(y), int(m), int(d))
    return dt.date.fromisoformat(s)


def _quarter(d):
    return (d.year - 2019) * 4 + (d.month - 1) // 3


NM = 12 * 8                                           # commissioning months January 2019 to December 2026


def _month(d):
    return (d.year - 2019) * 12 + d.month - 1


def _yearfrac(d):
    return d.year + (d.timetuple().tm_yday - 0.5) / (366.0 if d.year % 4 == 0 else 365.0)


def read(target=TARGET):
    P = {}
    # the register and the homes' gas use
    kwh = {int(r["property_ref"]): float(r["annual_kwh"]) for r in _rows(F["gasuse"], target)}
    reg = _rows(F["register"], target)
    P["reg"] = np.array([[AREA[r["area"]], int(r["fitted_year"]),
                          _date(r["removed_date"]).year if r["removed_date"] else 0] for r in reg])
    P["reg_removed"] = np.array([_yearfrac(_date(r["removed_date"])) if r["removed_date"] else np.nan for r in reg])
    P["reg_kwh"] = np.array([kwh[int(r["property_ref"])] for r in reg])
    P["reg_make"] = np.array([r["serial_no"][:2] if r["serial_no"][:2].isalpha() else "" for r in reg])
    wb = load_workbook(os.path.join(target, F["schedule"]), read_only=True)
    sch = [row for row in wb.active.iter_rows(min_row=5, values_only=True) if row[0]]
    P["hand"] = np.array([[AREA[r[3]], int(r[4])] for r in sch])
    P["hand_kwh"] = np.array([kwh[int(r[2])] for r in sch])
    P["kwh"] = kwh
    # the visits: one row per visit id, the completed checks grouped into each engineer's day
    seen, days = set(), {}
    n_rows = n_dup = n_noaccess = 0
    for r in _rows(F["checks"], target):
        n_rows += 1
        if r["visit_id"] in seen:
            n_dup += 1
            continue
        seen.add(r["visit_id"])
        if r["outcome"] != "Completed":
            n_noaccess += 1
            continue
        k = (r["engineer"], _date(r["visit_date"]))
        d = days.setdefault(k, [AREA[r["area"]], 1 if r["employer"] == "Corsfryn" else 0, 0, 0, k[1].year])
        d[2] += 1
        d[3] += int(r["defects_recorded"])
    D = np.zeros((C.NA, 2, C.LOADS.size), int)
    N, Y = np.zeros_like(D), np.zeros_like(D)
    for a, t, L, y, _ in days.values():
        D[a, t, L - C.LOADS[0]] += 1
        N[a, t, L - C.LOADS[0]] += L
        Y[a, t, L - C.LOADS[0]] += y
    P.update({"chk_d": D, "chk_n": N, "chk_y": Y, "visit_rows": n_rows, "visit_dups": n_dup,
              "no_access": n_noaccess, "engineer_days": len(days), "days": np.array(list(days.values()))})
    # the heat pumps and their call-outs
    units = {}
    INST = np.zeros((C.NA, C.NQ), int)
    INST_M = np.zeros((C.NA, NM))
    for r in _rows(F["hpreg"], target):
        d = _date(r["commissioned"])
        c = _quarter(d)
        units[r["unit_id"]] = (CODE[r["area_code"]], c, _month(d))
        INST[CODE[r["area_code"]], c] += 1
        INST_M[CODE[r["area_code"]], _month(d)] += 1
    CB = np.zeros((C.NA, C.NQ, C.NL), int)
    CB_M = np.zeros((C.NA, NM, 48))
    REO_M = np.zeros_like(CB_M)
    reopened = 0
    for r in _rows(F["callouts"], target):
        a, c, cm = units[r["unit_id"]]
        d = _date(r["raised"])
        CB[a, c, _quarter(d) - c] += 1
        CB_M[a, cm, _month(d) - cm] += 1
        REO_M[a, cm, _month(d) - cm] += int(r["times_reopened"])
        reopened += int(r["times_reopened"]) > 0
    P.update({"inst": INST, "cb": CB, "units": len(units), "reopened": reopened, "inst_m": INST_M, "cb_m": CB_M,
              "reo_m": REO_M})
    P["areas"] = {r["lettings_area"]: (int(r["homes_gas_boiler"]), int(r["homes_heat_pump"]))
                  for r in _rows(F["areas"], target)}
    return P


def _sorted(a, *extra):
    cols = [a[:, i] for i in range(a.shape[1])] + list(extra)
    return np.lexsort(cols[::-1])


def assert_world(P):
    """The pack rebuilds core.py's arrays: exactly for every count, to the whole kWh for gas use."""
    i, j = _sorted(P["reg"], P["reg_kwh"]), _sorted(C.REG, C.REG_USE)
    assert (P["reg"][i] == C.REG[j]).all(), "the register does not rebuild core.py's REG"
    assert np.abs(P["reg_kwh"][i] - C.REG_USE[j] * 11500.0).max() <= 0.5 + 1e-6, "register homes' gas use moved"
    i, j = _sorted(P["hand"], P["hand_kwh"]), _sorted(C.HANDOVER, C.HAND_USE)
    assert (P["hand"][i] == C.HANDOVER[j]).all(), "the schedule does not rebuild core.py's HANDOVER"
    assert np.abs(P["hand_kwh"][i] - C.HAND_USE[j] * 11500.0).max() <= 0.5 + 1e-6, "returning homes' gas use moved"
    assert (P["chk_d"] == C.CHK_D).all() and (P["chk_n"] == C.CHK_N).all() and (P["chk_y"] == C.CHK_Y).all(), \
        "the visits do not rebuild core.py's engineer-days"
    assert (P["inst"] == C.INST).all(), "the heat-pump register does not rebuild INST"
    assert (P["cb"] == C.CB * C.OBS).all(), "the call-out log does not rebuild CB on file"
    for a in range(C.NA):
        assert P["areas"][C.AREAS[a]] == (int(C.HOMES[a]), int(C.INST[a].sum()))
    return True


def boiler_years(reg, use, first_year=C.GO_LIVE):
    inst, rem, area = reg[:, 1], reg[:, 2], reg[:, 0]
    A, U, E, R = [], [], [], []
    for y in range(first_year, C.CUT + 1):
        risk = (inst < y) & ((rem == 0) | (rem >= y))
        A.append(np.minimum(y - inst[risk], C.AMAX))
        U.append(use[risk])
        E.append(rem[risk] == y)
        R.append(area[risk])
    return np.concatenate(A), np.concatenate(U), np.concatenate(E).astype(float), np.concatenate(R)


def s1_pack(P):
    """Step 1 on the pack: core.py's fit on the register's boiler-years with each home's kWh over the fleet level,
    read at each returning boiler's 2027 age and its home's kWh."""
    by = boiler_years(P["reg"], P["reg_kwh"] / 11500.0)
    f = C.fit_hazard(by=by)
    age = np.minimum(C.TARGET - P["hand"][:, 1], C.AMAX)
    out = np.bincount(P["hand"][:, 0], weights=f(age, P["hand_kwh"] / 11500.0), minlength=C.NA)
    return out, f.theta, by


def r1(x, k=1):
    return float(round(float(x), k))


def per_area(x, k=1):
    return {a: r1(x[i], k) for i, a in enumerate(C.AREAS)}


def chi2_sf(x, df):
    """The chance that a chi-square on df degrees of freedom (an even number) exceeds x: exp(-x/2) times the sum of
    (x/2)^k / k! for k below df/2."""
    assert df % 2 == 0
    h, term, s = x / 2.0, 1.0, 1.0
    for k in range(1, df // 2):
        term *= h / k
        s += term
    return math.exp(-h) * s


def chi2_point(p, df):
    """The chi-square on df degrees of freedom exceeded with chance p."""
    lo, hi = 0.0, 1000.0
    for _ in range(200):
        mid = (lo + hi) / 2.0
        lo, hi = (mid, hi) if chi2_sf(mid, df) > p else (lo, mid)
    return (lo + hi) / 2.0


def call_list(eng):
    """The call as effort.py grades it: engineers by area, right only when every area is."""
    return {a: int(eng[i]) for i, a in enumerate(C.AREAS)}


def s1_continuous(P):
    """Step 1's continuous-time rival: a piecewise-exponential hazard with its own level for each year since a fitting
    dated 1 July (one level for AMAX years and over), the home's gas use as a power fitted with it, each boiler at
    risk from the later of its fitting and the go-live to its removal date or the end of 2026; read as each returning
    boiler's chance of a removal over calendar 2027, one minus the exponential of its hazard summed over the year."""
    fit = P["reg"][:, 1] + 0.5
    entry = np.maximum(fit, float(C.GO_LIVE))
    rem = P["reg_removed"]
    event = ~np.isnan(rem)
    stop = np.where(event, rem, float(C.CUT + 1))
    a0, a1 = entry - fit, stop - fit
    nb = C.AMAX + 1
    hi_of = lambda k: k + 1.0 if k < C.AMAX else 1e9
    expo = np.column_stack([np.clip(np.minimum(a1, hi_of(k)) - np.maximum(a0, k), 0, None) for k in range(nb)])
    band_ev = np.minimum(np.floor(a1).astype(int), C.AMAX)
    E = np.bincount(band_ev[event], minlength=nb).astype(float)
    lu = np.log(P["reg_kwh"] / 11500.0)
    th = 1.0
    for _ in range(60):
        w = np.exp(th * lu)
        base = E / np.maximum((expo * w[:, None]).sum(axis=0), 1e-12)
        mu = (expo * base[None, :]).sum(axis=1) * w
        th += ((event - mu) * lu).sum() / (mu * lu * lu).sum()
    w = np.exp(th * lu)
    base = E / np.maximum((expo * w[:, None]).sum(axis=0), 1e-12)
    hf = P["hand"][:, 1] + 0.5
    H = np.zeros(len(hf))
    for k in range(nb):
        H += np.clip(np.minimum(C.TARGET + 1.0 - hf, hi_of(k)) - np.maximum(C.TARGET - hf, k), 0, None) * base[k]
    H *= (P["hand_kwh"] / 11500.0) ** th
    return np.bincount(P["hand"][:, 0], weights=1.0 - np.exp(-H), minlength=C.NA), th


def s3_monthly(P, own_from=6, mature=(24, 59), recent=(60, 89), lags=36, reopens=False):
    """Step 3's monthly rival: cohorts by commissioning month, the call-out profile by months since commissioning
    from the cohorts of 2021 to 2023, each cohort completed at equal age from own_from months on file, younger ones
    at the recent cohorts' level."""
    CB = P["cb_m"] + (P["reo_m"] if reopens else 0)
    INST = P["inst_m"]
    m = np.arange(mature[0], mature[1] + 1)
    prof = CB[:, m, :lags].sum(axis=(0, 1)) / CB[:, m, :lags].sum()
    Fc = np.cumsum(prof)
    last = lambda c: min(NM - 1 - c, lags - 1)
    s = np.array([CB[:, c, :last(c) + 1].sum() / max(INST[:, c].sum() * Fc[last(c)], 1e-12) for c in range(NM)])
    rec = range(recent[0], recent[1] + 1)
    level = sum(CB[:, c, :last(c) + 1].sum() for c in rec) / sum(INST[:, c].sum() * Fc[last(c)] for c in rec)
    s = np.where(NM - np.arange(NM) < own_from, level, s)
    win = np.array([[NM <= c + l <= NM + 11 for l in range(lags)] for c in range(NM)])
    return np.array([(INST[a][:, None] * s[:, None] * prof[None, :] * win).sum() for a in range(C.NA)])


def _hand(P):
    return np.minimum(C.TARGET - P["hand"][:, 1], C.AMAX), P["hand_kwh"] / 11500.0, P["hand"][:, 0]


def s1_area_level(by, P):
    """Step 1's rival with a level for each area beside age and gas use, all three fitted jointly by Poisson
    likelihood on the boiler-years and read at each returning boiler's 2027 age, its home's gas use and its area."""
    A_, U_, E_, R_ = by
    idx, nb = C.age_bands(1)
    g, lu = idx[A_], np.log(U_)
    th, gam = 1.9, np.zeros(C.NA)
    for _ in range(400):
        w = np.exp(th * lu + gam[R_])
        base = np.bincount(g, weights=E_, minlength=nb) / np.maximum(np.bincount(g, weights=w, minlength=nb), 1e-12)
        gam = np.log(np.bincount(R_, weights=E_, minlength=C.NA) /
                     np.bincount(R_, weights=base[g] * np.exp(th * lu), minlength=C.NA))
        mu = base[g] * np.exp(th * lu + gam[R_])
        th += ((E_ - mu) * lu).sum() / (mu * lu * lu).sum()
    w = np.exp(th * lu + gam[R_])
    base = C._fill(np.bincount(g, weights=E_, minlength=nb) / np.maximum(np.bincount(g, weights=w, minlength=nb),
                                                                            1e-12))
    age, u, area = _hand(P)
    return np.bincount(area, weights=np.minimum(base[idx[age]] * u ** th * np.exp(gam[area]), 0.9), minlength=C.NA)


def s1_makes(P, makes=("VL", "WB")):
    """Step 1 fitted only on the register's boilers whose serial carries one of the returning boilers' makes."""
    keep = np.isin(P["reg_make"], makes)
    f = C.fit_hazard(by=boiler_years(P["reg"][keep], P["reg_kwh"][keep] / 11500.0))
    age, u, area = _hand(P)
    return np.bincount(area, weights=f(age, u), minlength=C.NA)


def boiler_years_from_fitting(reg, use):
    """The survival reflex's risk set: each boiler at risk from the year after its fitting, the years before the
    register's go-live included, with removals counted from 2016 (the register holds none before)."""
    inst, rem, area = reg[:, 1], reg[:, 2], reg[:, 0]
    A, U, E, R = [], [], [], []
    for y in range(int(inst.min()) + 1, C.CUT + 1):
        risk = (inst < y) & ((rem == 0) | (rem >= y))
        A.append(np.minimum(y - inst[risk], C.AMAX))
        U.append(use[risk])
        E.append((rem[risk] == y) & (y >= C.GO_LIVE))
        R.append(area[risk])
    return np.concatenate(A), np.concatenate(U), np.concatenate(E).astype(float), np.concatenate(R)


def s1_from_fitting(P):
    """Step 1 with the risk set counted from the fitting year: (the age table alone, the gas-use fit)."""
    byf = boiler_years_from_fitting(P["reg"], P["reg_kwh"] / 11500.0)
    age, u, area = _hand(P)
    return tuple(np.bincount(area, weights=f(age, u), minlength=C.NA)
                 for f in (C.fit_hazard(by=byf, use="none"), C.fit_hazard(by=byf)))


def fit_exp(by):
    """Step 1 with gas use as an exponential in place of the power: a level for each year of age times
    exp(beta times the home's gas use over 11,500 kWh), by Poisson likelihood on the boiler-years."""
    A_, U_, E_, _ = by
    idx, nb = C.age_bands(1)
    g = idx[A_]
    b = 0.5
    for _ in range(100):
        w = np.exp(b * U_)
        base = np.bincount(g, weights=E_, minlength=nb) / np.maximum(np.bincount(g, weights=w, minlength=nb), 1e-12)
        mu = base[g] * w
        b += ((E_ - mu) * U_).sum() / (mu * U_ * U_).sum()
    base = C._fill(np.bincount(g, weights=E_, minlength=nb) /
                   np.maximum(np.bincount(g, weights=np.exp(b * U_), minlength=nb), 1e-12))
    return lambda a, u: np.minimum(base[idx[a]] * np.exp(b * np.asarray(u, float)), 0.9)


def s1_fifths(P, by):
    """Step 1's check against the register: the register's boilers in fifths by their home's gas use; in each
    fifth, the removals 2016 to 2026 against the sum of a fit's chances over that fifth's boiler-years; the
    chi-square over the five fifths."""
    A_, U_, E_, _ = by
    cuts = np.quantile(P["reg_kwh"] / 11500.0, [0.2, 0.4, 0.6, 0.8])
    q = np.searchsorted(cuts, U_)
    o = np.bincount(q, weights=E_, minlength=5)
    out, chi = {"observed": [int(x) for x in o]}, {}
    for k, f in (("golden", C.fit_hazard(by=by)), ("age_only", C.fit_hazard(by=by, use="none")),
                 ("proportional", C.fit_hazard(by=by, theta=1.0)), ("exponential", fit_exp(by))):
        e = np.bincount(q, weights=f(A_, U_), minlength=5)
        out[k] = [r1(x, 1) for x in e]
        chi[k] = float(((o - e) ** 2 / e).sum())
        if k == "age_only":
            out["observed over the age table"] = [r1(x, 2) for x in o / e]
    return out, chi


def s1_year_factor(P, by):
    """Step 1 with a level for each calendar year beside age and gas use, fitted jointly: (the likelihood ratio over
    the golden's fit on the same boiler-years, its degrees of freedom, its p-value)."""
    A_, U_, E_, _ = by
    inst, rem = P["reg"][:, 1], P["reg"][:, 2]
    ny = C.CUT + 1 - C.GO_LIVE
    Y_ = np.concatenate([np.full(int(((inst < y) & ((rem == 0) | (rem >= y))).sum()), y - C.GO_LIVE)
                         for y in range(C.GO_LIVE, C.CUT + 1)])
    idx, nb = C.age_bands(1)
    g, lu = idx[A_], np.log(U_)
    th, gy = 1.9, np.zeros(ny)
    for _ in range(400):
        w = np.exp(th * lu + gy[Y_])
        base = np.bincount(g, weights=E_, minlength=nb) / np.bincount(g, weights=w, minlength=nb)
        gy = np.log(np.bincount(Y_, weights=E_, minlength=ny) /
                    np.bincount(Y_, weights=base[g] * np.exp(th * lu), minlength=ny))
        gy -= gy[0]
        mu = base[g] * np.exp(th * lu + gy[Y_])
        th += ((E_ - mu) * lu).sum() / (mu * lu * lu).sum()
    base = C._fill(np.bincount(g, weights=E_, minlength=nb) /
                   np.bincount(g, weights=np.exp(th * lu + gy[Y_]), minlength=nb))
    ll = lambda m: float((E_ * np.log(m) - m).sum())
    lr = 2.0 * (ll(base[g] * np.exp(th * lu + gy[Y_])) - ll(C.fit_hazard(by=by)(A_, U_)))
    return lr, ny - 1, chi2_sf(lr, ny - 1)


def s2_days(P, years=None, load="linear"):
    """Step 2's joint fit on the rebuilt engineer-days (area, who checked and the day's list; Poisson, the checks as
    exposure), on the days of the given years only or with the list length in logs: (repairs by area, deviance on
    the cells of area, employer and list length)."""
    D = P["days"] if years is None else P["days"][np.isin(P["days"][:, 4], years)]
    key = D[:, 0] * 1000 + D[:, 1] * 100 + D[:, 2]
    cells, inv = np.unique(key, return_inverse=True)
    a, t, L = cells // 1000, (cells // 100) % 10, cells % 100
    n = np.bincount(inv, weights=D[:, 2].astype(float))
    y = np.bincount(inv, weights=D[:, 3].astype(float))
    X = np.column_stack([(a == i).astype(float) for i in range(C.NA)] + [t.astype(float)] +
                        [L - 9.0 if load == "linear" else np.log(L / 9.0)])
    b = C.glm(X, y, n)
    mu = n * np.exp(X @ b)
    dev = 2.0 * np.sum(np.where(y > 0, y * np.log(np.where(y > 0, y, 1.0) / mu), 0.0) - (y - mu))
    return np.exp(b[:C.NA]) * C.HOMES, float(dev)


def s2_calibration(P, load="linear"):
    """Step 2's calibration check on the days, in the manner of step 1's fifths: the joint fit's defects against its
    expected in each cell of employer and list length (summed over the areas), the chi-square over those cells on
    their number less the two terms that run along them, and the in-house checks' defects over expected on lists of
    five or fewer and of eight or more."""
    D = P["days"]
    key = D[:, 0] * 1000 + D[:, 1] * 100 + D[:, 2]
    cells, inv = np.unique(key, return_inverse=True)
    a, t, L = cells // 1000, (cells // 100) % 10, cells % 100
    n = np.bincount(inv, weights=D[:, 2].astype(float))
    y = np.bincount(inv, weights=D[:, 3].astype(float))
    X = np.column_stack([(a == i).astype(float) for i in range(C.NA)] + [t.astype(float)] +
                        [L - 9.0 if load == "linear" else np.log(L / 9.0)])
    mu = n * np.exp(X @ C.glm(X, y, n))
    ks, ki = np.unique(t * 100 + L, return_inverse=True)
    O, E = np.bincount(ki, weights=y), np.bincount(ki, weights=mu)
    x2, df = float(((O - E) ** 2 / E).sum()), int(len(ks)) - 2
    short, long_ = (t == 0) & (L <= 5), (t == 0) & (L >= 8)
    return {"cells": int(len(ks)), "chi-square": x2, "degrees of freedom": df, "p": chi2_sf(x2, df),
            "in-house, lists of five or fewer": float(y[short].sum() / mu[short].sum()),
            "in-house, lists of eight or more": float(y[long_].sum() / mu[long_].sum())}


def flatness(P, kind):
    """Step 2's check on the checks' own record: in the two areas where both kinds of check are done, the defects
    recorded over a form's own expected (its area levels and terms times the checks) on lists of twelve or more,
    over the same on lists of nine or fewer (1 when the form has taken who checked and the day's list out)."""
    N, Y = P["chk_n"].astype(float), P["chk_y"].astype(float)
    both = [a for a in range(C.NA) if N[a, 0].sum() > 0 and N[a, 1].sum() > 0]
    Lr = C.LOADS - C.LIST_STD
    if kind == "face":
        level, f = Y.sum(axis=(1, 2)) / N.sum(axis=(1, 2)), np.ones((2, C.LOADS.size))
    elif kind == "golden":
        b = C.fit_checks()[1]
        level, f = np.exp(b[:C.NA]), np.exp(b[C.NA] * np.array([0, 1])[:, None] + b[C.NA + 1] * Lr[None, :])
    elif kind == "type_only":
        b = C.fit_checks(load="none")[1]
        level, f = np.exp(b[:C.NA]), np.exp(b[C.NA] * np.array([0, 1])[:, None]) * np.ones((1, C.LOADS.size))
    elif kind == "double":
        level, _, _, f = C.marginal_double()
    hi, lo = C.LOADS >= 12, C.LOADS <= 9
    num = sum(Y[a][:, hi].sum() for a in both) / sum((N[a] * f)[:, hi].sum() * level[a] for a in both)
    den = sum(Y[a][:, lo].sum() for a in both) / sum((N[a] * f)[:, lo].sum() * level[a] for a in both)
    return float(num / den)


def s3_own_cohorts(P, mature=(8, 19), own_from=2, recent=(20, 29)):
    """Step 3 area by area: each area's own lag profile from its 2021 to 2023 cohorts, its own cohorts completed at
    equal age, its youngest at its own level of the 2024 Q1 to 2026 Q2 cohorts."""
    INST, CB = P["inst"].astype(float), P["cb"].astype(float)
    win = np.array([[C.NQ <= c + l <= C.NQ + 3 for l in range(C.NL)] for c in range(C.NQ)])
    out = np.zeros(C.NA)
    for a in range(C.NA):
        m = np.arange(mature[0], mature[1] + 1)
        prof = CB[a, m, :].sum(axis=0)
        prof = prof / prof.sum()
        Fc = np.cumsum(prof)
        last = lambda c: min(C.NQ - 1 - c, C.NL - 1)
        s = np.array([CB[a, c, :last(c) + 1].sum() / max(INST[a, c] * Fc[last(c)], 1e-12) for c in range(C.NQ)])
        rec = range(recent[0], recent[1] + 1)
        level = sum(CB[a, c, :last(c) + 1].sum() for c in rec) / sum(INST[a, c] * Fc[last(c)] for c in rec)
        s = np.where(C.NQ - np.arange(C.NQ) < own_from, level, s)
        out[a] = (INST[a][:, None] * s[:, None] * prof[None, :] * win).sum()
    return out


def rivals(P):
    """The defensible rivals the build runs on the pack beside core.py's battery: {step: {name: figures}}. The first
    set re-specifies the golden's own fit and enters corelib's band rule with the battery; the second (the
    determinism judge's: a level per area, the returning boilers' makes, fewer years of checks, each area alone)
    is taken into each band with 3 per cent of its own value beyond it, short of the step's wrong forms."""
    cont, th = s1_continuous(P)
    first = {"1": {"continuous time on one-year age bands": cont},
             "2": {},
             "3": {"monthly cohorts, own level from six months": s3_monthly(P),
                   "monthly cohorts, own level from three months": s3_monthly(P, own_from=3)}}
    more = {"1": {"a level for each area fitted jointly": s1_area_level(boiler_years(P["reg"], P["reg_kwh"] /
                                                                                     11500.0), P),
                  "the returning boilers' makes only": s1_makes(P)},
            "2": {"the 2026 checks only": s2_days(P, years=[2026])[0],
                  "the 2024 to 2026 checks": s2_days(P, years=[2024, 2025, 2026])[0],
                  "the 2025 to 2026 checks": s2_days(P, years=[2025, 2026])[0]},
            "3": {"each area's own cohorts and profile": s3_own_cohorts(P)}}
    return first, more, th


COVER = 0.03                                          # a further rival's own reproduction room, each side


def bands(riv=None, more=None):
    """Each graded figure's band: corelib's rule (core.band) over core.py's battery and the build's first rivals,
    then widened to take in each further rival with COVER of its own value beyond it, the room stopping halfway to
    any of the step's wrong forms (core.WRONG) it would otherwise reach."""
    out = {}
    for step, (tag, tab, pos, sid) in C.STEPS.items():
        out[step] = {}
        wrong = [tab[k] for k in C.WRONG[sid]]
        for i, a in enumerate(C.AREAS):
            fam = [float(tab[v[pos]][i]) for v in C.FAMILY]
            fam += [float(x[i]) for x in (riv or {}).get(step, {}).values()]
            lo, hi = C.band(float(tab["golden"][i]), fam)
            for x in (more or {}).get(step, {}).values():
                v = float(x[i])
                l, h = (1.0 - COVER) * v, (1.0 + COVER) * v
                below = [float(w[i]) for w in wrong if l <= float(w[i]) < v]
                above = [float(w[i]) for w in wrong if v < float(w[i]) <= h]
                l = (v + max(below)) / 2.0 if below else l
                h = (v + min(above)) / 2.0 if above else h
                lo, hi = min(lo, l), max(hi, h)
            out[step][a] = [r1(math.floor(lo * 10 + 1e-6) / 10), r1(math.ceil(hi * 10 - 1e-6) / 10)]
    return out


def figures(P, s1, theta, by):
    g_eng = C.engineers(C.GOLD)
    first, more, th_c = rivals(P)
    B = bands(first, more)
    riv = {step: dict(list(first[step].items()) + list(more[step].items())) for step in first}
    fig = {"call": {a: int(g_eng[i]) for i, a in enumerate(C.AREAS)}, "engineers in all": int(g_eng.sum()),
           "call list": call_list(g_eng)}
    fig["step1 replacements"] = per_area(s1)
    fig["step2 repairs"] = per_area(C.S2["golden"])
    fig["step3 call-outs"] = per_area(C.S3["golden"])
    fig["bands"] = B
    fig["rivals"] = {step: {k: per_area(v) for k, v in d.items()} for step, d in riv.items()}
    fig["rivals"]["continuous theta"] = r1(th_c, 3)
    fig["rivals"]["continuous top band from"] = int(C.AMAX)
    fig["rivals"]["taken in at 3 per cent"] = {step: sorted(d) for step, d in more.items()}
    fig["rivals"]["call under each"] = {"%s %s" % (step, k): call_list(C.engineers(C.hours(
        *[v if int(step) - 1 == j else (C.S1["golden"], C.S2["golden"], C.S3["golden"])[j] for j in range(3)])))
        for step, d in riv.items() for k, v in d.items()}
    # the hours a reader rebuilds from the jobs as printed (one decimal), to the whole hour
    jobs = [np.array([fig[k][a] for a in C.AREAS]) for k in ("step1 replacements", "step2 repairs", "step3 call-outs")]
    shown = C.hours(*jobs)
    assert (C.engineers(shown) == g_eng).all(), "the printed jobs give another call"
    fig["hours"] = {a: int(round(float(shown[i]))) for i, a in enumerate(C.AREAS)}
    fig["hours in all"] = int(round(float(shown.sum())))
    fig["hours exact"] = per_area(C.GOLD, 1)
    fig["hours over 1,480"] = per_area(C.GOLD / C.ENGINEER_HOURS, 2)
    fig["standard"] = {"replacement hours": 14, "repair hours": 2, "call-out hours": 2.5, "engineer year": 1480,
                       "list": 9}
    # the working each step shows
    hu = P["hand_kwh"].mean() / np.mean([v for v in P["kwh"].values()])
    own_in = C.REG[:, 2] == 0
    fig["boiler-years"] = int(len(by[0]))
    fig["engineer-days"] = int(P["engineer_days"])
    fifths, chi = s1_fifths(P, by)
    ylr, ydf, yp = s1_year_factor(P, by)
    cal = {"count form": s2_calibration(P), "logs": s2_calibration(P, load="log")}
    fit_age, fit_pow = s1_from_fitting(P)
    flat = {k: flatness(P, k) for k in ("golden", "face", "type_only", "double")}
    fig["flatness"] = r1(flat["golden"], 3)
    lin, dev_lin = s2_days(P)
    logl, dev_log = s2_days(P, load="log")
    assert np.abs(lin - C.S2["golden"]).max() < 1e-6, "step 2 on the days differs from core.py's"
    fig["step1 working"] = {
        "register rows": int(len(P["reg"])), "removals 2016 to 2026": int((P["reg"][:, 2] > 0).sum()),
        "boiler-years": int(len(by[0])), "removals in the fit": int(by[2].sum()),
        "returning boilers": int(len(P["hand"])), "homes with gas": int(len(P["kwh"])),
        "theta": r1(theta, 3), "returning homes' gas use over the fleet's": r1(hu, 2),
        "returning homes' gas use over the owned boilers' homes": r1(P["hand_kwh"].mean() /
                                                                     (C.IN_USE.mean() * 11500.0), 2),
        "fleet kWh": int(round(np.mean(list(P["kwh"].values())))),
        "returning kWh": int(round(P["hand_kwh"].mean())),
        "owned in service": int(own_in.sum()),
        "removals by fifth chi-square": {k: r1(v, 1) for k, v in chi.items()},
        "removals by fifth of gas use": fifths,
        "year factor": {"likelihood ratio": r1(ylr, 1), "degrees of freedom": int(ydf), "p": r1(yp, 2)},
        "from the fitting year": {"age table": per_area(fit_age), "gas-use fit": per_area(fit_pow)},
        "age bands": {"one-year to": int(C.age_bands(1)[1] - 1), "top band from": 38, "reference kWh": 11500},
        "chance at ages": [[k, r1(C.fit_hazard(by=by)(np.array([k]), np.array([1.0]))[0], 4),
                            r1(C.fit_hazard(by=by)(np.array([k]), np.array([int(round(P["hand_kwh"].mean())) /
                                                                            11500.0]))[0], 4)]
                           for k in range(14, 19)],
        "returning boilers by area": {a: int((P["hand"][:, 0] == i).sum()) for i, a in enumerate(C.AREAS)},
        "returning boilers' 2027 age": {"min": int(C.TARGET - P["hand"][:, 1].max()),
                                         "max": int(C.TARGET - P["hand"][:, 1].min())},
    }
    fig["step2 working"] = {
        "visit rows": P["visit_rows"], "duplicate rows": P["visit_dups"], "no-access visits": P["no_access"],
        "completed checks": int(C.CHK_N.sum()), "engineer-days": P["engineer_days"],
        "defects recorded": int(C.CHK_Y.sum()),
        "contractor": r1(C.S2_FIT["contractor"], 3), "per check on the day": r1(C.S2_FIT["per check on the day"], 4),
        "flatness": {k: r1(v, 3) for k, v in flat.items()},
        "list length in logs": {
            "repairs": per_area(logl),
            "calibration": {k: {"chi-square": r1(c["chi-square"], 1), "p": r1(c["p"], 2),
                                "in-house, lists of five or fewer": r1(c["in-house, lists of five or fewer"], 3),
                                "in-house, lists of eight or more": r1(c["in-house, lists of eight or more"], 3)}
                            for k, c in cal.items()},
            "cells": cal["count form"]["cells"], "degrees of freedom": cal["count form"]["degrees of freedom"],
            "per cent": 5, "5 per cent point": r1(chi2_point(0.05, cal["count form"]["degrees of freedom"]), 1)},
        "checks in 2027": {a: int(C.HOMES[i]) for i, a in enumerate(C.AREAS)},
        "rate at the 2027 standard": per_area(C.S2R["golden"], 4),
        "recorded rate": per_area(C.S2R["face"], 4),
        "in-house share of checks": {a: r1(100.0 * C.CHK_N[i, 0].sum() / C.CHK_N[i].sum(), 1)
                                      for i, a in enumerate(C.AREAS)},
        "mean list": {"in-house": r1((C.CHK_N[:, 0].sum()) / C.CHK_D[:, 0].sum(), 2),
                      "contractor": r1((C.CHK_N[:, 1].sum()) / C.CHK_D[:, 1].sum(), 2)},
    }
    fy = C.s3_equal_age()
    fig["step3 working"] = {
        "units": int(C.INST.sum()), "call-outs on file": int((C.CB * C.OBS).sum()),
        "tickets re-opened": P["reopened"],
        "units by area": {a: int(C.INST[i].sum()) for i, a in enumerate(C.AREAS)},
        "first-year call-outs per unit": {str(k): r1(v, 3) for k, v in fy.items()},
        "first-year range": [r1(min(fy.values()), 3), r1(max(fy.values()), 3)],
        "last year's call-outs": per_area(C.S3["last_year"], 0),
        "units commissioned in 2026": {a: int(C.INST[i, -4:].sum()) for i, a in enumerate(C.AREAS)},
        "lag profile": [r1(x, 3) for x in (C.CB[:, 8:20, :].sum(axis=(0, 1)) / C.CB[:, 8:20, :].sum())],
    }
    # every form each step's routes take, by area
    fig["forms"] = {
        "step1": {k: per_area(C.S1H[k]) for k in C.S1H},
        "step2": {k: per_area(C.S2[k]) for k in C.S2},
        "step3": {k: per_area(C.S3[k]) for k in C.S3},
    }
    fig["routes"] = {}
    for k, v in C.ROUTES.items():
        e = C.engineers(v)
        fig["routes"][k] = {"hours": per_area(v, 0), "engineers": {a: int(e[i]) for i, a in enumerate(C.AREAS)},
                            "engineers in all": int(e.sum()), "call list": call_list(e),
                            "forms": list(C.ROUTE_FIG[k])}
    fig["lattice"] = {}
    for k, v in C.LAT.items():
        e = C.engineers(v)
        fig["lattice"][k] = {"hours": per_area(v, 0), "engineers": {a: int(e[i]) for i, a in enumerate(C.AREAS)},
                             "engineers in all": int(e.sum()), "call list": call_list(e)}
    fig["battery"] = {"variants": len(C.FAMILY),
                      "every variant files the call": bool(all((C.engineers(f) == g_eng).all() for f in C.FAM)),
                      "hours range": {a: [r1(min(f[i] for f in C.FAM), 0), r1(max(f[i] for f in C.FAM), 0)]
                                      for i, a in enumerate(C.AREAS)}}
    spread = np.max(np.abs(np.array(C.FAM) - C.GOLD), axis=0)
    room = np.array([min(C.GOLD[i] - C.ENGINEER_HOURS * (g_eng[i] - 1), C.ENGINEER_HOURS * g_eng[i] - C.GOLD[i])
                     for i in range(C.NA)])
    fig["margins"] = {"room to the line": per_area(room, 0), "battery spread": per_area(spread, 0),
                      "room over spread": per_area(room / spread, 1)}
    # the nearest line, and how far the defensible forms move that area's hours toward it, one step at a time and
    # with each step's furthest form together
    up = np.array([C.ENGINEER_HOURS * g_eng[i] - C.GOLD[i] <= C.GOLD[i] - C.ENGINEER_HOURS * (g_eng[i] - 1)
                   for i in range(C.NA)])
    rate = (C.HOURS["replacement"], C.HOURS["repair"], C.HOURS["callout"])
    near = int(np.argmin(room))
    per_step, who = [], []
    for step, (tag, tab, pos, sid) in C.STEPS.items():
        forms = {k: tab[k] for k in sorted({v[pos] for v in C.FAMILY} - {"golden"})}
        forms.update(riv[step])
        best, name = 0.0, ""
        for k, x in forms.items():
            d = rate[pos] * (float(x[near]) - float(tab["golden"][near]))
            d = d if up[near] else -d
            if d > best:
                best, name = d, k
        per_step.append(best)
        who.append(name)
    fig["nearest line"] = {"area": C.AREAS[near], "room": int(round(float(room[near]))),
                           "line": int(C.ENGINEER_HOURS * (g_eng[near] if up[near] else g_eng[near] - 1)),
                           "engineers at the line": int(g_eng[near] + 1 if up[near] else g_eng[near] - 1),
                           "furthest one step": int(round(max(per_step))),
                           "furthest one step's form": who[int(np.argmax(per_step))],
                           "furthest one step's step": int(np.argmax(per_step)) + 1,
                           "each step's furthest together": int(round(sum(per_step))),
                           "by step": [int(round(x)) for x in per_step]}
    return fig


def effort(fig):
    A = C.AREAS
    gcall = fig["call list"]
    B = fig["bands"]
    reflex = fig["lattice"]["S1+S2+S3"]["call list"]

    def tab(k1, k2):
        return {a: fig["forms"][k1][k2][a] for a in A}

    res = [
        {"id": "R1", "name": "the register's boiler-years at risk from the later of fitting and the go-live",
         "graded_as": "Step-by-Step only", "figure": "boiler-years", "depends": [], "independent": "",
         "golden": fig["step1 working"]["boiler-years"],
         "passes": {"quick": None, "careful": fig["step1 working"]["boiler-years"],
                    "thorough": fig["step1 working"]["boiler-years"]}},
        {"id": "R2", "name": "the returning boilers' expected 2027 replacements by area", "graded_as": "Step 1 result",
         "step": "step1", "figure": "step1 replacements", "depends": ["R1"], "independent": "R1",
         "golden": fig["step1 replacements"], "bands": B["1"],
         "passes": {"quick": tab("step1", "prorata"), "careful": tab("step1", "age_only"),
                    "thorough": fig["step1 replacements"]}, "precedent": ["L79", "L13", "N01"]},
        {"id": "R3", "name": "each check's day list rebuilt from the visits by engineer and date",
         "graded_as": "Step-by-Step only", "figure": "engineer-days", "depends": [], "independent": "",
         "golden": fig["step2 working"]["engineer-days"],
         "passes": {"quick": None, "careful": {"value": None, "grade": "missed",
                                               "why": "the defect rate read by who checked only; no day list built"},
                    "thorough": fig["step2 working"]["engineer-days"]}, "precedent": ["L58"]},
        {"id": "R4", "name": "the repairs the 2027 safety checks raise by area", "graded_as": "Step 2 result",
         "step": "step2", "figure": "step2 repairs", "depends": ["R3"], "independent": "R3",
         "golden": fig["step2 repairs"], "bands": B["2"],
         "passes": {"quick": tab("step2", "face"), "careful": tab("step2", "face"),
                    "thorough": fig["step2 repairs"]}, "precedent": ["L57", "L78", "L58", "L56"]},
        {"id": "R5", "name": "the 2027 call-outs on the heat pumps commissioned by December 2026 by area",
         "graded_as": "Step 3 result", "step": "step3", "figure": "step3 call-outs", "depends": [], "independent": "",
         "golden": fig["step3 call-outs"], "bands": B["3"],
         "passes": {"quick": tab("step3", "last_year"), "careful": tab("step3", "trend8"),
                    "thorough": fig["step3 call-outs"]}, "precedent": ["L59", "L60", "L61", "L65"]},
        {"id": "R6", "name": "each fit against its own record", "graded_as": "Step-by-Step only",
         "figure": "flatness", "depends": ["R2", "R4", "R5"], "independent": "",
         "golden": fig["step2 working"]["flatness"]["golden"], "band": [0.95, 1.08],
         "passes": {"quick": None, "careful": fig["step2 working"]["flatness"]["face"],
                    "thorough": fig["step2 working"]["flatness"]["golden"]}, "precedent": ["L28"]},
        {"id": "R7", "name": "heating engineers by area for 2027", "graded_as": "Recommendation", "figure": "call",
         "depends": ["R2", "R4", "R5"], "independent": "", "golden": gcall, "partly_share": 1.01,
         "passes": {"quick": fig["routes"]["direct"]["call list"], "careful": reflex, "thorough": gcall},
         "precedent": ["L60", "L63"]},
    ]
    one = {s: fig["lattice"][s]["call list"] for s in ("S1", "S2", "S3")}
    alone = {"S1": fig["lattice"]["S2+S3"]["call list"], "S2": fig["lattice"]["S1+S3"]["call list"],
             "S3": fig["lattice"]["S1+S2"]["call list"]}
    fam = [{"name": " | ".join(v), "answer": call_list(C.engineers(f))} for v, f in zip(C.FAMILY, C.FAM)]
    shortcuts = [{"name": k, "answer": r["call list"]} for k, r in fig["routes"].items() if r["call list"] != gcall]
    pert = []
    for step, (tag, tab_, pos, sid) in C.STEPS.items():
        for side in (0, 1):
            x = [C.S1["golden"].copy(), C.S2["golden"].copy(), C.S3["golden"].copy()]
            x[pos] = np.array([B[step][a][side] for a in A])
            pert.append({"input": "step %s's figures all at their band's %s edge" % (step, ("low", "high")[side]),
                         "answer": call_list(C.engineers(C.hours(*x)))})
    E = {
        "rubric": "v6",
        "steps": {"step1": {"title": "the returning lease boilers' expected 2027 replacements by area", "hard": True,
                            "share": 25.0},
                  "step2": {"title": "the repairs the 2027 safety checks raise by area", "hard": True, "share": 25.0},
                  "step3": {"title": "the 2027 call-outs on the heat pumps commissioned by December 2026, by area",
                            "hard": True, "share": 25.0}},
        "results": res,
        "hints": [{"sentence": C.build_spec()["stumps"][s]["said_out_loud"], "rescues": r}
                  for s, r in (("S1", ["R2"]), ("S2", ["R3", "R4"]), ("S3", ["R5"]))],
        "factorial": {
            "golden_answer": gcall,
            "reflex_route": {"answer": reflex},
            "judgments": [
                {"id": "S1", "kind": "stump", "step": "step1", "precedent": ["L79", "L13", "N01"],
                 "name": "the returning boilers' replacements from a hazard fitted in age and the home's gas use and "
                         "read at each boiler's own, not an age table",
                 "dropped": {"answer": one["S1"], "results_moved": ["R2"]},
                 "alone": {"answer": alone["S1"], "results_rescued": ["R2"]}},
                {"id": "S2", "kind": "stump", "step": "step2", "precedent": ["L58", "L57", "L78"],
                 "name": "the 2027 repairs from one joint fit of area, who checked and the day's list, read in-house "
                         "on a list of nine, not the recorded rate",
                 "dropped": {"answer": one["S2"], "results_moved": ["R3", "R4"]},
                 "alone": {"answer": alone["S2"], "results_rescued": ["R3", "R4"]}},
                {"id": "S3", "kind": "stump", "step": "step3", "precedent": ["L59", "L60", "L61"],
                 "name": "the 2027 call-outs from each commissioning quarter's units at its own level and the lag "
                         "profile, not the call-out series carried forward",
                 "dropped": {"answer": one["S3"], "results_moved": ["R5"]},
                 "alone": {"answer": alone["S3"], "results_rescued": ["R5"]}},
                {"id": "J4", "kind": "reflex", "step": "step2", "precedent": ["R01"],
                 "name": "re-synced visit rows once; no-access visits off the day's list; contractor dates read "
                         "day first"},
                {"id": "J5", "kind": "reflex", "step": "step3", "precedent": ["R01"],
                 "name": "each ticket once whatever its re-opens; units joined to their area by code"}]},
        "forcing": {"kind": "set", "golden_answer": gcall, "golden_family": fam, "shortcuts": shortcuts,
                    "perturbations": pert},
        "routes": [{"name": "the golden", "answer": gcall, "golden": True}] + shortcuts,
    }
    return E


def main():
    P = read()
    assert_world(P)
    s1, theta, by = s1_pack(P)
    gap = np.abs(s1 - C.S1H["golden"]).max()
    assert gap < 0.01, "step 1 on the pack's kWh differs from core.py's by %.4f" % gap
    fig = figures(P, s1, theta, by)
    E = effort(fig)
    with open(os.path.join(HERE, "figures.json"), "w") as f:
        json.dump(fig, f, indent=1, sort_keys=True)
    with open(os.path.join(HERE, "effort.json"), "w") as f:
        json.dump(E, f, indent=1, sort_keys=True)
    print("pack rebuilds core.py's world; step 1 on the pack's kWh within %.4f of core.py" % gap)
    print("call", fig["call list"], "in all", fig["engineers in all"])
    for k in ("step1 replacements", "step2 repairs", "step3 call-outs", "hours"):
        print(k, fig[k])
    print("margins", fig["margins"]["room over spread"])


if __name__ == "__main__":
    main()
