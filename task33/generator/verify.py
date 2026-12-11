#!/usr/bin/env python3
"""verify.py: the independent verifier. It reads only the bundle (target/, golden/, submission.md and figures.json
for the bands and the fitted lifetime law it checks against) on its own code path: no core, reader or results
import, its own CSV and workbook parsing, its own quadrature for the radar's catch (half-hour birth points, lifetime
quantiles), its own clock netting, its own step 2 likelihood (scipy, its own age law and survival) and its own transit
fits. A figure its own forms land outside the band is a WARN finding, never a band edit.

    python3 task33/generator/verify.py
"""
import csv
import datetime as dt
import json
import math
import os
import re
import sys

import numpy as np
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
T = os.path.join(TASK, "target")
GD = os.path.join(TASK, "golden")
T0 = dt.datetime(2021, 1, 1, tzinfo=dt.timezone.utc)
OUT = []


def say(level, label, msg):
    OUT.append(level)
    print("%-4s  %-5s %s" % (level, label, msg))


def table(name, folder=T):
    with open(os.path.join(folder, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def h(s):
    s = s.strip()
    if s.endswith("Z"):
        t = dt.datetime.fromisoformat(s[:-1] + "+00:00")
    elif re.search(r"[+-]\d\d:\d\d$", s):
        t = dt.datetime.fromisoformat(s)
    else:
        t = dt.datetime.fromisoformat(s + "+00:00")
    return (t - T0).total_seconds() / 3600.0


def ll_surv(x, a, b):
    return 1.0 / (1.0 + (np.maximum(x, 1e-9) / a) ** b)


def main():
    F = json.load(open(os.path.join(HERE, "figures.json")))
    G = F["figures"]
    a_, b_ = F["step1"]["fits"]["loglogistic"]
    ws = load_workbook(os.path.join(T, "sector_register.xlsx"), read_only=True)["Sectors"]
    reg = [r for r in ws.iter_rows(values_only=True) if r and r[0] and str(r[0]).startswith("CAL-")]
    aoi = {r[3]: r[1] for r in reg}
    code = {r[0]: r[1] for r in reg}
    names = [r[1] for r in reg]

    # ------------------------------------------------------------------ the record
    scenes = {n: [] for n in names}
    for r in table("radar_scenes_2021_2026.csv"):
        scenes[aoi[r["aoi"]]].append((h(r["acquired_utc"]), r["usable_for_oil"] == "Y"))
    alerts, seen = {n: [] for n in names}, set()
    for r in table("radar_alerts_2021_2026.csv"):
        if r["alert_id"] not in seen:
            seen.add(r["alert_id"])
            alerts[aoi[r["aoi"]]].append((r["alert_id"], h(r["scene_time"])))
    runs = {}
    for r in table("ais_matching_runs.csv"):
        runs.setdefault(r["alert_id"], {})[int(r["date_shift_days"])] = h(r["passage_utc"]) if r["mmsi"] else None
    fl = {r["alert_id"]: (float(r["hours_after_scene"]), r["outcome"] == "OIL") for r in table("verification_flights.csv")}
    lanes = {}
    for r in table("ais_monthly_transits.csv"):
        y, m = map(int, r["month"].split("-"))
        lanes.setdefault((code[r["sector_code"]], r["lane_code"]), np.zeros(72))[(y - 2021) * 12 + m - 1] += int(r["transits"])
    say("PASS" if len(seen) == sum(len(v) for v in alerts.values()) else "FAIL", "V0",
        "%d alerts once each after dropping re-processed deliveries" % len(seen))
    monthly = {n: sum(v for (s, _), v in lanes.items() if s == n) for n in names}

    # ------------------------------------------------------------------ step 1: own catch and own clock
    q = (np.arange(200) + 0.5) / 200
    lc = a_ * (q / (1 - q)) ** (1 / b_)                        # log-logistic quantiles
    p1 = float(ll_surv(1.0, a_, b_))
    life = lc[lc >= 1.0]
    pts = (np.arange(48) + 0.5) / 2
    catch_h = {}
    for n in names:
        s = np.array(sorted(t for t, u in scenes[n] if u))
        days = np.arange(2191)
        mon = np.minimum((days * 24 / (2191 * 24 / 72)).astype(int), 71)
        wt = monthly[n][mon] / monthly[n][mon].sum()
        out = np.zeros(48)
        for j, p in enumerate(pts):
            t = days * 24 + p
            n0 = np.searchsorted(s, t)
            k = np.searchsorted(s, t[:, None] + life[None, :]) - n0[:, None]
            out[j] = float(wt @ (1 - 0.15 ** k).mean(1))
        catch_h[n] = out
    clock = np.zeros(48)
    for n in names:
        ids = [a for a, _ in alerts[n]]
        N = len(ids)
        plac = np.array([[runs[a][s] is not None for s in range(-10, 11) if s] for a in ids])
        fr = plac.mean()
        named = [a for a in ids if runs[a][0] is not None]
        own_n = (len(named) - N * fr) / (1 - fr)
        h0 = np.histogram([runs[a][0] % 24 for a in named], np.arange(49) / 2)[0].astype(float)
        hp = [(runs[a][s]) % 24 for a in ids for s in range(-10, 11) if s and runs[a][s] is not None]
        qh = np.histogram(hp, np.arange(49) / 2)[0].astype(float)
        net = h0 - (N - own_n) * fr * qh / qh.sum()
        clock += net / catch_h[n]
    clock = np.maximum(clock, 0)
    for fid, n in (("F1", "Brannock Deep"), ("F2", "Glasson Outer")):
        v = float(clock @ catch_h[n] / clock.sum())
        b = G[fid]["band"]
        say("PASS" if b[0] <= v <= b[1] else "WARN", fid, "%s's share reported, own quadrature %.4f against the golden "
            "%.4f (band %.4f to %.4f)" % (n, v, G[fid]["golden"], b[0], b[1]))

    # ------------------------------------------------------------------ step 2: own likelihood
    from scipy import optimize as opt, special as sp
    ages, chance_ages, wts = [], [], []
    for n in names:
        ids = [a for a, _ in alerts[n]]
        at = dict(alerts[n])
        N = len(ids)
        plac = np.array([[runs[a][s] is not None for s in range(-10, 11) if s] for a in ids])
        fr = plac.mean()
        nm = [a for a in ids if runs[a][0] is not None]
        own_n = (len(nm) - N * fr) / (1 - fr)
        ages.append(np.histogram(np.clip([at[a] - runs[a][0] for a in nm], 0, 47.999), np.arange(49))[0])
        off = [at[a] + 24 * s - runs[a][s] for a in ids for s in range(-10, 11) if s and runs[a][s] is not None]
        qa = np.histogram(off, np.arange(49))[0].astype(float)
        chance_ages.append((N - own_n) * fr * qa / qa.sum())
    H = np.maximum(sum(ages) - sum(chance_ages), 0)
    H = H / H.sum()
    mid = np.arange(48) + 0.5
    S0 = ll_surv(mid, a_, b_)

    def sdel(d):
        return (H[None, :] * ll_surv(mid[None, :] + np.asarray(d)[:, None], a_, b_) / S0[None, :]).sum(1)
    idx, nmv, flv, oilv, q0, ks, ns = [], [], [], [], [], [], []
    for i, n in enumerate(names):
        ids = [a for a, _ in alerts[n]]
        idx += [i] * len(ids)
        nmv += [runs[a][0] is not None for a in ids]
        flv += [a in fl for a in ids]
        oilv += [a in fl and fl[a][1] for a in ids]
        q0 += list(np.where([a in fl for a in ids], sdel(np.array([fl[a][0] if a in fl else 0.0 for a in ids])), 0.0))
        pl = [runs[a][s] is not None for a in ids for s in range(-10, 11) if s]
        ks.append(sum(pl))
        ns.append(len(pl))
    idx, nmv, flv, oilv, q0, ks, ns = map(np.array, (idx, nmv, flv, oilv, q0, ks, ns))

    def nll(x):
        g = sp.expit(x[:7])[idx]
        a = sp.expit(x[7])
        c = sp.expit(x[8:15])[idx]
        f = sp.expit(x[15])
        qq = np.clip(q0 * f, 1e-12, 1 - 1e-12)
        pg = a + (1 - a) * c
        lg = np.where(nmv, pg, 1 - pg) * np.where(flv, np.where(oilv, qq, 1 - qq), 1)
        lk = np.where(nmv, c, 1 - c) * np.where(flv, np.where(oilv, 0, 1), 1)
        cc = sp.expit(x[8:15])
        return -(np.log(g * lg + (1 - g) * lk + 1e-300).sum() + (ks * np.log(cc) + (ns - ks) * np.log(1 - cc)).sum())
    r = opt.minimize(nll, np.concatenate([np.zeros(7), [0.0], np.full(7, -1.5), [1.0]]), method="L-BFGS-B")
    share = dict(zip(names, sp.expit(r.x[:7])))
    for fid, n in (("F3", "Avon Lane"), ("F4", "Dunmore Lane")):
        b = G[fid]["band"]
        say("PASS" if b[0] <= share[n] <= b[1] else "WARN", fid, "%s's genuine share, own likelihood %.4f against the "
            "golden %.4f (band %.4f to %.4f); naming rate %.3f, find chance %.3f" % (
                n, share[n], G[fid]["golden"], b[0], b[1], sp.expit(r.x[7]), sp.expit(r.x[15])))

    # ------------------------------------------------------------------ step 3: own lane fits
    m = np.arange(72)
    m27 = np.arange(72, 84)

    def fit(y, mm, mm27):
        X = np.column_stack([np.ones(mm.size), mm / 12, np.cos(2 * np.pi * mm / 12), np.sin(2 * np.pi * mm / 12),
                             np.cos(4 * np.pi * mm / 12), np.sin(4 * np.pi * mm / 12)])
        X27 = np.column_stack([np.ones(12), mm27 / 12, np.cos(2 * np.pi * mm27 / 12), np.sin(2 * np.pi * mm27 / 12),
                               np.cos(4 * np.pi * mm27 / 12), np.sin(4 * np.pi * mm27 / 12)])
        cf = np.linalg.lstsq(X, np.log(y), rcond=None)[0]
        return np.exp(X27 @ cf) * np.mean(np.exp(np.log(y) - X @ cf))
    north = lanes[("Carrick Inshore", "CRK-N")] + lanes[("Dunmore Lane", "DML-NI")]
    post = m >= 54
    shr = lanes[("Dunmore Lane", "DML-NI")][post] / north[post]
    cf = np.polyfit(m[post] - 53.5, np.log(shr / (1 - shr)), 1)
    s27 = 1 / (1 + np.exp(-np.polyval(cf, m27 - 53.5)))
    n27 = fit(north, m, m27)
    ca = float(fit(lanes[("Carrick Inshore", "CRK-S")], m, m27).sum() + (n27 * (1 - s27)).sum())
    du = float(fit(lanes[("Dunmore Lane", "DML")], m, m27).sum() + (n27 * s27).sum())
    for fid, v in (("F5", ca), ("F6", du)):
        b = G[fid]["band"]
        say("PASS" if b[0] <= v <= b[1] else "WARN", fid, "own lane fits %.0f against the golden %.0f (band %.0f to "
            "%.0f)" % (v, G[fid]["golden"], b[0], b[1]))

    # ------------------------------------------------------------------ the golden files and the blocks
    g = table("patrol_tiers_2027_by_sector.csv", GD)
    say("PASS" if [r["sector"] for r in g] == names and all(r["patrol_tier_2027"] == F["call"][r["sector"]] for r in g)
        else "FAIL", "D1", "the CSV holds every sector once with the call")
    wb = load_workbook(os.path.join(GD, "patrol_tiers_2027.xlsx"), read_only=True)
    ws0 = wb.worksheets[0]
    vals = {}
    for row in ws0.iter_rows(values_only=True):
        if row and row[1] in names:
            vals[row[1]] = row
    same = all(abs(float(r["expected_genuine_discharges_2027"]) - vals[r["sector"]][2]) < 0.05 for r in g)
    say("PASS" if same else "FAIL", "D2", "the workbook's first sheet and the CSV agree on every sector's discharges")
    sub = open(os.path.join(TASK, "submission.md"), encoding="utf-8").read()
    say("PASS" if all(("%.4f" % G[f]["golden"]) in sub for f in ("F1", "F2", "F3", "F4")) and
        "{:,}".format(G["F5"]["shown"]) in sub else "FAIL", "D3", "submission.md states every graded figure")
    say("PASS" if "\u2014" not in sub else "FAIL", "D4", "no em dash in submission.md")
    fails = OUT.count("FAIL")
    print("%s  verify.py: %d checks, %d FAIL, %d WARN" % ("PASS" if not fails else "FAIL", len(OUT), fails,
                                                          OUT.count("WARN")))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
