#!/usr/bin/env python3
"""verify.py: the independent verifier. It reads only the bundle (target/, golden/, submission.md, figures.json for
the bands it checks against) on its own code path: no core, reader or results import, its own CSV and workbook
parsing, its own likelihood (the residual life integrated numerically, not the closed form), its own optimiser, a
deterministic quadrature for the radar's catch in place of draws, and its own transit models (log-linear and a Poisson
fit by iterated least squares). A figure its own forms land outside the band is a WARN finding, never a band edit.

    python3 task33/generator/verify.py
"""
import csv
import datetime as dt
import json
import math
import os
import re
import subprocess
import sys
import zipfile

import numpy as np
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
T = os.path.join(TASK, "target")
GD = os.path.join(TASK, "golden")
T0 = dt.datetime(2021, 1, 1, tzinfo=dt.timezone.utc)
SCHEME = dt.datetime(2025, 7, 1, tzinfo=dt.timezone.utc)
LINES = (75.0, 150.0)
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


_ERF = np.frompyfunc(math.erf, 1, 1)


def Phi(x):
    return 0.5 * (1.0 + np.asarray(_ERF(np.asarray(x, float) / math.sqrt(2.0)), dtype=float))


# -------------------------------------------------------------------------------- residual life, numerically
UG = np.concatenate([np.linspace(0, 2, 401)[:-1], np.geomspace(2, 3000, 3000)])


def surv(form, th, x):
    x = np.maximum(np.asarray(x, float), 1e-9)
    if form == "lognormal":
        return 1.0 - Phi((np.log(x) - th[0]) / th[1])
    return np.exp(-(x / th[1]) ** th[0])


def surv_res(form, th, g):
    s = surv(form, th, UG)
    cum = np.concatenate([[0.0], np.cumsum((s[1:] + s[:-1]) / 2 * np.diff(UG))])
    tail = cum[-1] - np.interp(g, UG, cum)
    return np.clip(tail / cum[-1], 0, 1)


def loglik(finds, form, th):
    """finds packed once: gaps G (inf padded), seen S, sighting P; the residual survivor by one interpolation."""
    if min(th) <= 0.02:
        return -1e18
    Gp, Sp, Pp, last = finds
    s = surv(form, th, UG)
    cum = np.concatenate([[0.0], np.cumsum((s[1:] + s[:-1]) / 2 * np.diff(UG))])
    fin = np.isfinite(Gp)
    Sg = np.where(fin, np.clip((cum[-1] - np.interp(np.where(fin, Gp, 0), UG, cum)) / cum[-1], 0, 1), 0.0)
    n, m = Gp.shape
    Sfull = np.column_stack([np.ones(n), Sg, np.zeros(n)])
    f = np.where(fin, np.where(Sp, Pp, 1 - Pp), 1.0)
    cp = np.column_stack([np.ones(n), np.cumprod(f, 1)])
    pr = np.maximum(Sfull[:, :-1] - Sfull[:, 1:], 0) * cp
    idx = np.arange(m + 1)[None, :]
    lk = np.sum(np.where(idx >= last[:, None], pr, 0.0), 1)
    return float(np.sum(np.log(np.maximum(lk, 1e-300))))


def pack_finds(FL):
    m = max(len(g) for g, _, _ in FL)
    n = len(FL)
    Gp, Sp, Pp = np.full((n, m), np.inf), np.zeros((n, m), bool), np.ones((n, m))
    last = np.zeros(n, int)
    for i, (g, sn, p) in enumerate(FL):
        Gp[i, :g.size], Sp[i, :g.size], Pp[i, :g.size] = g, sn, p
        last[i] = int(np.max(np.nonzero(sn)[0]) + 1) if sn.any() else 0
    return Gp, Sp, Pp, last


def nelder_mead(f, x0, step, iters=220):
    pts = [np.array(x0, float)] + [np.array(x0, float) + np.eye(len(x0))[i] * step[i] for i in range(len(x0))]
    vals = [f(p) for p in pts]
    for _ in range(iters):
        o = np.argsort(vals)
        pts, vals = [pts[i] for i in o], [vals[i] for i in o]
        c = np.mean(pts[:-1], 0)
        xr = c + (c - pts[-1])
        fr = f(xr)
        if fr < vals[0]:
            xe = c + 2 * (c - pts[-1])
            fe = f(xe)
            pts[-1], vals[-1] = (xe, fe) if fe < fr else (xr, fr)
        elif fr < vals[-2]:
            pts[-1], vals[-1] = xr, fr
        else:
            xc = c + 0.5 * (pts[-1] - c)
            fc = f(xc)
            if fc < vals[-1]:
                pts[-1], vals[-1] = xc, fc
            else:
                pts = [pts[0] + 0.5 * (p - pts[0]) for p in pts]
                vals = [f(p) for p in pts]
    i = int(np.argmin(vals))
    return pts[i], -vals[i]


