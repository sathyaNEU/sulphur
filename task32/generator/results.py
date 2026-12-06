"""Every owed figure, computed from the cut pack. reader.py reads target/ back into core.py's arrays and core.main()
runs on what the pack holds (its golden, the 50 variants, the lattice of lost stumps, the rigorous and run routes,
the 464 settings of the 55 swept families, the bands with room), never on the world: simulate() is replaced by the
pack's arrays for the run, and the world is read only for its truth, which no estimator touches. The run's printed
output must be byte for byte the one core.py prints on the world (OUT_MD5), so every band, price and route of the
design note holds on the cut pack. Writes nothing; make.py writes figures.json and effort.json from run().
"""
import contextlib
import hashlib
import io
import json
import math
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

import core  # noqa: E402
import reader  # noqa: E402

corelib = core.corelib
OUT_MD5 = "b29e11fd276869ff04faa7f5521d7609"       # core.py's printed output on the world (stage 4, 2026-12-06)
CORE_MD5 = "1457bb89609fbf1d2a70b9ada6dcb917"      # core.py itself, with the five rebuilds admitted at stage 4
DESKS, KINDS, ND, NK, NB = core.DESKS, core.KINDS, core.ND, core.NK, core.NB
SHORT = {"Suppliers": "Suppliers", "Payroll": "Payroll", "Cross-border": "Cross-border",
         "Tax and statutory": "Tax", "Same-day": "Same-day", "Treasury": "Treasury"}
COMPONENTS = ("left_2026", "tax_slips_2027_over_2026")
DP = 2                                             # the answer blocks state every graded figure to two decimals
# the 50 variants in core.main()'s order (surfacing x catch x keying)
SV = ["by kind", "kind and desk, additive", "kind and half the desk lift", "desk by kind cells",
      "cells shrunk to the kind"]
CV = ["level by stint", "cells"]
TV = ["one shape, slips with warnings", "one shape, kinds apart", "late-leaning window", "desk by desk",
      "strengths partially pooled"]
MEM = {DESKS[d]: "leaving_2027_d%d" % d for d in range(ND)}


def top2(r):
    return sorted(sorted(DESKS, key=lambda m: (-r[MEM[m]], m))[:2])


def run(target):
    """core.main() on the pack's arrays: (the arrays, the spec corelib priced, core's dump, the printed output)."""
    with open(os.path.join(HERE, "core.py"), "rb") as f:
        core_md5 = hashlib.md5(f.read()).hexdigest()
    assert core_md5 == CORE_MD5, "core.py is %s, not %s" % (core_md5, CORE_MD5)
    W = reader.read_all(target)
    W["truth"] = core.simulate()["truth"]         # the world's truth, for the spec's truth fields only
    cap = {}
    sim0, run0 = core.simulate, corelib.run

    def grab(spec):
        cap["spec"] = spec
        return run0(spec)
    fd, dump = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    old = os.environ.get("CORE_DUMP")
    os.environ["CORE_DUMP"] = dump
    core.simulate, corelib.run = (lambda: W), grab
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            rc = core.main()
    finally:
        core.simulate, corelib.run = sim0, run0
        if old is None:
            os.environ.pop("CORE_DUMP", None)
        else:
            os.environ["CORE_DUMP"] = old
    out = buf.getvalue()
    D = json.load(open(dump))
    os.remove(dump)
    md5 = hashlib.md5(out.encode()).hexdigest()
    assert rc == 0 and out.rstrip().endswith("CORE PASS level 4  task32"), out[-600:]
    assert md5 == OUT_MD5, "core.py on the cut pack prints %s, not the world's output %s" % (md5, OUT_MD5)
    X = dict(W=W, spec=cap["spec"], D=D, out=out, md5=md5, core_md5=core_md5)
    X.update(extras(X))
    return X


