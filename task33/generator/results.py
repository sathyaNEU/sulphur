"""Every graded figure computed from target/: the pack read back (reader.py), core.py's estimators run on it, the
answer checked against core.py run on the world, then figures.json (what the answer blocks and the goldens state)
and effort.json (the effort test on the cut pack) written.

    python3 task33/generator/results.py            -> reads task33/target/, writes generator/figures.json, effort.json
    python3 task33/generator/results.py --fast     -> skips the run on the world (the identity check)
"""
import csv
import json
import math
import os
import sqlite3
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import core as C  # noqa: E402
import reader  # noqa: E402
import world as WD  # noqa: E402

TASK = os.path.dirname(HERE)
TARGET = os.path.join(TASK, "target")
NAMES = C.NAMES
DP = {"mdt": 1, "win": 0, "mon": 0, "monw": 0, "cnt": 1}
KEYS = ("cnt", "mdt", "win", "mon", "monw")
STEP_OF = {"mdt": 1, "win": 1, "mon": 2, "monw": 2, "cnt": 3}
CALL = ["East Passage", "North Arm"]


def run_core(W):
    orig = C.world
    C.world = lambda seed: W
    try:
        return C.core(C.SEED)
    finally:
        C.world = orig


def rnd(x, dp):
    v = round(float(x), dp)
    return int(v) if dp == 0 else v


def top2(v):
    return sorted(NAMES[j] for j in np.argsort(-np.asarray(v))[:2])


def stated_band(g, ua, ub, dp, ea=None, eb=None):
    """the family's band (core.py), never under 3 per cent of the figure each side, rounded outward but never past
    the range the rubric's pricing earns (ea, eb)."""
    lo, hi = min(ua, g - 0.03 * abs(g)), max(ub, g + 0.03 * abs(g))
    f = 10 ** dp
    lo_r, hi_r = math.floor(lo * f) / f, math.ceil(hi * f) / f
    if ea is not None and lo_r < ea:
        lo_r = math.ceil(ea * f) / f
    if eb is not None and hi_r > eb:
        hi_r = math.floor(eb * f) / f
    return [rnd(lo_r, dp), rnd(hi_r, dp)]


def pack_counts(target):
    """the assembly the Step-by-Step reports: rows as shipped, and what one outage per aid and spell leaves."""
    out = {}
    with open(os.path.join(target, WD.FILES["faults"]), newline="") as f:
        rows = list(csv.DictReader(f))
    out["fault tickets"] = len(rows)
    out["VTS tickets"] = sum(r["desk"] == "VTS Corran" for r in rows)
    out["depot tickets"] = len(rows) - out["VTS tickets"]
    keys = {(int(r["aid"].split("/")[-1]), r["repaired_date"]) for r in rows}
    out["outages"] = len(keys)
    out["second desk copies"] = len(rows) - len(keys)
    out["prefixed aid numbers"] = sum("/" in r["aid"] for r in rows)
    with open(os.path.join(target, WD.FILES["rounds"]), newline="") as f:
        rr = list(csv.DictReader(f))
    out["round visits"] = len(rr)
    out["visits found unlit"] = sum(r["found"] == "unlit" for r in rr)
    out["visits with a defect already open"] = sum(r["action"] == "defect already open" for r in rr)
    with open(os.path.join(target, WD.FILES["ais"]), newline="") as f:
        ar = list(csv.DictReader(f))
    out["AIS rows"] = len(ar)
    out["AIS nights on the backup receiver"] = len({r["night_of"] for r in ar if "backup" in r["receiver"]})
    con = sqlite3.connect(os.path.join(target, WD.FILES["telemetry"]))
    out["telemetry nights"] = con.execute("SELECT COUNT(*) FROM nightly").fetchone()[0]
    out["telemetry nights on firmware 3.2.0"] = con.execute("SELECT COUNT(*) FROM nightly WHERE fw='3.2.0'").fetchone()[0]
    out["lanterns on firmware 3.2.0"] = con.execute("SELECT COUNT(DISTINCT unit_serial) FROM nightly WHERE fw='3.2.0'").fetchone()[0]
    out["telemetry nights logged LIT"] = con.execute("SELECT COUNT(*) FROM nightly WHERE status='LIT'").fetchone()[0]
    con.close()
    with open(os.path.join(target, WD.FILES["lfaults"]), newline="") as f:
        lf = list(csv.DictReader(f))
    out["lamp and controller faults"] = sum(r["event"] != "low-voltage disconnect" for r in lf)
    out["low-voltage disconnects"] = sum(r["event"] == "low-voltage disconnect" for r in lf)
    return out


