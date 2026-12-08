"""Every figure the answer blocks and the goldens state, computed from target/ through reader.py and core.py's own
estimators, written to generator/figures.json, with effort.json from the same objects.

core.py's main() is run on the world read back from the cut pack (its world builder swapped for the reader), so the
CORE PASS verdict, the battery and the prices are the cut pack's. The labelled figures below call the same core.py
functions on the same world.

    python3 task35/generator/results.py
"""
import contextlib
import io
import itertools
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import core as C  # noqa: E402
import corelib  # noqa: E402
import reader  # noqa: E402
import world as WD  # noqa: E402

M = C.MEMBERS
GRADED = {"q": ["s104", "s122", "s131"], "x": ["s117", "s153"], "d": ["s117", "s140"]}


def r2(x):
    return round(float(x), 2)


def band(g, fam):
    lo, hi = min(fam + [g]), max(fam + [g])
    w = hi - lo
    return [min(lo - 0.25 * w, g - 0.03 * abs(g)), max(hi + 0.25 * w, g + 0.03 * abs(g))]


def attach_kinds(Wp):
    """The truth (core.py's line kinds) laid on the pack's lines, for the bar block only; no estimator reads it."""
    W = WD.world()
    a, b = W["ref"], Wp["ref"]
    sec_a = np.round(a["min"] * 60).astype(int)
    sec_b = np.round(b["min"] * 60).astype(int)
    oa = np.lexsort((np.round(a["val"] * 100).astype(int), sec_a, a["day"], a["store"]))
    ob = np.lexsort((np.round(b["val"] * 100).astype(int), sec_b, b["day"], b["store"]))
    assert (a["store"][oa] == b["store"][ob]).all() and (a["day"][oa] == b["day"][ob]).all()
    assert np.allclose(a["val"][oa], b["val"][ob])
    kind = np.empty(len(b["val"]), dtype=a["kind"].dtype)
    kind[ob] = a["kind"][oa]
    b["kind"] = kind


def core_on_pack(Wp):
    """core.py's main() on the world read back from the pack; its locals are kept so that every figure below is the
    one core.py computes."""
    keep = C.build_world
    C.build_world = lambda seed=C.SEED: Wp
    buf = io.StringIO()
    cap = {}

    def prof(frame, event, arg):
        if event == "return" and frame.f_code is C.main.__code__:
            cap.update(frame.f_locals)
    try:
        with contextlib.redirect_stdout(buf):
            sys.setprofile(prof)
            try:
                spec = C.main()
            finally:
                sys.setprofile(None)
            code = corelib.run(spec)
    finally:
        C.build_world = keep
    out = buf.getvalue()
    code = code or (0 if C.RAW_OK else 1)
    out += "%s  no raw pairing lands two exchange figures\n" % ("PASS" if C.RAW_OK else "FAIL")
    prices = {}
    for lab, key in (("golden", "golden"), ("step1 lost alone", "S1"), ("step2 lost alone", "S2"),
                     ("step1 and step2 lost", "S1+S2"), ("rigorous standard route", "rigorous"),
                     ("calibrated run route", "calibrated"), ("cutoff run route", "cutoff"),
                     ("generous run route", "generous"), ("hedge run route", "hedge")):
        m = re.search(r"^\| %s \| \w+ \| (\d+) \|" % re.escape(lab), out, re.M)
        prices[key] = int(m.group(1))
    for lab, key in (("cutoff:value-match-equal-split", "value match, equal split"),
                     ("cutoff:value-match-unique", "value match, unique matches")):
        m = re.search(r"^  %s: .*; v6 rubric (\d+)$" % re.escape(lab), out, re.M)
        prices[key] = int(m.group(1))
    return spec, code, out, prices, cap


