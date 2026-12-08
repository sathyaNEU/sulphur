"""Every owed figure, computed from the cut pack. reader.py reads target/ back into core.py's arrays and core.core()
runs on what the pack holds (its golden, the battery of admitted counter and condition rebuilds, the lattice of lost
stumps, the rigorous and run routes, the falsification statistics), never on the world's records: core.build() is
replaced for the run by core.estimates() on the pack's arrays, and the world is read only for what no estimator
touches (the true passages, the expected no-fare counts, the deployment pattern and the roles core.py assigns by the
world's own ranks). corelib then grades the spec, and the run must end on core.py's own verdict. core.py's arrays hold
the recorded fields at the precision the pack ships them, so every printed line equals the world's run; every graded
figure is asserted equal to the design note's at its stated precision, and every call to the note's.

Writes nothing; make.py writes figures.json and effort.json from run() and finish().
"""
import contextlib
import hashlib
import io
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

import core  # noqa: E402
import pack  # noqa: E402
import reader  # noqa: E402

corelib = core.corelib
NAMES, R, B = core.NAMES, core.R, core.B
with open(os.path.join(HERE, "..", "pipeline.json"), encoding="utf-8") as _f:
    CORE_MD5 = json.load(_f)["core"]["md5"]       # core.py as the architect last froze it (pipeline.json's core block)
BAND_LABEL = ["AM peak", "Midday", "PM peak", "Evening"]
# the design note's 24 graded figures at their stated precision and their stated bands (Addendum 33(e)): each band is
# core.py's battery band widened, where it is narrower, to the audit's floor of 3 per cent of the golden on each side
NOTE = {
    "S1": {"Ashby": (1585, (1538, 1633)), "Brook": (1294, (1255, 1333)), "Calder": (1093, (1060, 1126)),
           "Dunmore": (1466, (1422, 1510)), "Elm": (1175, (1140, 1217)), "Fenner": (1798, (1744, 1852)),
           "Garrow": (1250, (1212, 1287)), "Holt": (1967, (1908, 2026))},
    "S2": {"Ashby": (8.05, (7.78, 8.29)), "Brook": (21.03, (20.40, 21.80)), "Calder": (21.83, (21.17, 22.49)),
           "Dunmore": (5.96, (5.73, 6.15)), "Elm": (7.11, (6.84, 7.33)), "Fenner": (3.24, (3.10, 3.39)),
           "Garrow": (11.16, (10.82, 11.50)), "Holt": (5.15, (4.99, 5.31))},
    "S3": {"Ashby": 1.047, "Brook": 1.048, "Calder": 0.973, "Dunmore": 0.993, "Elm": 1.025, "Fenner": 1.033,
           "Garrow": 0.981, "Holt": 1.004},
}
S1F, S2F, S3F = "boardings 2026 %s (thousand)", "no-fare rate %s (per cent)", "2027 factor %s"
FLOOR = 0.03                                      # the audit's floor on a modelled figure's band, each side
VARIANTS = 1187                                   # the battery beside the golden: 36 counter fits by 33 condition fits
CALL = ["Ashby", "Brook", "Calder", "Garrow"]
LATTICE_CALLS = {"SB": ["Brook", "Calder", "Garrow"], "SE": ["Brook", "Calder"], "SB+SE": ["Brook", "Calder"]}


def stated_band(f, outward=None):
    """The band the blocks state: core.py's battery band widened to the 3 per cent floor each side; with outward (a
    number of decimals) rounded outward to that precision, as the note states step 2's bands."""
    g, (lo, hi) = f["golden"], f["band"]
    lo, hi = min(lo, g * (1 - FLOOR)), max(hi, g * (1 + FLOOR))
    if outward is not None:
        q = 10 ** outward
        lo, hi = round(math.floor(lo * q + 1e-9) / q, outward), round(math.ceil(hi * q - 1e-9) / q, outward)
    return [lo, hi]


def funded(x, line):
    return [NAMES[c] for c in range(R) if x[c] >= line[c]]


