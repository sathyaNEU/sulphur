"""Every owed figure, computed from the cut pack. reader.py reads target/ back into core.py's arrays, every one equal
to the world's bit for bit, and core.build() then runs on what the pack holds: simulate() is replaced by the pack's
engineer-days and call-out tables and schedule() by the schedule workbook's rows, and the world is read only for its
truth (each depot's pace and cause shares), which no estimator touches. corelib's printed output on the pack must be
byte for byte the one core.py prints on the world (OUT_MD5), so every band, price and route of the design note holds
on the cut pack. Writes nothing; make.py writes figures.json and effort.json from finish().
"""
import contextlib
import hashlib
import io
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

import core  # noqa: E402
import reader  # noqa: E402

corelib = core.corelib
OUT_MD5 = "ac7e343fac0721b5bcff31ace939e724"       # core.py's printed output on the world (the judge round, 2026-12-06)
CORE_MD5 = "01ac41770da64eac4493d2119e396a01"      # core.py itself
DEPOTS, ND, NK = core.DEPOTS, core.ND, core.NK
COMP = {"desk_clears_wexbourne": ("cleared_d", 3), "desk_clears_pennar": ("cleared_d", 4),
        "planned_hours_stowick": ("planned_d", 5), "planned_hours_colby_vale": ("planned_d", 1)}
LAT = {"S1 lost": "S1", "S2 lost": "S2", "the reflex route": "S1+S2"}


def short(hours, line):
    return [m for d, m in enumerate(DEPOTS) if hours[d] > line[d]]


def values(v):
    """A route's eleven graded figures."""
    out = {fid: float(v[k][d]) for fid, (k, d) in COMP.items()}
    out.update({m: float(v["hours"][d]) for d, m in enumerate(DEPOTS)})
    out["desk_hours_freed"] = float(v["freed"])
    return out


def run(target, Ww=None):
    with open(os.path.join(HERE, "core.py"), "rb") as f:
        core_md5 = hashlib.md5(f.read()).hexdigest()
    assert core_md5 == CORE_MD5, "core.py is %s, not %s" % (core_md5, CORE_MD5)
    Ww = core.build() if Ww is None else Ww             # the world, built once per build and passed through
    D, co, sched, line = reader.read(target)
    bad = reader.same(Ww, D, co, sched)
    assert not bad, "the cut pack does not reproduce core.py's arrays: %s" % ", ".join(bad)
    assert np.array_equal(line, Ww["line"]), "the roster lines differ"
    for c, cw in zip(co, Ww["co"]):
        c["cls"] = cw["cls"]                            # the world's truth, read by the truth route alone
    f = Ww["f"]
    sim0, sch0 = core.simulate, core.schedule
    core.simulate = lambda: (f, D, co)
    core.schedule = lambda base, g, whole=True: ({k: v.copy() for k, v in sched.items()} if whole else
                                                  sch0(base, g, whole))
    try:
        W = core.build()
    finally:
        core.simulate, core.schedule = sim0, sch0
    spec = core.spec_from(W)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = corelib.run(spec)
    out = buf.getvalue()
    md5 = hashlib.md5(out.encode()).hexdigest()
    assert rc == 0 and out.rstrip().endswith("CORE PASS level 4  task30 architecture 3"), out[-600:]
    assert md5 == OUT_MD5, "core.py on the cut pack prints %s, not the world's output %s" % (md5, OUT_MD5)
    for k in Ww["R"]:
        for j in ("hours", "planned_d", "cleared_d"):
            assert np.array_equal(Ww["R"][k][j], W["R"][k][j]), (k, j)
    assert list(Ww["refused_crosses"]) == list(W["refused_crosses"])
    for k, x in Ww["refused_crosses"].items():
        for j in ("hours", "planned_d", "cleared_d"):
            assert np.array_equal(x["route"][j], W["refused_crosses"][k]["route"][j]), (k, j)
    return dict(W=W, Ww=Ww, spec=spec, out=out, md5=md5, core_md5=core_md5)


