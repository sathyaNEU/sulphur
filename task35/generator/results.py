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
GRADED = {"q": ["s104", "s122", "s131"], "x": ["s117", "s131", "s153"], "d": ["s117", "s140"]}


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
    keep = C.build_world
    C.build_world = lambda seed=C.SEED: Wp
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            spec = C.main()
            code = corelib.run(spec)
    finally:
        C.build_world = keep
    out = buf.getvalue()
    prices = {}
    for lab, key in (("golden", "golden"), ("step1 lost alone", "S1"), ("step2 lost alone", "S2"),
                     ("step1 and step2 lost", "S1+S2"), ("rigorous standard route", "rigorous"),
                     ("calibrated run route", "calibrated"), ("cutoff run route", "cutoff"),
                     ("generous run route", "generous"), ("hedge run route", "hedge")):
        m = re.search(r"^\| %s \| \w+ \| (\d+) \|" % re.escape(lab), out, re.M)
        prices[key] = int(m.group(1))
    return spec, code, out, prices


def compute(Wp):
    year, ref = Wp["year"], Wp["ref"]
    m26 = year[ref["day"]] == 2026
    stores = Wp["stores"]
    o = {}
    R = {s: float(ref["val"][(ref["store"] == s) & m26].sum()) / 1000.0 for s in M}
    lines = {s: int(((ref["store"] == s) & m26).sum()) for s in M}
    o["R"], o["lines"] = R, lines
    o["journal"], o["stores"], o["n_ref"] = Wp["journal"], stores, len(ref["val"])
    wt = {lab: C.step3(Wp, **kw) for lab, kw in C.S3_VARIANTS}
    WT = wt["placed back 2 days"]
    o["wt"], o["WT"] = wt, WT
    # step 3
    L = Wp["ledger"]
    comp = {}
    for s in C.STUDIO_MEMBERS:
        t26 = sum(dep for _, s_, k, dep in L["taken"] if s_ == s and year[k] == 2026) / 1000.0
        a26 = sum(dep for _, s_, k, dep in L["applied"] if s_ == s and year[k] == 2026) / 1000.0
        import datetime as dt
        b0 = L["balance"][s][dt.date(2025, 12, 31)] / 1000.0
        b1 = L["balance"][s][dt.date(2026, 12, 31)] / 1000.0
        comp[s] = {"open end 2025": b0, "taken 2026": t26, "applied 2026": a26, "open end 2026": b1}
    o["d_comp"] = comp
    o["d"] = {s: (C.deposits_back(Wp, s) if s in C.STUDIO_MEMBERS else 0.0) for s in M}
    o["d_flow"] = {s: C.deposits_back(Wp, s, "flow") for s in C.STUDIO_MEMBERS}
    o["d_unap"] = {s: C.deposits_back(Wp, s, "unapplied") for s in C.STUDIO_MEMBERS}
    # step 1
    forms = C.S1_VARIANTS + C.S1_PENDING
    q = {lab: C.step1_all(Wp, kw) for lab, kw in forms}

    def retest(fa, fb, fc):
        return float(np.median([abs(fa[st] - fb[st]) / abs(fc[st]) for st in stores]))
    rep, q25, q26 = {}, {}, {}
    for lab, kw in forms:
        k2 = {a: b for a, b in kw.items() if a != "years"}
        q25[lab] = C.step1_all(Wp, dict(years=(2025,), **k2))
        q26[lab] = C.step1_all(Wp, dict(years=(2026,), **k2))
        rep[lab] = retest(q25[lab], q26[lab], q[lab])
    for den, lab in (("chain", "surge difference over the chain's hand-backs"),
                     ("excess", "surge difference over the chain's own surge excess")):
        q[lab] = C.step1_surge(Wp, den)
        keep_s, keep_c = C.SURGE, C.CALM
        C.SURGE, C.CALM = ((2024, 12, 27), (2025, 1, 24)), ((2025, 1, 25), (2025, 3, 7))
        q25[lab] = C.step1_surge(Wp, den)
        C.SURGE, C.CALM = keep_s, keep_c
        q26[lab] = q[lab]
        rep[lab] = retest(q25[lab], q[lab], q[lab])
    sumq = {lab: float(sum(v.values())) for lab, v in q.items()}
    q_noctl = C.step1_all(Wp, dict(years=(2025, 2026), control=False))
    adm1 = [l for l in q if 0.90 <= sumq[l] <= 1.10 and rep[l] <= 0.10]
    sales_tot = sum(Wp["own"][s][year == 2026].sum() for s in stores)
    own_share = {s: float(Wp["own"][s][year == 2026].sum() / sales_tot) for s in stores}
    refund_tot = sum(C.refunds_daily(Wp, s)[year == 2026].sum() for s in stores)
    refund_share = {s: float(C.refunds_daily(Wp, s)[year == 2026].sum() / refund_tot) for s in stores}
    jan = np.array([(d.month == 1) or (d.month == 12 and d.day >= 27) for d in Wp["cal"]]) & (year == 2026)
    jan_tot = sum(C.refunds_daily(Wp, s)[jan].sum() for s in stores)
    jan_share = {s: float(C.refunds_daily(Wp, s)[jan].sum() / jan_tot) for s in stores}
    ratio = {s: float(C.refunds_daily(Wp, s)[year == 2026].sum() / Wp["own"][s][year == 2026].sum()) for s in stores}
    o.update(q=q, rep=rep, q25=q25, q26=q26, sumq=sumq, q_noctl_sum=float(sum(q_noctl.values())), adm1=adm1,
             own_share=own_share, refund_share=refund_share, jan_share=jan_share, ratio=ratio)
    gl1 = C.S1_VARIANTS[0][0]
    # the golden fit with the week of 21 December 2026 kept in (the fit drops the last whole week)
    o["q_with_xmas_week"] = {s: fit_all_weeks(Wp, s) for s in GRADED["q"]}
    # step 2
    pts = {s: C.pair_table(Wp, s) for s in M}
    xf = {}
    for lab, kw in C.S2_VARIANTS + C.S2_SCREENED + C.S2_REVERSE_BASE:
        xf[lab] = {s: C.exchange_netted(pts[s], **kw)[0] for s in M}
    for lab, kw in C.S2_MIXTURE:
        xf[lab] = {s: C.exchange_mixture(pts[s], **kw) for s in M}
    rev = {}
    for lab, kw in C.S2_VARIANTS + C.S2_SCREENED:
        rev[lab] = {s: C.exchange_netted(pts[s], direction="rev", **kw)[0] for s in M}
    for lab, kw in C.S2_MIXTURE:
        rev[lab] = {s: C.exchange_mixture(pts[s], direction="rev", **kw) for s in M}
    rb = {}
    for lab, kw in C.S2_REVERSE_BASE:
        rb[lab] = [float((pts[s]["val"] * C.chance_model(pts[s], kw["window"], kw["floor"], "rev")).sum() /
                         (pts[s]["val"] * C.chance_model(pts[s], kw["window"], kw["floor"], "fwd")).sum()) for s in M]
    wide = {s: C.exchange_netted(pts[s], 30.0, 0.7)[0] for s in M}
    test2 = {}
    for lab in xf:
        short = max((wide[s] - xf[lab][s]) / wide[s] for s in M)
        if lab in rb:
            okk = all(0.95 <= r <= 1.05 for r in rb[lab]) and abs(short) <= 0.08
            test2[lab] = {"ratio_lo": min(rb[lab]), "ratio_hi": max(rb[lab]), "short": short, "ok": okk}
        else:
            resid = max(abs(rev[lab][s]) / R[s] for s in M)
            test2[lab] = {"resid": resid, "short": short, "ok": resid <= 0.04 and abs(short) <= 0.08}
    adm2 = [l for l in xf if test2[l]["ok"]]
    gl2 = C.S2_VARIANTS[0][0]
    xr = {"raw10": {s: C.exchange_raw(pts[s], 10.0, 0.0) for s in M},
          "raw10v": {s: C.exchange_raw(pts[s], 10.0, 0.8) for s in M},
          "raw15v7": {s: C.exchange_raw(pts[s], 15.0, 0.7) for s in M},
          "strict": {s: C.exchange_raw(pts[s], 3.0, band=0.05) for s in M},
          "raw20": {s: C.exchange_raw(pts[s], 20.0, 0.8) for s in M}}
    xr["hedge"] = {s: 0.5 * (xr["raw10"][s] + C.exchange_raw(pts[s], 15.0, 0.8)) for s in M}
    fal = {"golden": rev[gl2]["s131"], "raw10": C.exchange_raw_rev(pts["s131"], 10.0, 0.0),
           "raw10v": C.exchange_raw_rev(pts["s131"], 10.0, 0.8), "raw15v7": C.exchange_raw_rev(pts["s131"], 15.0, 0.7)}
    gaps = {}
    for s in M:
        kx = (pts[s]["val"] > 0)
        gaps[s] = kx
    o.update(xf=xf, rev=rev, rb=rb, test2=test2, adm2=adm2, xr=xr, fal=fal, wide=wide)
    o["pbar"] = {s: C.exchange_netted(pts[s], 20.0, 0.8)[1] for s in M}
    # the remainders
    qg, xg = q[gl1], xf[gl2]

    def fict(qm, xm, wt_=WT, dm=None):
        dm = o["d"] if dm is None else dm
        return {s: R[s] - qm[s] * wt_ - xm[s] - dm[s] for s in M}
    o["fict"] = fict
    gold = fict(qg, xg)
    o["gold"] = gold
    fam, labs = {s: [] for s in M}, []
    for l1, l2 in itertools.product(adm1, adm2):
        f = fict(q[l1], xf[l2])
        labs.append((l1, l2))
        for s in M:
            fam[s].append(f[s])
    for l3 in wt:
        f = fict(qg, xg, wt[l3])
        labs.append(("chain total", l3))
        for s in M:
            fam[s].append(f[s])
    o["fam"], o["fam_labs"] = fam, labs
    near = {s: min(abs(v - C.LINE) for v in fam[s] + [gold[s]]) for s in M}
    o["near"] = near
    sp1 = {s: max(abs(fict(q[l], xg)[s] - gold[s]) for l in adm1) for s in M}
    sp2 = {s: max(abs(fict(qg, xf[l])[s] - gold[s]) for l in adm2) for s in M}
    o["sp1"], o["sp2"] = sp1, sp2
    dflow = {s: (o["d_flow"][s] if s in o["d_flow"] else 0.0) for s in M}
    o["routes"] = {
        "reflex": fict(own_share, xr["raw10"]),
        "S1 lost": fict(own_share, xg),
        "S2 lost": fict(qg, xr["raw10"]),
        "step 3 lost": fict(qg, xg, dm=dflow),
        "strict exchange": fict(own_share, xr["strict"]),
        "strict exchange, fitted shares": fict(qg, xr["strict"]),
        "surge excess": fict(q["surge difference over the chain's own surge excess"], xg),
        "calendar months 2025-26": fict(q["2025-26, calendar-month levels beside the chain series"], xg),
        "calendar months 2024-26": fict(q["2024-26, calendar-month levels beside the chain series"], xg),
        "generous": fict(refund_share, xr["raw15v7"]),
        "calibrated": fict(jan_share, xr["raw10v"]),
        "hedge": fict({s: 0.5 * (own_share[s] + refund_share[s]) for s in M}, xr["hedge"]),
        "rigorous": fict(own_share, xr["raw10v"]),
    }
    # independence: steps 1 and 2 without the deposit refunds in the log
    W0 = C.without_deposits(Wp) if "kind" in Wp["ref"] else None
    if W0 is not None:
        o["indep_q"] = {s: C.step1_fit(W0, s) for s in GRADED["q"]}
        o["indep_x"] = {s: C.exchange_netted(C.pair_table(W0, s), 20.0, 0.8)[0] for s in GRADED["x"]}
    return o


