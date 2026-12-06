"""Every owed figure, computed from the cut pack. reader.py reads target/ back into core.py's arrays and core.main()
runs on what the pack holds (the golden, the battery of 30 readings of the stamps and 24 fits of the loss, the 340
rebuilds, the lattice, the direct, rigorous and run routes, the checks and the forcing), never on the world:
core.world() is replaced by the pack's arrays for the run, with the world's truth fields added for the printed truth
alone, which no estimator reads. The run's printed output must be byte for byte the one core.py prints on the world
(OUT_MD5), so every band, price and route of the design note holds on the cut pack. The estimators' own returns are
recorded on the way through (a pass-through wrapper on each), so the figures below are core's arrays, never the
printed digits. Writes nothing in target/; make.py writes figures.json and effort.json from finish().
"""
import contextlib
import hashlib
import io
import math
import os
import pickle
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
OUT_MD5 = "db673a8cafa6428741b267eea3c16c3d"       # core.py's printed output on the world (stage 4 round, 2026-12-06)
CORE_MD5 = "5555157be722553e5965cf570a9d96ce"      # core.py itself, after the stage 4 architect round
NAMES = core.NAMES
CNAME = dict(zip(NAMES, pack.NAME))
CALLS = ("renew", "improvement notice", "re-tender")
CACHE = os.path.join(HERE, "__pycache__")
ACCEPTED_WRONG = ("run calibrated:matched",)   # a wrong call over 50, accepted by the coordinator's ruling of 2026-12-06
ACCEPTED = ("partial: no stock term", "rejected fit: each carrier's deliveries on their own",
            "rejected fit: no stock term", "rejected fit: sales and stock slopes common to a category")


def _target_key(target):
    h = hashlib.md5()
    for k in sorted(reader.FN):
        with open(os.path.join(target, reader.FN[k]), "rb") as f:
            h.update(hashlib.md5(f.read()).digest())
    return h.hexdigest()


