"""Every owed figure, computed from the cut pack. reader.py reads target/ back into core.py's arrays and core.core()
runs on what the pack holds (its golden, the 28 variants, the lattice of lost stumps, the rigorous and run routes,
the falsification statistics), never on the world's records: core.build() is replaced for the run by the pack's
arrays, and the world is read only for what no estimator touches (the true boardings, the expected no-fare counts,
the deployment pattern and the roles core.py assigns by the world's own ranks). corelib then grades the spec, and the
run must end on core.py's own verdict. The check log ships hours into the sweep to the hundredth of a minute (whole
minutes on paper-keyed rows), so a few of core.py's ungraded printed digits differ from the world's run; every graded
figure is asserted equal to the design note's at its stated precision, and every call to the note's.

Writes nothing; make.py writes figures.json and effort.json from run() and finish().
"""
import contextlib
import hashlib
import io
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
NAMES, R, B = core.NAMES, core.R, core.B
CORE_MD5 = "59c6e5bbaa2a05512561b717798fc280"   # core.py as the architect froze it at DRAWN (3e2b0b8)
BAND_LABEL = ["AM peak", "Midday", "PM peak", "Evening"]
# the design note's graded figures at their stated precision (## Stump core), and its bands as stated
NOTE = {
    "C1": (1982, (1869, 2035)),
    "C2": (11.12, (10.35, 11.38)),
    "lost": {"Ashby": (525.0, (495.3, 543.4)), "Brook": (443.4, (421.0, 451.6)), "Calder": (168.5, (160.8, 185.6)),
             "Dunmore": (181.9, (176.8, 186.1)), "Elm": (149.6, (140.7, 152.8)), "Fenner": (117.8, (111.5, 122.4)),
             "Garrow": (254.8, (237.2, 260.8)), "Holt": (231.7, (218.0, 240.9))},
}
CALL = ["Ashby", "Brook", "Garrow", "Holt"]
LATTICE_CALLS = {"SB": ["Ashby", "Brook", "Garrow"], "SE": ["Ashby", "Brook"], "SB+SE": ["Ashby", "Brook"]}


def funded(x, line):
    return [NAMES[c] for c in range(R) if x[c] >= line[c]]