# ---------------------------------------------------------------- the routes, whole, on the cut pack
def routes_of(X):
    """{name: {figure id: value}} for every route core priced: the named rows and every setting of the 55 families."""
    spec, D = X["spec"], X["D"]
    figs = [f for f in spec["figures"] if f.get("member") is None]
    keys = list(figs[0]["routes"])
    out = {}
    for k in keys:
        r = {f["id"]: float(f["routes"][k]) for f in figs}
        if k == "rigorous":
            r.update({MEM[m]: float(spec["members"][m]["routes"]["rigorous"]) for m in DESKS})
        else:
            r.update({MEM[m]: float(spec["run_routes"][k][m]) for m in DESKS})
        out[k] = r
    named = {"the reflex route": D["lattice"]["S1+S2"], "S1 lost": D["lattice"]["S1"], "S2 lost": D["lattice"]["S2"],
             "rigorous": D["rigorous"], "generous": D["run"]["generous"], "calibrated": D["run"]["calibrated"],
             "hedge": D["run"]["hedge"], "cutoff": D["run"]["cutoff"], "S1 one-fact shortcut": D["one1"],
             "S2 one-fact shortcut": D["one2"], "S1 over-corrected": D["over1"], "S2 over-corrected": D["over2"]}
    return out, {k: {i: float(v) for i, v in r.items()} for k, r in named.items()}


def swept(key):
    """Whether a family route is a point of a swept range (core.is_swept on its family and setting)."""
    route, rest = key.split(":", 1)
    family, setting = rest.rsplit(", ", 1) if ", " in rest else (rest, "")
    return core.is_swept(family, setting)


def _split(key):
    route, rest = key.split(":", 1)
    i = rest.rfind(", ")
    return route, rest[:i], rest[i + 2:]


# ---------------------------------------------------------------- the stated figures and bands
def fmt(x, dp=DP):
    return "%.*f" % (dp, x)


def stated_bands(X):
    """Each graded figure as the answer blocks state it: the golden and the band edges to two decimals. An edge core.py
    holds back (a route with no free setting sits just past it) is rounded toward the golden, as the Build brief rules;
    every other edge to the nearest unit, unless the stated band as a whole (stated golden, both stated edges) would let
    in a figure of a route with no free setting that the numeric band keeps out, when that side is rounded inward.
    Returns {fid: (golden, lo, hi, how)}."""
    spec, D = X["spec"], X["D"]
    lat = {corelib._key(k.split("+")): v for k, v in spec["lattice"].items()}
    cfigs, _ = corelib._figures(spec, lat)
    full, named = routes_of(X)
    fixed = dict(named)
    fixed.update({k: r for k, r in full.items() if k in ("generous", "calibrated", "hedge", "cutoff", "rigorous")
                  or (":" in k and not swept(k))})
    held = D["bands_held"]
    q = 10 ** -DP
    up = lambda x: math.ceil(x / q - 1e-9) * q
    down = lambda x: math.floor(x / q + 1e-9) * q
    out = {}
    for f in cfigs:
        g, (lo, hi) = float(f["golden"]), f["band"]
        gs = round(g, DP)
        h = held.get(f["id"], {})
        how = []
        los, his = round(lo, DP), round(hi, DP)
        if "below" in h:
            los = up(lo)
            how.append("low edge held, rounded toward the golden")
        if "above" in h:
            his = down(hi)
            how.append("high edge held, rounded toward the golden")

        def lets_in(a, b):
            f0 = dict(f, golden=g, band=[lo, hi])
            f1 = dict(f, golden=gs, band=[a, b])
            return [v for r in fixed.values() for v in (r[f["id"]],)
                    if corelib._earned(f1, v) and not corelib._earned(f0, v)]
        let = lets_in(los, his)
        if [v for v in let if v < g] or los > g:
            los = up(lo)
            how.append("low edge rounded inward")
        if [v for v in let if v > g] or his < g:
            his = down(hi)
            how.append("high edge rounded inward")
        assert los <= g <= his, f["id"]
        assert not lets_in(los, his), "%s: no inward rounding keeps the band" % f["id"]
        out[f["id"]] = (gs, round(los, DP), round(his, DP), "; ".join(dict.fromkeys(how)))
    return out


def price_on(X, stated):
    """Every route priced on the stated golden and bands (house and v4-ECF), and on core's numeric bands."""
    spec, D = X["spec"], X["D"]
    lat = {corelib._key(k.split("+")): v for k, v in spec["lattice"].items()}
    cfigs, _ = corelib._figures(spec, lat)
    sfigs = [dict(f, golden=stated[f["id"]][0], band=[stated[f["id"]][1], stated[f["id"]][2]]) for f in cfigs]
    gcall = sorted(D["golden_call"])
    full, named = routes_of(X)

    def price(fs, r):
        right = top2(r) == gcall
        return right, corelib._score(fs, right, lambda f: r[f["id"]]), corelib._score_v4(fs, right, lambda f: r[f["id"]])
    rows = {}
    for name, r in list(named.items()) + list(full.items()):
        right, h, v = price(sfigs, r)
        _, h0, v0 = price(cfigs, r)
        landed = [f["id"] for f in sfigs if corelib._earned(f, r[f["id"]])]
        rows[name] = {"right": right, "house": h, "v4": v, "house_numeric": h0, "v4_numeric": v0,
                      "call": top2(r), "landed": landed}
    return rows