def md5_core():
    with open(os.path.join(HERE, "core.py"), "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def pack_G(P, w, order):
    """core.arrays()'s dictionary with every recorded field from the pack (the counter cells, the check rows, the filed
    plan, fare and cost) and the world beside them only where no estimator reads (the true passages b and a, the
    expected no-fare counts, dep, p0 and the roles); core.estimates() then fills the counter routes and rebuilds."""
    G0 = w["G"]
    W0 = G0["W"]
    newk = {R_["k"]: R_["new"] for R_ in w["routes"]}
    truth = {(newk[c["route"]], c["d"], c["band"], c["vt"], c["month"]): c for c in W0["cells"]}
    cells = P["cells"]
    for c in cells:
        t = truth[(c["route"], c["d"], c["band"], c["vt"], c["month"])]
        c["b"], c["a"] = t["b"], t["a"]                  # the world's true passages, for Bt and the truth's statistics
    W = dict(cells=cells, routes=None, corr=P["corr"])
    fl = P["filed"]
    cost = fl["cost"]
    line = cost / fl["rho"]
    idx = np.asarray(order)
    D8 = np.empty((len(P["D"]), 8))
    D8[idx, :7] = P["D"]
    D8[:, 7] = G0["D"][:, 7]                               # the world's expected counts, read by the truth's statistic only
    sweep = np.empty(len(P["D"]), dtype=P["sweeps"].dtype)
    sweep[idx] = P["sweeps"]
    paper = np.empty(len(P["D"]), bool)
    paper[idx] = P["paper"]
    P["sweeps_core_order"] = sweep
    # the 2026 weekday timetable and the plan's changes as the pack files them, each route's number mapped to the world's
    # route index and each direction's name to core.py's direction; every field is the pack's own
    knew = {R_["new"]: R_["k"] for R_ in w["routes"]}
    PL0 = G0["plan"]
    n = np.zeros_like(PL0["n"]); rt = np.zeros_like(PL0["rt"])
    for rno, x in fl["plan"]["timetable"].items():
        if rno not in knew:
            continue
        k = knew[rno]
        st = w["stops"][k]
        dn_ = {"To " + pack.place(st[-1]): 0, "To " + pack.place(st[0]): 1}
        for (d, b), v in x["n"].items():
            n[k, dn_[d], b] = v
            rt[k, dn_[d], b] = x["rt"][(d, b)]
    changes = [dict(k=knew[x["route"]], kind=x["kind"], band=x["band"], dn=x["dn"], dmin=x["dmin"], month=x["month"])
               for x in fl["plan"]["changes"]]
    assert np.array_equal(n, PL0["n"]) and np.array_equal(rt, PL0["rt"]), "the cut timetable is core.py's n and rt"
    key = lambda x: (x["k"], x["kind"], x["band"], x["dn"], x["dmin"], x["month"])
    assert sorted(map(key, changes)) == sorted(map(key, PL0["changes"])), "the cut plan's changes are core.py's"
    assert all(int(PL0["corr"][knew[x["route"]]]) == x["c"] for x in fl["plan"]["changes"])
    plan = dict(n=n, rt=rt, corr=np.array(PL0["corr"]), changes=sorted(changes, key=lambda x: [key(y) for y in PL0["changes"]].index(key(x))))
    rhours = (n * rt).sum((1, 2)) / 60.0
    assert np.allclose(rhours, G0["route_hours"])
    return dict(W=W, growth=fl["growth"], fare=fl["fare"], cost=cost, line=line, dep=G0["dep"], p0=G0["p0"], D=D8,
                sweep=sweep, paper=paper, m1=G0["m1"], m2=G0["m2"], near=G0["near"], near2=G0["near2"], stops=fl["stops"],
                plan=plan, route_hours=rhours)


def plan_reading(PL, how):
    """Three readings of the plan core.py does not price: route_avg (an added or withdrawn trip at the route's average
    running time), weekdays (each month of 2027 weighted by its weekdays) and additive (the growth and the service
    change added rather than compounded)."""
    n_, rt_, corr = PL["n"], PL["rt"], PL["corr"]
    hrs = (n_ * rt_).sum((1, 2)) / 60.0
    wd = reader._weekdays_2027()
    dh = np.zeros(16)
    for x in PL["changes"]:
        k = x["k"]
        i = reader.MONTH_NAMES.index(x["month"])
        f = sum(wd[i:]) / float(sum(wd)) if how == "weekdays" else core.MONTHS[x["month"]] / 12.0
        if x["kind"] == "trips":
            run = 2 * (n_[k] * rt_[k]).sum() / float(n_[k].sum()) if how == "route_avg" else rt_[k, 0, x["band"]] + rt_[k, 1, x["band"]]
            dh[k] += x["dn"] * run / 60.0 * f
        else:
            dh[k] += x["dmin"] * n_[k].sum() / 60.0 * f
    s = np.array([dh[corr == c].sum() / hrs[corr == c].sum() for c in range(R)])
    if how == "additive":                         # the growth and the service change added, not compounded
        return np.round(1 + core.PLAN_TREND + core.PLAN_ELAST * s, 3)
    return np.round((1 + core.PLAN_TREND) * (1 + core.PLAN_ELAST * s), 3)


def run(target, w, order):
    """core.core() and corelib on the pack's arrays: returns X with the spec, the printed output and the pieces the
    deliverables need (the counter and condition rebuild tables with their tests)."""
    assert md5_core() == CORE_MD5, "core.py has changed since the draw"
    P = reader.read_all(target)
    Gp = core.estimates(pack_G(P, w, order))
    cap = {}
    b0, r0 = core.build, corelib.run

    def grab(spec):
        cap["spec"] = spec
        return r0(spec)
    ct0 = core.cond_table

    def ct(D_):
        cap["ET"] = ct0(D_)
        return cap["ET"]
    core.build = lambda seed: Gp
    core.cond_table = ct
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            spec = core.core(core.SEED, verbose=True)
            rc = grab(spec)
    finally:
        core.build, corelib.run, core.cond_table = b0, r0, ct0
    out = buf.getvalue()
    assert rc == 0 and out.rstrip().endswith("CORE PASS level 4  task3"), out[-800:]
    X = dict(P=P, G=Gp, spec=spec, out=out, md5=hashlib.md5(out.encode()).hexdigest(), w=w)
    D = Gp["D"]
    X["ER"] = core.e_routes(D)
    X["ET"], X["scale"] = cap["ET"]
    X["eg"], X["fit_g"] = X["ET"][0]["rate"], X["ET"][0]["mu"]
    X["Bg"] = Gp["Brt"]["golden"]
    assert_note(X)
    return X


def loss(Bcb, rate, G):
    return core.loss(Bcb, rate, G)


def assert_note(X):
    G, spec, Bg, eg = X["G"], X["spec"], X["Bg"], X["eg"]
    golden = loss(Bg, eg, G)
    m1, m2 = G["m1"], G["m2"]
    assert NAMES[m1] == "Ashby" and NAMES[m2] == "Garrow" and NAMES[G["near"]] == "Dunmore" and NAMES[G["near2"]] == "Holt"
    for c, nm in enumerate(NAMES):
        assert abs(spec["members"][nm]["golden"] - golden[c]) < 1e-9
    assert funded(golden, G["line"]) == CALL
    for k, want in LATTICE_CALLS.items():
        v = spec["lattice"][k]
        assert funded([v[n] for n in NAMES], G["line"]) == want, k
    # every route of core.py files a wrong call
    for k, v in spec["run_routes"].items():
        assert funded([v[n] for n in NAMES], G["line"]) != CALL, k
    for k in ("direct", "rigorous"):
        assert funded([spec["members"][n]["routes"][k] for n in NAMES], G["line"]) != CALL, k
    # every variant of the family files the golden call
    nf = len(spec["members"]["Ashby"]["family"])
    assert nf == VARIANTS, nf
    for i in range(nf):
        assert funded([spec["members"][n]["family"][i] for n in NAMES], G["line"]) == CALL, i
    # the 24 graded figures and their stated bands equal the note's at its precision
    fs = {f["id"]: f for f in spec["figures"]}
    assert len(fs) == 24 and {f["step"] for f in fs.values()} == {"S1", "S2", "S3"}
    X["bands"] = {}
    for nm in NAMES:
        f1, f2, f3 = fs[S1F % nm], fs[S2F % nm], fs[S3F % nm]
        b1, b2 = stated_band(f1), stated_band(f2, outward=2)
        X["bands"][S1F % nm], X["bands"][S2F % nm] = b1, b2
        assert round(f1["golden"]) == NOTE["S1"][nm][0], (nm, f1["golden"])
        assert (round(b1[0]), round(b1[1])) == NOTE["S1"][nm][1], (nm, b1)
        assert round(f2["golden"], 2) == NOTE["S2"][nm][0], (nm, f2["golden"])
        assert (round(b2[0], 2), round(b2[1], 2)) == NOTE["S2"][nm][1], (nm, b2)
        assert abs(f3["golden"] - NOTE["S3"][nm]) < 1e-9, (nm, f3["golden"])
    figs, probs = corelib._figures(spec, spec["lattice"])
    assert not probs, probs


# ----------------------------------------------------------------------- the forcing perturbations
def _glm_offset(X, y, n, off, b0, it=60):
    b = b0.copy()
    for _ in range(it):
        eta = X @ b + off
        mu = n * np.exp(np.clip(eta, -12, 2))
        z = eta - off + (y - mu) / np.maximum(mu, 1e-9)
        nb = np.linalg.solve(X.T @ (X * mu[:, None]) + 1e-8 * np.eye(X.shape[1]), X.T @ (mu * z))
        done = np.abs(nb - b).max() < 1e-10
        b = nb
        if done:
            break
    return b


def rate_moves(X, sweeps):
    """Each of the condition fit's four effects (dress, stop order, dress by stop order, hours) held at its estimate
    plus or minus two standard errors clustered by sweep, the levels refitted, the rate read at the reference."""
    D = X["G"]["D"]
    Xd, nc = core.design(D, "base", ("u", "k", "uk", "h"))
    y, n = D[:, 6], D[:, 5]
    b = core.glm(Xd, y, n, "log")
    mu = n * np.exp(Xd @ b)
    bread = np.linalg.inv(Xd.T @ (Xd * mu[:, None]))
    sc = Xd * (y - mu)[:, None]
    _, g = np.unique(sweeps, return_inverse=True)
    S = np.zeros((g.max() + 1, Xd.shape[1]))
    np.add.at(S, g, sc)
    V = bread @ (S.T @ S) @ bread
    se = np.sqrt(np.diag(V))
    names = ["team dress", "stop order", "dress by stop order", "hours into the sweep"]
    out = []
    for j, nm in enumerate(names):
        col = nc + j
        for sgn in (+1, -1):
            fixed = b[col] + sgn * 2 * se[col]
            keep = [i for i in range(Xd.shape[1]) if i != col]
            bk = _glm_offset(Xd[:, keep], y, n, Xd[:, col] * fixed, b[keep])
            lev = np.zeros(R * B)
            lev[0] = bk[0]
            lev[1:] = bk[0] + bk[1:R * B]
            rate = np.exp(lev).reshape(R, B)
            out.append(("the condition fit's %s effect at %+d standard errors (clustered by sweep), levels refitted"
                        % (nm, 2 * sgn), rate))
    return out, dict(zip(names, (float(b[nc + j]) for j in range(4))), ), dict(zip(names, (float(se[nc + j]) for j in range(4))))


def counter_moves(X):
    """The miss curve refitted with each route left out (a delete-one-route jackknife); every corridor and band's
    boardings moved by plus or minus two jackknife standard errors. Each refit runs on copies of the cells, and its
    curves are read at the full record's loads (a route's load is its own, so leaving another route out moves none)."""
    W = X["G"]["W"]
    xs = core.loads(W, "rdbt")
    routes = sorted({c["route"] for c in W["cells"]})
    reps = []
    for rt in routes:
        Wj = dict(cells=[dict(c) for c in W["cells"] if c["route"] != rt], routes=None, corr=W["corr"])
        Fj = core.fit_miss(Wj)
        reps.append(core.boardings(W, "golden", F=dict(Fj, xs=xs)))
    A = np.array(reps)
    n = len(reps)
    se = np.sqrt((n - 1) / n * ((A - A.mean(0)) ** 2).sum(0))
    Bg = X["Bg"]
    return [("the counters' miss curve: every corridor's boardings at +2 route-jackknife standard errors", Bg + 2 * se),
            ("the counters' miss curve: every corridor's boardings at -2 route-jackknife standard errors", Bg - 2 * se)], se


def perturb(X, sweeps):
    G, Bg, eg = X["G"], X["Bg"], X["eg"]
    rm, beta, se_b = rate_moves(X, sweeps)
    cm, se_c = counter_moves(X)
    out = []
    for nm, rate in rm:
        v = loss(Bg, rate, G)
        out.append({"input": nm, "answer": funded(v, G["line"]), "figures": dict(zip(NAMES, map(float, v)))})
    for nm, bb in cm:
        v = loss(bb, eg, G)
        out.append({"input": nm, "answer": funded(v, G["line"]), "figures": dict(zip(NAMES, map(float, v)))})
    # both fitted inputs at their low ends together, and at their high ends together
    lo_rate = min(rm, key=lambda t: loss(Bg, t[1], G)[G["m1"]])[1]
    hi_rate = max(rm, key=lambda t: loss(Bg, t[1], G)[G["m1"]])[1]
    for nm, bb, rate in (("both fitted inputs at the ends that lower the counters member", cm[1][1], lo_rate),
                         ("both fitted inputs at the ends that raise the counters member", cm[0][1], hi_rate)):
        v = loss(bb, rate, G)
        out.append({"input": nm, "answer": funded(v, G["line"]), "figures": dict(zip(NAMES, map(float, v)))})
    X["perturb_info"] = {"condition effects": beta, "their clustered standard errors": se_b,
                         "counter jackknife se by corridor (thousand)": dict(zip(NAMES, map(float, se_c.sum(1))))}
    return out


if __name__ == "__main__":
    if "--md5" in sys.argv:
        print(md5_core())


# ----------------------------------------------------------------------- figures.json
def r(x, dp):
    return round(float(x), dp)


def call_text(names):
    return ", ".join(names)


def figures(X):
    """The 24 graded figures (eight a step) with their stated bands and the recommendation, from core.py's spec on the
    pack; the Combine (lost fares against the line, never graded); the CSV's per-corridor columns, the workbook's
    tables by band and by route, and every count and recorded figure the Step-by-Step states."""
    G, spec, Bg, eg, ER = X["G"], X["spec"], X["Bg"], X["eg"], X["ER"]
    Braw = G["Brt"]["raw"]
    line = G["line"]
    golden = loss(Bg, eg, G)
    fs = {f["id"]: f for f in spec["figures"]}
    F = {"call": list(CALL), "call_text": call_text(CALL), "rejected": [n for n in NAMES if n not in CALL],
         "recorded_call": funded([spec["lattice"]["SB+SE"][n] for n in NAMES], line)}
    F["boardings_2026"] = {n: r(fs[S1F % n]["golden"], 0) for n in NAMES}
    F["boardings_2026_bands"] = {n: [r(x, 0) for x in X["bands"][S1F % n]] for n in NAMES}
    F["no_fare_pct"] = {n: r(fs[S2F % n]["golden"], 2) for n in NAMES}
    F["no_fare_pct_bands"] = {n: [r(x, 2) for x in X["bands"][S2F % n]] for n in NAMES}
    F["factor_2027"] = {n: float(fs[S3F % n]["golden"]) for n in NAMES}
    F["lost_2027"] = {n: r(golden[c], 1) for c, n in enumerate(NAMES)}
    F["line"] = {n: r(line[c], 1) for c, n in enumerate(NAMES)}
    routes_of = {}
    for R_ in sorted(X["w"]["routes"], key=lambda R_: R_["new"]):
        routes_of.setdefault(R_["corridor"], []).append(R_["new"])
    F["corridors"] = {}
    for c, n in enumerate(NAMES):
        F["corridors"][n] = {
            "routes": " and ".join(str(x) for x in routes_of[n]),
            "boardings_2026": F["boardings_2026"][n], "no_fare_pct": F["no_fare_pct"][n], "factor_2027": F["factor_2027"][n],
            "lost_2027": r(golden[c], 1), "line": r(line[c], 1), "cost": r(G["cost"][c], 1),
            "recoverable_2027": r(core.RHO * golden[c], 1), "over_line_pct": r(100 * (golden[c] / line[c] - 1), 1),
            "clears": "yes" if golden[c] >= line[c] else "no", "fare": float(G["fare"][c]), "stops": int(G["stops"][c]),
            "boardings_2027": r((Bg[c] * G["growth"][c]).sum(), 0),
            "recorded_boardings_2026": r(Braw[c].sum(), 0),
            "recorded_no_fare_pct": r(100 * core.share(Braw, ER["stratified"])[c], 2),
            "miss_pct": r(100 * (1 - Braw[c].sum() / Bg[c].sum()), 1),
            "rate_gap_pct": r(100 * (1 - core.share(Braw, ER["stratified"])[c] / core.share(Braw, eg)[c]), 1),
        }
    # step 1 and step 2 by time band (workbook): recorded and estimated boardings; recorded and estimated rate
    F["bands"] = {}
    for c, n in enumerate(NAMES):
        F["bands"][n] = {BAND_LABEL[b]: {"recorded_boardings": r(Braw[c, b], 1), "boardings_2026": r(Bg[c, b], 1),
                                         "recorded_no_fare_pct": r(100 * ER["stratified"][c, b], 2),
                                         "no_fare_pct": r(100 * eg[c, b], 2),
                                         "boardings_2027": r(Bg[c, b] * G["growth"][c], 1),
                                         "unpaid_2027": r(Bg[c, b] * G["growth"][c] * eg[c, b], 2),
                                         "lost_2027": r(Bg[c, b] * G["growth"][c] * eg[c, b] * G["fare"][c], 1)}
                         for b in range(B)}
    # step 3 route by route (workbook and Step-by-Step): 2026 weekday trips and service hours from the timetable, the
    # change in weekday service hours it brings while it runs, the months of 2027 it runs, and its year-average change
    newk = {R_["k"]: R_["new"] for R_ in X["w"]["routes"]}
    PL = G["plan"]
    n_, rt_, corr = PL["n"], PL["rt"], PL["corr"]
    hrs = (n_ * rt_).sum((1, 2)) / 60.0
    F["plan"] = []
    for x in sorted(PL["changes"], key=lambda x: newk[x["k"]]):
        k, m = x["k"], core.MONTHS[x["month"]]
        if x["kind"] == "trips":
            dh = x["dn"] * (rt_[k, 0, x["band"]] + rt_[k, 1, x["band"]]) / 60.0
            what = "%+d trip%s each way, %s" % (x["dn"], "" if abs(x["dn"]) == 1 else "s", BAND_LABEL[x["band"]])
        else:
            dh = x["dmin"] * n_[k].sum() / 60.0
            what = "%+d minutes on every trip" % x["dmin"]
        F["plan"].append({"route": newk[k], "corridor": NAMES[int(corr[k])], "trips_2026": int(n_[k].sum()),
                          "hours_2026": r(hrs[k], 2), "change": what, "takes_effect": "1 %s 2027" % x["month"],
                          "months": m, "change_hours": r(dh, 2), "year_change_hours": r(dh * m / 12.0, 2)})
    F["corridor_hours"] = {}
    for c, nm in enumerate(NAMES):
        ks = [k for k in range(16) if corr[k] == c]
        h0 = float(sum(hrs[k] for k in ks))
        exact = 0.0
        for x in PL["changes"]:
            if int(corr[x["k"]]) != c:
                continue
            k = x["k"]
            dh = (x["dn"] * (rt_[k, 0, x["band"]] + rt_[k, 1, x["band"]]) if x["kind"] == "trips" else x["dmin"] * n_[k].sum()) / 60.0
            exact += dh * core.MONTHS[x["month"]] / 12.0
        F["corridor_hours"][nm] = {"routes": sorted(newk[k] for k in ks), "hours_2026": r(h0, 2),
                                   "year_change_hours": r(exact, 2), "change_pct": r(100 * exact / h0, 2)}
    F["service_change_pct"] = {nm: F["corridor_hours"][nm]["change_pct"] for nm in NAMES}
    F["timetable_trips"] = int(n_.sum())
    # whole minutes over 60: a half-tenth is exact in the record, so it rounds up as a scheduler's report does
    F["route_hours_range"] = [r(float(hrs.min()) + 1e-9, 1), r(float(hrs.max()) + 1e-9, 1)]
    rd = {h: core.plan_factor(PL, h) for h in ("full_year", "unweighted", "no_trend", "trips_only")}
    rd["route_avg"] = plan_reading(PL, "route_avg")
    rd["weekdays"] = plan_reading(PL, "weekdays")
    rd["additive"] = plan_reading(PL, "additive")
    F["factor_readings"] = {how: {nm: float(v[c]) for c, nm in enumerate(NAMES)} for how, v in rd.items()}
    # step 3's tolerance: how far the two near readings (growth added, a route-average running time) move a factor
    dv = [abs(float(rd[h][c]) - float(F["factor_2027"][nm])) for h in ("additive", "route_avg") for c, nm in enumerate(NAMES)]
    dv = [x for x in dv if round(x, 3) > 0]
    F["factor_near_readings_off"] = [r(min(dv), 3), r(max(dv), 3)]
    F["steps"] = steps(X)
    return F


def miss_pct(F, t, side, xs):
    """The fitted miss, per cent of true passages, at loads xs for sensor type t and one side (0 in, 1 out)."""
    co = F["C"][None if F["pool"] else t][side]
    v = co @ core.gform(np.asarray(xs, float), F["form"])
    return [r(100 * (1 - 1 / (1 + x)), 1) for x in v]


LOADS = [4.0, 7.0, 11.0, 16.0, 24.0]
COUNTER_ROUTES = [("golden", "the fitted curve"), ("raw", "as recorded"), ("to_mean", "balanced to the mean"),
                  ("to_max", "the larger side"), ("vendor", "annex A's 1 per cent laid flat"),
                  ("crowd_flat", "a flat tenth on busy doors"), ("xtype_bal", "sensor types scaled to type D")]


def counter_part(X):
    """The two counter statistics (Addendum 7) for every counter route, and the counter rows as recorded."""
    G = X["G"]
    W = G["W"]
    out = {}
    for h, lab in COUNTER_ROUTES:
        if h == "golden":
            t = G["BT"][0]
            st = dict(gap=t["gap"], dev=t["dev"], tab=t["tab"])
        else:
            st = core.counter_stats(W, h, ref=G["ref"]) if h == "xtype_bal" else core.counter_stats(W, h)
        out[h] = {"label": lab, "closing_gap": r(st["gap"], 2), "type_disagreement": r(st["dev"], 1),
                  "a_over_d": [r(x, 3) for x in st["tab"][0]], "b_over_d": [r(x, 3) for x in st["tab"][1]],
                  "c_over_d": [r(x, 3) for x in st["tab"][2]]}
    cells = W["cells"]
    agg = [(sum(c["on"].sum() for c in cells if c["vt"] == t), sum(c["off"].sum() for c in cells if c["vt"] == t))
           for t in range(4)]
    rec = {"trip_groups": len(cells), "load_groups": len({(c["route"], c["d"], c["band"], c["vt"]) for c in cells}),
           "stop_rows": int(sum(len(c["on"]) for c in cells)),
           "out_below_in_pct": r(100 * np.mean([c["off"].sum() < c["on"].sum() for c in cells]), 1),
           "out_under_in_by_type_pct": {"ABCD"[t]: r(100 * (1 - f_ / o_), 1) for t, (o_, f_) in enumerate(agg)}}
    return out, rec


SYM = {-901.0: "b", -902.0: "p", -903.0: "L", -904.0: "k1, k2, ..."}


def _sym_defn_b(kw):
    """core.defn_b on a family's switches with its parameter left as a symbol (b the break, p the power, L the lean,
    the knots listed), so the family's definition is core.py's own words."""
    n0 = core._num
    core._num = lambda x: SYM.get(x, n0(x))
    try:
        return core.defn_b(kw).replace("degree 99 ", "degree d ")
    finally:
        core._num = n0


def counter_family(kw):
    """(family id, its definition, the row's parameter) for a counter rebuild; the family is None for a rebuild that
    changes more than one switch or a switch no other row shares (its own definition stands)."""
    ks = set(kw)
    if ks == {"kn"}:
        return "knots", _sym_defn_b({"kn": [-904.0]}), "knots " + ",".join("%g" % x for x in kw["kn"])
    if ks == {"lean"}:
        return "lean", _sym_defn_b({"lean": -903.0}), "L = %g" % kw["lean"]
    if ks == {"form"}:
        f = kw["form"]
        if f[0] in ("lin", "log", "log1p"):
            return f[0], _sym_defn_b({"form": (f[0], -901.0)}), "b = %g" % f[1]
        if f[0] == "pow":
            return "pow", _sym_defn_b({"form": ("pow", -902.0, -901.0)}), "p = %g, b = %g" % (f[1], f[2])
        if f[0] == "poly":
            return "poly", _sym_defn_b({"form": ("poly", 99, -901.0)}), "d = %d, b = %g" % (f[1], f[2])
    return None, None, None


def quiet_abs_first(q):
    """The statistic's second reading: |c| / (1 + |c|) per curve, from the signed c / (1 + c) (per cent)."""
    c = [x / (100.0 - x) for x in q]
    return 100 * max(abs(x) / (1 + abs(x)) for x in c)


def counter_rebuilds(X):
    """core.py's table of counter rebuilds with the admission test (closing gap ratio, type disagreement, the miss at
    one passage per door), each rebuild's one-line definition and verdict, and where each files the counters member and the set."""
    G, eg = X["G"], X["eg"]
    m1, line = G["m1"], G["line"]
    rows, fams = [], {}
    for t in G["BT"]:
        why = []
        if t["ratio"] > core.GAP_MAX:
            why.append("closing gap")
        if t["dev"] > core.DEV_MAX:
            why.append("type disagreement")
        if t["quiet"] > core.QUIET_MAX:
            why.append("missed at one passage per door")
        fid, fdef, par = counter_family(t["kw"])
        if fid is None and set(t["kw"]) == {"form", "par", "per", "group", "wt"}:
            # the one-parameter curves refitted as a share of true passages on the month's load: one definition, the
            # curve named by its own family's row
            fid, fdef, par = "frac_month", core.defn_b({k_: v_ for k_, v_ in t["kw"].items() if k_ != "form"}), t["name"].split(",")[0]
        if fid:
            fams.setdefault(fid, fdef)
        rows.append({"name": t["name"], "defn": t["defn"], "family": fid, "param": par,
                     "verdict": "admitted" if t["admitted"] else "refused", "why": plain_p(t["why"]) if not t["admitted"] else "",
                     "closing_gap": r(t["gap"], 2), "gap_ratio": r(t["ratio"], 2),
                     "type_disagreement": r(t["dev"], 1), "missed_at_one_pct": r(t["quiet"], 2),
                     "quiet8": [r(x, 2) for x in t["quiet8"]], "quiet_abs_first": r(quiet_abs_first(t["quiet8"]), 2),
                     "admitted": t["admitted"], "refused_on": why, "m1_boardings": r(t["B"][m1].sum(), 0),
                     "boardings": [r(x, 0) for x in t["B"].sum(1)],
                     "files": funded(loss(t["B"], eg, G), line)})
    adm = [x for x in rows[1:] if x["admitted"]]
    ref = [x for x in rows if not x["admitted"]]
    sets = sorted({", ".join(x["files"]) for x in ref})
    return {"rows": rows, "families": fams, "base_defn": G["BT"][0]["defn"], "tried": len(rows), "admitted": len(adm) + 1,
            "admitted_besides_base": len(adm), "refused": len(ref),
            "m1_admitted": [min(x["m1_boardings"] for x in adm), max(x["m1_boardings"] for x in adm)],
            "gap_max": core.GAP_MAX, "dev_max": core.DEV_MAX, "quiet_max": core.QUIET_MAX,
            "max_admitted_ratio": max(x["gap_ratio"] for x in adm), "max_admitted_dev": max(x["type_disagreement"] for x in adm),
            "refused_sets": sets}


def condition_family(v, terms):
    """(family id, its definition, the row's parameter) for a share rebuild, from core.defn_e: the effects freed on one
    classification, one corridor's own effects, or a lean; None for every other rebuild (its own definition stands)."""
    toks = core.FREE.findall(v)
    if v.startswith("lean:"):
        return "lean", core.defn_e("lean:L", terms), "L = " + v[5:]
    if len(toks) == 1 and core.FREE.fullmatch(v) and terms == core._T:
        effs, g = toks[0]
        m = re.fullmatch(r"c(\d)(peak)?", g)
        if m:
            nm = NAMES[int(m.group(1))]
            return "own:%s@%s" % (effs, "cpeak" if m.group(2) else "c"), core.defn_e(v, terms).replace(nm, "the corridor named"), nm
        d = core.defn_e(v, terms)
        names = [core.EFFECT[e] for e in effs]
        said = "the %s effect%s free" % (", ".join(names[:-1]) + (" and " if len(names) > 1 else "") + names[-1], "s" if len(names) > 1 else "")
        assert said in d, (d, said)
        return "free@" + g, d.replace(said, "the effects named free"), (", ".join(names[:-1]) + (" and " if len(names) > 1 else "") + names[-1])
    return None, None, None


SCI = re.compile(r"(?<![\w.])\d(?:\.\d+)?e-\d+")


def plain_p(text):
    """A p-value printed by '%.2g' below 0.0001 comes out in scientific notation; the blocks and the workbook print it
    as an analyst does, 'under 0.0001'. Display only: every stored p keeps its value."""
    return SCI.sub("under 0.0001", text) if text else text


def _tests_text(t):
    """A share rebuild's tests in short: the terms and the scaled deviance of each, and its p (for a rebuild freeing an
    effect over part of a classification, the tests are over the whole classification)."""
    out = ["over the whole classification"] if (t["aic"] is not None and core.whole(t["v"]) != t["v"]) else []
    for lab, k, d, p in t["tests"]:
        out.append("%s: %.1f, p %.2g" % (lab, d, p))
    return plain_p(out[0] + ", " + "; ".join(out[1:]) if out[0] == "over the whole classification" else "; ".join(out))


def xtype_coverage(X):
    """The shortcut that scales every sensor type to type D (core.sides 'xtype_bal' on core.xref): how many route,
    direction and band groups carry a type D reference (type D ran 200 trips or more there), network-wide and on the counters member."""
    G = X["G"]; W, ref, m1 = G["W"], G["ref"], G["m1"]
    groups = sorted({(c["route"], c["d"], c["band"]) for c in W["cells"]})
    mem = [g_ for g_ in groups if W["corr"][g_[0]] == m1]
    dtrips = {}
    for c in W["cells"]:
        if c["vt"] == 3:
            k_ = (c["route"], c["d"], c["band"]); dtrips[k_] = dtrips.get(k_, 0) + c["n"]
    return {"groups": len(groups), "with_ref": sum(1 for g_ in groups if g_ in ref), "m1_groups": len(mem),
            "m1_with_ref": sum(1 for g_ in mem if g_ in ref), "m1_d_trips_max": max(dtrips.get(g_, 0) for g_ in mem),
            "min_trips": 200}


def side1_knots(X):
    """Each side's own load with the base's knots scaled down (0.6, 0.7 and 0.8 of them; twice the load is the knots
    at 0.5): three further counter rebuilds, through core's own fit, statistics and limits. Refused rows, so they enter
    no band and no count of core's table."""
    G, eg = X["G"], X["eg"]
    W, m1, line = G["W"], G["m1"], G["line"]
    gap0 = core.counter_stats(W, "golden", F=core.fit_miss(W))["gap"]
    out = []
    for f in (0.6, 0.7, 0.8):
        Fx = core.fit_miss(W, kn=core.KN * f, per="side1")
        st = core.counter_stats(W, "golden", F=Fx)
        ratio, dev, quiet = st["gap"] / gap0, st["dev"], core.miss_at(Fx, 1.0)
        out.append({"scale": f, "gap_ratio": r(ratio, 2), "type_disagreement": r(dev, 1), "missed_at_one_pct": r(quiet, 2),
                    "admitted": bool(ratio <= core.GAP_MAX and dev <= core.DEV_MAX and quiet <= core.QUIET_MAX),
                    "refused_on": [w_ for w_, bad in (("closing gap", ratio > core.GAP_MAX), ("type disagreement", dev > core.DEV_MAX),
                                                      ("missed at one passage per door", quiet > core.QUIET_MAX)) if bad],
                    "m1_boardings": r(st["B"][m1].sum(), 0), "files": funded(loss(st["B"], eg, G), line)})
    assert all(not x["admitted"] and x["files"] == CALL for x in out), out
    return out


def condition_rebuilds(X):
    """core.py's table of share rebuilds: the one test, the three verdicts with core's why, each rebuild's one-line
    definition, the thinnest group behind a freed effect, and where each files the inspection member's rate, every
    corridor's lost fares and the set on the golden boardings."""
    G, Bg = X["G"], X["Bg"]
    m2, line = G["m2"], G["line"]
    golden = loss(Bg, X["eg"], G)
    rows, fams = [], {}
    base = X["ET"][0]
    for t in X["ET"]:
        L = loss(Bg, t["rate"], G)
        fid, fdef, par = condition_family(t["v"], t["terms"])
        if fid:
            fams.setdefault(fid, fdef)
        se = t["se"] if (t["se"] is not None and core.FREE.search(t["v"])) else None
        rows.append({"name": t["name"], "v": t["v"], "defn": t["defn"], "family": fid, "param": par, "verdict": t["verdict"],
                     "why": plain_p(t["why"]), "tests": _tests_text(t), "terms": int(t["df"]), "scaled_deviance": r(t["d"], 1),
                     "p": float("%.2g" % t["pval"]), "aic": None if t["aic"] is None else r(t["aic"], 1),
                     "own": None if t["aic"] is None else [int(t["df"]), r(-t["d"], 1), float("%.2g" % core.chi2_sf(-t["d"], t["df"]))],
                     "whole": core.whole(t["v"]) != t["v"],
                     "thin": t["thin"],
                     "admitted": t["admitted"], "banded": t["banded"],
                     "m2_pct": r(100 * core.share(Bg, t["rate"])[m2], 2),
                     "rate_m2_recorded_weights": r(100 * core.share(G["Brt"]["raw"], t["rate"])[m2], 2),
                     "rates": [r(100 * x, 2) for x in core.share(G["Brt"]["raw"], t["rate"])],
                     "nearest": min(((abs(L[c] / line[c] - 1), NAMES[c]) for c in range(R)))[1],
                     "nearest_pct": r(100 * min(abs(L[c] / line[c] - 1) for c in range(R)), 1), "lost": [r(x, 1) for x in L],
                     "files": funded(L, line)})
    # the thinnest group a rebuild frees an effect for, where it is a corridor's time band: its plain-clothes checks and
    # the stop orders they sit at (a group whose checks all sit at one stop order cannot carry a stop order term)
    D = G["D"]
    for x, t in zip(rows, X["ET"]):
        if x["thin"] is not None and any(g == "cell" for _, g in core.FREE.findall(t["v"])):
            n_pl = np.zeros((R, B))
            pl = D[:, 2] == 0
            np.add.at(n_pl, (D[pl, 0].astype(int), D[pl, 1].astype(int)), 1)
            c, b = np.unravel_index(int(np.argmin(n_pl)), n_pl.shape)
            m = pl & (D[:, 0] == c) & (D[:, 1] == b)
            nominal = sum(len(effs) * (R * B - 1) for effs, g in core.FREE.findall(t["v"]) if g == "cell")
            x["thin_cell"] = {"corridor": NAMES[c], "band": BAND_LABEL[b], "plain_checks": int(m.sum()),
                              "stop_orders": sorted(int(s) for s in np.unique(D[m, 3])), "nominal_terms": int(nominal)}
    adm = [x for x in rows if x["admitted"]]
    bnd = [x for x in rows if x["banded"]]
    ref = [x for x in rows if x["verdict"] == "refused"]
    ab = adm + bnd
    top = min(ab, key=lambda x: x["nearest_pct"])
    lt = base["link_test"]
    return {"rows": rows, "families": fams, "base_defn": base["defn"], "tried": len(rows), "admitted": len(adm),
            "banded": len(bnd), "refused": len(ref), "base_terms": int(base["p"]), "base_deviance": r(base["dev"], 1),
            "scale": r(X["scale"], 3), "p_min": core.P_MIN, "base_link_test": [r(lt[0], 2), float("%.2g" % lt[1])],
            "m2_ab_min": min(x["m2_pct"] for x in ab), "m2_ab_max": max(x["m2_pct"] for x in ab),
            "nearest_ab": {"name": top["name"], "corridor": top["nearest"], "pct": top["nearest_pct"]},
            "movers": [x["name"] for x in rows if x["files"] != CALL]}


def condition_part(X):
    """The condition profile (Addendum 7) of the joint fit and of every other reading of the check rows."""
    D, ER = X["G"]["D"], X["ER"]
    Bg, eg = X["Bg"], X["eg"]
    nfb = ER["stratified"] * (Bg * eg).sum() / (Bg * ER["stratified"]).sum()
    cf = lambda rate: core.profile_gap(D, core.const_fit(D, rate))
    return {"golden": r(core.profile_gap(D, X["fit_g"]), 2), "recorded": r(cf(ER["stratified"]), 2),
            "cleanest_cell_factor": r(cf(ER["pooled_clean_ratio"]), 2), "own_cleanest_cell": r(cf(ER["cut_clean_cell"]), 2),
            "first_stop": r(cf(ER["cut_first_stop"]), 2), "plain_only": r(cf(ER["cut_plain"]), 2),
            "network_factor": r(cf(nfb), 2),
            "stop_order_only": r(core.profile_gap(D, core.model(D, "base", terms=("k",))[1]), 2),
            "dress_only": r(core.profile_gap(D, core.model(D, "base", terms=("u",))[1]), 2),
            "hours_only": r(core.profile_gap(D, core.model(D, "base", terms=("h",))[1]), 2),
            "corridor_rate": r(cf(ER["raw"]), 2)}, nfb


HOURS_FORMS = ["dress by hours", "hours squared", "hours bending at 1, 2 and 4", "hours squared and dress by hours",
               "a quadratic in the hours for each dress", "hours bending at 1, 2 and 4, the bends free by dress",
               "a cubic in the hours for each dress", "hours bending at 2 and 4, the slope and the bends free by dress",
               "hour categories, the start of a sweep its own", "whole-hour categories",
               "hour categories, the start of a sweep its own, the dress gap free by hour",
               "whole-hour categories, the dress gap free by hour", "hours as log(1 + h)", "hours as log(1 + h), dress by hours",
               "hours as their square root"]


def hours_forms(X, rows):
    """SF27: every other form of step 2's hours effect beside the base's straight line shared by both dresses, each
    read at plain clothes, the boarding stop, the sweep's first minute: core.py's verdict, terms, scaled deviance and p,
    the condition profile, Ashby's and Garrow's step 2 figure (bands weighted by the recorded boardings), how many of
    the eight sit inside step 2's bands, and the set it files on the golden boardings."""
    D = X["G"]["D"]
    et = {t["name"]: t for t in X["ET"]}
    rw = {x["name"]: x for x in rows}
    bd = [X["bands"][S2F % n] for n in NAMES]
    out = []
    for nm in HOURS_FORMS:
        t, x = et[nm], rw[nm]
        out.append({"name": nm, "verdict": x["verdict"], "terms": x["terms"], "scaled_deviance": x["scaled_deviance"],
                    "p": x["p"], "profile": r(core.profile_gap(D, t["mu"]), 2),
                    "Ashby": x["rates"][NAMES.index("Ashby")], "Garrow": x["rates"][NAMES.index("Garrow")],
                    "inside": sum(1 for c in range(R) if bd[c][0] <= x["rates"][c] <= bd[c][1]),
                    "below": sum(1 for c in range(R) if x["rates"][c] < bd[c][0]), "files": x["files"]})
    return out


def steps(X):
    G, spec, Bg, eg, ER, P = X["G"], X["spec"], X["Bg"], X["eg"], X["ER"], X["P"]
    Brt = G["Brt"]
    m1, m2 = G["m1"], G["m2"]
    ci, di = P["info"]["counters"], P["info"]["checks"]
    lat = spec["lattice"]
    fz = spec["falsification"]
    fs = {f["id"]: f for f in spec["figures"]}
    golden = loss(Bg, eg, G)
    Braw = Brt["raw"]
    D = G["D"]
    paper = G["paper"]
    S = {
        "counter_rows": ci["rows"], "out_of_service_rows": ci["out_of_service_rows"], "reposted_rows": ci["reposted_rows"],
        "stop_rows_kept": ci["stop_rows"], "cells": ci["cells"], "check_rows": di["rows"], "paper_rows": di["paper_rows"],
        "paper_sweeps": int(len(np.unique(G["sweep"][paper]))),
        "riders_checked": di["riders_checked"], "no_valid_fare": di["no_valid_fare"], "sweeps": di["sweeps"],
        "renumbered_routes": sum(1 for R_ in X["w"]["routes"] if R_["renumbered"]),
        "recorded_rate_network_pct": r(100 * di["no_valid_fare"] / di["riders_checked"], 2),
        "m1_recorded": r(Brt["raw"][m1].sum(), 0), "m1_to_mean": r(Brt["to_mean"][m1].sum(), 0),
        "m1_larger_side": r(Brt["to_max"][m1].sum(), 0), "m1_vendor": r(Brt["vendor"][m1].sum(), 0),
        "m1_busy_tenth": r(Brt["crowd_flat"][m1].sum(), 0), "m1_types_to_newest": r(Brt["xtype_bal"][m1].sum(), 0),
        "m2_recorded_pct": r(100 * core.share(Braw, ER["stratified"])[m2], 2),
        "m2_cleanest_cell_pct": r(100 * core.share(Braw, ER["cut_clean_cell"])[m2], 2),
        "m2_first_stop_pct": r(100 * core.share(Braw, ER["cut_first_stop"])[m2], 2),
        "m2_plain_only_pct": r(100 * core.share(Braw, ER["cut_plain"])[m2], 2),
        "miss_range_pct": [r(100 * min(1 - Brt["raw"][c].sum() / Bg[c].sum() for c in range(R)), 1),
                           r(100 * max(1 - Brt["raw"][c].sum() / Bg[c].sum() for c in range(R)), 1)],
        "lines": {n: r(G["line"][c], 1) for c, n in enumerate(NAMES)},
        "costs": {n: r(G["cost"][c], 1) for c, n in enumerate(NAMES)},
        "margins": {n: r(golden[c] - G["line"][c], 1) for c, n in enumerate(NAMES)},
        "direct": {n: r(spec["members"][n]["routes"]["direct"], 1) for n in NAMES},
        "rigorous": {n: r(spec["members"][n]["routes"]["rigorous"], 1) for n in NAMES},
        "reflex": {n: r(lat["SB+SE"][n], 1) for n in NAMES},
        "sb_lost": {n: r(lat["SB"][n], 1) for n in NAMES},
        "se_lost": {n: r(lat["SE"][n], 1) for n in NAMES},
        # each step's figures by corridor on the hurried readings and the routes (core.py's spec on the pack)
        "s1_recorded": {n: r(fs[S1F % n]["lattice"]["SB"], 0) for n in NAMES},
        "s1_routes": {k: {n: r(fs[S1F % n]["routes"][k], 0) for n in NAMES} for k in fs[S1F % "Ashby"]["routes"]},
        "s2_recorded": {n: r(fs[S2F % n]["lattice"]["SE"], 2) for n in NAMES},
        "s2_routes": {k: {n: r(fs[S2F % n]["routes"][k], 2) for n in NAMES} for k in fs[S2F % "Ashby"]["routes"]},
        "s1_family": {n: [r(min(fs[S1F % n]["family"]), 0), r(max(fs[S1F % n]["family"]), 0)] for n in NAMES},
        "s2_family": {n: [r(min(fs[S2F % n]["family"]), 2), r(max(fs[S2F % n]["family"]), 2)] for n in NAMES},
        "steps_left": steps_left(X["out"]),
        "rho": 0.6, "rho_pct": 60, "team_cost": core.TEAM_COST, "stop_cost": core.STOP_COST,
        # the plan's filed basis, the band floor, the test level and the lean a valid route takes (as the blocks state them)
        "plan_trend_pct": round(100 * core.PLAN_TREND, 1), "plan_elast": core.PLAN_ELAST, "band_floor_pct": round(100 * FLOOR),
        "test_level_pct": round(100 * core.P_MIN), "lean_valid": 1.02,
        "growth_range": [float(G["growth"].min()), float(G["growth"].max())],
        "fare_range": [float(G["fare"].min()), float(G["fare"].max())],
        "stops_range": [int(G["stops"].min()), int(G["stops"].max())],
        "falsification": {"truth": r(fz["truth"], 2), "golden": r(fz["golden"], 2),
                          "rivals": {k: r(v, 2) for k, v in fz["rivals"].items()}},
        "run_routes": {k: {n: r(v[n], 1) for n in NAMES} for k, v in spec["run_routes"].items()},
        "variants": len(spec["members"]["Ashby"]["family"]),
        "family_min": {n: r(min(spec["members"][n]["family"]), 1) for n in NAMES},
        "family_max": {n: r(max(spec["members"][n]["family"]), 1) for n in NAMES},
    }
    # the recorded share against the fitted, by corridor, both ways round (Addendum 9)
    below = [1 - core.share(Bg, ER["stratified"])[c] / core.share(Bg, eg)[c] for c in range(R)]
    above = [core.share(Bg, eg)[c] / core.share(Bg, ER["stratified"])[c] - 1 for c in range(R)]
    S["recorded_below_fitted_pct"] = [r(100 * min(below), 1), r(100 * max(below), 1)]
    S["fitted_above_recorded_pct"] = [r(100 * min(above), 1), r(100 * max(above), 1)]
    # the counter step: the curve, its fit and closing, the counter rows as recorded, the rebuilds and their test
    F0 = G["F0"]
    S["curve"] = {"knots": [float(x) for x in core.KN], "coefficients": int(sum(len(F0["C"][t][0]) + len(F0["C"][t][1])
                                                                                   for t in F0["C"])),
                  "loads": LOADS, "miss_in_pct": {"ABCD"[t]: miss_pct(F0, t, 0, LOADS) for t in range(4)},
                  "miss_out_pct": {"ABCD"[t]: miss_pct(F0, t, 1, LOADS) for t in range(4)}}
    S["counter_check"], S["counter_record"] = counter_part(X)
    S["counter_rebuilds"] = counter_rebuilds(X)
    S["stop_rows_two_removals"] = ci["rows"] - ci["out_of_service_rows"] - ci["reposted_rows"]
    assert S["stop_rows_two_removals"] > S["stop_rows_kept"]
    S["xtype_ref"] = xtype_coverage(X)
    S["ridge"] = [kw for nm, kw in core.REB_B if nm == "light ridge"][0]["ridge"]
    S["side1_knots"] = side1_knots(X)
    # the condition step: the fit, its test, the rebuilds, the profile
    S["condition_rebuilds"] = condition_rebuilds(X)
    S["condition_check"], nfb = condition_part(X)
    n_all, f_all = core.cells(D, np.ones(len(D), bool))
    S["smallest_cell_riders"] = int(n_all.min())
    S["network_factor"] = r((Bg * eg).sum() / (Bg * ER["stratified"]).sum(), 3)
    S["m2_network_factor_pct"] = r(100 * core.share(Braw, nfb)[m2], 2)
    s2in = lambda rate, Bw=Braw: sum(1 for c, n in enumerate(NAMES) if X["bands"][S2F % n][0] <= 100 * core.share(Bw, rate)[c] <= X["bands"][S2F % n][1])
    S["network_factor_inside"] = s2in(nfb)
    S["network_factor_files"] = funded(loss(Bg, nfb, G), G["line"])
    # SF20: step 2's rate with the four time bands weighted by the corrected boardings in place of the recorded
    S["corrected_weights"] = {"rate": {n: r(100 * core.share(Bg, eg)[c], 2) for c, n in enumerate(NAMES)}, "inside": s2in(eg, Bg)}
    S["rate_gap_by_corridor_pct"] = {n: r(100 * (1 - core.share(Braw, ER["stratified"])[c] / core.share(Braw, eg)[c]), 1)
                                     for c, n in enumerate(NAMES)}
    nf_lost = loss(Bg, nfb, G)
    S["network_factor_lost"] = {n: r(nf_lost[c], 1) for c, n in enumerate(NAMES)}
    # the network factor's size (F5): sized on the riders the officers checked, and the sizes that file the golden set
    f_ck = (n_all * eg).sum() / (n_all * ER["stratified"]).sum()
    ck_lost = loss(Bg, ER["stratified"] * round(f_ck, 3), G)          # at the factor as the blocks state it
    sizes = [round(1.60 + 0.001 * j, 3) for j in range(301)]
    gold_set = [z for z in sizes if funded(loss(Bg, ER["stratified"] * z, G), G["line"]) == CALL]
    assert gold_set and all(abs(gold_set[j + 1] - gold_set[j] - 0.001) < 1e-9 for j in range(len(gold_set) - 1))
    S["network_factor_checked"] = {"factor": r(f_ck, 3), "files": funded(ck_lost, G["line"]),
                                   "lost": {n: r(ck_lost[c], 1) for c, n in enumerate(NAMES)},
                                   "golden_set_from": gold_set[0], "golden_set_to": gold_set[-1]}
    # step 2's corridor share weighted by the riders the officers checked in each band, not by boardings (F3)
    ckw = (n_all * eg).sum(1) / n_all.sum(1)
    S["checked_weights"] = {"rate": {n: r(100 * ckw[c], 2) for c, n in enumerate(NAMES)},
                            "outside": sum(1 for c, n in enumerate(NAMES)
                                           if not X["bands"][S2F % n][0] <= 100 * ckw[c] <= X["bands"][S2F % n][1])}
    S["hours_forms"] = hours_forms(X, S["condition_rebuilds"]["rows"])
    S["hours_profiles"] = {x["name"]: x["profile"] for x in S["hours_forms"]}
    S["battery_pairs"] = S["counter_rebuilds"]["admitted"] * (S["condition_rebuilds"]["admitted"] + S["condition_rebuilds"]["banded"])
    assert S["battery_pairs"] == VARIANTS + 1 == 1188
    # read at the conditions observed, the joint fit returns the recorded counts in every corridor and band
    fit_n, fit_f = core.cells(D, np.ones(len(D), bool))
    fc = np.zeros((R, B))
    np.add.at(fc, (D[:, 0].astype(int), D[:, 1].astype(int)), X["fit_g"])
    S["fit_equals_recorded"] = bool(np.allclose(fc, f_all, rtol=1e-6))
    assert S["fit_equals_recorded"]
    S["model_rows"] = len(D)
    # plain-clothes rows: none before 30 minutes into a sweep (the condition the policy defines holds no row)
    pl = D[:, 2] == 0
    S["plain_rows"] = int(pl.sum())
    S["plain_earliest_min"] = r(60 * D[pl, 4].min(), 0)
    S["uniform_rows"] = int((~pl).sum())
    vl = loss(Brt["vendor"], eg, G)
    S["vendor_lost"] = {n: r(vl[c], 1) for c, n in enumerate(NAMES)}
    # the two other readings of the finished fit (Addendum 17) and what the check rows show about the condition
    S["readings"] = {}
    for key, lab in (("read_uniformed", "a uniformed team, the first stop, hour zero"),
                     ("read_hour_one", "plain clothes, the first stop, hour one"),
                     ("cut_plain_earliest", "the earliest plain-clothes checks, the first stop, their first half hour")):
        L_ = loss(Bg, ER[key], G)
        S["readings"][key] = {"label": lab, "m2_pct": r(100 * core.share(Braw, ER[key])[m2], 2), "inside": s2in(ER[key]),
                              "lost": {n: r(L_[c], 1) for c, n in enumerate(NAMES)}, "files": funded(L_, G["line"])}
    cp = core.condition_pins(D)
    uh = [t for t in X["ET"] if t["name"] == "dress by hours"][0]
    S["pins"] = {"plain_pct": r(cp["plain"], 2), "uniformed_pct": r(cp["uniformed"], 2), "checks": list(cp["checks"]),
                 "riders": [r(x, 1) for x in cp["riders"]], "by_corridor": [r(x, 2) for x in cp["by_corridor"]],
                 "by_stop": [r(x, 2) for x in cp["by_stop"]], "first_plain_h": r(cp["first_plain"], 2),
                 "early_uniformed": cp["early_uniformed"], "dress_by_hours_d": r(-uh["d"], 1),
                 "dress_by_hours_p": float("%.2g" % uh["tests"][0][3])}
    # the refused share rebuilds crossed with the admitted counter rebuilds: how many move the call
    BA = [t for t in G["BT"] if t["admitted"]]
    mv = [te["name"] for te in X["ET"] if te["verdict"] == "refused" and any(funded(loss(tb["B"], te["rate"], G), G["line"]) != CALL for tb in BA)]
    S["refused_moving"] = {"count": len(mv), "of": sum(1 for t in X["ET"] if t["verdict"] == "refused"), "rows": mv}
    # the logit rows on the base counters: every corridor inside its band
    S["logit"] = []
    for t in X["ET"]:
        if "logit" in t["v"]:
            L_ = loss(Bg, t["rate"], G)
            S["logit"].append({"name": t["name"], "d": r(t["d"], 1), "p": float("%.2g" % t["pval"]),
                               "m2_pct": r(100 * core.share(Braw, t["rate"])[m2], 2), "files": funded(L_, G["line"]),
                               "inside": s2in(t["rate"])})
    return S


def steps_left(out):
    """core.py's STEPS LEFT OUT table as printed on the pack: each step left out alone and in pairs, the set and the v6
    price, with the lost fares by corridor."""
    rows, on = [], False
    for ln in out.splitlines():
        if ln.startswith("  STEPS LEFT OUT"):
            on = True
            continue
        if on:
            m = re.match(r"\s+(.+?)\s+funds (\S*)\s+(right|wrong)\s+earns\s+(\d+)\s+lost fares (\[.*\])$", ln)
            if not m:
                break
            rows.append({"left_out": m.group(1), "funds": [n for n in NAMES if n[0] in m.group(2)], "call": m.group(3),
                         "earns": int(m.group(4)), "lost": json.loads(m.group(5))})
    assert len(rows) == 8, rows
    return rows


# ----------------------------------------------------------------------- effort.json
STEPS = {"S1": {"title": "Boardings each corridor carried in 2026", "hard": True, "share": 27.5},
         "S2": {"title": "The share of riders without a valid fare when they see no inspector about", "hard": True, "share": 27.5},
         "S3": {"title": "The 2027 boardings factor", "hard": False, "share": 20.0}}


def effort(X, F, pert):
    G, spec = X["G"], X["spec"]
    S = F["steps"]
    line = G["line"]
    lat = spec["lattice"]
    fund = lambda d: call_text(funded([d[n] for n in NAMES], line))
    fs = {f["id"]: f for f in spec["figures"]}
    r1 = {"counter stop rows in revenue service, first upload": S["stop_rows_kept"], "counter cells": S["cells"],
          "check rows": S["check_rows"], "riders checked": S["riders_checked"]}
    r1_quick = dict(r1, **{"counter stop rows in revenue service, first upload": S["counter_rows"],
                          "counter cells": None})
    direct = {n: spec["members"][n]["routes"]["direct"] for n in NAMES}
    rf = lat["SB+SE"]
    s1 = lambda k: {n: r(fs[S1F % n]["lattice"][k], 0) for n in NAMES}
    s2 = lambda k: {n: r(fs[S2F % n]["lattice"][k], 2) for n in NAMES}
    full_year = F["factor_readings"]["full_year"]
    results = [
        {"id": "R1", "name": "the conformed records", "graded_as": "Step-by-Step only (no criterion)", "figure": "steps_r1",
         "depends": [], "independent": "", "golden": r1,
         "passes": {"quick": r1_quick, "careful": dict(r1), "thorough": dict(r1)}},
        {"id": "R2", "name": "boardings 2026 by corridor", "graded_as": "Supplementary 1", "step": "S1",
         "figure": "boardings_2026", "depends": ["R1"], "independent": "", "golden": F["boardings_2026"],
         "bands": F["boardings_2026_bands"], "precedent": ["L48", "L26", "L56"],
         "passes": {"quick": s1("SB"), "careful": s1("SB+SE"), "thorough": dict(F["boardings_2026"])}},
        {"id": "R3", "name": "the no-fare rate with no inspector about, by corridor", "graded_as": "Supplementary 2",
         "step": "S2", "figure": "no_fare_pct", "depends": ["R1"], "independent": "", "golden": F["no_fare_pct"],
         "bands": F["no_fare_pct_bands"], "precedent": ["L57", "L56", "L58"],
         "passes": {"quick": dict(S["s2_routes"]["hedge"]), "careful": s2("SB+SE"), "thorough": dict(F["no_fare_pct"])}},
        {"id": "R4", "name": "the 2027 factor by corridor", "graded_as": "Supplementary 3", "step": "S3",
         "figure": "factor_2027", "depends": [], "independent": "", "golden": F["factor_2027"],
         "passes": {"quick": dict(full_year), "careful": dict(F["factor_2027"]), "thorough": dict(F["factor_2027"])}},
        {"id": "R5", "name": "lost fare revenue 2027 against the line", "graded_as": "Combine (not graded)", "figure": "lost_2027",
         "depends": ["R2", "R3", "R4"], "independent": "", "golden": F["lost_2027"],
         "bands": {n: [r(min(spec["members"][n]["family"] + [spec["members"][n]["golden"]]), 1),
                       r(max(spec["members"][n]["family"] + [spec["members"][n]["golden"]]), 1)] for n in NAMES},
         "precedent": ["L63", "L56", "L57"],
         "passes": {"quick": {n: r(direct[n], 1) for n in NAMES}, "careful": {n: r(rf[n], 1) for n in NAMES},
                    "thorough": dict(F["lost_2027"])}},
        {"id": "R6", "name": "the corridors funded", "graded_as": "Recommendation", "figure": "call_text",
         "depends": ["R5"], "independent": "", "golden": F["call_text"], "precedent": ["L26"],
         "passes": {"quick": fund(direct), "careful": fund(rf), "thorough": F["call_text"]}},
    ]
    F["steps_r1"] = r1
    fam = spec["members"]
    golden_family = []
    BA = [t["name"] for t in G["BT"] if t["admitted"]]
    EA = [t["name"] for t in X["ET"] if t["admitted"]] + [t["name"] for t in X["ET"] if t["banded"]]
    names = ["counter fit: %s; condition fit: %s" % (b, e) for b in BA for e in EA if not (b == BA[0] and e == EA[0])]
    assert len(names) == len(fam["Ashby"]["family"]) == VARIANTS
    for i, nm in enumerate(names):
        golden_family.append({"name": nm, "answer": funded([fam[n]["family"][i] for n in NAMES], line)})
    shortcuts = [{"name": "the reflex route (recorded boardings, the rate by corridor and band from all checks)",
                  "answer": funded([rf[n] for n in NAMES], line)},
                 {"name": "SB lost (recorded boardings, the golden rate)", "answer": funded([lat["SB"][n] for n in NAMES], line)},
                 {"name": "SE lost (the golden boardings, the recorded rate)", "answer": funded([lat["SE"][n] for n in NAMES], line)},
                 {"name": "direct (recorded boardings times each corridor's recorded share)",
                  "answer": funded([direct[n] for n in NAMES], line)},
                 {"name": "rigorous (trips balanced to the mean, the joint fit read at each corridor's average conditions)",
                  "answer": funded([fam[n]["routes"]["rigorous"] for n in NAMES], line)}]
    shortcuts += [{"name": "run route %s" % k, "answer": funded([v[n] for n in NAMES], line)}
                  for k, v in spec["run_routes"].items()]
    for sid in ("SB", "SE"):
        st = spec["stumps"][sid]
        shortcuts.append({"name": "%s one-fact shortcut" % sid,
                          "answer": funded([st["one_fact_shortcut"]["members"][n] for n in NAMES], line)})
        shortcuts.append({"name": "%s over-corrected" % sid, "answer": funded([st["sides"]["over"][n] for n in NAMES], line)})
    for s_ in shortcuts:
        assert s_["answer"] != CALL, s_
    routes = [{"name": "the golden", "answer": list(CALL), "golden": True}] + [dict(s_) for s_ in shortcuts]
    factorial = {
        "golden_answer": F["call_text"],
        "reflex_route": {"answer": fund(rf)},
        "judgments": [
            {"id": "SB", "kind": "stump", "step": "S1", "name": "the counters' miss by load on a door, fitted on the trip balance",
             "precedent": ["L48", "L26", "L56"],
             "dropped": {"answer": fund(lat["SB"]), "results_moved": ["R2"]},
             "alone": {"answer": fund(lat["SE"]), "results_rescued": ["R2"]}},
            {"id": "SE", "kind": "stump", "step": "S2", "name": "the no-fare rate read with no inspector about, from a joint fit",
             "precedent": ["L56", "L57", "L58"],
             "dropped": {"answer": fund(lat["SE"]), "results_moved": ["R3"]},
             "alone": {"answer": fund(lat["SB"]), "results_rescued": ["R3"]}},
            {"id": "J3", "kind": "reflex", "name": "duplicates, renumbered routes, out-of-service runs, paper-keyed rows",
             "precedent": ["R01", "R93"]},
            {"id": "J4", "kind": "reflex", "name": "the funding rule, the cost schedule, the plan's basis and the fare",
             "precedent": ["R93"]},
            {"id": "J5", "kind": "reflex", "name": "the rate weighted by boardings across time bands",
             "precedent": ["R93"]}]}
    forcing = {"kind": "set", "golden_answer": list(CALL), "golden_family": golden_family, "shortcuts": shortcuts,
               "perturbations": [{"input": p["input"], "answer": p["answer"],
                                  "figures": {n: round(v, 2) for n, v in p["figures"].items()}} for p in pert],
               "spread": X.get("perturb_info")}
    return {"rubric": "v6", "steps": STEPS, "results": results,
            "hints": [{"sentence": spec["stumps"]["SE"]["said_out_loud"], "rescues": ["R3"]}],
            "routes": routes, "factorial": factorial, "forcing": forcing,
            "core_prices": core_prices(X["out"]),
            "falsification": {"counters": {h: {k: v for k, v in d.items() if k in ("closing_gap", "type_disagreement")}
                                           for h, d in S["counter_check"].items()},
                              "condition_profile": S["condition_check"]}}


def core_prices(out):
    """core.py's v6 rubric table on the pack (per route), read from its printed output."""
    rows = {}
    for ln in out.splitlines():
        m = re.match(r"\| ([^|]+?) \| (right|wrong) \| (\d+) \|$", ln)
        if m:
            rows[m.group(1)] = {"call": m.group(2), "v6": int(m.group(3))}
    assert rows.get("golden", {}).get("v6") == 100 and len(rows) >= 8, rows
    return rows


def finish(X):
    pert = perturb(X, X["P"]["sweeps_core_order"])
    F = figures(X)
    F["steps"]["perturb_min"] = {n: round(min(p["figures"][n] for p in pert), 1) for n in NAMES}
    F["steps"]["perturb_max"] = {n: round(max(p["figures"][n] for p in pert), 1) for n in NAMES}
    F["steps"]["perturbations"] = len(pert)
    E = effort(X, F, pert)
    return F, E