# ---------------------------------------------------------------- the stated figures and bands
def numeric_figs(X):
    spec = X["spec"]
    lat = {corelib._key(k.split("+")): v for k, v in spec["lattice"].items()}
    figs, prob = corelib._figures(spec, lat)
    assert not prob, prob
    return figs


def all_routes(X):
    """Every route core.py prices (the named routes, the four run routes and the 29 further settings, the lattice and
    the one-fact and over-corrected sides) and every battery member, each as its eleven figures."""
    R = X["W"]["R"]
    out = {k: values(v) for k, v in R.items() if k not in ("truth", "golden")}
    for (a, b), v in zip(X["W"]["admitted"], X["W"]["fam"]):
        out["battery: %s, %s" % (a, b)] = values(v)
    return out


def stated_bands(X):
    """Each graded figure as the answer blocks state it, in whole hours or call-outs: the golden and the band edges
    rounded to the nearest unit, unless the stated band would let in a coded route that core.py's numeric band keeps
    out, when that side is rounded inward. Returns {fid: (golden, lo, hi, how)}."""
    figs = numeric_figs(X)
    routes = all_routes(X)
    out = {}
    for f in figs:
        g, (lo, hi) = float(f["golden"]), f["band"]
        gs = float(round(g))
        los, his = float(round(lo)), float(round(hi))
        how = []

        def lets(a, b):
            f0 = dict(f, golden=g, band=[lo, hi])
            f1 = dict(f, golden=gs, band=[a, b])
            return [(n, r[f["id"]]) for n, r in routes.items()
                    if corelib._earned(f1, r[f["id"]]) != corelib._earned(f0, r[f["id"]])]
        if [x for _, x in lets(los, his) if x < g]:
            los = float(math.ceil(lo))
            how.append("low edge rounded inward")
        if [x for _, x in lets(los, his) if x > g]:
            his = float(math.floor(hi))
            how.append("high edge rounded inward")
        assert los <= gs <= his and not lets(los, his), f["id"]
        out[f["id"]] = (gs, los, his, "; ".join(how))
    return out


def price_on(X, stated):
    """Every route priced on the stated golden and bands, house and v4-ECF, and on core's numeric bands."""
    figs = numeric_figs(X)
    sfigs = [dict(f, golden=stated[f["id"]][0], band=[stated[f["id"]][1], stated[f["id"]][2]]) for f in figs]
    W = X["W"]
    line = W["line"]
    gcall = short(W["R"]["golden"]["hours"], line)
    rows = {}
    for name, r in all_routes(X).items():
        hrs = np.array([r[m] for m in DEPOTS])
        call = short(hrs, line)
        right = call == gcall
        val = lambda f: r[f["id"]]
        rows[name] = {"right": right, "call": call,
                      "house": corelib._score(sfigs, right, val), "v4": corelib._score_v4(sfigs, right, val),
                      "house_numeric": corelib._score(figs, right, val), "v4_numeric": corelib._score_v4(figs, right, val),
                      "landed": [f["id"] for f in sfigs if corelib._earned(f, val(f))],
                      "pct": [round(float((hrs[d] / line[d] - 1) * 100), 2) for d in range(ND)]}
    return rows