# ---------------------------------------------------------------- perturbations of each fitted input
def perturb(X):
    """Each fitted input moved 20 per cent each way, one at a time, the rest at the golden, on core's estimators."""
    W = X["W"]
    C = core.cells(W)
    sk, cm = core.s_kind(C), core.catch_mult(C)
    thG = core.curve_joint(W)
    u27 = core.u27_of(W, thG)
    ub = core.ubar(W)
    out = []
    call = lambda r: top2(r)
    for k in range(NK):
        for f in (0.8, 1.2):
            s = sk.copy()
            s[:, k] = np.clip(s[:, k] * f, 0.01, 0.99)
            r = core.figs(W, s, cm, u27)
            out.append({"input": "surfacing of %s %+d per cent" % (KINDS[k], round(100 * (f - 1))), "answer": call(r),
                        "figures": {m: r[MEM[m]] for m in DESKS}})
    for f in (0.8, 1.2):
        r = core.figs(W, sk, np.clip(cm * f, 0.02, 0.98), u27)
        out.append({"input": "the bench's catch share %+d per cent" % round(100 * (f - 1)), "answer": call(r),
                    "figures": {m: r[MEM[m]] for m in DESKS}})
    for f in (0.8, 1.2):
        r = core.figs(W, sk, cm, ub * (1 + f * (u27 / ub - 1)))
        out.append({"input": "each desk's 2027 keying effect %+d per cent" % round(100 * (f - 1)), "answer": call(r),
                    "figures": {m: r[MEM[m]] for m in DESKS}})
    for f in (0.8, 1.2):
        base = thG.min(2, keepdims=True)
        r = core.figs(W, sk, cm, core.u27_of(W, base + f * (thG - base)))
        out.append({"input": "each desk's strength over the watch %+d per cent" % round(100 * (f - 1)),
                    "answer": call(r), "figures": {m: r[MEM[m]] for m in DESKS}})
    return out


# ---------------------------------------------------------------- the reflex work and the hurried passes
def extras(X):
    W, D = X["W"], X["D"]
    C = core.cells(W)
    nc, nu, U, P, F = C
    cc, cm, cn = core.catch_cells(C), core.catch_mult(C), core.catch_naive(C)
    assert np.allclose(cm, np.array(D["catch"]), atol=1e-12)
    sk = core.s_kind(C)[0]
    n = np.bincount(W["desk"], weights=W["n"], minlength=ND)
    revk = np.stack([np.bincount(W["desk"], weights=W["U"][:, k] + W["P"][:, k], minlength=ND) for k in range(NK)], 1)
    counts = {"batches": int(len(W["n"])), "payments": int(W["n"].sum()), "payments_millions": round(W["n"].sum() / 1e6, 1),
              "rejections": int(W["F"].sum()), "reversals": int((W["U"] + W["P"]).sum()),
              "checked": int(W["nc"].sum()), "hashed_half_pct": round(100 * W["nc"].sum() / W["n"].sum(), 1)}
    fall = ((U * core._rat(nc, nu)[:, :, None] - P).sum((0, 1)))
    ratio = F.sum((0, 1)) / fall
    # the golden's bridge by desk and kind, per 1,000 keyed in 2027: made, stopped by the bench, leaving
    skf = core.s_kind(C)
    u27 = core.u27_of(W, core.curve_joint(W))
    made = 1000 * u27 / skf
    leave = made * (1 - core.Q * (core.W27R @ cm.T))
    for d in range(ND):
        assert abs(leave[d].sum() - D["golden"]["leaving_2027_d%d" % d]) < 1e-9
        assert abs(made[d].sum() - D["golden"]["made_2027_d%d" % d]) < 1e-9
    ub = core.ubar(W)
    return dict(cc=cc, cm=cm, cn=cn, sk=sk, counts=counts, fall_ratio=ratio, revk=1000 * revk / n[:, None],
                pooled_catch=float(1 - (P.sum() / nc.sum()) / (U.sum() / nu.sum())), made_k=made, leave_k=leave,
                catch27=core.W27R @ cm.T, catch_today=np.stack([np.bincount(W["desk"], weights=W["nc"] * cm[k][W["rb"]],
                                                                         minlength=ND) for k in range(NK)], 1)
                / np.bincount(W["desk"], weights=W["nc"], minlength=ND)[:, None],
                made_today=1000 * ub / skf, keying_effect=(u27 / ub))