def figures(o, spec, counts, target=TARGET):
    W = o["W"]
    R, F = o["R"], o["F"]
    rg = C.ranges(o)
    fig = {"call": " and ".join(CALL), "rejected": "Harbour Entrance and Main Channel", "districts": list(NAMES)}
    steps = {}
    for key in KEYS:
        dp = DP[key]
        tab = {}
        for j, n in enumerate(NAMES):
            g = float(R["golden"][key][j])
            tab[n] = {"golden": rnd(g, dp), "band": stated_band(g, rg[key][0][j], rg[key][1][j], dp, rg[key][2][j], rg[key][3][j]),
                      "earned": [float(rg[key][2][j]), float(rg[key][3][j])], "raw": g}
        steps[key] = tab
    fig["steps"] = steps
    rf = o["fam"]["rates"]
    fig["rates"] = {}
    for i, lab in enumerate(("beacon", "buoy")):
        g = float(R["golden"]["rates"][i])
        lo, hi = min(rf[:, i].min(), g), max(rf[:, i].max(), g)
        w = hi - lo
        fig["rates"][lab] = {"golden": rnd(g, 3), "band": stated_band(g, lo - 0.25 * w, hi + 0.25 * w, 3), "raw": g}
    fig["outer banks without the works plan"] = rnd(o["cnt_noplan"][NAMES.index("Outer Banks")], 1)
    fig["combine"] = {n: rnd(F["golden"][j], 2) for j, n in enumerate(NAMES)}
    fam = o["famF"]
    fig["combine family"] = {n: [rnd(fam[:, j].min(), 2), rnd(fam[:, j].max(), 2)] for j, n in enumerate(NAMES)}
    gi = [NAMES.index(n) for n in CALL]
    oth = [j for j in range(C.ND) if j not in gi]
    fig["variants"] = int(len(fam))
    fig["nearest approach"] = rnd((fam[:, gi].min(1) - fam[:, oth].max(1)).min(), 3)
    s1n, s2n = len(o["s1fam"]), len(o["s2fam"])
    gap = fam[:, gi].min(1) - fam[:, oth].max(1); k_ = int(np.argmin(gap))
    assert k_ < s1n * s2n
    fig["battery"] = {"step 1 readings": s1n, "step 2 readings": s2n, "step 3 counts": int(len(fam) - s1n * s2n),
                      "nearest at": {"step 1": o["fam_lab"]["mdt"][k_ // s2n], "step 2": o["fam_lab"]["mon"][k_ % s2n],
                                     "third": NAMES[oth[int(np.argmax(fam[k_, oth]))]]}}
    fig["targets"] = {n: float(C.TARGET[j]) for j, n in enumerate(NAMES)}
    fig["aids"] = {n: int(o["aids"][j]) for j, n in enumerate(NAMES)}
    fig["darkness hours 2027-28"] = rnd(C.DEN, 1)
    # the routes the Step-by-Step and the Alternative box name
    lyc = o["r3_wrong"]["last year's logged outages"]
    out3 = lambda r: dict(r, cnt=lyc)
    left = {}
    for lab, r in (("step 1 left out", R["S1"]), ("step 2 left out", R["S2"]), ("step 3 left out", out3(R["golden"])),
                   ("steps 1 and 2 left out", R["S1+S2"]), ("steps 1 and 3 left out", out3(R["S1"])),
                   ("steps 2 and 3 left out", out3(R["S2"])), ("all three left out", out3(R["S1+S2"]))):
        v = o["combine"](r)
        s_, _ = C.price(spec, o, None, r=dict(r, rates=np.array([np.nan, np.nan]) if ("3" in lab or "all" in lab) else r["rates"]))
        left[lab] = {"combine": {n: rnd(v[j], 2) for j, n in enumerate(NAMES)}, "call": " and ".join(top2(v)),
                     "score": int(round(s_))}
    fig["steps left out"] = left
    lv = lambda key, v: int(((v >= rg[key][2]) & (v <= rg[key][3])).sum())
    routes = {}
    for k in ("S1+S2", "rigorous", "generous", "calibrated", "hedge", "cutoff", "k5", "one_fact_S1", "one_fact_S2"):
        r = R[k]
        routes[k] = {"call": " and ".join(top2(F[k])), "score": int(round(C.price(spec, o, k)[0])),
                     "combine": {n: rnd(F[k][j], 2) for j, n in enumerate(NAMES)},
                     "figures": {key: {n: rnd(r[key][j], DP[key]) for j, n in enumerate(NAMES)} for key in KEYS},
                     "inside": {key: lv(key, r[key]) for key in KEYS},
                     "rates": [rnd(r["rates"][0], 3), rnd(r["rates"][1], 3)]}
    fig["routes"] = routes

    def pick(key, sub):
        return next(i for i, l in enumerate(o["fam_lab"][key]) if sub in l)
    valid = {}
    for key, sub in (("mdt", "the joint fit on 2021-10 to 2027-09 only, traffic 12 months"),
                     ("mdt", "the golden's joint fit, traffic 12 months, waits from 3 years"),
                     ("win", "the joint fit on 2021-10 to 2027-09 only"), ("win", "a Category 3 factor"),
                     ("mon", "(12.75, 12.4), exp, yield ceiling 12.72, step 0.01, fitted"),
                     ("mon", "(12.7, 12.32), exp, yield ceiling 12.65, step 0.01, fitted"),
                     ("monw", "(12.75, 12.4), exp, yield ceiling 12.72, step 0.01, fitted pair"),
                     ("cnt", "simple, lit nights, whole record"), ("cnt", "the count on the nights a light is lit"),
                     ("cnt", "the joint fit on 2021-10 to 2027-09 only")):
        i = pick(key, sub)
        v = o["fam"][key][i]
        valid.setdefault(key, {})[o["fam_lab"][key][i]] = {"figures": {n: rnd(v[j], DP[key]) for j, n in enumerate(NAMES)},
                                                           "inside": lv(key, v)}
    for sub in ("simple, lit nights, whole record", "simple, all nights, whole record",
                "the joint fit on 2021-10 to 2027-09 only"):
        i = pick("rates", sub)
        valid.setdefault("rates", {})[sub] = [rnd(o["fam"]["rates"][i][0], 3), rnd(o["fam"]["rates"][i][1], 3)]
    fig["valid routes"] = valid
    fig["wrong counts"] = {k: {n: rnd(v[j], 1) for j, n in enumerate(NAMES)} for k, v in o["r3_wrong"].items()}
    fig["wrong counts inside"] = {k: lv("cnt", v) for k, v in o["r3_wrong"].items()}
    # step 1's fit
    xg = o["fits"]["golden"][0]
    lg = lambda a: 0.5 * (1 + math.tanh(a / 2))
    fig["step 1 fit"] = {"report chance per general passage": round(lg(xg[3]), 4),
                         "report chance per pilot passage": round(lg(xg[4]), 4),
                         "winter excess": round(float(xg[2]), 3),
                         "outage rate per lit year, beacon": rnd(math.exp(xg[1]) * 365.25, 3),
                         "outage rate per lit year, buoy": rnd(math.exp(xg[0]) * 365.25, 3)}
    wt = C.waits(W)
    fig["repair waits"] = {n: rnd(wt[j], 2) for j, n in enumerate(NAMES)}
    fig["repaired on the spot share"] = rnd(C.pfix_of(W), 3)
    fig["tests"] = {"S1": {name: (None if s is None else round(float(s), 2)) for name, s, p, ok in o["adm1"]},
                    "S2": {name: (None if s is None else round(float(s), 2)) for name, s, p, ok in o["adm2"]},
                    "admitted": {name: bool(ok) for name, s, p, ok in o["adm1"] + o["adm2"]}}
    # step 2's fit
    P = o["parts"]["P"]
    low = P["low"]
    dep = W["dep"]
    fig["step 2 fit"] = {"lanterns whose dawn volts went under 12.30": int(low.sum()),
                         "Ketch Point low lanterns": int((low & (dep == "N")).sum()),
                         "Swanwick low lanterns": int((low & (dep == "S")).sum()),
                         "Ketch Point battery-save median": rnd(np.median(P["thd"][low & (dep == "N")]), 2),
                         "Ketch Point restore median": rnd(np.median(P["thr"][low & (dep == "N")]), 2),
                         "Swanwick battery-save median": rnd(np.median(P["thd"][low & (dep == "S")]), 2),
                         "Swanwick restore median": rnd(np.median(P["thr"][low & (dep == "S")]), 2),
                         "climate seasons": len(C.SEASONS)}
    fal = o["fal"]
    fig["falsification"] = {k: {"observed spread": round(v[0], 4), "predicted spread": round(v[1], 4),
                                "miss": round(abs(v[0] - v[1]), 4), "nights": int(v[2])} for k, v in fal.items()}
    fm = fal["the maker's setting"]
    fig["slice"] = {"observed difference": round(2 * fal["golden"][0], 4), "fitted difference": round(2 * fal["golden"][1], 4),
                    "maker difference": round(2 * fm[1], 4), "nights": int(fal["golden"][2])}
    fig["repair"] = repair(o, W, P, target)
    fig["assembly"] = counts
    fig["unmonitored lights"] = int((~W["mon"]).sum())
    fig["monitored lanterns"] = int(W["mon"].sum())
    fig["spells"] = int(len(W["seg"]))
    fig["outages logged"] = int((W["ev"][:, 3] < 2).sum())
    fig["outages reported"] = int((W["ev"][:, 3] == 1).sum())
    fig["outages found"] = int((W["ev"][:, 3] == 0).sum())
    fig["conventions"] = {"full nights dusk": 12.70, "full nights dawn": 12.32, "pair grid": 0.01,
                          "battery-save range": list(C.RANGE[0]), "restore range": list(C.RANGE[1]),
                          "factory pair": list(C.FACT), "restore margin": C.HYST, "battery-save intensity per cent": 40,
                          "check slice dusk": [12.30, 12.44], "check slice dawn": 12.20, "check slice reset": 12.62,
                          "full nights strict": [12.75, 12.40], "yield ceiling": [12.72, 12.65],
                          "low lantern dawn": C.RANGE[0][1], "cut-off dawn": 12.10, "traffic windows months": [6, 24, 36, 96], "climate first season": 1965,
                          "window test limit": 2.77, "share test limit": 1.96, "six-month window nights": [183, 182],
                          "recent years tested": 3,
                          "works in service": "1 December 2027", "piled buoys": C.WORKS[1],
                          "volts per unit charge": C.VS, "controller and AIS draw": C.A_AIS, "rest volts empty": C.V0,
                          "rest volts full": round(C.V0 + C.VS, 2), "disconnect volts": C.VLVD, "pair fit dusk": 12.75,
                          "yield exposure floor": 0.3, "yield panel factor": 1.6}
    fig["v6"] = {"golden": 100, "one hard step lost": int(round(C.price(spec, o, "S1")[0])),
                 "both hard steps lost": int(round(C.price(spec, o, "S1+S2")[0]))}
    return fig


def _window_variant(W, P, thd, thr, fault_save=False, lvd_save=True):
    """core.s2_window's replay of the year just ended, with the two readings the fork table refuses as switches:
    battery-save hours added on FAULT nights as well (fault_save, SF25 b) and none on LVD nights (lvd_save False,
    SF26 b). With neither switch it is core.s2_window."""
    Vd = W["Vd_obs"]; M = Vd.shape[0]; H = C.HD[:C.T]
    fn = C.fault_nights(W)
    if fault_save:
        fn = np.zeros_like(fn)
    rf = C.VS * (W["L"] + C.A_AIS)[:, None] / (12 * P["Crec"])
    st = np.zeros(M, int); tot = np.zeros(M)
    for t in range(C.T):
        v = Vd[:, t]
        st = np.where(v >= thr, 0, np.where(v < thd, 1, st))
        fh = np.where(st == 0, np.minimum(H[t], np.maximum(0.0, v - thd) / rf[:, t]), 0.0)
        dh = H[t] - fh
        if t >= C.T0:
            skip = fn[:, t] | (np.zeros(M, bool) if lvd_save else W["off"][:, t] > 0)
            tot += np.where(skip, 0.0, np.maximum(dh - W["off"][:, t], 0.0))
        st = np.where(dh > 1e-9, 1, st)
    return tot


def _fixed_unmasked(W):
    """core.mon_window_fixed with no FAULT night masked (the disconnect hours of a FAULT night counted again)."""
    saved = C.fault_nights(W)
    W["_fault"] = np.zeros_like(saved)
    try:
        return C.mon_window_fixed(W)
    finally:
        W["_fault"] = saved


def pilot_check(target):
    """in Harbour Entrance and Main Channel: the VTS desk's reports by source, and pilot passages over all passages."""
    with open(os.path.join(target, WD.FILES["register"]), newline="") as f:
        dist = {int(r["aid_no"]): r["district"] for r in csv.DictReader(f)}
    two = ("Harbour Entrance", "Main Channel")
    with open(os.path.join(target, WD.FILES["faults"]), newline="") as f:
        rr = [r for r in csv.DictReader(f) if r["desk"] == "VTS Corran"
              and dist[int(r["aid"].split("/")[-1])] in two]
    codes = {WD.CODE[n] for n in two}
    pas = {"general": 0, "pilot": 0}
    with open(os.path.join(target, WD.FILES["ais"]), newline="") as f:
        for r in csv.DictReader(f):
            if r["district"] in codes:
                pas[r["class"]] += int(r["passages"])
    return {"desk reports": len(rr), "pilot reports": sum(r["source"] == "pilot report" for r in rr),
            "pilot passages": pas["pilot"], "passages": pas["general"] + pas["pilot"],
            "pilot share of passages": round(pas["pilot"] / (pas["general"] + pas["pilot"]), 4)}


def repair(o, W, P, target):
    """the figures the judge's pass 1 repair adds to the blocks and the fork table (SF20 to SF26)."""
    mon, ga, mk = W["mon"], W["ga"], W["mk"]
    dsum = lambda v: np.array([v[(ga == g) & mon].sum() for g in range(C.ND)])
    per = lambda v: C.per_aid(W, v)
    mp = lambda v, dp=1: {n: rnd(v[j], dp) for j, n in enumerate(NAMES)}
    rg = C.ranges(o)
    lv = lambda key, v: int(((v >= rg[key][2]) & (v <= rg[key][3])).sum())
    R = o["R"]
    out = {}

    def third(v):
        j = np.argsort(-np.asarray(v))[:3]
        return {"call": " and ".join(sorted(NAMES[i] for i in j[:2])), "third": NAMES[j[2]],
                "margin": rnd(v[j[1]] - v[j[2]], 3)}
    fe = o["fe"]
    lg = lambda a: 1 / (1 + np.exp(-np.asarray(a, float)))
    out["district factor"] = dict(third(fe["F"]), **{
        "general chance": mp(lg(fe["x"][5:5 + C.ND]), 4), "pilot chance": round(float(lg(fe["x"][4])), 4),
        "hours an outage": mp(fe["mdt"]), "year just ended": mp(fe["win"]), "combine": mp(fe["F"], 3),
        "inside": {"mdt": lv("mdt", fe["mdt"]), "win": lv("win", fe["win"])}})
    po = o["pooled"]
    out["pooled report chance"] = dict(third(po["F"]), **{
        "hours an outage": mp(po["mdt"]), "combine": mp(po["F"], 3), "inside": {"mdt": lv("mdt", po["mdt"])},
        "pilot check": pilot_check(target)})
    out["step 2 rivals"] = {k: mp(v) for k, v in o["rx_fig"].items()}
    out["step 2 rival calls"] = {k: third(v) for k, v in o["rx_F"].items()}
    rx = o["rx"]
    out["LIT-only pairs changed"] = {"12.75": int(rx["lit pairs changed 12.75"]), "12.70": int(rx["lit pairs changed 12.70"])}
    out["median-ratio yield over the golden's"] = {"median": round(rx["median ratio"][0], 4), "mean": round(rx["median ratio"][3], 4)}
    out["one yield per watt"] = {"yield": round(rx["per W"][0], 4), "F": round(rx["per W"][1], 2), "df": [rx["per W"][2], rx["per W"][3]]}
    out["outcome-selected yield over the golden's"] = {"median": round(rx["outcome"][0], 3), "5th": round(rx["outcome"][1], 3),
                                                       "mean": round(rx["outcome"][3], 3)}
    out["log-drop capacity over the golden's"] = round(rx["logcap"][0], 4)
    # the yield the golden fits: each lantern's, in Ah per kWh/m2, and per W of the register's panel rating
    with open(os.path.join(target, WD.FILES["register"]), newline="") as f:
        reg = sorted(csv.DictReader(f), key=lambda x: int(x["aid_no"]))       # the reader's row order
    panel = np.array([float(reg[int(k)]["panel_w"]) for k in mk])
    out["yield"] = {"fleet median Ah per kWh/m2": rnd(np.median(P["Y"]), 2),
                    "fleet median Ah per kWh/m2 per W": rnd(np.median(P["Y"] / panel), 4)}
    # SF20: 2027-28 counted once against the expected fault hours added whole
    mo, s2g = o["parts"]["mo"], o["parts"]["s2g"]
    out["2027-28 save and disconnect hours"] = mp(dsum(per(s2g)))
    out["2027-28 expected fault hours"] = mp(dsum(mo))
    out["2027-28 added whole"] = mp(dsum(mo + per(s2g)))
    # SF25 and SF26: the year just ended under the two refused readings, and the golden replayed here as a check
    d, r = P["thd"], P["thr"]
    gold = dsum(C.mon_window_fixed(W) + per(_window_variant(W, P, d, r)))
    assert np.allclose(gold, R["golden"]["monw"], atol=1e-6), "the replay does not reproduce core's year just ended"
    fsave = dsum(_fixed_unmasked(W) + per(_window_variant(W, P, d, r, fault_save=True)))
    nolvd = dsum(C.mon_window_fixed(W) + per(_window_variant(W, P, d, r, lvd_save=False)))
    out["year just ended with FAULT-night save hours"] = mp(fsave)
    out["year just ended without LVD-night save hours"] = mp(nolvd)
    out["year just ended inside"] = {"FAULT-night save hours": lv("monw", fsave), "no LVD-night save hours": lv("monw", nolvd)}
    out.update(repair2(o, W, P, reg, rg, lv, mp, third))
    return out


def repair2(o, W, P, reg, rg, lv, mp, third):
    """the figures the judge's pass 2 adds: the lanterns the record never took under 12.30 V (the maker's pair in the
    golden, their depot's median fitted pair in the rival, SF27), the lantern whose pair the LIT-only fit moves in
    East Passage, and the stacked case of step 1's within-district chances with one yield per watt for the fleet."""
    R, rx, low, dep = o["R"], o["rx"], P["low"], W["dep"]
    ga, mk = W["ga"], W["mk"]
    out = {}
    unseen = ~low
    assert int(unseen.sum()) == int(rx["depot median for the unseen"])
    assert np.all(P["thd"][unseen] == C.FACT[0]) and np.all(P["thr"][unseen] == C.FACT[1])
    dm = o["rx_fig"]["depot median for the unseen, 2027-28"]
    dmw = o["rx_fig"]["depot median for the unseen, year just ended"]
    out["unseen lanterns"] = {
        "count": int(unseen.sum()), "low": int(low.sum()), "pair in the golden": list(C.FACT),
        "depot median pairs": {d_: [rnd(np.median(P["thd"][low & (dep == d_)]), 2), rnd(np.median(P["thr"][low & (dep == d_)]), 2)]
                               for d_ in sorted(set(dep))},
        "2027-28": mp(dm), "year just ended": mp(dmw), "inside": {"mon": lv("mon", dm), "monw": lv("monw", dmw)},
        "combine": dict(third(o["rx_F"]["depot median for the unseen, 2027-28"]),
                        values=mp(o["rx_F"]["depot median for the unseen, 2027-28"], 3))}
    # the LIT-only pair (dusk under 12.70 V, FAULT and LVD nights out) on each low lantern, against the golden's
    fn = C.fault_nights(W); lvdn = W["off"] > 0
    thd, thr = P["thd"].copy(), P["thr"].copy()
    for i in np.where(low)[0]:
        d_, r_, sse_ = C._thr_sse(W, i, P["Crec"][i], 12.70, ~fn[i] & ~lvdn[i])
        j = int(np.argmin(sse_)); thd[i], thr[i] = d_[j], r_[j]
    moved = np.where((np.abs(thd - P["thd"]) > 1e-9) | (np.abs(thr - P["thr"]) > 1e-9))[0]
    assert len(moved) == rx["lit pairs changed 12.70"]
    wg = C.s2_window(W, P, P["thd"], P["thr"]); wl = C.s2_window(W, P, thd, thr)
    rows = []
    for i in moved:
        r_ = reg[int(mk[i])]
        rows.append({"aid": int(r_["aid_no"]), "unit": r_["unit_serial"], "district": C.NAMES[int(ga[mk[i]])],
                     "golden pair": [rnd(P["thd"][i], 2), rnd(P["thr"][i], 2)], "LIT-only pair": [rnd(thd[i], 2), rnd(thr[i], 2)],
                     "year just ended, golden": rnd(wg[i], 1), "year just ended, LIT-only": rnd(wl[i], 1)})
    out["LIT-only pair lanterns"] = rows
    # the stacked case: step 1's within-district chances (valid route 2) with one yield per watt for the fleet
    fe = o["fe"]
    st = o["combine"](dict(R["golden"], mdt=fe["mdt"], cnt=fe["cnt"], mon=o["rx_fig"]["one yield per watt, 2027-28"]))
    out["stacked: district chances with one yield per watt"] = dict(third(st), combine=mp(st, 3))
    return out


def effort(o, spec, fig):
    R, F = o["R"], o["F"]
    S = fig["steps"]

    def table(r, keys):
        return {"%s %s" % (n, k): float(r[k][j]) for k in keys for j, n in enumerate(NAMES)}

    def bands(keys):
        return {"%s %s" % (n, k): S[k][n]["band"] for k in keys for n in NAMES}

    def rtab(r):
        return {"beacon": float(r[0]), "buoy": float(r[1])}
    gold = R["golden"]
    rb = {k: fig["rates"][k]["band"] for k in ("beacon", "buoy")}
    a = fig["assembly"]
    asm = {"outages": a["outages"], "spells": fig["spells"], "round visits": a["round visits"]}
    fit1 = {"report chance per general passage": fig["step 1 fit"]["report chance per general passage"],
            "report chance per pilot passage": fig["step 1 fit"]["report chance per pilot passage"]}
    pairs = {k: fig["step 2 fit"][k] for k in ("Ketch Point battery-save median", "Ketch Point restore median",
                                               "Swanwick battery-save median", "Swanwick restore median")}
    falg = {"miss": fig["falsification"]["golden"]["miss"]}
    simple_all = fig["valid routes"]["rates"]["simple, all nights, whole record"]
    reflex = R["S1+S2"]
    res = [
        {"id": "R1", "name": "the spells between known-good points", "graded_as": "Step-by-Step only (Independent step 1)",
         "figure": "effort R1", "depends": [], "independent": "", "golden": asm,
         "passes": {"quick": {"outages": a["fault tickets"], "spells": None, "round visits": a["round visits"]},
                    "careful": dict(asm), "thorough": dict(asm)}},
        {"id": "R2", "name": "the report chance with the outage rate", "graded_as": "Step-by-Step only (Independent step 1)",
         "figure": "effort R2", "depends": ["R1"], "independent": "", "golden": fit1,
         "passes": {"quick": None, "careful": None, "thorough": dict(fit1)}, "precedent": ["L43", "L39"]},
        {"id": "R3", "name": "step 1's figures by district", "graded_as": "Step 1 result; Ask 2", "step": "step 1",
         "figure": "effort R3", "depends": ["R2"], "independent": "", "golden": table(gold, ("mdt", "win")),
         "bands": bands(("mdt", "win")),
         "passes": {"quick": table(reflex, ("mdt", "win")), "careful": table(reflex, ("mdt", "win")),
                    "thorough": table(gold, ("mdt", "win"))}, "precedent": ["L63"]},
        {"id": "R4", "name": "each low lantern's pair", "graded_as": "Step-by-Step only (Independent step 2)",
         "figure": "effort R4", "depends": [], "independent": "", "golden": pairs,
         "passes": {"quick": None, "careful": None, "thorough": dict(pairs)}, "precedent": ["N46", "L56"]},
        {"id": "R5", "name": "step 2's figures by district", "graded_as": "Step 2 result; Ask 3", "step": "step 2",
         "figure": "effort R5", "depends": ["R4"], "independent": "", "golden": table(gold, ("mon", "monw")),
         "bands": bands(("mon", "monw")),
         "passes": {"quick": table(reflex, ("mon", "monw")), "careful": table(reflex, ("mon", "monw")),
                    "thorough": table(gold, ("mon", "monw"))}, "precedent": ["L63"]},
        {"id": "R6", "name": "the falsification check", "graded_as": "Step-by-Step only (Independent step 2)",
         "figure": "effort R6", "depends": ["R4"], "independent": "", "golden": falg,
         "passes": {"quick": None, "careful": None, "thorough": dict(falg)}, "precedent": ["L28"]},
        {"id": "R7", "name": "step 3's rates and counts", "graded_as": "Step 3 result; Ask 1", "step": "step 3",
         "figure": "effort R7", "depends": ["R1"],
         "independent": "the fault log's outages by structure on lit light-nights and the works programme",
         "golden": dict(table(gold, ("cnt",)), **rtab(gold["rates"])),
         "bands": dict(bands(("cnt",)), **rb),
         "passes": {"quick": dict(table({"cnt": o["r3_wrong"]["last year's logged outages"]}, ("cnt",)),
                                  **rtab(simple_all)),
                    "careful": dict(table(reflex, ("cnt",)), **rtab(reflex["rates"])),
                    "thorough": dict(table(gold, ("cnt",)), **rtab(gold["rates"]))}},
        {"id": "R8", "name": "the ranking and the call", "graded_as": "Recommendation", "figure": "effort R8",
         "depends": ["R3", "R5", "R7"], "independent": "", "golden": top2(F["golden"]),
         "passes": {"quick": top2(F["S1+S2"]), "careful": top2(F["S1+S2"]), "thorough": top2(F["golden"])},
         "precedent": ["L26", "L09", "L63"]},
    ]
    fig["effort R1"], fig["effort R2"], fig["effort R3"] = asm, fit1, res[2]["golden"]
    fig["effort R4"], fig["effort R5"], fig["effort R6"] = pairs, res[4]["golden"], falg
    fig["effort R7"], fig["effort R8"] = res[6]["golden"], res[7]["golden"]
    fam = o["famF"]
    s1n = len(o["s1fam"])
    s2n = len(o["s2fam"])
    fam_rows = []
    for i in range(len(fam)):
        if i < s1n * s2n:
            a_, b_ = divmod(i, s2n)
            lab = "step 1: %s; step 2: %s" % (o["fam_lab"]["mdt"][a_], o["fam_lab"]["mon"][b_])
        else:
            lab = "step 3: %s" % o["fam_lab"]["cnt"][len(o["cnt_fit"]) - (len(fam) - i)]
        fam_rows.append({"name": lab, "answer": top2(fam[i])})
    pert = [r for r in fam_rows if ("end of its interval" in r["name"] or "low end" in r["name"] or
                                    "high end" in r["name"])]
    shortcuts = [{"name": k, "answer": top2(F[k])} for k in
                 ("S1", "S2", "S1+S2", "rigorous", "generous", "calibrated", "hedge", "cutoff", "k5", "one_fact_S1",
                  "one_fact_S2")]
    E = {
        "rubric": "v6",
        "steps": {"step 1": {"title": C.STEPS["R1"]["title"], "hard": True, "share": 27.5},
                  "step 2": {"title": C.STEPS["R2"]["title"], "hard": True, "share": 27.5},
                  "step 3": {"title": C.STEPS["R3"]["title"], "hard": False, "share": 20.0}},
        "results": res,
        "hints": [{"sentence": "the Swanwick depot's lanterns switch to battery-save at a higher voltage than the maker's",
                   "rescues": ["R4", "R5"]},
                  {"sentence": "an unmonitored light is dark from before the night it is reported or found",
                   "rescues": ["R2", "R3"]}],
        "factorial": {
            "golden_answer": top2(F["golden"]),
            "reflex_route": {"answer": top2(F["S1+S2"])},
            "judgments": [
                {"id": "S1", "kind": "stump", "step": "step 1",
                 "name": "when an unmonitored light went dark: the report chance fitted on the traffic with the outage rate",
                 "precedent": spec["stumps"]["S1"]["precedents"],
                 "dropped": {"answer": top2(F["S1"]), "results_moved": ["R2", "R3"]},
                 "alone": {"answer": top2(F["S2"]), "results_rescued": ["R2", "R3"]}},
                {"id": "S2", "kind": "stump", "step": "step 2",
                 "name": "what LIT means: each low lantern's battery-save pair from its overnight drops",
                 "precedent": spec["stumps"]["S2"]["precedents"],
                 "dropped": {"answer": top2(F["S2"]), "results_moved": ["R4", "R5", "R6"]},
                 "alone": {"answer": top2(F["S1"]), "results_rescued": ["R4", "R5"]}},
                {"id": "J3", "kind": "reflex", "step": "step 1",
                 "name": "the second desk's copies, the prefixed aid numbers, the late round entries, the swapped "
                         "firmware columns", "precedent": ["R01", "R93"]},
                {"id": "J4", "kind": "reflex", "step": "step 3",
                 "name": "the outage rate by structure on lit exposure, with the works programme's piled beacons",
                 "precedent": ["R93", "R73"]}]},
        "forcing": {"kind": "set", "golden_answer": top2(F["golden"]), "golden_family": fam_rows,
                    "shortcuts": shortcuts, "perturbations": [{"input": r["name"], "answer": r["answer"]} for r in pert]},
        "routes": [{"name": "the golden", "answer": top2(F["golden"]), "golden": True}] +
                  [{"name": s["name"], "answer": s["answer"]} for s in shortcuts],
        "core_prices": {k: int(round(C.price(spec, o, k)[0])) for k in
                        ("golden", "S1", "S2", "S1+S2", "rigorous", "generous", "calibrated", "hedge", "cutoff")},
    }
    return E


def identical(o1, o2):
    bad = []
    for k in o1["R"]["golden"]:
        a, b = np.asarray(o1["R"]["golden"][k], float), np.asarray(o2["R"]["golden"][k], float)
        if not np.allclose(a, b, rtol=1e-9, atol=1e-9):
            bad.append("golden %s" % k)
    for k in ("S1", "S2", "S1+S2", "rigorous", "generous", "calibrated", "hedge", "cutoff"):
        if not np.allclose(o1["F"][k], o2["F"][k], rtol=1e-9, atol=1e-9):
            bad.append("route %s" % k)
    if not np.allclose(o1["famF"], o2["famF"], rtol=1e-9, atol=1e-9):
        bad.append("family")
    return bad


def main():
    target = sys.argv[sys.argv.index("--target") + 1] if "--target" in sys.argv else TARGET
    W = reader.merged(target)
    bad = reader.compare(W, WD.world())
    assert not bad, "the pack does not read back to the world: %s" % bad
    o = run_core(W)
    spec = C.build_spec(o)
    if "--fast" not in sys.argv:
        o0 = C.core(C.SEED)
        bad = identical(o, o0)
        assert not bad, "figures from the pack differ from core.py on the world: %s" % bad
        print("the pack's figures equal core.py's on the world")
    fig = figures(o, spec, pack_counts(target), target)
    E = effort(o, spec, fig)
    with open(os.path.join(HERE, "figures.json"), "w") as f:
        json.dump(fig, f, indent=1, sort_keys=True)
    with open(os.path.join(HERE, "effort.json"), "w") as f:
        json.dump(E, f, indent=1, sort_keys=True)
    print("call", fig["call"], "| v6", E["core_prices"])
    for key in KEYS:
        print(key, " ".join("%s %s %s" % (n[:6], S["golden"], S["band"]) for n, S in fig["steps"][key].items()))
    print("rates", fig["rates"]["beacon"]["golden"], fig["rates"]["beacon"]["band"], fig["rates"]["buoy"]["golden"],
          fig["rates"]["buoy"]["band"])


if __name__ == "__main__":
    main()