def compute(Wp, L):
    """The figures, from core.py's own objects on the pack (L, its main()'s locals) and a few further readings."""
    year, ref = Wp["year"], Wp["ref"]
    m26 = year[ref["day"]] == 2026
    stores = Wp["stores"]
    o = dict(L)
    o["lines"] = {s: int(((ref["store"] == s) & m26).sum()) for s in M}
    o["n_ref"] = len(ref["val"])
    o["WT"] = L["WT"]
    # step 3 components
    import datetime as dt
    Ld = Wp["ledger"]
    comp = {}
    for s in C.STUDIO_MEMBERS:
        t26 = sum(dep for _, s_, k, dep in Ld["taken"] if s_ == s and year[k] == 2026) / 1000.0
        a26 = sum(dep for _, s_, k, dep in Ld["applied"] if s_ == s and year[k] == 2026) / 1000.0
        b0 = Ld["balance"][s][dt.date(2025, 12, 31)] / 1000.0
        b1 = Ld["balance"][s][dt.date(2026, 12, 31)] / 1000.0
        comp[s] = {"open end 2025": b0, "taken 2026": t26, "applied 2026": a26, "open end 2026": b1}
    o["d_comp"] = comp
    o["ratio"] = {s: float(C.refunds_daily(Wp, s)[year == 2026].sum() / Wp["own"][s][year == 2026].sum())
                  for s in stores}
    o["q_with_xmas_week"] = {s: fit_all_weeks(Wp, s) for s in GRADED["q"]}
    # the surge construction, stated so it rebuilds
    sc = {}
    for winter in (2026, 2025):
        (s0, s1), (c0, c1) = C.WINTERS[winter]
        thu = C.week_thursdays(Wp)
        sw = np.array([dt.date(*s0) <= d <= dt.date(*s1) for d in thu])
        cw = np.array([dt.date(*c0) <= d <= dt.date(*c1) for d in thu])
        z = C.weekly(Wp, C.dc_series(Wp, 2))
        own_tot = sum(C.weekly(Wp, Wp["own"][x]) for x in stores)
        rate = z[cw].sum() / own_tot[cw].sum()
        mon = lambda i: C.A0 + dt.timedelta(7 * int(i))
        sc[winter] = {"surge weeks": [mon(np.nonzero(sw)[0][0]).isoformat(),
                                      (mon(np.nonzero(sw)[0][-1]) + dt.timedelta(6)).isoformat()],
                      "calm weeks": [mon(np.nonzero(cw)[0][0]).isoformat(),
                                     (mon(np.nonzero(cw)[0][-1]) + dt.timedelta(6)).isoformat()],
                      "n surge": int(sw.sum()), "n calm": int(cw.sum()),
                      "chain surge hand-backs": float(z[sw].sum()), "chain calm rate pct": 100.0 * float(rate),
                      "chain surge sales": float(own_tot[sw].sum()),
                      "chain excess": float(z[sw].sum() - rate * own_tot[sw].sum())}
    o["surge construction"] = sc
    # the full fit held out in the surge windows, the two winters pooled, and the 2025-26 surge share read as a 2026
    # share (the surge form's ten weeks at its share, the fit's share for the rest of 2026)
    thu = C.week_thursdays(Wp)
    surge_m = np.zeros(len(thu), dtype=bool)
    for winter in (2026, 2025):
        (s0, s1), _ = C.WINTERS[winter]
        surge_m |= np.array([dt.date(*s0) <= d <= dt.date(*s1) for d in thu])
    wk_year = np.array([d.year for d in thu])
    hold = {}
    for s in M:
        y, z, own = C.step1_design(Wp, s)
        keep = np.isin(wk_year, (2025, 2026)) & ~surge_m
        keep[-1] = False
        qf = float(np.linalg.lstsq(np.column_stack([z, own])[keep], y[keep], rcond=None)[0][0])
        pts_, t_ = C.outside_loading(Wp, s, qf, ~surge_m)
        hold[s] = {"share pct": 100 * qf, "points": pts_, "t": t_}
    o["full fit held out in the surge weeks"] = hold
    num, den = {x: 0.0 for x in stores}, 0.0
    for winter in (2026, 2025):
        (s0, s1), (c0, c1) = C.WINTERS[winter]
        sw = np.array([dt.date(*s0) <= d <= dt.date(*s1) for d in thu])
        cw = np.array([dt.date(*c0) <= d <= dt.date(*c1) for d in thu])
        z = C.weekly(Wp, C.dc_series(Wp, 2))
        own_all = {x: C.weekly(Wp, Wp["own"][x]) for x in stores}
        tot = sum(own_all.values())
        den += z[sw].sum() - z[cw].sum() / tot[cw].sum() * tot[sw].sum()
        for x in stores:
            yy = C.weekly(Wp, C.refunds_daily(Wp, x))
            num[x] += yy[sw].sum() - yy[cw].sum() / own_all[x][cw].sum() * own_all[x][sw].sum()
    qpool = {x: num[x] / den for x in stores}
    o["surge pooled"] = {"shares": qpool, "left": L["fict"](qpool, L["x_gold"]), "sum": float(sum(qpool.values()))}
    (s0, _), (_, c1) = C.WINTERS[2026]
    zd = C.dc_series(Wp, 2)[:len(Wp["cal"])]
    in26 = year == 2026
    win = np.array([dt.date(*s0) - dt.timedelta(3) <= d <= dt.date(*c1) + dt.timedelta(3) for d in Wp["cal"]])
    qs = L["q_fits"][L["surge_forms"][1]]
    blend = {x: float((qs[x] * zd[in26 & win].sum() + L["q_gold"][x] * zd[in26 & ~win].sum()) / zd[in26].sum())
             for x in stores}
    o["surge as a 2026 share"] = {"weeks share of 2026 hand-backs": float(zd[in26 & win].sum() / zd[in26].sum()),
                                  "shares": blend, "left": L["fict"](blend, L["x_gold"])}
    # the Christmas and hand-back weeks the fit leaves out (a week's Thursday 20 December to 24 January)
    cw_ = C.christmas_weeks(Wp)
    o["christmas weeks"] = [(C.A0 + dt.timedelta(7 * int(i))).isoformat() for i in np.nonzero(cw_)[0]]
    # one more share form a reviewer fits: 2024-26 with a constant and a linear trend
    tr = {}
    for s in GRADED["q"]:
        y, z, own = C.step1_design(Wp, s)
        keep = np.isin(wk_year, (2024, 2025, 2026))
        keep[-1] = False
        X = np.column_stack([z, own, np.ones(len(z)), np.arange(len(z), dtype=float)])
        tr[s] = float(np.linalg.lstsq(X[keep], y[keep], rcond=None)[0][0])
    o["trend form"] = tr
    # the reverse 10-minute pairs at s131 with a sale at exactly ten minutes counted in
    pt = L["pts"]["s131"]
    jr = Wp["journal"]["s131"]
    same = set(zip(jr["till"].tolist(), jr["day"].tolist(), np.round(jr["min"] * 60).astype(int).tolist()))
    hit = C._hit(pt, "own", "rev", 10.0, 0.0) | np.array(
        [(int(t), int(d), int(round(m * 60))) in same for t, d, m in zip(pt["till"], pt["day"], pt["mod"])])
    o["fal incl"] = float((pt["val"] * hit).sum()) / 1000.0
    # the 2025-26 surge share read as a 2026 share: its ten surge and calm weeks at the surge share, the rest of 2026
    # at the fit's share, weighted by the chain's hand-backs
    sc_m = C.surge_weeks(Wp, 2026)
    wday = np.zeros(len(Wp["cal"]), dtype=bool)
    for i in np.nonzero(sc_m)[0]:
        wday[7 * i:7 * i + 7] = True
    blend = {x: float((qs[x] * zd[in26 & wday].sum() + L["q_gold"][x] * zd[in26 & ~wday].sum()) / zd[in26].sum())
             for x in stores}
    o["surge as a 2026 share"] = {"weeks share of 2026 hand-backs": float(zd[in26 & wday].sum() / zd[in26].sum()),
                                  "shares": blend, "left": L["fict"](blend, L["x_gold"])}
    # the strict exchange rule's refuting stretches (what three minutes at 5 per cent leaves out)
    pts = L["pts"]
    st_t = [0, 0]
    st_v = [0, 0]
    for s in M:
        a = C.stretch_pairs(pts[s], 3.0, 20.0, 0.95, 1.05 + 1e-6)
        b = C.stretch_pairs(pts[s], 0.0, 20.0, 1.05 + 1e-6, 2.0)
        st_t = [st_t[0] + a[0], st_t[1] + a[1]]
        st_v = [st_v[0] + b[0], st_v[1] + b[1]]
    split = {}
    for g0, g1 in ((10.0, 15.0), (15.0, 20.0)):
        f_ = r_ = 0
        for s in M:
            a = C.stretch_pairs(pts[s], g0, g1, 0.8, 1e9)
            f_, r_ = f_ + a[0], r_ + a[1]
        split["%d to %d minutes" % (g0, g1)] = [f_, r_, round((f_ - r_) / np.sqrt(f_ + r_), 1)]
    o["ten split"] = split
    o["strict stretches"] = {"3 to 20 minutes within 5 per cent": st_t, "within 20 minutes, 1.05 to 2 of value": st_v}
    o["fal"] = {"golden": L["falsification"]["golden"],
                "raw10": L["falsification"]["rivals"]["raw pairing, 10 minutes, any value"],
                "raw10v": L["falsification"]["rivals"]["raw pairing, 10 minutes, 0.8 of value"],
                "raw15v7": L["falsification"]["rivals"]["raw pairing, 15 minutes, 0.7 of value"]}
    fict = L["fict"]
    o["routes"] = {
        "reflex": L["both"], "S1 lost": L["lattice"]["S1"], "S2 lost": L["lattice"]["S2"],
        "step 3 lost": fict(L["q_gold"], L["x_gold"], dmap=L["d_flow"]),
        "strict exchange": L["run_routes"]["cutoff"],
        "strict exchange, fitted shares": fict(L["q_gold"], L["x_route"]["strict"]),
        "surge excess 2025-26": fict(L["q_fits"][L["surge_forms"][1]], L["x_gold"]),
        "surge excess 2024-25": fict(L["q_fits"][L["surge_forms"][3]], L["x_gold"]),
        "value match, equal split": L["run_routes"]["cutoff:value-match-equal-split"],
        "value match, unique matches": L["run_routes"]["cutoff:value-match-unique"],
        "value-matched shares, equal split": L["match_s2_right"]["equal split"],
        "value-matched shares, unique matches": L["match_s2_right"]["unique matches"],
        "calendar months 2025-26": fict(L["q_fits"]["2025-26, calendar-month levels beside the chain series"],
                                        L["x_gold"]),
        "generous": L["run_routes"]["generous"], "calibrated": L["run_routes"]["calibrated"],
        "hedge": L["run_routes"]["hedge"], "rigorous": L["rigorous"],
    }
    W0 = C.without_deposits(Wp) if "kind" in Wp["ref"] else None
    if W0 is not None:
        o["indep_q"] = {s: C.step1_fit(W0, s) for s in GRADED["q"]}
        o["indep_x"] = {s: C.exchange_netted(C.pair_table(W0, s), 20.0, 0.8)[0] for s in GRADED["x"]}
    return o