def md5_core():
    with open(os.path.join(HERE, "core.py"), "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def pack_G(P, w, order):
    """core.build()'s dictionary, every estimator input from the pack (cells, D, the filed plan, fare and cost)."""
    G0 = w["G"]
    W0 = G0["W"]
    newk = {R_["k"]: R_["new"] for R_ in w["routes"]}
    truth = {(newk[c["route"]], c["d"], c["band"], c["vt"], c["month"]): c for c in W0["cells"]}
    cells = P["cells"]
    for c in cells:
        t = truth[(c["route"], c["d"], c["band"], c["vt"], c["month"])]
        c["b"], c["a"] = t["b"], t["a"]                  # the world's true passages, for Bt and the truth's statistic
    W = dict(cells=cells, routes=None, corr=P["corr"])
    F0 = core.fit_miss(W)
    ref = core.xref(W)
    Bt = core.boardings(W, "truth")
    Brt = {h: core.boardings(W, h) for h in ("raw", "to_mean", "to_max", "vendor", "crowd_flat")}
    Brt["xtype_bal"] = core.boardings(W, "xtype_bal", ref=ref)
    Brt["golden"] = core.boardings(W, "golden", F=F0)
    Brt["top_flat"] = Brt["raw"] * (Brt["golden"].sum(1) / Brt["raw"].sum(1)).max()
    BF = [core.boardings(W, "golden", F=core.fit_miss(W, **kw)) for nm, kw in core.FAM_B]
    fl = P["filed"]
    cost = fl["cost"]
    line = cost / fl["rho"]
    D7 = np.empty((len(P["D"]), 8))
    D7[np.asarray(order), :7] = P["D"]
    D7[:, 7] = G0["D"][:, 7]                               # the world's expected counts, read by the truth's statistic only
    sweeps = np.empty(len(P["D"]), dtype=P["sweeps"].dtype)
    sweeps[np.asarray(order)] = P["sweeps"]
    P["sweeps_core_order"] = sweeps
    return dict(W=W, F0=F0, ref=ref, Bt=Bt, Brt=Brt, BF=BF, growth=fl["growth"], fare=fl["fare"], cost=cost, line=line,
                dep=G0["dep"], p0=G0["p0"], D=D7, m1=G0["m1"], m2=G0["m2"], near=G0["near"], near2=G0["near2"],
                stops=fl["stops"], rawerr=Brt["raw"].sum(1) / Bt.sum(1) - 1)


def run(target, w, order):
    """core.core() and corelib on the pack's arrays: returns X with the spec, the printed output and the pieces the
    deliverables need."""
    assert md5_core() == CORE_MD5, "core.py has changed since the draw"
    P = reader.read_all(target)
    Gp = pack_G(P, w, order)
    cap = {}
    b0, r0 = core.build, corelib.run

    def grab(spec):
        cap["spec"] = spec
        return r0(spec)
    core.build = lambda seed: Gp
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            spec = core.core(core.SEED, verbose=True)
            rc = grab(spec)
    finally:
        core.build, corelib.run = b0, r0
    out = buf.getvalue()
    assert rc == 0 and out.rstrip().endswith("CORE PASS level 4  task3"), out[-800:]
    X = dict(P=P, G=Gp, spec=spec, out=out, md5=hashlib.md5(out.encode()).hexdigest(), w=w)
    D = Gp["D"]
    X["ER"] = core.e_routes(D)
    X["eg"], X["fit_g"] = core.model(D, "base")
    X["Bg"] = Gp["Brt"]["golden"]
    assert_note(X)
    return X


def loss(Bcb, rate, G):
    return core.loss(Bcb, rate, G)


def assert_note(X):
    G, spec, Bg, eg = X["G"], X["spec"], X["Bg"], X["eg"]
    golden = loss(Bg, eg, G)
    m1, m2 = G["m1"], G["m2"]
    assert NAMES[m1] == "Holt" and NAMES[m2] == "Garrow"
    assert round(float(Bg[m1].sum())) == NOTE["C1"][0], Bg[m1].sum()
    assert round(100 * float(core.share(Bg, eg)[m2]), 2) == NOTE["C2"][0], core.share(Bg, eg)[m2]
    for c, nm in enumerate(NAMES):
        assert round(float(golden[c]), 1) == NOTE["lost"][nm][0], (nm, golden[c])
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
    assert nf == 28
    for i in range(nf):
        assert funded([spec["members"][n]["family"][i] for n in NAMES], G["line"]) == CALL, i
    # bands: corelib's numeric bands round to the note's stated ones
    figs, probs = corelib._figures(spec, spec["lattice"])
    assert not probs, probs
    X["bands"] = {f["id"]: f["band"] for f in figs}
    for f in figs:
        lo, hi = f["band"]
        if f["id"].startswith("C1"):
            st = NOTE["C1"][1]
            assert (round(lo), round(hi)) == st, (f["id"], lo, hi)
        elif f["id"].startswith("C2"):
            st = NOTE["C2"][1]
            assert (round(100 * lo, 2), round(100 * hi, 2)) == st, (f["id"], lo, hi)
        else:
            st = NOTE["lost"][f["id"].rsplit(" ", 1)[1]][1]
            assert (round(lo, 1), round(hi, 1)) == st, (f["id"], lo, hi)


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
    boardings moved by plus or minus two jackknife standard errors."""
    W = X["G"]["W"]
    routes = sorted({c["route"] for c in W["cells"]})
    reps = []
    for rt in routes:
        Wj = dict(cells=[c for c in W["cells"] if c["route"] != rt], routes=None, corr=W["corr"])
        Fj = core.fit_miss(Wj)
        reps.append(core.boardings(W, "golden", F=Fj))
    core.intensity(W)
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
    for nm, bb, rate in (("both fitted inputs at the ends that lower Holt", cm[1][1], lo_rate),
                         ("both fitted inputs at the ends that raise Holt", cm[0][1], hi_rate)):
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
    """The ten graded figures with their stated bands and the recommendation (from core.py's spec on the pack),
    the CSV's per-corridor columns, and every count and recorded figure the Step-by-Step states."""
    G, spec, Bg, eg, ER = X["G"], X["spec"], X["Bg"], X["eg"], X["ER"]
    Braw = G["Brt"]["raw"]
    line = G["line"]
    golden = loss(Bg, eg, G)
    m1, m2 = G["m1"], G["m2"]
    rate = core.share(Bg, eg)
    F = {"call": list(CALL), "call_text": call_text(CALL), "rejected": [n for n in NAMES if n not in CALL]}
    F["holt_boardings_2026"] = r(Bg[m1].sum(), 0)
    F["holt_boardings_2026_band"] = list(NOTE["C1"][1])
    F["garrow_no_fare_pct"] = r(100 * rate[m2], 2)
    F["garrow_no_fare_pct_band"] = list(NOTE["C2"][1])
    F["lost_2027"] = {n: r(golden[c], 1) for c, n in enumerate(NAMES)}
    F["lost_2027_bands"] = {n: list(NOTE["lost"][n][1]) for n in NAMES}
    routes_of = {}
    for R_ in sorted(X["w"]["routes"], key=lambda R_: R_["new"]):
        routes_of.setdefault(R_["corridor"], []).append(R_["new"])
    F["corridors"] = {}
    for c, n in enumerate(NAMES):
        F["corridors"][n] = {
            "routes": " and ".join(str(x) for x in routes_of[n]),
            "boardings_2026": r(Bg[c].sum(), 0), "no_fare_pct": r(100 * rate[c], 2), "lost_2027": r(golden[c], 1),
            "line": r(line[c], 1), "cost": r(G["cost"][c], 1), "recoverable_2027": r(0.6 * golden[c], 1),
            "clears": "yes" if golden[c] >= line[c] else "no", "growth": float(G["growth"][c]),
            "fare": float(G["fare"][c]), "stops": int(G["stops"][c]),
            "boardings_2027": r((Bg[c] * G["growth"][c]).sum(), 0),
            "recorded_boardings_2026": r(Braw[c].sum(), 0), "recorded_no_fare_pct": r(100 * core.share(Bg, ER["stratified"])[c], 2),
            "miss_pct": r(100 * (1 - Braw[c].sum() / Bg[c].sum()), 1),
            "rate_gap_pct": r(100 * (1 - core.share(Bg, ER["stratified"])[c] / rate[c]), 1),
        }
    # the stages by time band (workbook)
    F["bands"] = {}
    for c, n in enumerate(NAMES):
        F["bands"][n] = {BAND_LABEL[b]: {"recorded_boardings": r(Braw[c, b], 1), "boardings_2026": r(Bg[c, b], 1),
                                         "recorded_no_fare_pct": r(100 * ER["stratified"][c, b], 2),
                                         "no_fare_pct": r(100 * eg[c, b], 2), "boardings_2027": r(Bg[c, b] * G["growth"][c], 1),
                                         "unpaid_2027": r(Bg[c, b] * G["growth"][c] * eg[c, b], 2),
                                         "lost_2027": r(Bg[c, b] * G["growth"][c] * eg[c, b] * G["fare"][c], 1)}
                         for b in range(B)}
    F["steps"] = steps(X)
    return F


def steps(X):
    G, spec, Bg, eg, ER, P = X["G"], X["spec"], X["Bg"], X["eg"], X["ER"], X["P"]
    Brt = G["Brt"]
    m1, m2 = G["m1"], G["m2"]
    ci, di = P["info"]["counters"], P["info"]["checks"]
    lat = spec["lattice"]
    fz = spec["falsification"]
    fig = {f["id"][:2]: f for f in spec["figures"] if f.get("member") is None}
    golden = loss(Bg, eg, G)
    S = {
        "counter_rows": ci["rows"], "out_of_service_rows": ci["out_of_service_rows"], "reposted_rows": ci["reposted_rows"],
        "stop_rows_kept": ci["stop_rows"], "cells": ci["cells"], "check_rows": di["rows"], "paper_rows": di["paper_rows"],
        "riders_checked": di["riders_checked"], "no_valid_fare": di["no_valid_fare"], "sweeps": di["sweeps"],
        "renumbered_routes": sum(1 for R_ in X["w"]["routes"] if R_["renumbered"]),
        "recorded_rate_network_pct": r(100 * di["no_valid_fare"] / di["riders_checked"], 2),
        "holt_recorded": r(Brt["raw"][m1].sum(), 0), "holt_to_mean": r(Brt["to_mean"][m1].sum(), 0),
        "holt_larger_side": r(Brt["to_max"][m1].sum(), 0), "holt_vendor": r(Brt["vendor"][m1].sum(), 0),
        "holt_busy_tenth": r(Brt["crowd_flat"][m1].sum(), 0), "holt_types_to_newest": r(Brt["xtype_bal"][m1].sum(), 0),
        "garrow_recorded_pct": r(100 * core.share(Bg, ER["stratified"])[m2], 2),
        "garrow_cleanest_cell_pct": r(100 * core.share(Bg, ER["cut_clean_cell"])[m2], 2),
        "garrow_network_factor_pct": r(100 * core.share(Bg, ER["network_factor"])[m2], 2),
        "garrow_observed_mix_pct": r(100 * core.share(Bg, ER["standard_reg"])[m2], 2),
        "garrow_first_stop_pct": r(100 * core.share(Bg, ER["cut_first_stop"])[m2], 2),
        "garrow_plain_only_pct": r(100 * core.share(Bg, ER["cut_plain"])[m2], 2),
        "calder_network_factor": r(loss(Bg, ER["network_factor"], G)[2], 1),
        "miss_range_pct": [r(100 * min(1 - Brt["raw"][c].sum() / Bg[c].sum() for c in range(R)), 1),
                           r(100 * max(1 - Brt["raw"][c].sum() / Bg[c].sum() for c in range(R)), 1)],
        "rate_gap_range_pct": [r(100 * min(1 - core.share(Bg, ER["stratified"])[c] / core.share(Bg, eg)[c] for c in range(R)), 1),
                               r(100 * max(1 - core.share(Bg, ER["stratified"])[c] / core.share(Bg, eg)[c] for c in range(R)), 1)],
        "lines": {n: r(G["line"][c], 1) for c, n in enumerate(NAMES)},
        "costs": {n: r(G["cost"][c], 1) for c, n in enumerate(NAMES)},
        "margins": {n: r(golden[c] - G["line"][c], 1) for c, n in enumerate(NAMES)},
        "direct": {n: r(spec["members"][n]["routes"]["direct"], 1) for n in NAMES},
        "rigorous": {n: r(spec["members"][n]["routes"]["rigorous"], 1) for n in NAMES},
        "reflex": {n: r(lat["SB+SE"][n], 1) for n in NAMES},
        "sb_lost": {n: r(lat["SB"][n], 1) for n in NAMES},
        "se_lost": {n: r(lat["SE"][n], 1) for n in NAMES},
        "c1_sb_lost": r(fig["C1"]["lattice"]["SB"], 0), "c2_sb_lost_pct": r(100 * fig["C2"]["lattice"]["SB"], 2),
        "c1_se_lost": r(fig["C1"]["lattice"]["SE"], 0), "c2_se_lost_pct": r(100 * fig["C2"]["lattice"]["SE"], 2),
        "c1_both_lost": r(fig["C1"]["lattice"]["SB+SE"], 0), "c2_both_lost_pct": r(100 * fig["C2"]["lattice"]["SB+SE"], 2),
        "rho": 0.6, "rho_pct": 60, "team_cost": core.TEAM_COST, "stop_cost": core.STOP_COST,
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
    # the counter and inspection parts of the falsification check, separately (core.py's printed statistics)
    W = G["W"]
    part = lambda h, **kw: core.symmetry(W, h, **kw) + core.type_spread(W, h, **kw)
    S["counter_check"] = {"golden": r(part("golden", F=G["F0"]), 2), "recorded": r(part("raw"), 2),
                          "to_mean": r(part("to_mean"), 2), "larger_side": r(part("to_max"), 2)}
    D = G["D"]
    S["condition_check"] = {"golden": r(core.profile_gap(D, X["fit_g"]), 2),
                            "recorded": r(core.profile_gap(D, core.const_fit(D, ER["stratified"])), 2),
                            "cleanest_cell": r(core.profile_gap(D, core.const_fit(D, ER["pooled_clean_ratio"])), 2),
                            "network_factor": r(core.profile_gap(D, core.const_fit(D, ER["network_factor"])), 2)}
    # plain-clothes rows: none before an hour into a sweep (the reference condition holds no row)
    pl = D[:, 2] == 0
    S["plain_rows"] = int(pl.sum())
    S["plain_earliest_min"] = r(60 * D[pl, 4].min(), 0)
    S["uniform_rows"] = int((~pl).sum())
    return S


# ----------------------------------------------------------------------- effort.json
WEIGHTS = {"recommendation": 18, "components": 20, "asks": 53, "instruction": 9}


def effort(X, F, pert):
    G, spec = X["G"], X["spec"]
    S = F["steps"]
    line = G["line"]
    lat = spec["lattice"]
    fund = lambda d: call_text(funded([d[n] for n in NAMES], line))
    fig = {f["id"][:2]: f for f in spec["figures"] if f.get("member") is None}
    r1 = {"counter stop rows in revenue service, first upload": S["stop_rows_kept"], "counter cells": S["cells"],
          "check rows": S["check_rows"], "riders checked": S["riders_checked"]}
    r1_quick = dict(r1, **{"counter stop rows in revenue service, first upload": S["counter_rows"],
                          "counter cells": None})
    direct = {n: spec["members"][n]["routes"]["direct"] for n in NAMES}
    rf = lat["SB+SE"]
    results = [
        {"id": "R1", "name": "the conformed records", "graded_as": "Step-by-Step only", "figure": "steps_r1",
         "depends": [], "independent": "", "golden": r1,
         "passes": {"quick": r1_quick, "careful": dict(r1), "thorough": dict(r1)}},
        {"id": "R2", "name": "boardings 2026", "graded_as": "Component 1", "figure": "holt_boardings_2026",
         "depends": ["R1"], "independent": "", "golden": F["holt_boardings_2026"], "band": F["holt_boardings_2026_band"],
         "precedent": ["L48", "L26", "L56"],
         "passes": {"quick": S["holt_recorded"], "careful": r(fig["C1"]["lattice"]["SB+SE"], 0),
                    "thorough": F["holt_boardings_2026"]}},
        {"id": "R3", "name": "the no-fare rate with no inspector about", "graded_as": "Component 2",
         "figure": "garrow_no_fare_pct", "depends": ["R1"], "independent": "", "golden": F["garrow_no_fare_pct"],
         "band": F["garrow_no_fare_pct_band"], "precedent": ["L57", "L56", "L58"],
         "passes": {"quick": S["recorded_rate_network_pct"],
                    "careful": r(100 * fig["C2"]["lattice"]["SB+SE"], 2), "thorough": F["garrow_no_fare_pct"]}},
        {"id": "R4", "name": "lost fare revenue 2027", "graded_as": "Ask 1", "figure": "lost_2027",
         "depends": ["R2", "R3"], "independent": "", "golden": F["lost_2027"], "bands": F["lost_2027_bands"],
         "precedent": ["L63", "L56", "L57"],
         "passes": {"quick": {n: r(direct[n], 1) for n in NAMES}, "careful": {n: r(rf[n], 1) for n in NAMES},
                    "thorough": dict(F["lost_2027"])}},
        {"id": "R5", "name": "the corridors funded", "graded_as": "Recommendation", "figure": "call_text",
         "depends": ["R4"], "independent": "", "golden": F["call_text"], "precedent": ["L26"],
         "passes": {"quick": fund(direct), "careful": fund(rf), "thorough": F["call_text"]}},
    ]
    F["steps_r1"] = r1
    fam = spec["members"]
    golden_family = []
    fb = [nm for nm, _ in core.FAM_B][1:]
    fe = core.FAM_E[1:]
    names = ["counter fit: %s" % x for x in fb] + ["condition fit: %s" % x for x in fe]
    assert len(names) == len(fam["Ashby"]["family"])
    for i, nm in enumerate(names):
        golden_family.append({"name": nm, "answer": funded([fam[n]["family"][i] for n in NAMES], line)})
    shortcuts = [{"name": "the reflex route (recorded boardings, the rate by corridor and band from all checks)",
                  "answer": funded([rf[n] for n in NAMES], line)},
                 {"name": "SB lost (recorded boardings, the golden rate)", "answer": funded([lat["SB"][n] for n in NAMES], line)},
                 {"name": "SE lost (the golden boardings, the recorded rate)", "answer": funded([lat["SE"][n] for n in NAMES], line)},
                 {"name": "direct (recorded boardings times each corridor's recorded share)",
                  "answer": funded([direct[n] for n in NAMES], line)},
                 {"name": "rigorous (trips balanced to the mean, a regression at observed conditions)",
                  "answer": funded([fam[n]["routes"]["rigorous"] for n in NAMES], line)}]
    shortcuts += [{"name": "run route %s" % k, "answer": funded([v[n] for n in NAMES], line)}
                  for k, v in spec["run_routes"].items()]
    for sid in ("SB", "SE"):
        st = spec["stumps"][sid]
        shortcuts.append({"name": "%s one-fact shortcut" % sid,
                          "answer": funded([st["one_fact_shortcut"]["members"][n] for n in NAMES], line)})
        shortcuts.append({"name": "%s over-corrected" % sid, "answer": funded([st["sides"]["over"][n] for n in NAMES], line)})
    for s in shortcuts:
        assert s["answer"] != CALL, s
    routes = [{"name": "the golden", "answer": list(CALL), "golden": True}] + [dict(s) for s in shortcuts]
    factorial = {
        "golden_answer": F["call_text"],
        "reflex_route": {"answer": fund(rf)},
        "judgments": [
            {"id": "SB", "kind": "stump", "name": "the counters' miss by load on a door, fitted on the trip balance",
             "precedent": ["L48", "L26", "L56"],
             "dropped": {"answer": fund(lat["SB"]), "results_moved": ["R2", "R4", "R5"]},
             "alone": {"answer": fund(lat["SE"]), "results_rescued": ["R2"]}},
            {"id": "SE", "kind": "stump", "name": "the no-fare rate read with no inspector about, from a joint fit",
             "precedent": ["L56", "L57", "L58"],
             "dropped": {"answer": fund(lat["SE"]), "results_moved": ["R3", "R4", "R5"]},
             "alone": {"answer": fund(lat["SB"]), "results_rescued": ["R3"]}},
            {"id": "J3", "kind": "reflex", "name": "duplicates, renumbered routes, out-of-service runs, paper-keyed rows",
             "precedent": ["R01", "R93"]},
            {"id": "J4", "kind": "reflex", "name": "the funding rule, the cost schedule, the plan's factor and the fare",
             "precedent": ["R93"]},
            {"id": "J5", "kind": "reflex", "name": "the rate weighted by boardings across time bands",
             "precedent": ["R93"]}]}
    forcing = {"kind": "set", "golden_answer": list(CALL), "golden_family": golden_family, "shortcuts": shortcuts,
               "perturbations": [{"input": p["input"], "answer": p["answer"],
                                  "figures": {n: round(v, 2) for n, v in p["figures"].items()}} for p in pert],
               "spread": X.get("perturb_info")}
    return {"results": results,
            "hints": [{"sentence": spec["stumps"]["SE"]["said_out_loud"], "rescues": ["R3"]}],
            "routes": routes, "weights": WEIGHTS, "factorial": factorial, "forcing": forcing}


def finish(X):
    pert = perturb(X, X["P"]["sweeps_core_order"])
    F = figures(X)
    F["steps"]["perturb_min"] = {n: round(min(p["figures"][n] for p in pert), 1) for n in NAMES}
    F["steps"]["perturb_max"] = {n: round(max(p["figures"][n] for p in pert), 1) for n in NAMES}
    F["steps"]["perturbations"] = len(pert)
    E = effort(X, F, pert)
    return F, E