def fit_all_weeks(W, s):
    """The golden fit with every whole week whose Thursday falls in 2025 or 2026 (the core fit leaves the last out)."""
    y = C.weekly(W, C.refunds_daily(W, s))
    own = C.weekly(W, W["own"][s])
    z = C.weekly(W, C.dc_series(W, 2))
    wk_year = np.array([W["cal"][7 * i + 3].year for i in range(len(y))])
    keep = np.isin(wk_year, (2025, 2026))
    X = np.column_stack([z, own])[keep]
    return float(np.linalg.lstsq(X, y[keep], rcond=None)[0][0])


def call_of(f):
    return [s for s in M if f[s] > C.LINE]


def figures(o, counts, prices, spec):
    gl1, gl2 = C.S1_VARIANTS[0][0], C.S2_VARIANTS[0][0]
    q, xf = o["q"], o["xf"]
    fig = {"call": "s117, s122 and s131", "review": call_of(o["gold"]),
           "not reviewed": [s for s in M if s not in call_of(o["gold"])]}
    fig["line thousand pounds"] = C.LINE
    fig["chain web hand-backs 2026"] = r2(o["WT"])
    fig["chain total readings"] = {k: round(v, 1) for k, v in o["wt"].items()}
    fig["chain total readings, 2dp"] = {k: r2(v) for k, v in o["wt"].items()}
    fig["chain web hand-backs 2026, 1dp"] = round(o["WT"], 1)
    bridge = {}
    for s in M:
        bridge[s] = {"no-receipt refunds": r2(o["R"][s]), "lines": o["lines"][s],
                     "share pct": round(100 * q[gl1][s], 3), "web hand-backs": r2(q[gl1][s] * o["WT"]),
                     "exchange refunds": r2(xf[gl2][s]), "deposits paid back": r2(o["d"][s]),
                     "left": r2(o["gold"][s]), "review": "yes" if o["gold"][s] > C.LINE else "no"}
    fig["bridge"] = bridge
    # graded figures and their bands
    graded = {}
    for s in GRADED["q"]:
        famv = [100 * q[l][s] for l in o["adm1"]]
        g = 100 * q[gl1][s]
        b = band(g, famv)
        graded["q_" + s] = {"golden": round(g, 3), "band": [round(b[0], 3), round(b[1], 3)],
                            "admitted lo": round(min(famv), 3), "admitted hi": round(max(famv), 3),
                            "hurried": round(100 * o["own_share"][s], 2)}
    for s in GRADED["x"]:
        famv = [xf[l][s] for l in o["adm2"]]
        g = xf[gl2][s]
        b = band(g, famv)
        graded["x_" + s] = {"golden": r2(g), "band": [r2(b[0]), r2(b[1])], "admitted lo": r2(min(famv)),
                            "admitted hi": r2(max(famv)), "hurried": round(o["xr"]["raw10"][s], 1)}
    for s in GRADED["d"]:
        g = o["d"][s]
        b = band(g, [g])
        graded["d_" + s] = {"golden": r2(g), "band": [r2(b[0]), r2(b[1])], "hurried": r2(o["d_flow"][s]),
                            "unapplied": r2(o["d_unap"][s])}
    fig["graded"] = graded
    # step 1 detail
    fig["step 1"] = {
        "admitted": {l: {"sum": round(o["sumq"][l], 3), "median change pct": round(100 * o["rep"][l], 1),
                         "s104": round(100 * q[l]["s104"], 3), "s122": round(100 * q[l]["s122"], 3),
                         "s131": round(100 * q[l]["s131"], 3)} for l in o["adm1"]},
        "refused": {l: {"sum": round(o["sumq"][l], 3), "median change pct": round(100 * o["rep"][l], 1)}
                    for l in q if l not in o["adm1"]},
        "no own-sales control sum": round(o["q_noctl_sum"], 3),
        "golden sum": round(o["sumq"][gl1], 3), "golden median change pct": round(100 * o["rep"][gl1], 1),
        "till-sales shares pct": {s: round(100 * o["own_share"][s], 2) for s in M},
        "exception ratio pct": {s: round(100 * o["ratio"][s], 2) for s in M},
        "with the week of 21 December": {s: round(100 * v, 3) for s, v in o["q_with_xmas_week"].items()},
        "golden shares pct": {s: round(100 * q[gl1][s], 3) for s in M},
        "surge excess shares pct": {s: round(100 * q["surge difference over the chain's own surge excess"][s], 2)
                                    for s in M},
        "surge excess 2025 pct": {s: round(100 * o["q25"]["surge difference over the chain's own surge excess"][s], 2)
                                  for s in M},
        "surge excess 2026 pct": {s: round(100 * o["q26"]["surge difference over the chain's own surge excess"][s], 2)
                                  for s in M},
        "golden 2025 alone pct": {s: round(100 * o["q25"][gl1][s], 2) for s in M},
        "golden 2026 alone pct": {s: round(100 * o["q26"][gl1][s], 2) for s in M},
    }
    t2 = o["test2"]
    fig["step 2"] = {
        "admitted": {l: dict({s: r2(xf[l][s]) for s in GRADED["x"]},
                             **{k: (round(100 * v, 1) if isinstance(v, float) and k != "ratio_lo" and k != "ratio_hi"
                                    else (round(v, 3) if isinstance(v, float) else v))
                                for k, v in t2[l].items() if k != "ok"}) for l in o["adm2"]},
        "refused": {l: {k: (round(100 * v, 1) if isinstance(v, float) else v) for k, v in t2[l].items() if k != "ok"}
                    for l in xf if l not in o["adm2"]},
        "golden residue pct": round(100 * t2[gl2]["resid"], 1), "golden short pct": round(100 * t2[gl2]["short"], 1),
        "30 minute 0.7 netting": {s: r2(o["wide"][s]) for s in M},
        "raw 10 minutes any value": {s: round(o["xr"]["raw10"][s], 1) for s in M},
        "raw 10 minutes 0.8": {s: round(o["xr"]["raw10v"][s], 1) for s in M},
        "strict 3 minutes 5 pct": {s: round(o["xr"]["strict"][s], 1) for s in M},
        "golden exchange refunds": {s: r2(xf[gl2][s]) for s in M},
        "golden mean chance": {s: round(o["pbar"][s], 3) for s in M},
        "falsification s131": {k: (r2(v) if k == "golden" else round(v, 1)) for k, v in o["fal"].items()},
    }
    fig["step 3"] = {s: dict({k: r2(v) for k, v in o["d_comp"][s].items()}, **{
        "paid back": r2(o["d"][s]), "taken less applied": r2(o["d_flow"][s]),
        "taken in 2026, never collected": r2(o["d_unap"][s])}) for s in C.STUDIO_MEMBERS}
    fig["remainders"] = {"golden": {s: round(o["gold"][s], 1) for s in M}}
    for k, v in o["routes"].items():
        fig["remainders"][k] = {s: round(v[s], 1) for s in M}
    fig["route calls"] = {k: call_of(v) for k, v in o["routes"].items()}
    fig["battery"] = {"readings": len(o["fam_labs"]), "share fits": len(o["adm1"]), "nettings": len(o["adm2"]),
                      "chain totals": len(o["wt"]),
                      "lo": {s: round(min(o["fam"][s]), 1) for s in M},
                      "hi": {s: round(max(o["fam"][s]), 1) for s in M},
                      "nearest": {s: round(o["near"][s], 1) for s in M},
                      "nearest overall": round(min(o["near"].values()), 1),
                      "step 1 spread": {s: round(o["sp1"][s], 2) for s in M},
                      "step 2 spread": {s: round(o["sp2"][s], 2) for s in M},
                      "every reading files the call": all(call_of({s: o["fam"][s][i] for s in M}) == fig["review"]
                                                          for i in range(len(o["fam_labs"])))}
    fig["assembly"] = dict(counts)
    fig["assembly"]["no-receipt lines 2026 at the six"] = sum(o["lines"].values())
    fig["assembly"]["no-receipt lines"] = int(o["n_ref"])
    fig["assembly"]["journal sales"] = int(sum(len(j["val"]) for j in o["journal"].values()))
    fig["assembly"]["till weeks"] = int(len(o["stores"]) * 157)
    fig["battery"]["twice the largest step spread"] = round(2 * max(max(o["sp1"].values()), max(o["sp2"].values())), 2)
    cb = band(o["WT"], list(o["wt"].values()))
    fig["graded"]["chain total"] = {"golden": round(o["WT"], 1), "band": [round(cb[0], 1), round(cb[1], 1)]}
    fig["conventions"] = {"windows minutes": [3, 10, 15, 20, 25, 30, 40, 45], "value floors": [0.6, 0.7, 0.8, 1.0],
                          "share sum test": [0.90, 1.10], "year on year test pct": 10, "residue test pct": 4,
                          "shortfall test pct": 8, "before over after test": [0.95, 1.05], "stores": len(o["stores"]),
                          "placed back days": [1, 2, 3], "strict value pct": 5, "band floor pct": 3,
                          "tail minutes": [30, 45], "line": 30.0, "line pounds": 30000, "chance cells": 10}
    fig["v6 prices"] = prices
    if "indep_q" in o:
        fig["independence"] = {"q without deposit refunds": {s: round(100 * v, 3) for s, v in o["indep_q"].items()},
                               "x without deposit refunds": {s: r2(v) for s, v in o["indep_x"].items()}}
    # the effort results' figures
    fig["effort R1"] = {s: r2(o["R"][s]) for s in M}
    fig["effort R2"] = {s: round(100 * q[gl1][s], 3) for s in GRADED["q"]}
    fig["effort R3"] = {s: r2(xf[gl2][s]) for s in GRADED["x"]}
    fig["effort R4"] = {s: r2(o["d"][s]) for s in GRADED["d"]}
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
        {"id": "R3", "name": "the exchange refunds at s117, s131 and s153", "graded_as": "Step 2 result",
         "step": "step2", "figure": "effort R3", "depends": [], "independent": "", "golden": fig["effort R3"],
         "bands": {s: gq["x_" + s]["band"] for s in GRADED["x"]},
         "passes": {"quick": {s: r2(o["xr"]["raw10"][s]) for s in GRADED["x"]},
                    "careful": {s: r2(o["xr"]["raw10v"][s]) for s in GRADED["x"]},
                    "thorough": dict(fig["effort R3"])}, "precedent": ["N07", "L57"]},
        {"id": "R4", "name": "deposits paid back on cancelled special orders at s117 and s140",
         "graded_as": "Step 3 result", "step": "step3", "figure": "effort R4", "depends": [], "independent": "",
         "golden": fig["effort R4"], "bands": {s: gq["d_" + s]["band"] for s in GRADED["d"]},
         "passes": {"quick": {s: r2(o["d_flow"][s]) for s in GRADED["d"]},
                    "careful": {s: r2(o["d_flow"][s]) for s in GRADED["d"]},
                    "thorough": dict(fig["effort R4"])}, "precedent": ["L11", "L63"]},
        {"id": "R5", "name": "reverse-order pairs at s131 hold no exchange value", "graded_as": "Step-by-Step only",
         "figure": "effort R5", "depends": ["R3"], "independent": "",
         "golden": fig["effort R5"], "bands": {"reverse-order exchange value at s131": [-2.0, 2.0]},
         "passes": {"quick": None, "careful": {"reverse-order exchange value at s131": r2(o["fal"]["raw10v"])},
                    "thorough": dict(fig["effort R5"])}, "precedent": ["L28"]},
        {"id": "R6", "name": "the review set", "graded_as": "Recommendation", "figure": "effort R6",
         "depends": ["R1", "R2", "R3", "R4"], "independent": "", "golden": golden_call,
         "passes": {"quick": sorted(sorted(M_, key=lambda s: -o["ratio"][s])[:3]),
                    "careful": call_of(o["routes"]["reflex"]), "thorough": golden_call},
         "precedent": ["L26", "L09"]},
    ]
    fam_rows = [{"name": "%s | %s" % lab, "answer": call_of({s: o["fam"][s][i] for s in M_})}
                for i, lab in enumerate(o["fam_labs"])]
    shortcuts = [{"name": k, "answer": call_of(v)} for k, v in o["routes"].items()
                 if k not in ("step 3 lost",) and call_of(v) != golden_call]
    pert = [{"input": "step 3 taken less applied", "answer": call_of(o["routes"]["step 3 lost"])}] + \
           [{"input": "chain total %s" % l, "answer": call_of(o["fict"](o["q"][C.S1_VARIANTS[0][0]],
                                                                          o["xf"][C.S2_VARIANTS[0][0]], v))}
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
                 "alone": {"answer": call_of(o["fict"](o["q"][C.S1_VARIANTS[0][0]], o["xr"]["raw10"])),
                           "results_rescued": ["R2"]}},
                {"id": "S2", "kind": "stump", "step": "step2",
                 "name": "exchange refunds as refund-then-sale pairs netted of the pairs a busy till makes anyway",
                 "precedent": ["N07", "L57"],
                 "dropped": {"answer": call_of(o["routes"]["S2 lost"]), "results_moved": ["R3"]},
                 "alone": {"answer": call_of(o["fict"](o["own_share"], o["xf"][C.S2_VARIANTS[0][0]])),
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
    spec, code, out, prices = core_on_pack(Wp)
    cache = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".cache")
    os.makedirs(cache, exist_ok=True)
    with open(os.path.join(cache, "task35_core_on_pack.txt"), "w") as f:
        f.write(out)
    assert code == 0, "core.py's checks fail on the cut pack:\n" + out[-3000:]
    o = compute(Wp)
    fig = figures(o, counts, prices, spec)
    fig["core on the cut pack"] = out.strip().splitlines()[-1]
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