def fit_all_weeks(W, s):
    """The golden fit with the last whole week of 2026 (from 21 December) kept in."""
    y, z, own = C.step1_design(W, s)
    wk_year = np.array([d.year for d in C.week_thursdays(W)])
    keep = np.isin(wk_year, (2025, 2026))
    X = np.column_stack([z, own])[keep]
    return float(np.linalg.lstsq(X, y[keep], rcond=None)[0][0])


def call_of(f):
    return [s for s in M if f[s] > C.LINE]


def figures(o, counts, prices, spec):
    gl1, gl2 = C.S1_VARIANTS[0][0], C.S2_VARIANTS[0][0]
    q, xf, xr = o["q_fits"], o["x_fam"], o["x_ref"]
    gold = o["gold"]
    fig = {"call": "s117, s122 and s131", "review": call_of(gold),
           "not reviewed": [s for s in M if s not in call_of(gold)]}
    fig["line thousand pounds"] = C.LINE
    fig["chain web hand-backs 2026"] = r2(o["WT"])
    fig["chain total readings"] = {k: round(v, 1) for k, v in o["wt"].items()}
    fig["chain web hand-backs 2026, 1dp"] = round(o["WT"], 1)
    bridge = {}
    for s in M:
        bridge[s] = {"no-receipt refunds": r2(o["R"][s]), "lines": o["lines"][s],
                     "share pct": round(100 * q[gl1][s], 3), "web hand-backs": r2(q[gl1][s] * o["WT"]),
                     "exchange refunds": r2(xf[gl2][s]), "deposits paid back": r2(o["d_gold"][s]),
                     "left": round(gold[s], 1), "review": "yes" if gold[s] > C.LINE else "no"}
    fig["bridge"] = bridge
    adm1, adm2 = o["adm1"], o["adm2"]
    graded = {}
    for s in GRADED["q"]:
        famv = [100 * q[l][s] for l in adm1]
        g = 100 * q[gl1][s]
        b = band(g, famv)
        if s == "s104":
            # a reviewer's 2024-26 fit with a constant and a trend reads 5.090 (judge pass 2): the edge sits above it
            b = [b[0], max(b[1], 5.10)]
        graded["q_" + s] = {"golden": round(g, 3), "band": [round(b[0], 3), round(b[1], 3)],
                            "admitted lo": round(min(famv), 3), "admitted hi": round(max(famv), 3),
                            "hurried": round(100 * o["own_share"][s], 2)}
    for s in GRADED["x"]:
        famv = [xf[l][s] for l in adm2]
        g = xf[gl2][s]
        b = band(g, famv)
        graded["x_" + s] = {"golden": r2(g), "band": [r2(b[0]), r2(b[1])], "admitted lo": r2(min(famv)),
                            "admitted hi": r2(max(famv)), "hurried": round(o["x_route"]["hurried"][s], 1)}
    for s in GRADED["d"]:
        g = o["d_gold"][s]
        b = band(g, [g])
        graded["d_" + s] = {"golden": r2(g), "band": [r2(b[0]), r2(b[1])], "hurried": r2(o["d_flow"][s]),
                            "unapplied": r2(o["d_unap"][s])}
    cb = band(o["WT"], list(o["wt"].values()))
    graded["chain total"] = {"golden": round(o["WT"], 1), "band": [round(cb[0], 1), round(cb[1], 1)]}
    fig["graded"] = graded
    # step 1
    load1 = o["load1"]

    def loading(lab):
        if lab not in load1:
            return None
        st = max(M, key=lambda m: abs(load1[lab][m][1]))
        return {"store": st, "points": round(load1[lab][st][0], 2), "t": round(load1[lab][st][1], 1)}
    sf = o["surge_forms"]
    sx = "2025-26, Christmas and hand-back weeks left out"
    fig["step 1"] = {
        "admitted": {l: {"sum": round(o["sumq"][l], 3), "s104": round(100 * q[l]["s104"], 3),
                         "s122": round(100 * q[l]["s122"], 3), "s131": round(100 * q[l]["s131"], 3),
                         "outside loading": loading(l)} for l in adm1},
        "refused": {l: {"sum": round(o["sumq"][l], 3), "reason": o["refused1"][l], "outside loading": loading(l)}
                    for l in q if l not in adm1},
        "admitted sums": [round(min(o["sumq"][l] for l in adm1), 3), round(max(o["sumq"][l] for l in adm1), 3)],
        "no own-sales control sum": round(sum(o["q_noctl"].values()), 3),
        "golden sum": round(o["sumq"][gl1], 3),
        "first differences lag-one": [round(min(o["ac_fd"].values()), 2), round(max(o["ac_fd"].values()), 2)],
        "levels lag-one": [round(min(o["ac_lev"].values()), 2), round(max(o["ac_lev"].values()), 2)],
        "till-sales shares pct": {s: round(100 * o["own_share"][s], 2) for s in M},
        "exception ratio pct": {s: round(100 * o["ratio"][s], 2) for s in M},
        "with the week of 21 December": {s: round(100 * v, 3) for s, v in o["q_with_xmas_week"].items()},
        "golden shares pct": {s: round(100 * q[gl1][s], 3) for s in M},
        "surge weeks left out pct": {s: round(100 * q[sx][s], 3) for s in M},
        "surge weeks left out, largest gap points": round(max(abs(100 * (q[sx][s] - q[gl1][s])) for s in M), 2),
        "surge excess 2025-26 pct": {s: round(100 * q[sf[1]][s], 2) for s in M},
        "surge excess 2024-25 pct": {s: round(100 * q[sf[3]][s], 2) for s in M},
        "surge chain 2025-26 sum": round(o["sumq"][sf[0]], 3), "surge chain 2024-25 sum": round(o["sumq"][sf[2]], 3),
        "surge excess 2025-26 sum": round(o["sumq"][sf[1]], 3), "surge excess 2024-25 sum": round(o["sumq"][sf[3]], 3),
        "surge excess 2025-26 loading": loading(sf[1]), "surge excess 2024-25 loading": loading(sf[3]),
        "full fit held out in the surge weeks": {s: {"share pct": round(v["share pct"], 3),
                                                     "points": round(v["points"], 2), "t": round(v["t"], 1)}
                                                 for s, v in o["full fit held out in the surge weeks"].items()},
        "surge pooled pct": {s: round(100 * o["surge pooled"]["shares"][s], 3) for s in M},
        "surge pooled left": {s: round(o["surge pooled"]["left"][s], 1) for s in M},
        "surge pooled sum": round(o["surge pooled"]["sum"], 3),
        "surge as a 2026 share": {"weeks pct of 2026 hand-backs":
                                  round(100 * o["surge as a 2026 share"]["weeks share of 2026 hand-backs"], 1),
                                  "s140 pct": round(100 * o["surge as a 2026 share"]["shares"]["s140"], 2),
                                  "s140 left": round(o["surge as a 2026 share"]["left"]["s140"], 1)},
        "christmas weeks": o["christmas weeks"],
        "surge construction": {str(k): {kk: (round(vv, 3) if isinstance(vv, float) else vv) for kk, vv in v.items()}
                               for k, v in o["surge construction"].items()},
    }
    c2 = o["comp2"]

    def compl(lab):
        return [{"stretch": w_, "forward": f_, "reverse": r_, "se": round(z_, 1)} for w_, f_, r_, z_ in c2[lab]]
    pool = {l: {"lo": round(v[0], 2), "hi": round(v[1], 2), "chi": round(v[2], 0), "df": v[3]}
            for l, v in o["pool_chance"].items()}
    allx = dict(xr)
    allx.update(xf)
    fig["step 2"] = {
        "admitted": {l: {s: r2(xf[l][s]) for s in M} for l in adm2},
        "refused": {l: dict({"completeness": compl(l), "pooled": pool.get(l),
                             "chance": round(o["dom2"][(o["s2_kw"][l]["window"], o["s2_kw"][l]["floor"])][1], 2),
                             "chance 0.9 or more pct": round(100 * o["dom2"][(o["s2_kw"][l]["window"],
                                                                               o["s2_kw"][l]["floor"])][0], 1),
                             "swamped": l in o["swamped2"], "parted": l in o["parted2"],
                             "day-part chance": ({"lo": round(o["part_chance"][l][0], 2),
                                                  "hi": round(o["part_chance"][l][1], 2),
                                                  "chi": round(o["part_chance"][l][2], 0), "df": o["part_chance"][l][3]}
                                                 if l in o["part_chance"] else None)}, **{s: r2(allx[l][s]) for s in M})
                    for l in c2 if l not in adm2},
        "largest kept chance": round(max(o["dom2"][(o["s2_kw"][l]["window"], o["s2_kw"][l]["floor"])][1]
                                         for l in adm2), 2),
        "golden chance": round(o["dom2"][(20.0, 0.8)][1], 2),
        "value cells only, forms refused": sum(1 for l in c2 if l not in adm2 and l in o["parted2"]),
        "golden completeness": compl(gl2),
        "raw 10 minutes any value": {s: round(o["x_route"]["hurried"][s], 1) for s in M},
        "raw 10 minutes 0.8": {s: round(o["x_route"]["raw10v"][s], 1) for s in M},
        "strict 3 minutes 5 pct": {s: round(o["x_route"]["strict"][s], 1) for s in M},
        "strict stretches": o["strict stretches"],
        "ten-minute window, what it leaves out": o["ten split"],
        "golden exchange refunds": {s: r2(xf[gl2][s]) for s in M},
        "golden mean chance": {s: round(o["pbar"][s], 3) for s in M},
        "falsification s131": {k: (r2(v) if k == "golden" else round(v, 1)) for k, v in o["fal"].items()},
        "reverse 10 minutes s131, same-second sales counted": round(o["fal incl"], 1),
    }
    fig["step 3"] = {s: dict({k: r2(v) for k, v in o["d_comp"][s].items()}, **{
        "paid back": r2(o["d_gold"][s]), "taken less applied": r2(o["d_flow"][s]),
        "taken in 2026, never collected": r2(o["d_unap"][s])}) for s in C.STUDIO_MEMBERS}
    fig["remainders"] = {"golden": {s: round(gold[s], 1) for s in M}}
    for k, v in o["routes"].items():
        fig["remainders"][k] = {s: round(v[s], 1) for s in M}
    fig["route calls"] = {k: call_of(v) for k, v in o["routes"].items()}
    cand = o["cand"]
    fig["value match"] = {
        "returns": int(len(cand)), "median candidates": int(np.median(cand)), "mean candidates": round(float(cand.mean()), 1),
        "exactly one pct": round(100 * float((cand == 1).mean()), 2), "none pct": round(100 * float((cand == 0).mean()), 2),
        "equal split shares pct": {s: round(100 * o["q_eq"][s], 3) for s in M},
        "unique match shares pct": {s: round(100 * o["q_un"][s], 3) for s in M},
        "deposits": {s: {"orders": o["dm"][s][0], "one": o["dm"][s][1], "none": o["dm"][s][2], "more": o["dm"][s][3],
                         "first match": r2(o["dm"][s][4]), "unique": r2(o["dm"][s][5])} for s in C.STUDIO_MEMBERS},
        "exact value 10 minutes": {s: round(o["x_route"]["exact10"][s], 1) for s in M},
    }
    fam, labels = o["family"], o["labels"]
    near = {s: min(abs(v - C.LINE) for v in fam[s] + [gold[s]]) for s in M}
    ns = min(near, key=near.get)
    j = int(np.argmin([abs(v - C.LINE) for v in fam[ns]]))
    fig["battery"] = {"readings": len(labels), "share forms": len(adm1), "nettings": len(adm2),
                      "chain totals": len(o["wt"]),
                      "lo": {s: round(min(fam[s]), 1) for s in M}, "hi": {s: round(max(fam[s]), 1) for s in M},
                      "nearest": {s: round(near[s], 1) for s in M},
                      "nearest overall": round(near[ns], 2), "nearest store": ns,
                      "nearest reading": round(fam[ns][j], 1), "nearest labels": labels[j],
                      "every reading files the call": all(call_of({s: fam[s][i] for s in M}) == fig["review"]
                                                          for i in range(len(labels)))}
    fig["assembly"] = dict(counts)
    fig["assembly"]["no-receipt lines 2026 at the six"] = sum(o["lines"].values())
    fig["assembly"]["no-receipt lines"] = int(o["n_ref"])
    fig["assembly"]["journal sales"] = int(sum(len(j_["val"]) for j_ in o["W"]["journal"].values()))
    fig["conventions"] = {"windows minutes": [3, 10, 15, 20, 25, 30, 40, 45], "value floors": [0.6, 0.7, 0.8, 1.0],
                          "stores": len(o["stores"]), "placed back days": [0, 1, 2, 3], "strict value pct": 5,
                          "band floor pct": 3, "tail minutes": [30, 45], "line": 30.0, "line pounds": 30000,
                          "chance cells": 10, "three standard errors": 3, "a quarter": 0.25,
                          "policy clauses": [3.1, 3.2, 5.1, 5.2, 6.2, 7.1, 7.2, 8.2],
                          "refund value cell edges, pounds": [float(x) for x in C.VALUE_BINS[1:-1]]}
    fig["v6 prices"] = prices
    if "indep_q" in o:
        fig["independence"] = {"q without deposit refunds": {s: round(100 * v, 3) for s, v in o["indep_q"].items()},
                               "x without deposit refunds": {s: r2(v) for s, v in o["indep_x"].items()}}
    fig["effort R1"] = {s: r2(o["R"][s]) for s in M}
    fig["effort R2"] = {s: round(100 * q[gl1][s], 3) for s in GRADED["q"]}
    fig["effort R3"] = {s: r2(xf[gl2][s]) for s in GRADED["x"]}
    fig["effort R4"] = {s: r2(o["d_gold"][s]) for s in GRADED["d"]}
    fig["effort R5"] = {"reverse-order exchange value at s131": r2(o["fal"]["golden"])}
    fig["effort R6"] = fig["review"]
    return fig