def main():
    FJ = json.load(open(os.path.join(HERE, "figures.json")))
    G = FJ["figures"]
    # ---------------------------------------------------------------- the register
    wb = load_workbook(os.path.join(T, "sector_register.xlsx"), read_only=True)
    rr = list(wb["Sectors"].iter_rows(values_only=True))
    hi = [i for i, r in enumerate(rr) if r and r[0] == "Sector code"][0]
    reg = [dict(zip(rr[hi], r)) for r in rr[hi + 1:] if r and r[0]]
    aoi = {r["Radar AOI"]: r["Sector"] for r in reg}
    code = {r["Sector code"]: r["Sector"] for r in reg}
    names = [r["Sector"] for r in reg]
    # ---------------------------------------------------------------- scenes, alerts, runs, flights
    scenes = {n: [] for n in names}
    stime = {}
    for r in table("radar_scenes_2021_2026.csv"):
        t = h(r["acquired_utc"])
        scenes[aoi[r["aoi"]]].append((t, r["usable_for_oil"] == "Y"))
        stime[r["scene_id"]] = t
    for n in names:
        scenes[n].sort()
    alerts = {}
    for r in table("radar_alerts_2021_2026.csv"):
        alerts.setdefault(r["alert_id"], (aoi[r["aoi"]], stime[r["scene_id"]]))
    named0, namedS, pas = {}, {}, {}
    for r in table("ais_matching_runs.csv"):
        s = int(r["date_shift_days"])
        hit = bool(r["mmsi"].strip())
        if s == 0:
            named0[r["alert_id"]] = hit
            if hit:
                pas[r["alert_id"]] = h(r["passage_utc"])
        else:
            namedS.setdefault(r["alert_id"], []).append(hit)
    vf = table("verification_flights.csv")
    oil = {r["alert_id"]: r["outcome"].strip().upper() == "OIL" for r in vf}
    delay = {r["alert_id"]: float(r["hours_after_scene"]) for r in vf}
    # ---------------------------------------------------------------- step 2, own
    by = {n: [a for a, (s, _) in alerts.items() if s == n] for n in names}
    c = {n: float(np.mean([x for a in by[n] for x in namedS[a]])) for n in names}
    num = den = 0.0
    for n in names:
        conf = [a for a in by[n] if oil.get(a)]
        num += sum(named0[a] for a in conf) - len(conf) * c[n]
        den += len(conf) * (1 - c[n])
    att = num / den
    ppv = {n: (np.mean([named0[a] for a in by[n]]) - c[n]) / (att * (1 - c[n])) for n in names}
    for fid, n in (("F3", "Avon Lane"), ("F4", "Brannock Deep")):
        lo, hi_ = G[fid]["band"]
        say("PASS" if lo <= ppv[n] <= hi_ else "WARN", fid, "own genuine share %s %.4f (band %.4f to %.4f)" % (
            n, ppv[n], lo, hi_))
    # ---------------------------------------------------------------- step 1, own
    finds = {}
    for r in table("slick_tracking_log.csv"):
        finds.setdefault(r["find_ref"], []).append((float(r["hours_after_find"]), r["seen_again"] == "Y",
                                                   0.90 if r["check_source"] == "aircraft return leg" else 0.85))
    FL = []
    for ref in sorted(finds):
        x = sorted(finds[ref])
        FL.append((np.array([a for a, _, _ in x]), np.array([b for _, b, _ in x]), np.array([p for _, _, p in x])))
    FL = pack_finds(FL)
    th, ll = nelder_mead(lambda v: -loglik(FL, "lognormal", v), [1.5, 1.2], [0.3, 0.2])
    thw, llw = nelder_mead(lambda v: -loglik(FL, "weibull", v), [0.8, 6.0], [0.2, 2.0])
    keep = lambda form, t: surv(form, t, 12.0) / surv(form, t, 1.0)
    share = {"lognormal": float(keep("lognormal", th)), "Weibull": float(keep("weibull", thw))}
    lo, hi_ = G["F1"]["band"]
    for form, v in share.items():
        say("PASS" if lo <= v <= hi_ else "WARN", "F1", "own %s residual-life fit: share lasting 12 h or more %.4f "
            "(band %.4f to %.4f)" % (form, v, lo, hi_))
    say("PASS", "F1L", "own fits: lognormal (%.3f, %.3f) loglik %.1f; Weibull (%.3f, %.3f) loglik %.1f" % (
        th[0], th[1], ll, thw[0], thw[1], llw))
    # the radar's catch, by quadrature
    trm = {n: np.zeros(72) for n in names}
    for r in table("ais_monthly_transits.csv"):
        y, m = map(int, r["month"].split("-"))
        trm[code[r["sector_code"]]][(y - 2021) * 12 + m - 1] += int(r["transits"])

    def catch(n, form, t):
        sc = np.array([a for a, _ in scenes[n]])
        ok = np.array([b for _, b in scenes[n]])
        cum = np.concatenate([[0], np.cumsum(ok)])
        q = (np.arange(200) + 0.5) / 200
        s1 = surv(form, t, 1.0)
        target = s1 * (1 - q)                          # survivor levels of lives of an hour or more
        grid = np.geomspace(1.0, 5000, 20000)
        sg = surv(form, t, grid)
        lives = np.interp(-target, -sg, grid)
        edges = [dt.datetime(2021 + i // 12, i % 12 + 1, 1, tzinfo=dt.timezone.utc) for i in range(73)]
        eh = np.array([(e - T0).total_seconds() / 3600 for e in edges])
        tot = wsum = 0.0
        for i in range(72):
            b = np.linspace(eh[i], eh[i + 1], 1001)[:-1] + (eh[i + 1] - eh[i]) / 2000     # every 44 minutes, so no
            # birth grid locks onto the fixed passes' twelve-hour rhythm
            lo_ = np.searchsorted(sc, b)
            hi2 = np.searchsorted(sc, (b[:, None] + lives[None, :]).ravel()).reshape(b.size, lives.size)
            nn = cum[hi2] - cum[lo_][:, None]
            tot += trm[n][i] * float(np.mean(1 - 0.15 ** nn))
            wsum += trm[n][i]
        return tot / wsum
    cg = {n: catch(n, "lognormal", th) for n in names}
    cgw = catch("Glasson Outer", "weibull", thw)
    lo, hi_ = G["F2"]["band"]
    say("PASS" if lo <= cg["Glasson Outer"] <= hi_ else "WARN", "F2", "own quadrature catch, Glasson Outer, lognormal "
        "%.4f (band %.4f to %.4f)" % (cg["Glasson Outer"], lo, hi_))
    say("PASS" if lo <= cgw <= hi_ else "WARN", "F2w", "own quadrature catch, Glasson Outer, Weibull %.4f" % cgw)
    # ---------------------------------------------------------------- step 3, own
    n_m = np.arange(72)
    mid = np.array([(dt.datetime(2021 + i // 12, i % 12 + 1, 15, tzinfo=dt.timezone.utc) - T0).total_seconds() / 3600
                    for i in n_m])
    post = (mid >= (SCHEME - T0).total_seconds() / 3600).astype(float)
    t = n_m / 12.0
    mo = n_m % 12

    def X(tt, mm, pp):
        return np.column_stack([np.ones_like(tt), tt, pp, np.cos(2 * np.pi * mm / 12), np.sin(2 * np.pi * mm / 12),
                                np.cos(4 * np.pi * mm / 12), np.sin(4 * np.pi * mm / 12)])
    X0, X27 = X(t, mo, post), X(np.arange(72, 84) / 12.0, np.arange(12), np.ones(12))
    tr27 = {}
    for n in names:
        y = trm[n]
        b = np.linalg.lstsq(X0, np.log(y), rcond=None)[0]
        ols = float(np.sum(np.exp(X27 @ b)) * np.mean(np.exp(np.log(y) - X0 @ b)))
        bp = b.copy()
        for _ in range(30):                              # Poisson by iterated weighted least squares
            mu = np.exp(X0 @ bp)
            z = X0 @ bp + (y - mu) / mu
            Wt = np.sqrt(mu)
            bp = np.linalg.lstsq(X0 * Wt[:, None], z * Wt, rcond=None)[0]
        tr27[n] = (ols, float(np.sum(np.exp(X27 @ bp))))
    for fid, n in (("F5", "Carrick Inshore"), ("F6", "Dunmore Lane")):
        lo, hi_ = G[fid]["band"]
        for lab, v in zip(("log-linear, two harmonics", "Poisson"), tr27[n]):
            say("PASS" if lo <= v <= hi_ else "WARN", fid, "own %s transits %s %.0f (band %.0f to %.0f)" % (
                lab, n, v, lo, hi_))
    # ---------------------------------------------------------------- the call, own
    own = {}
    for n in names:
        own[n] = len(by[n]) * ppv[n] / cg[n] / trm[n].sum() * tr27[n][1]
    tier = lambda v: "radar only" if v < LINES[0] else ("weekly" if v <= LINES[1] else "daily")
    owncall = {n: tier(v) for n, v in own.items()}
    say("PASS" if owncall == FJ["call"] else "FAIL", "CALL", "own route's tiers %s" % ", ".join(
        "%s %.1f" % (n, v) for n, v in own.items()))
    # SF16 to SF18: one rate per transit (above), the flights' survival-corrected route, a naming rate per sector
    fl = {}
    for n in names:
        ver = [a for a in by[n] if a in delay]
        exp_finds = float(np.sum(0.90 * surv_res("lognormal", th, np.array([delay[a] for a in ver]))))
        share = sum(oil[a] for a in ver) / exp_finds
        fl[n] = len(by[n]) * share / cg[n] / trm[n].sum() * tr27[n][1]
    flcall = {n: tier(v) for n, v in fl.items()}
    say("PASS" if flcall == FJ["call"] else "FAIL", "SF17", "own survival-corrected flight route files the same tiers "
        "(%s)" % ", ".join("%s %.1f" % (n, v) for n, v in fl.items()))
    confF = [a for a in by["Fenwick Shoal"] if oil.get(a)]
    qF = (sum(named0[a] for a in confF) - len(confF) * c["Fenwick Shoal"]) / (len(confF) * (1 - c["Fenwick Shoal"]))
    pF = (np.mean([named0[a] for a in by["Fenwick Shoal"]]) - c["Fenwick Shoal"]) / (qF * (1 - c["Fenwick Shoal"]))
    say("PASS" if pF > 1.0 else "FAIL", "SF18", "own naming rate per sector: Fenwick Shoal's genuine share %.3f "
        "(%d named of %d confirmed)" % (pF, sum(named0[a] for a in confF), len(confF)))
    # the falsification check's observation
    ages = [stime_a - pas[a] for a, (s, stime_a) in alerts.items() if oil.get(a) and a in pas]
    say("PASS" if abs(np.mean(ages) - FJ["falsification"]["observed"]) < 0.01 else "FAIL", "FAL",
        "observed mean age at first report %.2f h over %d alerts" % (np.mean(ages), len(ages)))
    # ---------------------------------------------------------------- read-backs
    g = {r["sector"]: r for r in table("patrol_tiers_2027_by_sector.csv", GD)}
    say("PASS" if {n: r["patrol_tier"] for n, r in g.items()} == FJ["call"] else "FAIL", "GCSV", "golden CSV tiers")
    ws = load_workbook(os.path.join(GD, "patrol_tiers_2027.xlsx"), read_only=True).worksheets[0]
    vals = list(ws.iter_rows(values_only=True))
    call_line = vals[2][0]
    wt = {r[0]: r[2] for r in vals[5:12]}
    say("PASS" if wt == FJ["call"] and call_line.startswith("Daily patrols") else "FAIL", "GXLS",
        "workbook first sheet: the call and the tiers")
    pdf = lambda f: re.sub(r"\s+", " ", subprocess.run(["pdftotext", os.path.join(T, f), "-"], capture_output=True,
                                                       text=True).stdout)
    with zipfile.ZipFile(os.path.join(T, "patrol_policy_2027.docx")) as z:
        pol = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", z.read("word/document.xml").decode()))
    sentences = [(pol, "Over 150: a daily patrol."), (pol, "visible on the sea surface for an hour or more"),
                 (pol, "whether or not a flight confirmed it"), (pdf("radar_service_handbook.pdf"),
                                                                 "between 2.5 and 11 m/s"),
                 (pdf("radar_service_handbook.pdf"), "85 per cent"), (pdf("aircraft_operations_manual.pdf"),
                                                                     "9 in 10"),
                 (pdf("notice_to_mariners_2025_14.pdf"), "1 July 2025"),
                 (pol, "taken as one rate for the six years"), (pol, "the one the whole record supports most tightly")]
    miss = [s for txt, s in sentences if s not in txt]
    say("PASS" if "taken as one rate for the six years" in pol and owncall == FJ["call"] else "FAIL", "SF16",
        "tasking rules 3.5 read back; the own route's one six-year rate per transit files the call")
    say("PASS" if not miss else "FAIL", "DOCS", "filed sentences read back from the PDFs and the docx (%d)" %
        len(sentences) + ("; missing %s" % miss if miss else ""))
    sub = open(os.path.join(TASK, "submission.md"), encoding="utf-8").read()
    want = ["%.3f" % G[f]["shown"] for f in ("F1", "F2", "F3", "F4")] + [format(G[f]["shown"], ",d")
                                                                          for f in ("F5", "F6")]
    say("PASS" if all(w in sub for w in want) else "FAIL", "SUB", "every graded figure stated in submission.md")
    fails = OUT.count("FAIL")
    print("%s  verify.py: %d checks, %d FAIL, %d WARN" % ("PASS" if not fails else "FAIL", len(OUT), fails,
                                                           OUT.count("WARN")))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