# ---------------------------------------------------------------- the measured lines of the Step-by-Step
def measures(X):
    W = X["W"]
    D, tabs, s2, s1 = W["D"], W["tabs"], W["s2"], W["s1"]
    out = {}
    ll0 = core.lca_loglik(tabs, core.lca(tabs))
    out["lr_free"] = {name: 2.0 * (core.lca_loglik(tabs, core.lca(tabs, **kw)) - ll0) for name, kw in (
        ("parts and event tables by depot", {"free_ph": True, "free_al": True, "iters": 6000}),
        ("event table by depot", {"free_al": True}), ("parts table by depot", {"free_ph": True}),
        ("one close-code table for every depot", {"share_th": True}))}
    ntot = float(sum(t.sum() for t in tabs))
    out["classes"] = {}
    for K in (3, 4, 5):
        ll, npar, pi_k, board, proc = core.lca_k(tabs, K)
        like = proc > 0.25
        share = pi_k[:, like].sum(1)
        pl, re, cl = core.hours_struct(W["sched"], s2["ols"][0], s2["ols"][1], share)
        out["classes"][K] = {"ll": ll, "npar": npar, "aic": -2 * ll + 2 * npar, "bic": -2 * ll + npar * np.log(ntot),
                             "share": share, "cleared": cl, "short": short(pl + re, W["line"])}
    out["same_mix"] = W["same_mix"]
    out["zed"] = W["zed"]
    zk = core.paid_hours_z(D, {"ols": s2["ols"], "keyed2": W["keyed2"]})["keyed2"]
    out["zed_keyed2"] = zk
    ten = D["y"] > 10.0                                  # FS-07 4.1: paid hours past ten in a day need approval
    out["keyed_over_ten"] = (float(D["man"][ten].mean()), float(D["man"][~ten].mean()), int(ten.sum()))
    b0, v0, _ = s2["ols"]
    res = D["y"] - (D["sites"] * v0[D["d"]] + (D["cnt"] * b0[D["d"]]).sum(1))
    sd = np.array([res[D["d"] == d].std() for d in range(ND)])
    nd = np.array([(D["d"] == d).sum() for d in range(ND)])
    out["admission_se"] = sd * np.sqrt(nd)
    jps = D["cnt"].sum(1) / D["sites"]
    q = float(np.quantile(jps, 0.9))
    top = jps >= q
    out["top_decile"] = {"threshold": q, "days": int(top.sum()), "share": float(top.mean()),
                         "mean": float(D["y"][top].mean())}
    out["floor_places"] = {}
    for pl in ("depot", "table"):
        v = W["pack"](core.hours_struct(W["sched"], s2["ols"][0], s2["ols"][1], core.lca(tabs, place=pl)[0][:, 1]))
        out["floor_places"][pl] = {"wexbourne": float(v["cleared_d"][3]), "pennar": float(v["cleared_d"][4]),
                                   "freed": float(v["freed"])}
    out["refused_block"] = core.refused_block(W, X["spec"])
    out["paid_2025"] = np.array([D["y"][(D["d"] == d) & (D["yr"] == 2025)].sum() for d in range(ND)])
    return out


def perturb(X):
    """Each fitted input moved, one depot at a time, to the low and the high end its admitted rebuilds reach; the
    rest at the golden."""
    W = X["W"]
    s2, s1, sched, line = W["s2"], W["s1"], W["sched"], W["line"]
    ok = [a for a in s2 if np.abs(W["zed"][a][1]).max() < core.ADMIT_Z]
    beta, visit = s2["ols"][0], s2["ols"][1]
    share = W["pib"]["lca"]
    sh = np.array([s1[b] for b in s1])
    vis = np.array([s2[a][1] for a in ok if a != "icpt"])
    bet = np.array([s2[a][0] for a in ok if a != "icpt"])
    out = []

    def one(label, b, v, p):
        pl, re, _ = core.hours_struct(sched, b, v, p)
        out.append({"input": label, "answer": short(pl + re, line),
                    "figures": {m: round(float(x), 1) for m, x in zip(DEPOTS, pl + re)}})
    for d, m in enumerate(DEPOTS):
        for side, fn in (("low", np.min), ("high", np.max)):
            p = share.copy()
            p[d] = fn(sh[:, d])
            one("%s's controller share at its rebuilds' %s end (%.3f)" % (m, side, p[d]), beta, visit, p)
            v = visit.copy()
            v[d] = fn(vis[:, d])
            one("%s's time per site visit at its rebuilds' %s end (%.3f hours)" % (m, side, v[d]), beta, v, share)
            b = beta.copy()
            b[d] = fn(bet[:, d], axis=0)
            one("%s's hours per job, every kind at its rebuilds' %s end" % (m, side), b, visit, share)
    return out


def finish(X):
    X["stated"] = stated_bands(X)
    X["prices"] = price_on(X, X["stated"])
    X["measures"] = measures(X)
    X["perturb"] = perturb(X)
    return X