def core_md5():
    with open(os.path.join(HERE, "core.py"), "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


# ---------------------------------------------------------------- core.main() on the pack
def run(target, use_cache=True):
    """core.main() on the pack's arrays, cached by the pack's own bytes. Returns X: the arrays, the spec corelib
    priced, the printed output, every estimator return recorded, the raw reader output."""
    cm = core_md5()
    assert cm == CORE_MD5, "core.py is %s, not %s" % (cm, CORE_MD5)
    key = _target_key(target)
    path = os.path.join(CACHE, "results_%s_%s.pkl" % (key, cm))
    if use_cache and os.path.exists(path):
        with open(path, "rb") as f:
            X = pickle.load(f)
        X.update(derive(X))
        return X
    w = core.world()
    P = pack.layout(w)
    R = reader.read(target)
    W = reader.to_core(R, P["bcode"], P["cid"][:w["n"]], w)
    for k in reader.FIELDS:
        a, b = np.asarray(W[k]), np.asarray(w[k])
        assert a.dtype == b.dtype and np.array_equal(a, b), "the pack reads back %s differently from core.world()" % k
    rec = {"s1": [], "s2": [], "s1_routes": [], "s2_routes": [], "wald": []}
    orig = {k: getattr(core, k) for k in ("world", "s1_golden", "s2_golden", "s1_routes", "s2_routes", "wald")}

    def wrap(name, tag):
        f = orig[name]

        def g(*a, **kw):
            out = f(*a, **kw)
            rec[tag].append((dict(kw), out))
            return out
        return g
    core.world = lambda seed=core.SEED: W
    core.s1_golden = wrap("s1_golden", "s1")
    core.s2_golden = wrap("s2_golden", "s2")
    core.s1_routes = wrap("s1_routes", "s1_routes")
    core.s2_routes = wrap("s2_routes", "s2_routes")
    core.wald = wrap("wald", "wald")
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            spec = core.main()
            rc = corelib.run(spec)
    finally:
        for k, f in orig.items():
            setattr(core, k, f)
    out = buf.getvalue()
    md5 = hashlib.md5(out.encode()).hexdigest()
    assert rc == 0 and out.rstrip().endswith("CORE PASS level 4  task31"), out[-600:]
    assert md5 == OUT_MD5, "core.py on the cut pack prints %s, not the world's output %s" % (md5, OUT_MD5)
    X = {"W": W, "spec": spec, "out": out, "md5": md5, "core_md5": cm, "rec": rec, "target_key": key,
         "R": {k: R[k] for k in ("n", "events_raw", "drivers", "days", "bcode", "cid", "car", "st", "brn")}}
    os.makedirs(CACHE, exist_ok=True)
    for old in os.listdir(CACHE):
        if old.startswith("results_"):
            os.remove(os.path.join(CACHE, old))
    with open(path, "wb") as f:
        pickle.dump(X, f)
    X.update(derive(X))
    return X


# ---------------------------------------------------------------- what the run computed, in core's arrays
def _printed(out):
    """The battery's lines as core printed them: (name, admitted, the reason) in the order core ran them."""
    v1, v2 = [], []
    part = None
    for line in out.splitlines():
        if line.startswith("readings of the stamps:"):
            part = v1
            continue
        if line.startswith("fits of the by-exception loss:"):
            part = v2
            continue
        m = re.match(r"  (admitted|REJECTED) (.+?)\s{2,}[-\d.]+\s.*\| (.*)$", line)
        if part is not None and m:
            part.append((m.group(2).strip(), m.group(1) == "admitted", m.group(3)))
        elif part is not None and not line.startswith("  "):
            part = None if part is v2 else part
    return v1, v2


def derive(X):
    W, rec, out = X["W"], X["rec"], X["out"]
    C = core.C
    g = W["car"] * 2 + W["st"]
    W26 = np.bincount(g, weights=W["charge"], minlength=2 * C).reshape(C, 2)
    N = np.bincount(g, minlength=2 * C).reshape(C, 2).astype(float)
    W27 = W26 * core.PLAN
    v1, v2 = _printed(out)
    assert len(v1) == 36 and len(v2) == 24, (len(v1), len(v2))
    s1 = [r for kw, r in rec["s1"]][:36]
    s2_est = [r for kw, r in rec["s2"] if not ({"mask", "cov", "test"} & set(kw))][:22]
    r1, _ = rec["s1_routes"][0][1]
    r2 = rec["s2_routes"][0][1]
    g_ld = r2["door"]
    ex = W["ex"]
    gold_ont, gold_late = s1[0][0], s1[0][1]
    gold_lx = s2_est[0]
    F = lambda o, l, lx: core.figures_for(o, l, lx, g_ld, W26, W27, N)
    gold = F(gold_ont, gold_late, gold_lx)
    spec = X["spec"]
    for m in NAMES:
        assert gold[m] == spec["members"][m]["golden"]
    flat = [r for kw, r in rec["s1"] if kw.get("flat")][0]
    cnt = [r for kw, r in rec["s2"] if kw.get("mask") is not None and not kw.get("cov") and not kw.get("test")]
    # the counting branches' reading of the golden fit and of its rivals (core prints these to two decimals)
    pl_gold = 1000 * np.abs(cnt[0]).mean()
    pl_nostock = 1000 * np.abs(cnt[1]).mean()
    # what core priced beside its routes, rebuilt from the recorded arrays
    priced_extra = {"partial: no stock term": F(gold_ont, gold_late, r2["sales_only"])}
    for (name, adm, why), res in zip(v1, s1):
        if not adm:
            priced_extra["rejected reading: " + name[:44]] = F(res[0], res[1], gold_lx)
    for (name, adm, why), res in zip(v2[:22], s2_est):
        if not adm:
            priced_extra["rejected fit: " + name[:44]] = F(gold_ont, gold_late, res)
    scaled = {kw["scale"]: r for kw, r in rec["s1"] if "scale" in kw}
    otc = lambda o: 100.0 * (o * N).sum(1) / N.sum(1)
    return {"N": N, "W26": W26, "W27": W27, "g_ld": g_ld, "gold": gold, "gold_ont": gold_ont, "gold_late": gold_late,
            "gold_lx": gold_lx, "v1": v1, "v2": v2, "s1": s1, "s2": s2_est, "r1": r1, "r2": r2,
            "priced_extra": priced_extra, "pl_gold": pl_gold, "pl_nostock": pl_nostock, "scaled": scaled,
            "flat": flat, "ot": otc(gold_ont), "otc": otc}


# ---------------------------------------------------------------- the stated figures and bands
def sig4(x):
    """The answer blocks state every graded figure to four significant figures."""
    dp = max(0, 3 - int(math.floor(math.log10(abs(x)))))
    return round(x, dp), dp


def fmt(x):
    v, dp = sig4(x)
    return "%.*f" % (dp, v)


def cfigs(X):
    spec = X["spec"]
    lat = {corelib._key(k.split("+")): v for k, v in spec["lattice"].items()}
    f, problems = corelib._figures(spec, lat)
    assert not problems, problems
    return f


def value_of(f, r):
    return r[f["member"]] if f["member"] is not None else r[f["id"]]


def all_routes(X):
    """{name: figures dict} for every route core priced, plus the lattice, the golden and the truth."""
    spec, gold = X["spec"], X["gold"]
    figs = {f["id"]: f for f in spec["figures"] if f.get("member") is None}
    comp = lambda route: {fid: float(figs[fid]["routes"][route]) for fid in figs}
    rows = {}
    for k, r in spec["run_routes"].items():
        rows["run " + k] = dict(r, **comp(k))
    for k in ("direct", "rigorous"):
        r = {m: spec["members"][m]["routes"][k] for m in NAMES}
        if k == "rigorous":
            r.update(comp("rigorous"))
        else:                                  # the direct route is the hedge run route (core's F("P", "booked"))
            assert all(abs(r[m] - spec["run_routes"]["hedge"][m]) < 1e-12 for m in NAMES)
            r.update(comp("hedge"))
        rows[k] = r
    for k, r in spec["lattice"].items():
        rows["lattice " + k] = dict(r, **{fid: float(figs[fid]["lattice"][k]) for fid in figs})
    for k, r in X["priced_extra"].items():
        rows[k] = dict(r)
    for s, tag in (("S1", "one fact S1 (mean residual)"), ("S2", "one fact S2 (excess rate)")):
        st = spec["stumps"][s]
        r = dict(st["one_fact_shortcut"]["members"])
        rows[tag] = r
    for s, tag in (("S1", "S1 over (both mean delays off)"), ("S2", "S2 over (all count loss)")):
        rows[tag] = dict(spec["stumps"][s]["sides"]["over"])
    return rows


def complete(X, rows):
    """Fill each route's component figures where core's spec carries only the rates, from the recorded arrays."""
    r1, r2, otc = X["r1"], X["r2"], X["otc"]
    ot = lambda k: otc(r1[k][0])
    lx = lambda k: 1000 * r2[k]
    fill = {"one fact S1 (mean residual)": (ot("meanres"), 1000 * X["gold_lx"]),
            "one fact S2 (excess rate)": (X["ot"], lx("excess")),
            "S1 over (both mean delays off)": (ot("generous"), 1000 * X["gold_lx"]),
            "S2 over (all count loss)": (X["ot"], lx("all_loss"))}
    for k, (o, l) in fill.items():
        rows[k].update({"OT_K2": float(o[1]), "OT_K4": float(o[3]), "LX_K3": float(l[2]), "LX_K5": float(l[4])})
    for k, r in rows.items():
        assert all(i in r for i in ("OT_K2", "OT_K4", "LX_K3", "LX_K5")), k
    return rows


def stated_bands(X, rows):
    """Each graded figure as the answer blocks state it: the golden and both band edges to four significant figures,
    each edge to the nearest; an edge is rounded inward instead where the stated band (stated golden, both stated
    edges) would let in a priced route's figure that core's numeric band keeps out. Every admitted rebuild stays
    inside. Returns {fid: (golden, lo, hi, how)}."""
    out = {}
    fam_of = {f["id"]: f["family"] for f in cfigs(X)}
    for f in cfigs(X):
        g, (lo, hi) = float(f["golden"]), f["band"]
        gs = sig4(g)[0]
        los, ldp = sig4(lo)
        his, hdp = sig4(hi)
        how = []

        def lets_in(a, b):
            f1 = dict(f, golden=gs, band=[a, b])
            return [value_of(f, r) for r in rows.values()
                    if corelib._earned(f1, value_of(f, r)) and not corelib._earned(f, value_of(f, r))]
        let = lets_in(los, his)
        if [v for v in let if v < g]:
            los = math.ceil(lo * 10 ** ldp - 1e-9) / 10 ** ldp
            how.append("low edge rounded inward")
        if [v for v in let if v > g]:
            his = math.floor(hi * 10 ** hdp + 1e-9) / 10 ** hdp
            how.append("high edge rounded inward")
        assert los <= gs <= his and not lets_in(los, his), f["id"]
        fam = fam_of[f["id"]]
        assert los <= min(fam) and max(fam) <= his, "%s: a stated edge cuts an admitted rebuild" % f["id"]
        out[f["id"]] = (gs, los, his, "; ".join(how))
    return out


def price(X, rows, stated):
    """Every route on core's numeric bands (which must reproduce core's printed prices) and on the stated bands."""
    spec = X["spec"]
    figs = cfigs(X)
    sf = [dict(f, golden=stated[f["id"]][0], band=[stated[f["id"]][1], stated[f["id"]][2]]) for f in figs]
    gcall = corelib._calls(spec, {m: X["gold"][m] for m in NAMES})
    res = {}
    for k, r in rows.items():
        right = corelib._calls(spec, {m: r[m] for m in NAMES}) == gcall
        v = lambda f: value_of(f, r)
        res[k] = {"call": [CALLS[c] for c in corelib._calls(spec, {m: r[m] for m in NAMES})], "right": right,
                  "house_numeric": corelib._score(figs, right, v),
                  "v4_numeric": corelib._score_v4(figs, right, v, apply_ecf=True),
                  "house": corelib._score(sf, right, v), "v4": corelib._score_v4(sf, right, v, apply_ecf=True),
                  "landed": [f["id"] for f in sf if corelib._earned(f, v(f))]}
    # the numeric prices are core's own: every "priced" line it printed reproduces
    for line in X["out"].splitlines():
        m = re.match(r"priced (.+?)\s+call (right|wrong)\s+house\s+([\d.]+)\s+v4-ECF\s+([\d.]+)", line)
        if m:
            k = {n.strip(): n for n in res}[m.group(1).strip()]
            assert (res[k]["right"] == (m.group(2) == "right") and abs(res[k]["house_numeric"] - float(m.group(3))) < 0.051
                    and abs(res[k]["v4_numeric"] - float(m.group(4))) < 0.051), (k, res[k], line)
    return res


def call_list(spec, r):
    return ["%s: %s" % (CNAME[m], CALLS[c]) for m, c in zip(NAMES, corelib._calls(spec, {m: r[m] for m in NAMES}))]


def finish(X):
    rows = complete(X, all_routes(X))
    stated = stated_bands(X, rows)
    prices = price(X, rows, stated)
    return rows, stated, prices


# ---------------------------------------------------------------- figures.json
WEIGHTS = {"recommendation": 18, "components": 20, "asks": 53, "instruction": 9}
LANES = ("direct", "cross-dock")
R1_ROUTE = {"S1": ["R2", "R4", "R6", "R7"], "S2": ["R3", "R5", "R6", "R7"]}


def _r(x, dp):
    return round(float(x), dp)


def _by(vals, dp):
    return {CNAME[m]: _r(v, dp) for m, v in zip(NAMES, vals)}


def quick_counts(X, target):
    """The quick pass's count: arrival confirmations in the handheld feed by carrier and lane type, every row taken
    as an event (re-sent batches counted twice)."""
    import pandas as pd
    ev = pd.read_csv(os.path.join(target, reader.FN["events"]), dtype=str, usecols=["consignment_id", "event_type"])
    ev = ev[ev["event_type"] == "ARR_CONF"]
    R = X["R"]
    pos = pd.Series(np.arange(R["n"]), index=R["cid"])
    i = pos[ev["consignment_id"]].to_numpy()
    g = R["car"][i] * 2 + R["st"][i]
    return np.bincount(g, minlength=2 * core.C).reshape(core.C, 2)


def figures(X, rows, stated, prices, target):
    spec, W = X["spec"], X["W"]
    gold, N = X["gold"], X["N"]
    st = lambda fid: stated[fid][0]
    band = lambda fid: [stated[fid][1], stated[fid][2]]
    F = {}
    gcall = call_list(spec, gold)
    F["call"] = gcall
    F["call_by"] = {CNAME[m]: CALLS[c] for m, c in zip(NAMES, corelib._calls(spec, {m: gold[m] for m in NAMES}))}
    F["rates"] = {CNAME[m]: st("R27_" + m) for m in NAMES}
    F["rates_band"] = {CNAME[m]: band("R27_" + m) for m in NAMES}
    F["rates_text"] = {CNAME[m]: [fmt(gold[m]), fmt(stated["R27_" + m][1]), fmt(stated["R27_" + m][2])] for m in NAMES}
    F["r2_ontime"] = {CNAME["K2"]: st("OT_K2"), CNAME["K4"]: st("OT_K4")}
    F["r2_bands"] = {CNAME["K2"]: band("OT_K2"), CNAME["K4"]: band("OT_K4")}
    F["r3_loss"] = {CNAME["K3"]: st("LX_K3"), CNAME["K5"]: st("LX_K5")}
    F["r3_bands"] = {CNAME["K3"]: band("LX_K3"), CNAME["K5"]: band("LX_K5")}
    F["components_text"] = {fid: [fmt(gold[fid]), fmt(stated[fid][1]), fmt(stated[fid][2])]
                            for fid in ("OT_K2", "OT_K4", "LX_K3", "LX_K5")}
    margins = {CNAME[m]: min(abs(gold[m] - l) for l in core.LINES) for m in NAMES}
    near = min(margins, key=margins.get)
    F["nearest_line"] = {"carrier": near, "distance": _r(margins[near], 3)}
    # R1: the records conformed
    cnt = N.astype(int)
    F["r1_counts"] = {"%s, %s" % (CNAME[m], LANES[t]): int(cnt[c, t]) for c, m in enumerate(NAMES) for t in (0, 1)}
    F["delivered_total"] = int(N.sum())
    F["quick_counts"] = quick_counts(X, target).tolist()
    # the on-time share at the gate, every carrier and lane type, and the late share of carriage
    ont, late = X["gold_ont"], X["gold_late"]
    F["ontime"] = _by(X["ot"], 2)
    F["ontime_lane"] = {CNAME[m]: [_r(100 * ont[c, 0], 2), _r(100 * ont[c, 1], 2)] for c, m in enumerate(NAMES)}
    F["late_carriage_lane"] = {CNAME[m]: [_r(100 * late[c, 0], 2), _r(100 * late[c, 1], 2)] for c, m in enumerate(NAMES)}
    F["loss_x"] = _by(1000 * X["gold_lx"], 3)
    F["loss_d"] = _by(1000 * X["g_ld"], 3)
    # the charge split into its two credits on the planned carriage, per cent
    W27 = X["W27"]
    lc = 100 * core.CREDIT * (W27 * late).sum(1) / W27.sum(1)
    loss = np.stack([X["g_ld"], X["gold_lx"]], 1)
    xc = 100 * core.LOSS * (W27 * loss).sum(1) / W27.sum(1)
    assert np.allclose(lc + xc, [gold[m] for m in NAMES], atol=1e-12)
    F["late_credit"] = _by(lc, 3)
    F["loss_credit"] = {CNAME[m]: _r(st("R27_" + m) - _r(lc[c], 3), 3) for c, m in enumerate(NAMES)}
    F["planned_2027"] = {CNAME[m]: [_r(W27[c, 0], 2), _r(W27[c, 1], 2)] for c, m in enumerate(NAMES)}
    F["rates_2026_mix"] = _by([gold["R26_" + m] for m in NAMES], 3)
    # R4: the check on the stamps
    chk = X["s1"][0][2]
    cp = spec["stage4"]["check_points"]
    F["r4_check_miss"] = _r(cp["golden"], 3)
    F["r4_stats"] = {k: [_r(p, 3), _r(o, 3), _r(s, 3)] for k, (p, o, s) in chk.items()}
    F["r4_rivals"] = {k: _r(v, 2) for k, v in cp["rivals"].items()}
    # R5: the loss estimator at the counting branches
    ex = W["ex"]
    F["r5_counting"] = _r(X["pl_gold"], 2)
    F["r5_rivals"] = {"no stock term": _r(X["pl_nostock"], 2),
                      "heavy against light": _r(1000 * np.abs(core.wald(W, 1.25, ~ex)).mean(), 2),
                      "pooled": _r(1000 * np.abs(core.pooled(W, ~ex)).mean(), 2)}
    b, t = core.stock_term(W)
    F["stock_term"] = [_r(b, 2), _r(t, 1)]
    F["stock_term_clustered_t"] = _r(spec["stage4"]["stock_term"]["t_branch_clustered"], 1)
    F["stage4"] = stage4(spec)
    F["stage4_two_way_full"] = {k: {CNAME[m]: _r(x, 2) for m, x in zip(NAMES, v["on_time"])}
                                for k, v in spec["stage4"]["two_way"].items()}
    F["stage4_two_way_rates"] = {k: {"rates": {CNAME[m]: _r(x, 3) for m, x in zip(NAMES, v["rate_golden_loss"])},
                                     "call": call_list(spec, dict(zip(NAMES, v["rate_golden_loss"])))}
                                 for k, v in spec["stage4"]["two_way"].items()}
    # the delays fitted
    lam, pi, mu = core.fit_delays(W)
    cn = np.bincount(W["car"], minlength=core.C).astype(float)
    sn = np.bincount(W["st"], minlength=2).astype(float)
    F["at_once"] = _by(np.bincount(W["car"], weights=pi, minlength=core.C) / cn, 3)
    F["lag_mean"] = _by(np.bincount(W["car"], weights=1.0 / lam, minlength=core.C) / cn, 1)
    F["desk_mean"] = [_r(x, 1) for x in np.bincount(W["st"], weights=1.0 / mu, minlength=2) / sn]
    cvs, shp = core.gap_shape(W)
    F["gap_cv"] = [_r(cvs[0], 3), _r(cvs[1], 3)]
    F["weibull_shape"] = _r(shp, 3)
    D = W["oP"] - W["oR"]
    F["handheld_earlier"] = _by(np.bincount(W["car"], weights=(D < 0).astype(float), minlength=core.C) / cn, 3)
    # every reading of the stamps and of the loss (the routes sheet and the Step-by-Step)
    r1, r2, otc = X["r1"], X["r2"], X["otc"]
    RD = {"P": "the handheld confirmation as the arrival", "R": "the desk check-in as the arrival",
          "min": "the earlier stamp as the arrival", "shift": "the two-way regression on driver and desk, stamps shifted",
          "meanres": "the earlier stamp less its mean residual", "flat": "the delay model applied row by row",
          "generous": "both mean delays taken off", "cut20": "consignments whose stamps agree within 20 minutes",
          "cut45": "consignments whose stamps agree within 45 minutes", "ties": "consignments whose stamps agree within 2 minutes"}
    F["ontime_routes"] = {RD[k]: _by(otc(r1[k][0]), 2) for k in RD}
    LD = {"transfer": "the counted lanes' door rate carried over", "claims": "the claims raised",
          "excess": "the excess count loss per unit sold over the counting branches'",
          "pooled": "a pooled regression with no branch structure", "all_loss": "every unit the counts lost",
          "wald1.25": "heavy against light windows at a quarter over", "wald1.5": "heavy against light windows at a half over",
          "waldcal": "heavy against light at a quarter over, less its counting-branch reading", "sales_only": "the fit with no stock term"}
    F["loss_routes"] = {LD[k]: _by(1000 * r2[k], 2) for k in LD}
    lat = spec["lattice"]
    F["lattice"] = {k: {"rates": _by([lat[k][m] for m in NAMES], 3), "call": call_list(spec, lat[k]),
                        "wrong": sum(a != b for a, b in zip(call_list(spec, lat[k]), gcall))} for k in lat}
    F["hurried"] = {"ontime": {CNAME["K2"]: _r(rows["lattice S1+S2"]["OT_K2"], 2), CNAME["K4"]: _r(rows["lattice S1+S2"]["OT_K4"], 2)},
                    "loss": {CNAME["K3"]: _r(rows["lattice S1+S2"]["LX_K3"], 2), CNAME["K5"]: _r(rows["lattice S1+S2"]["LX_K5"], 2)}}
    F["named_routes"] = {k: {"rates": _by([rows[k][m] for m in NAMES], 3), "call": call_list(spec, rows[k])}
                         for k in ("direct", "rigorous", "run calibrated", "run cutoff", "run generous", "run hedge",
                                   "one fact S1 (mean residual)", "one fact S2 (excess rate)")}
    # the battery and its refusals
    v1, v2 = X["v1"], X["v2"]
    F["battery"] = {"readings": len(v1), "readings_admitted": sum(a for _, a, _ in v1), "fits": len(v2),
                    "fits_admitted": sum(a for _, a, _ in v2), "rebuilds": len(spec["members"]["K1"]["family"])}
    fam = {m: spec["members"][m]["family"] for m in NAMES}
    F["family_rates"] = {CNAME[m]: [_r(min(fam[m]), 3), _r(max(fam[m]), 3)] for m in NAMES}
    cf = {f["id"]: f["family"] for f in cfigs(X) if f["member"] is None}
    F["family_components"] = {fid: [_r(min(v), 3), _r(max(v), 3)] for fid, v in cf.items()}
    F["refused_readings"] = {n: why for n, a, why in v1 if not a}
    F["refused_fits"] = {n: why for n, a, why in v2 if not a}
    F["admitted_readings"] = [n for n, a, _ in v1 if a]
    F["admitted_fits"] = [n for n, a, _ in v2 if a]
    F["forcing"] = perturbations(X)
    F["forcing_beyond_spread"] = {k: {"rate": {CNAME[m]: _r(x, 3) for m, x in zip(NAMES, v["rate"])},
                                      "answer": call_list(spec, dict(zip(NAMES, v["rate"])))}
                                  for k, v in spec["stage4"]["forcing"].items() if not v["holds"]}
    F["accepted_rungs"] = {k: {"call_right": prices[k]["right"], "house": _r(prices[k]["house"], 1),
                               "v4": _r(prices[k]["v4"], 1)} for k in ACCEPTED}
    F["contract_terms"] = {"lines_pct": [2.5, 3.5], "late_credit_pct": 20, "loss_multiple": 3, "loss_per_units": 1000}
    F["conventions"] = {"grid_minutes": 2, "iterations": 45, "kernel_classes": "6 by 6", "desk_floor_gaps": 25,
                        "driver_floor_gaps": 12, "driver_floor_consignments": 40, "z_check": 2.576,
                        "counting_chi2_point": 16.8}
    F["texture"] = texture(X, target)
    return F


def perturbations(X):
    """Each fitted input moved by its spread across the rebuilds and by a fifth, the call under each (core's own runs)."""
    spec = X["spec"]
    gcall = corelib._calls(spec, {m: X["gold"][m] for m in NAMES})
    F = lambda o, l, lx: core.figures_for(o, l, lx, X["g_ld"], X["W26"], X["W27"], X["N"])
    out = []
    sc = sorted(X["scaled"])
    tags = {sc[0]: "delay rates down a fifth", sc[-1]: "delay rates up a fifth"}
    for s in sc[1:-1]:
        tags[s] = "delay rates %s by their spread across the rebuilds (%.1f per cent)" % (
            "down" if s < 1 else "up", 100 * abs(s - 1))
    for s in sc:
        o, l, _, _ = X["scaled"][s]
        f = F(o, l, X["gold_lx"])
        out.append({"input": tags[s], "answer": call_list(spec, f), "figures": {m: round(f[m], 4) for m in NAMES},
                    "holds": corelib._calls(spec, f) == gcall})
    S4 = spec["stage4"]
    for tag, v in S4["forcing"].items():           # each delay on its own, both together, the at-once share
        f = {m: x for m, x in zip(NAMES, v["rate"])}
        if v["holds"]:
            out.append({"input": tag, "answer": call_list(spec, f), "figures": {m: round(f[m], 4) for m in NAMES},
                        "holds": True})
    for d in ("odd", "even"):
        f = {m: x for m, x in zip(NAMES, S4["delay_spread"]["rate_" + d])}
        out.append({"input": "delays fitted on the %s days" % d, "answer": call_list(spec, f),
                    "figures": {m: round(f[m], 4) for m in NAMES}, "holds": corelib._calls(spec, f) == gcall})
    for s, tag in ((0.8, "loss rates down a fifth"), (1.2, "loss rates up a fifth")):
        f = F(X["gold_ont"], X["gold_late"], X["gold_lx"] * s)
        out.append({"input": tag, "answer": call_list(spec, f), "figures": {m: round(f[m], 4) for m in NAMES},
                    "holds": corelib._calls(spec, f) == gcall})
    return out


def texture(X, target):
    """The hygiene counts the Step-by-Step carries (every route reaches them; none is graded)."""
    import pandas as pd
    p = lambda k: os.path.join(target, reader.FN[k])
    c = pd.read_csv(p("consignments"), dtype=str)
    reg = pd.read_csv(p("register"), dtype=str, keep_default_na=False)
    b = pd.read_csv(p("branches"), dtype=str, keep_default_na=False)
    R = X["R"]
    ev_unique = len(pd.read_csv(p("events"), dtype=str, usecols=["event_id"]).drop_duplicates())
    return {"booking_rows": int(len(c)), "superseded": int((c["booking_status"] == "superseded").sum()),
            "cancelled": int((c["consignment_status"] == "cancelled").sum()),
            "refused": int((c["consignment_status"] == "refused by carrier").sum()),
            "event_rows": int(R["events_raw"]), "event_copies": int(R["events_raw"] - ev_unique),
            "utc_carrier": CNAME[NAMES[pack.UTC_PLATFORM]], "renumbered": int((b["previous_code"] != "").sum()),
            "branches": int(len(b)), "direct": int((b["lane_type"] == "direct").sum()),
            "by_exception": int((b["receiving"] == "advice note").sum()),
            "devices": int(len(reg)), "drivers": int(reg["driver_code"].nunique())}


# ---------------------------------------------------------------- effort.json
def effort(X, F, rows, prices, stated):
    spec = X["spec"]
    rf = rows["lattice S1+S2"]
    dr = rows["direct"]
    gcall = F["call"]
    two = lambda r, a, b: {CNAME[a[-2:]]: float(r[a]), CNAME[b[-2:]]: float(r[b])}
    rates = lambda r: {CNAME[m]: float(r[m]) for m in NAMES}
    qc = np.array(F["quick_counts"])
    quick1 = {"%s, %s" % (CNAME[m], LANES[t]): int(qc[c, t]) for c, m in enumerate(NAMES) for t in (0, 1)}
    fals = {"rivals": spec["stage4"]["check_points"]["rivals"]}
    results = [
        {"id": "R1", "name": "the 2026 records conformed", "graded_as": "Step-by-Step only", "figure": "r1_counts",
         "depends": [], "independent": "", "golden": F["r1_counts"],
         "passes": {"quick": quick1, "careful": dict(F["r1_counts"]), "thorough": dict(F["r1_counts"])}},
        {"id": "R2", "name": "on-time share at the gate", "graded_as": "Component 1, Component 2", "figure": "r2_ontime",
         "depends": ["R1"], "independent": "", "golden": F["r2_ontime"], "bands": F["r2_bands"],
         "precedent": ["L56", "L57", "N40"],
         "passes": {"quick": two(dr, "OT_K2", "OT_K4"), "careful": two(rf, "OT_K2", "OT_K4"),
                    "thorough": dict(F["r2_ontime"])}},
        {"id": "R3", "name": "units lost on cross-dock lanes", "graded_as": "Component 3, Component 4", "figure": "r3_loss",
         "depends": ["R1"], "independent": "", "golden": F["r3_loss"], "bands": F["r3_bands"],
         "precedent": ["N10", "L03", "L43"],
         "passes": {"quick": two(dr, "LX_K3", "LX_K5"), "careful": two(rf, "LX_K3", "LX_K5"),
                    "thorough": dict(F["r3_loss"])}},
        {"id": "R4", "name": "the check on the stamps", "graded_as": "Step-by-Step only", "figure": "r4_check_miss",
         "depends": ["R2"], "independent": "", "golden": F["r4_check_miss"], "band": [0.0, 0.5], "precedent": ["L30"],
         "passes": {"quick": None, "careful": float(fals["rivals"]["earlier stamp is the arrival"]),
                    "thorough": F["r4_check_miss"]}},
        {"id": "R5", "name": "the loss estimator at the counting branches", "graded_as": "Step-by-Step only",
         "figure": "r5_counting", "depends": ["R3"], "independent": "", "golden": F["r5_counting"], "band": [0.0, 0.5],
         "precedent": ["L30"], "passes": {"quick": None, "careful": None, "thorough": F["r5_counting"]}},
        {"id": "R6", "name": "the six 2027 rates", "graded_as": "Ask 1", "figure": "rates", "depends": ["R2", "R3"],
         "independent": "", "golden": F["rates"], "bands": F["rates_band"], "precedent": ["L63"],
         "passes": {"quick": rates(dr), "careful": rates(rf), "thorough": dict(F["rates"])}},
        {"id": "R7", "name": "the call", "graded_as": "Recommendation", "figure": "call", "depends": ["R6"],
         "independent": "", "golden": gcall, "precedent": ["L63"],
         "passes": {"quick": call_list(spec, dr), "careful": call_list(spec, rf), "thorough": list(gcall)}},
    ]
    lat = spec["lattice"]
    hints = [{"sentence": "neither stamp is the arrival: each trails it by its own delay, and the gap between them "
                          "shows how long each one runs", "rescues": ["R2", "R4"]},
             {"sentence": "the by-exception branches book no shortage, so their carriers' losses sit in the stock "
                          "counts with the branch's own shrinkage", "rescues": ["R3", "R5"]}]
    routes = [{"name": "the golden", "answer": list(gcall), "golden": True}]
    for k in ("direct", "rigorous", "lattice S1+S2", "lattice S1", "lattice S2", "run calibrated", "run cutoff",
              "run generous", "run hedge", "one fact S1 (mean residual)", "one fact S2 (excess rate)",
              "S1 over (both mean delays off)", "S2 over (all count loss)"):
        routes.append({"name": k, "answer": call_list(spec, rows[k])})
    factorial = {
        "golden_answer": list(gcall),
        "reflex_route": {"answer": call_list(spec, rf)},
        "judgments": [
            {"id": "S1", "kind": "stump", "name": "the arrival behind two late stamps", "precedent": ["L56", "L57", "N40"],
             "dropped": {"answer": call_list(spec, lat["S1"]), "results_moved": R1_ROUTE["S1"]},
             "alone": {"answer": call_list(spec, lat["S2"]), "results_rescued": ["R2", "R4"]}},
            {"id": "S2", "kind": "stump", "name": "the loss the by-exception branches never book",
             "precedent": ["N10", "L03", "L43"],
             "dropped": {"answer": call_list(spec, lat["S2"]), "results_moved": R1_ROUTE["S2"]},
             "alone": {"answer": call_list(spec, lat["S1"]), "results_rescued": ["R3", "R5"]}},
            {"id": "J3", "kind": "reflex", "name": "the records conformed", "precedent": ["R01"]},
            {"id": "J4", "kind": "reflex", "name": "the charge as the contract files it", "precedent": ["R01"]},
            {"id": "J5", "kind": "reflex", "name": "the 2026 rates carried to the planned 2027 mix", "precedent": ["R01"]},
            {"id": "J6", "kind": "reflex", "name": "a hold-out, a bootstrap, a regression of totals", "precedent": ["R01"]}]}
    v1, v2 = X["v1"], X["v2"]
    a1 = [n for n, a, _ in v1 if a]
    a2 = [n for n, a, _ in v2 if a]
    names = ["%s; %s" % (p, q) for p in a1 for q in a2]
    fam = spec["members"]
    assert len(names) == len(fam["K1"]["family"])
    golden_family = [{"name": nm, "answer": call_list(spec, {m: fam[m]["family"][i] for m in NAMES})}
                     for i, nm in enumerate(names)]
    shortcuts = [{"name": r["name"], "answer": r["answer"]} for r in routes[1:]]
    forcing = {"kind": "set", "golden_answer": list(gcall), "golden_family": golden_family, "shortcuts": shortcuts,
               "perturbations": [{"input": p["input"], "answer": p["answer"], "figures": p["figures"]}
                                 for p in F["forcing"]]}
    reprice = {"on": "the stated golden and bands of the answer blocks (four significant figures), corelib's house "
                     "and v4-ECF rubrics, beside core's numeric bands",
               "routes": {k: {"call": "right" if p["right"] else "wrong", "house": round(p["house"], 1),
                              "v4": round(p["v4"], 1), "house_numeric": round(p["house_numeric"], 1),
                              "v4_numeric": round(p["v4_numeric"], 1), "landed": p["landed"],
                              "accepted_by_ruling": k in ACCEPTED or k in ACCEPTED_WRONG,
                              "refused_rebuild": k.startswith("rejected ")}
                          for k, p in sorted(prices.items())},
               "wrong_max": round(max(max(p["house"], p["v4"]) for k, p in prices.items() if not p["right"]
                                      and k not in ACCEPTED_WRONG), 1),
               "accepted": list(ACCEPTED) + list(ACCEPTED_WRONG),
               "cross_pricing": {k: {"pairings": v["pairings"], "wrong_calls": v["wrong_calls"],
                                     "house": [round(x, 1) for x in v["house"]], "v4": [round(x, 1) for x in v["v4"]],
                                     "over_50": v["over_50"], "over_50_with": v["over_50_with"],
                                     "accepted_by_ruling": v["over_50"] > 0}
                                 for k, v in spec["stage4"]["cross"].items()}}
    return {"results": results, "hints": hints, "routes": routes, "weights": WEIGHTS, "factorial": factorial,
            "forcing": forcing, "reprice": reprice}


def owed(target, use_cache=True):
    """(X, figures dict, effort dict) on the cut pack."""
    X = run(target, use_cache)
    rows, stated, prices = finish(X)
    F = figures(X, rows, stated, prices, target)
    E = effort(X, F, rows, prices, stated)
    return X, F, E, rows, stated, prices


def stage4(spec):
    """The stage 4 round's figures the answer blocks quote (core.py's spec["stage4"]), at the precision they are stated."""
    S = spec["stage4"]
    K2, K4 = 1, 3
    two = lambda v, dp: {CNAME["K2"]: _r(v[K2], dp), CNAME["K4"]: _r(v[K4], dp)}
    out = {"grid": {k: {"on_time": two(v["on_time"], 2), "z_level": _r(abs(v["z"][0]), 1),
                        "wrong_side_points": _r(v["wrong_side_points"], 3), "admitted": v["admitted"],
                        "rate": {CNAME[m]: _r(x, 3) for m, x in zip(NAMES, v["rate"])}} for k, v in S["grid"].items()},
           "forcing": {k: {"rate": two(v["rate"], 3), "holds": v["holds"]} for k, v in S["forcing"].items()},
           "delay_spread": {"driver": [_r(S["delay_spread"]["mean_driver_delay"][d], 2) for d in ("odd", "even")],
                            "desk": [_r(S["delay_spread"]["mean_desk_delay"][d], 2) for d in ("odd", "even")],
                            "driver_by_carrier_max_apart": _r(max(S["delay_spread"]["by_carrier"]["driver_apart_per_cent"]), 1),
                            "desk_by_carrier_max_apart": _r(max(S["delay_spread"]["by_carrier"]["desk_apart_per_cent"]), 1),
                            "rate_odd": two(S["delay_spread"]["rate_odd"], 3), "rate_even": two(S["delay_spread"]["rate_even"], 3)},
           "mean_shift_by_stamp": {k: two(v, 2) for k, v in S["mean_shift_by_stamp"].items()},
           "recovered_by_stamp": {k: two(v, 2) for k, v in S["recovered_by_stamp"].items()},
           "rivals": {k: {"level": [_r(v["level"][0], 3), _r(v["level"][1], 3)], "z": [_r(abs(z), 1) for z in v["z"]],
                          "chi2": _r(v["chi2"], 0), "df": int(v["df"]), "point": _r(v["point"], 0),
                          "by_carrier": {CNAME[m]: [_r(v["by_carrier"][m][0], 0), int(v["by_carrier"][m][1]),
                                                    _r(v["by_carrier"][m][2], 0)] for m in ("K2", "K4")},
                          "refused_by": list(v["refused_by"])} for k, v in S["rivals"].items()},
           "golden_check": {"chi2": _r(S["golden_check"]["chi2"], 0), "df": int(S["golden_check"]["df"]),
                            "point": _r(S["golden_check"]["point"], 0)},
           "two_way": {}, "stock_term": {"per_1000": _r(S["stock_term"]["per_1000"], 2),
                                          "t_classical": _r(S["stock_term"]["t_classical"], 1),
                                          "t_branch_clustered": _r(S["stock_term"]["t_branch_clustered"], 1)},
           "cross": {k: {"house": [_r(x, 1) for x in v["house"]], "v4": [_r(x, 1) for x in v["v4"]],
                         "over_50": v["over_50"], "pairings": v["pairings"], "wrong_calls": v["wrong_calls"]}
                     for k, v in S["cross"].items()}}
    for k, v in S["two_way"].items():
        d = {"shift": [_r(v["mean_shift_driver"], 2), _r(v["mean_shift_desk"], 2)], "on_time": two(v["on_time"], 2),
             "rate_golden_loss": two(v["rate_golden_loss"], 3),
             "shifted_confirmation": two(v["on_time_shifted_confirmation"], 2),
             "shifted_check_in": two(v["on_time_shifted_check_in"], 2), "disagreement": _r(v["disagreement_sd"], 1)}
        if "cells_floored" in v:
            d["cells_floored"] = list(v["cells_floored"])
            d["rate_door_loss"] = two(v["rate_door_loss"], 3)
        out["two_way"][k] = d
    return out