def reversal_rows(target):
    with open(os.path.join(target, reader.FN["reversals"]), encoding="utf-8") as f:
        return sum(1 for _ in f) - 1


# ---------------------------------------------------------------- figures.json
CELL_KIND = {"slip": "keying slips", "warning": "missed warnings", "judgement": "judgement errors"}
FOUR = [0, 1, 2, 3]          # the pair named (Cross-border, Tax) and the pair with the most reversals today


def figures(X, target):
    D, st = X["D"], X["stated"]
    g = lambda fid: st[fid][0]
    band = lambda fid: [st[fid][1], st[fid][2]]
    gcall = sorted(D["golden_call"])
    lat = D["lattice"]
    rflx = lat["S1+S2"]
    F = {"call": gcall, "call_text": " and ".join(gcall)}
    F["left_2026"], F["left_2026_band"] = g("left_2026"), band("left_2026")
    F["tax_slips_2027_over_2026"], F["tax_slips_2027_over_2026_band"] = (g("tax_slips_2027_over_2026"),
                                                                         band("tax_slips_2027_over_2026"))
    desks, r5, r5b = {}, {}, {}
    for d, m in enumerate(DESKS):
        lv, md = "leaving_2027_d%d" % d, "made_2027_d%d" % d
        desks[m] = {"made": g(md), "made_band": band(md), "leaving": g(lv), "leaving_band": band(lv)}
        r5["%s made" % m], r5b["%s made" % m] = g(md), band(md)
        r5["%s leaving" % m], r5b["%s leaving" % m] = g(lv), band(lv)
    F["desks_2027"], F["r5_desks"], F["r5_bands"] = desks, r5, r5b
    kinds, r7, r7b = {}, {}, {}
    for d in FOUR:
        m = DESKS[d]
        kinds[m] = {}
        for k in KINDS:
            fid = "leaving_%s_d%d" % (k, d)
            if fid in core.UNGRADED:
                continue
            kinds[m][k] = {"value": g(fid), "band": band(fid)}
            r7["%s %s" % (m, CELL_KIND[k])], r7b["%s %s" % (m, CELL_KIND[k])] = g(fid), band(fid)
    # the kinds a desk's record does not fix (core.UNGRADED): reported for the workbook and the Step-by-Step with the
    # rebuilds' range and the reversals each rests on, and graded nowhere
    thin = {}
    for fid in core.UNGRADED:
        u = D["ungraded"][fid]
        d, k = int(fid[-1]), fid.split("_")[1]
        thin.setdefault(DESKS[d], {})[k] = {"value": round(float(u["golden"]), DP),
                                             "rebuilds": [round(float(u["battery"][0]), DP),
                                                          round(float(u["battery"][1]), DP)],
                                             "reversals_unchecked": int(u["reversals_unchecked"])}
    F["by_kind_reported"] = thin
    F["thin_cell_floor"] = int(core.THIN_CELL)
    F["cell_reversals_unchecked"] = {"%s %s" % (DESKS[int(fid[-1])], fid.split("_")[1]): int(v)
                                     for fid, v in D["cell_reversals_unchecked"].items()}
    F["fewest_in_a_graded_cell"] = int(min(v for f_, v in D["cell_reversals_unchecked"].items()
                                           if f_ not in core.UNGRADED))
    F["by_kind_2027"], F["r7_kinds"], F["r7_bands"] = kinds, r7, r7b
    # the second desk of the pair over the third, on the unrounded golden
    v = sorted((D["golden"][MEM[m]] for m in DESKS), reverse=True)
    F["margin_second_over_third"] = round(v[1] - v[2], 2)
    # the reflex work and the counts (Step-by-Step only)
    c = X["counts"]
    F["r1_counts"] = {"batches": c["batches"], "payments (millions)": float(c["payments_millions"]),
                      "rejections": c["rejections"], "reversals": c["reversals"],
                      "hashed half (per cent)": float(c["hashed_half_pct"])}
    F["reversal_rows"] = reversal_rows(target)
    F["reversals_booked_twice"] = F["reversal_rows"] - c["reversals"]
    cm, cc = X["cm"], X["cc"]
    F["r3_catch"] = {"%s, %s" % (CELL_KIND[k], st_): round(float(cm[i, j]), 2) for i, k in enumerate(KINDS)
                     for st_, j in (("first stint", 0), ("fifth stint", 4))}
    F["r3_bands"] = {"%s, %s" % (CELL_KIND[k], st_): [round(min(cm[i, j], cc[i, j]) - 0.02, 2),
                                                       round(max(cm[i, j], cc[i, j]) + 0.02, 2)]
                     for i, k in enumerate(KINDS) for st_, j in (("first stint", 0), ("fifth stint", 4))}
    F["catch_by_stint"] = {k: [round(float(x), 2) for x in cm[i]] for i, k in enumerate(KINDS)}
    F["surfacing_by_kind"] = [round(float(x), 2) for x in X["sk"]]
    F["surfacing_pooled"] = round(float(D["surfacing"]["pooled"]), 2)
    F["rejections_over_fall"] = [round(float(x), 2) for x in X["fall_ratio"]]
    F["pooled_catch"] = round(X["pooled_catch"], 2)
    F["direct_reversals_per_1000"] = {m: round(float(D["direct"][d]), 2) for d, m in enumerate(DESKS)}
    F["hurried"] = {"left_2026": round(float(rflx["left_2026"]), 2),
                    "tax_slips_stamps": round(float(rflx["tax_slips_2027_over_2026"]), 2),
                    "tax_slips_midpoint": round(float(D["one2"]["tax_slips_2027_over_2026"]), 2),
                    "left_2026_one_pooled_share": round(float(D["one1"]["left_2026"]), 2),
                    "leaving": {m: round(float(rflx[MEM[m]]), 2) for m in DESKS},
                    "call": top2(rflx)}
    F["lattice"] = {k: {"call": top2(v), "left_2026": round(float(v["left_2026"]), 2),
                        "tax_slips_2027_over_2026": round(float(v["tax_slips_2027_over_2026"]), 2),
                        "leaving": {m: round(float(v[MEM[m]]), 2) for m in DESKS}} for k, v in lat.items()}
    F["routes_calls"] = {"rigorous": top2(D["rigorous"]), "one pooled share": top2(D["one1"]),
                         "the middle of the window": top2(D["one2"]), "S1 over-corrected": top2(D["over1"]),
                         "S2 over-corrected": top2(D["over2"])}
    F["one_pooled_share"] = {m: round(float(D["one1"][MEM[m]]), 2) for m in DESKS}
    F["midpoint"] = {m: round(float(D["one2"][MEM[m]]), 2) for m in DESKS}
    F["keying_effect"] = {m: round(float(x), 2) for m, x in zip(DESKS, D["keying_effect"]["golden"])}
    F["keying_effect_stamps"] = {m: round(float(x), 2) for m, x in zip(DESKS, D["keying_effect"]["stamps"])}
    fam_lo = {m: round(float(D["family"][m][0]), 2) for m in DESKS}
    fam_hi = {m: round(float(D["family"][m][1]), 2) for m in DESKS}
    F["battery"] = {"variants": len(X["spec"]["members"][DESKS[0]]["family"]), "low": fam_lo, "high": fam_hi,
                    "edge": round(min(D["family"][m][0] for m in gcall) - max(D["family"][m][1] for m in DESKS
                                                                             if m not in gcall), 2)}
    # the five rebuilds admitted at stage 4 (core.py's `admitted`): each one convention moved with the golden's others
    adm = D["admitted"]
    F["admitted"] = {n: {"call": top2(r), "figures": {fid: round(float(r[fid]), 4) for fid in st}}
                     for n, r in adm.items()}
    lo_all = min(min(float(D["family"][m][0]) for m in gcall), min(float(r[MEM[m]]) for r in adm.values() for m in gcall))
    hi_all = max(max(float(D["family"][m][1]) for m in DESKS if m not in gcall),
                 max(float(r[MEM[m]]) for r in adm.values() for m in DESKS if m not in gcall))
    F["rebuilds_edge"] = round(lo_all - hi_all, 2)
    F["text"] = {fid: "%s (%s to %s)" % (fmt(a), fmt(b), fmt(c)) for fid, (a, b, c, _) in st.items()}
    fz = D["falsification"]
    F["falsification"] = {"observed": round(float(fz["truth"]), 2), "golden": round(float(fz["golden"]), 2),
                          "rivals": {k: round(float(v), 2) for k, v in fz["rivals"].items()}}
    F["checked_millions"] = round(c["checked"] / 1e6, 1)
    F["rate_base_payments_keyed"] = 1000          # QS-4 section 3.1: every rate per 1,000 payments keyed at the desk
    return F