def effort(o, fig, spec):
    M_ = M
    gq = fig["graded"]
    golden_call = fig["review"]
    R_raw = {s: r2(o["R"][s]) for s in M_}
    R_quick = {s: r2(o["R"][s] + 0) for s in M_}
    res = [
        {"id": "R1", "name": "each listed store's 2026 no-receipt refunds", "graded_as": "Step-by-Step only",
         "figure": "effort R1", "depends": [], "independent": "", "golden": fig["effort R1"],
         "passes": {"quick": None, "careful": dict(R_raw), "thorough": dict(R_raw)}},
        {"id": "R2", "name": "each store's share of the chain's 2026 web hand-backs", "graded_as": "Step 1 result",
         "step": "step1", "figure": "effort R2", "depends": [], "independent": "", "golden": fig["effort R2"],
         "bands": {s: gq["q_" + s]["band"] for s in GRADED["q"]},
         "passes": {"quick": {s: round(100 * o["own_share"][s], 3) for s in GRADED["q"]},
                    "careful": {s: round(100 * o["own_share"][s], 3) for s in GRADED["q"]},
                    "thorough": dict(fig["effort R2"])}, "precedent": ["L85", "L24"]},
        {"id": "R3", "name": "the exchange refunds at s117 and s153", "graded_as": "Step 2 result",
         "step": "step2", "figure": "effort R3", "depends": [], "independent": "", "golden": fig["effort R3"],
         "bands": {s: gq["x_" + s]["band"] for s in GRADED["x"]},
         "passes": {"quick": {s: r2(o["x_route"]["hurried"][s]) for s in GRADED["x"]},
                    "careful": {s: r2(o["x_route"]["raw10v"][s]) for s in GRADED["x"]},
                    "thorough": dict(fig["effort R3"])}, "precedent": ["N07", "L57"]},
        {"id": "R4", "name": "deposits paid back on cancelled special orders at s117 and s140",
         "graded_as": "Step 3 result", "step": "step3", "figure": "effort R4", "depends": [], "independent": "",
         "golden": fig["effort R4"], "bands": {s: gq["d_" + s]["band"] for s in GRADED["d"]},
         "passes": {"quick": {s: r2(o["d_flow"][s]) for s in GRADED["d"]},
                    "careful": {s: r2(o["d_flow"][s]) for s in GRADED["d"]},
                    "thorough": dict(fig["effort R4"])}, "precedent": ["L11", "L63"]},
        {"id": "R5", "name": "reverse-order pairs at s131 hold no exchange value", "graded_as": "Step-by-Step only",
         "figure": "effort R5", "depends": ["R3"], "independent": "",
         "golden": fig["effort R5"], "bands": {"reverse-order exchange value at s131": [-2.5, 2.5]},
         "passes": {"quick": None, "careful": {"reverse-order exchange value at s131": r2(o["fal"]["raw10v"])},
                    "thorough": dict(fig["effort R5"])}, "precedent": ["L28"]},
        {"id": "R6", "name": "the review set", "graded_as": "Recommendation", "figure": "effort R6",
         "depends": ["R1", "R2", "R3", "R4"], "independent": "", "golden": golden_call,
         "passes": {"quick": sorted(sorted(M_, key=lambda s: -o["ratio"][s])[:3]),
                    "careful": call_of(o["routes"]["reflex"]), "thorough": golden_call},
         "precedent": ["L26", "L09"]},
    ]
    fam_rows = [{"name": lab, "answer": call_of({s: o["family"][s][i] for s in M_})}
                for i, lab in enumerate(o["labels"])]
    shortcuts = [{"name": k, "answer": call_of(v)} for k, v in o["routes"].items()
                 if k not in ("step 3 lost",) and call_of(v) != golden_call]
    pert = [{"input": "step 3 taken less applied", "answer": call_of(o["routes"]["step 3 lost"])}] + \
           [{"input": "chain total %s" % l, "answer": call_of(o["fict"](o["q_fits"][C.S1_VARIANTS[0][0]],
                                                                          o["x_fam"][C.S2_VARIANTS[0][0]], v))}
            for l, v in o["wt"].items()]
    E = {
        "rubric": "v6",
        "steps": {"step1": {"title": "each listed store's share of the chain's 2026 web hand-backs", "hard": True,
                            "share": 27.5},
                  "step2": {"title": "the exchange refunds each listed store paid in 2026", "hard": True,
                            "share": 27.5},
                  "step3": {"title": "the deposits each studio store paid back on cancelled special orders in 2026",
                            "hard": False, "share": 20.0}},
        "results": res,
        "hints": [{"sentence": "a busy refund till rings unrelated sales minutes after any refund",
                   "rescues": ["R3"]},
                  {"sentence": "web orders handed back in a store follow the web channel's clock, not the store's own "
                               "till sales", "rescues": ["R2"]}],
        "factorial": {
            "golden_answer": golden_call,
            "reflex_route": {"answer": call_of(o["routes"]["reflex"])},
            "judgments": [
                {"id": "S1", "kind": "stump", "step": "step1",
                 "name": "each store's web hand-backs as its fitted share of the chain's weekly series, not its till "
                         "sales share", "precedent": ["L85", "L24"],
                 "dropped": {"answer": call_of(o["routes"]["S1 lost"]), "results_moved": ["R2"]},
                 "alone": {"answer": call_of(o["fict"](o["q_fits"][C.S1_VARIANTS[0][0]], o["x_route"]["hurried"])),
                           "results_rescued": ["R2"]}},
                {"id": "S2", "kind": "stump", "step": "step2",
                 "name": "exchange refunds as refund-then-sale pairs netted of the pairs a busy till makes anyway",
                 "precedent": ["N07", "L57"],
                 "dropped": {"answer": call_of(o["routes"]["S2 lost"]), "results_moved": ["R3"]},
                 "alone": {"answer": call_of(o["fict"](o["own_share"], o["x_fam"][C.S2_VARIANTS[0][0]])),
                           "results_rescued": ["R3"]}},
                {"id": "J3", "kind": "reflex", "step": "step1",
                 "name": "with-receipt, voided and training lines out of the refund log; re-scanned returns once",
                 "precedent": ["R01"]}]},
        "forcing": {"kind": "set", "golden_answer": golden_call, "golden_family": fam_rows, "shortcuts": shortcuts,
                    "perturbations": pert},
        "routes": [{"name": "the golden", "answer": golden_call, "golden": True}] + shortcuts,
        "core_prices": fig["v6 prices"],
    }
    return E


def main():
    Wp, counts = reader.read()
    attach_kinds(Wp)
    spec, code, out, prices, L = core_on_pack(Wp)
    cache = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".cache")
    os.makedirs(cache, exist_ok=True)
    with open(os.path.join(cache, "task35_core_on_pack.txt"), "w") as f:
        f.write(out)
    assert code == 0, "core.py's checks fail on the cut pack:\n" + out[-3000:]
    o = compute(Wp, L)
    fig = figures(o, counts, prices, spec)
    fig["core on the cut pack"] = re.search(r"^CORE \w+.*$", out, re.M).group(0).strip()
    E = effort(o, fig, spec)
    with open(os.path.join(HERE, "figures.json"), "w") as f:
        json.dump(fig, f, indent=1, sort_keys=True)
    with open(os.path.join(HERE, "effort.json"), "w") as f:
        json.dump(E, f, indent=1, sort_keys=True)
    print(fig["core on the cut pack"], "| call", fig["review"], "| v6", prices)
    for k, v in fig["graded"].items():
        print(k, v)
    print("remainders", fig["remainders"]["golden"])
    print("battery", fig["battery"]["readings"], fig["battery"]["nearest"], fig["battery"]["every reading files the call"])


if __name__ == "__main__":
    main()