# ---------------------------------------------------------------- effort.json
WEIGHTS = {"recommendation": 18, "components": 20, "asks": 53, "instruction": 9}


def families(X):
    D = X["D"]
    fams = sorted(D["dearest"], key=len, reverse=True)
    out = {}
    for name, r in X["prices"].items():
        if ":" not in name:
            continue
        route, rest = name.split(":", 1)
        fam = next(f for f in fams if rest.startswith(f + ", "))
        out.setdefault(fam, []).append((rest[len(fam) + 2:], r))
    return out


def effort(X, F, target):
    D = X["D"]
    gcall = F["call"]
    lat = D["lattice"]
    rf = lat["S1+S2"]
    st = X["stated"]
    sv = lambda r, fid: float(r[fid])
    tab5 = lambda r: {"%s made" % m: sv(r, "made_2027_d%d" % d) for d, m in enumerate(DESKS)} | {
        "%s leaving" % m: sv(r, MEM[m]) for m in DESKS}
    tab7 = lambda r: {"%s %s" % (DESKS[d], CELL_KIND[k]): sv(r, "leaving_%s_d%d" % (k, d)) for d in FOUR for k in KINDS}
    order5 = list(F["r5_desks"])
    order7 = list(F["r7_kinds"])
    revk = X["revk"]
    direct = {MEM[m]: float(D["direct"][d]) for d, m in enumerate(DESKS)}
    quick5 = {"%s made" % m: float(D["direct"][d]) for d, m in enumerate(DESKS)} | {
        "%s leaving" % m: float(D["direct"][d]) for d, m in enumerate(DESKS)}
    quick7 = {"%s %s" % (DESKS[d], CELL_KIND[k]): float(revk[d, i]) for d in FOUR for i, k in enumerate(KINDS)}
    rows = F["reversal_rows"]
    c = F["r1_counts"]
    r1_quick = dict(c, reversals=rows)
    r1_quick["hashed half (per cent)"] = None
    pooled = F["pooled_catch"]
    results = [
        {"id": "R1", "name": "the conformed ledger", "graded_as": "Step-by-Step only", "figure": "r1_counts",
         "depends": [], "independent": "", "golden": c,
         "passes": {"quick": r1_quick, "careful": dict(c), "thorough": dict(c)}},
        {"id": "R2", "name": "what left South", "graded_as": "Component 1", "figure": "left_2026", "depends": ["R1"],
         "independent": "", "golden": F["left_2026"], "band": F["left_2026_band"],
         "precedent": ["L58", "L56", "L53"],
         "passes": {"quick": round(1000.0 * rows / c["payments (millions)"] / 1e6, 4),
                    "careful": float(rf["left_2026"]), "thorough": F["left_2026"]}},
        {"id": "R3", "name": "the bench's catch share", "graded_as": "Step-by-Step only", "figure": "r3_catch",
         "depends": ["R1"], "independent": "", "golden": F["r3_catch"], "bands": F["r3_bands"],
         "passes": {"quick": {k: pooled for k in F["r3_catch"]}, "careful": dict(F["r3_catch"]),
                    "thorough": dict(F["r3_catch"])}},
        {"id": "R4", "name": "Tax's slips in 2027", "graded_as": "Component 2", "figure": "tax_slips_2027_over_2026",
         "depends": ["R1"], "independent": "", "golden": F["tax_slips_2027_over_2026"],
         "band": F["tax_slips_2027_over_2026_band"], "precedent": ["L57", "L56"],
         "passes": {"quick": 1.0, "careful": float(rf["tax_slips_2027_over_2026"]),
                    "thorough": F["tax_slips_2027_over_2026"]}},
        {"id": "R5", "name": "each desk's 2027 figures", "graded_as": "Ask 1", "figure": "r5_desks",
         "depends": ["R2", "R3", "R4"], "independent": "", "golden": F["r5_desks"], "bands": F["r5_bands"],
         "precedent": ["L63", "L11"],
         "passes": {"quick": {k: quick5[k] for k in order5}, "careful": {k: tab5(rf)[k] for k in order5},
                    "thorough": dict(F["r5_desks"])}},
        {"id": "R6", "name": "the two desks", "graded_as": "Recommendation", "figure": "call", "depends": ["R5"],
         "independent": "", "golden": gcall, "precedent": ["L26", "L27"],
         "passes": {"quick": top2(direct | {k: 0.0 for k in ()}), "careful": top2(rf), "thorough": list(gcall)}},
        {"id": "R7", "name": "what leaves by kind", "graded_as": "Ask 2", "figure": "r7_kinds",
         "depends": ["R2", "R4"], "independent": "", "golden": F["r7_kinds"], "bands": F["r7_bands"],
         "precedent": ["L57", "L58"],
         "passes": {"quick": {k: quick7[k] for k in order7}, "careful": {k: tab7(rf)[k] for k in order7},
                    "thorough": dict(F["r7_kinds"])}},
    ]
    names = [(a, b, c_) for a in SV for b in CV for c_ in TV]
    fam = X["spec"]["members"]
    assert len(names) == len(fam[DESKS[0]]["family"]) == 50
    golden_family = [{"name": "%s; catch %s; keying %s" % t, "answer": top2({MEM[m]: fam[m]["family"][i] for m in DESKS})}
                     for i, t in enumerate(names)]
    golden_family += [{"name": "admitted at stage 4: %s" % n, "answer": v["call"]} for n, v in F["admitted"].items()]
    shortcuts = [{"name": n, "answer": X["prices"][n]["call"]} for n in (
        "the reflex route", "S1 lost", "S2 lost", "rigorous", "generous", "calibrated", "hedge", "cutoff",
        "S1 one-fact shortcut", "S2 one-fact shortcut", "S1 over-corrected", "S2 over-corrected")]
    routes = [{"name": "the golden", "answer": list(gcall), "golden": True},
              {"name": "direct (reversals per 1,000 today)", "answer": top2(direct)}] + shortcuts
    factorial = {
        "golden_answer": list(gcall),
        "reflex_route": {"answer": top2(rf)},
        "judgments": [
            {"id": "S1", "kind": "stump", "name": "what leaves is not what is reversed", "precedent": ["L58", "L56"],
             "dropped": {"answer": top2(lat["S1"]), "results_moved": ["R2", "R5", "R6", "R7"]},
             "alone": {"answer": top2(lat["S2"]), "results_rescued": ["R2"]}},
            {"id": "S2", "kind": "stump", "name": "the keying stint is not the stamp", "precedent": ["L57", "L56"],
             "dropped": {"answer": top2(lat["S2"]), "results_moved": ["R4", "R5", "R6", "R7"]},
             "alone": {"answer": top2(lat["S1"]), "results_rescued": ["R4"]}},
            {"id": "J3", "kind": "reflex", "name": "the three files conformed", "precedent": ["R01", "R93"]},
            {"id": "J4", "kind": "reflex", "name": "the hashed half read as an experiment, by kind and release stint",
             "precedent": ["R55", "R67"]},
            {"id": "J5", "kind": "reflex", "name": "the 2027 plans applied", "precedent": ["R25", "R37"]}]}
    forcing = {"kind": "set", "golden_answer": list(gcall), "golden_family": golden_family,
               "shortcuts": [dict(s) for s in shortcuts],
               "perturbations": [{"input": p["input"], "answer": p["answer"],
                                  "figures": {m: round(v, 4) for m, v in p["figures"].items()}} for p in X["perturb"]]}
    fams = families(X)
    rep = {}
    for f_, rows_ in fams.items():
        top = max(rows_, key=lambda t: max(t[1]["house"], t[1]["v4"]))
        rep[f_] = {"settings": len(rows_), "dearest": top[0], "house": round(top[1]["house"], 1),
                   "v4": round(top[1]["v4"], 1), "call": top[1]["call"],
                   "right_at": [s for s, r in rows_ if r["right"]]}
    named = {n: {k: (round(v, 1) if isinstance(v, float) else v) for k, v in X["prices"][n].items() if k != "landed"}
             for n in ("the reflex route", "S1 lost", "S2 lost", "rigorous", "generous", "calibrated", "hedge",
                       "cutoff", "S1 one-fact shortcut", "S2 one-fact shortcut", "S1 over-corrected",
                       "S2 over-corrected")}
    fam_rows = [r for n, r in X["prices"].items() if ":" in n]
    reprice = {"families": len(fams), "settings": sum(len(v) for v in fams.values()), "fam_max": core.FAM_MAX,
               "max_house": round(max(r["house"] for r in fam_rows), 1), "max_v4": round(max(r["v4"] for r in fam_rows), 1),
               "right": sum(1 for r in fam_rows if r["right"]), "by_family": rep, "named": named,
               "on": "the stated golden and bands of the answer blocks (two decimals), corelib's house and v4-ECF rubrics"}
    # the thin rows of the design note's Forcing, re-measured on the cut pack
    fz = D["falsification"]
    err = abs(fz["golden"] - fz["truth"])
    near = min(fz["rivals"], key=lambda k: abs(fz["rivals"][k] - fz["truth"]))
    full, _ = routes_of(X)
    pr = full["generous:a desk's pooled share drawn to the hub's, keying fitted, 0.0"]
    pv = sorted((pr[MEM[m]] for m in DESKS), reverse=True)
    nb = D["bands"]
    lo_pair = min(gcall, key=lambda m: nb[MEM[m]][0])
    hi_out = max((m for m in DESKS if m not in gcall), key=lambda m: nb[MEM[m]][1])
    held3 = D["bands_held"].get("made_2027_d3", {})
    ran3 = D["bands_ran"].get("made_2027_d3", {})
    thin = {"easier route (Tax's direct against Payroll's reflex)": round(float(rf[MEM["Payroll"]]) - direct[MEM[
                "Tax and statutory"]], 2),
            "dearest swept family, house": reprice["max_house"], "dearest swept family, v4-ECF": reprice["max_v4"],
            "dearest swept family, room under 45": round(core.FAM_MAX - max(reprice["max_house"], reprice["max_v4"]), 1),
            "falsification separation (the nearest rival's error over the golden's)": round(
                abs(fz["rivals"][near] - fz["truth"]) / err, 2),
            "falsification, the nearest rival": near,
            "battery's edge (the pair's lowest rebuild over the highest elsewhere)": F["battery"]["edge"],
            "battery's edge with the five rebuilds admitted at stage 4": F["rebuilds_edge"],
            "per-desk pooled read (Cross-border below the second desk)": round(pv[1] - pr[MEM["Cross-border"]], 2),
            "bands at the call line": {"pair's lowest edge": [lo_pair, round(nb[MEM[lo_pair]][0], 4)],
                                       "highest edge outside": [hi_out, round(nb[MEM[hi_out]][1], 4)],
                                       "room": round(nb[MEM[lo_pair]][0] - nb[MEM[hi_out]][1], 2)},
            "Tax and statutory made, held below, run out above": {
                "exact": [round(float(nb["made_2027_d3"][0]), 4), round(float(nb["made_2027_d3"][1]), 4)],
                "held by": {side: [n, round(float(v), 4)] for side, (n, v) in held3.items()},
                "run out to": {side: [n, round(float(v), 4)] for side, (n, v) in ran3.items()},
                "stated": [st["made_2027_d3"][1], st["made_2027_d3"][2]], "golden": st["made_2027_d3"][0]},
            "held edges": {fid: {side: [n, v] for side, (n, v) in sides.items()}
                           for fid, sides in D["bands_held"].items()},
            "stated bands at the held edges": {fid: [st[fid][1], st[fid][2]] for fid in D["bands_held"]},
            "edges run out to a rebuild admitted at stage 4": {
                fid: {side: {"rebuild": n, "its figure": round(float(v), 4),
                             "edge": [round(float(D["bands_before_run_out"][fid][0 if side == "below" else 1]), 4),
                                      round(float(nb[fid][0 if side == "below" else 1]), 4)],
                             "stated": st[fid][1] if side == "below" else st[fid][2]}
                      for side, (n, v) in sides.items()} for fid, sides in D["bands_ran"].items() if fid in st}}
    return {"results": results, "hints": [{"sentence": "most wrong payments that leave are never reversed, and how many "
                                                       "depends on the kind of error", "rescues": ["R2"]}],
            "routes": routes, "weights": WEIGHTS, "factorial": factorial, "forcing": forcing, "reprice": reprice,
            "thin_rows": thin}


def finish(X, target):
    """The stated bands, every route priced on them, the perturbations; then figures.json and effort.json."""
    X["stated"] = stated_bands(X)
    X["prices"] = price_on(X, X["stated"])
    X["perturb"] = perturb(X)
    F = figures(X, target)
    E = effort(X, F, target)
    return F, E
