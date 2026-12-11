"""Every figure the answer blocks and the goldens state, computed from target/ through reader.py and core.py's own
estimators, written to generator/figures.json, with effort.json from the same objects.

core.py's own flow (core, decide, build_spec, corelib.run) is run on the world read back from the cut pack: its world
builders swapped for the reader, the budget's filed margins in place of the placement, and the farmland pair read
from 2012, where the provincial series turns quarterly. The world's truth (the 2026 snapshot's class split, the true
market values) is laid on the pack for the members' truth only; no estimator reads it.

    python3 task34/generator/results.py [target]
"""
import contextlib
import io
import json
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import core as C  # noqa: E402
import corelib  # noqa: E402
import reader as RD  # noqa: E402
import world as WD  # noqa: E402

TASK = os.path.dirname(HERE)
TARGET = os.path.join(TASK, "target")
FARM_FROM = 2012
CRE_KINDS = ("office", "retail", "industrial")
NAME = WD.BOOK_NAME
ORDER = WD.ORDER
HURRIED = {"S1": "inv", "S2": "gap", "S3": "vasicek"}      # the strongest careful run's move on each step


def pct(x, k=2):
    return round(100.0 * float(x), k)


def s(x, k=2):
    return ("%%.%df" % k) % x


def band(g, fam, floor=0.03):
    vals = list(fam) + [g]
    return [min(min(vals), g - floor * abs(g)), max(max(vals), g + floor * abs(g))]


def pack_world(target):
    """The cut pack in core.py's structures, the world's truth laid on for the members' truth only."""
    TWc, Vc, _, _ = WD.world()
    TWp = RD.panel(target)
    TW = {}
    for b in C.BOOKS:
        if b in C.PANEL:
            rows = [dict(r) for r in TWp[b]]
            w, last = TWc[b][-1], rows[-1]
            assert (w["cd"] + w["cn"] == last["cd"] + last["cn"]).all(), b
            rows[-1] = {"year": last["year"], "n": last["n"], "nd": w["nd"], "cd": w["cd"], "cn": w["cn"]}
            TW[b] = rows
        else:
            TW[b] = TWc[b]                       # no panel for the risk-rated books; core.py never uses their rows
    V = {k: dict(v) for k, v in RD.indices(target).items()}
    for k in V:
        V[k]["true"] = Vc[k]["true"]
    return {"TW": TW, "V": V, "L": RD.tape(target), "R": RD.record(target)}


@contextlib.contextmanager
def on_pack(Wp, margin):
    names = ("world_record", "world_triggers", "world_values", "world_collateral", "place_margins", "s2_a_pair")
    saved = {k: getattr(C, k) for k in names}
    pair = saved["s2_a_pair"]

    def pair_on_pack(V, kinds, form="levels", start=2006):
        if tuple(kinds) == ("farm",):
            start = max(start, FARM_FROM)
        return pair(V, kinds, form, start)
    C.world_record = lambda rng: Wp["R"]
    C.world_triggers = lambda rng, R: Wp["TW"]
    C.world_values = lambda rng: Wp["V"]
    C.world_collateral = lambda rng, V: Wp["L"]
    C.place_margins = lambda pd27, lgd, u, target: dict(margin)
    C.s2_a_pair = pair_on_pack
    try:
        yield
    finally:
        for k, v in saved.items():
            setattr(C, k, v)


def core_on_pack(target):
    Wp = pack_world(target)
    reg = RD.register(target)
    buf = io.StringIO()
    with on_pack(Wp, reg["margin"]):
        Cc = C.core()
        D = C.decide(Cc)
        spec = C.build_spec(Cc, D)
        with contextlib.redirect_stdout(buf):
            C.report(Cc, D, spec)
            print()
            code = corelib.run(spec)
        R_of = route_fn(Cc, reg)
    out = buf.getvalue()
    prices = {}
    for m in re.finditer(r"^\| ([^|]+?) \| (right|wrong) \| (\d+) \|$", out, re.M):
        prices[m.group(1)] = int(m.group(3))
    return Wp, reg, Cc, D, spec, code, out, prices, R_of


def route_fn(Cc, reg):
    """Each book's return on any choice per step, with the filed margins (core.py's decide, written out)."""
    s1, sev, s3 = Cc["s1"], Cc["sev"], Cc["s3"]

    def pd27(b, ch):
        if b not in C.PANEL:
            return reg["pd27"][b]
        return s1[b]["family"][ch] if isinstance(ch, int) else (ch[b] if isinstance(ch, dict) else s1[b][ch])

    def lgd(b, ch):
        if b not in ("CRE", "AGR"):
            return reg["lgd"][b]
        if isinstance(ch, int):
            return sev["family"][ch][b]
        if isinstance(ch, tuple):
            return Cc["sev_cut"][ch[1]][b]
        return ch[b] if isinstance(ch, dict) else sev[ch][b]

    def rho(b, ch):
        if isinstance(ch, int):
            return s3[b]["family"][ch]
        if isinstance(ch, tuple):
            return s3[b]["cut"][ch[1]]
        return ch[b] if isinstance(ch, dict) else s3[b][ch]

    def R_of(c1, c2, c3):
        return {b: C.raroc(reg["margin"][b], pd27(b, c1), lgd(b, c2), C.u_of(s3[b]["pd"], rho(b, c3))) for b in C.BOOKS}
    R_of.pd27, R_of.lgd, R_of.rho = pd27, lgd, rho
    return R_of


def top(m):
    return max(m, key=lambda b: m[b])


def call(m):
    return [NAME[top(m)]]


def placebo(TW):
    """The selection threshold tried where nothing moved: each December snapshot 2016-2025 in turn taken as the year
    under test, the other nine years as the history; how many years each threshold frees a trigger in, and the largest
    single-trigger gain any such year shows."""
    out = {}
    for b in C.PANEL:
        hist = TW[b][:-1]
        res = {"years": len(hist), "five per cent": 0, "criterion": 0, "largest gain": 0.0, "largest second gain": 0.0}
        for r in hist:
            ys = [x["year"] for x in hist if x["year"] != r["year"]]
            rows_y = [x for x in hist if x["year"] != r["year"]] + [r]
            res["five per cent"] += bool(C.s1_freed(rows_y, ys, "lr5"))
            res["criterion"] += bool(C.s1_freed(rows_y, ys, "bic"))
            _, l0 = C.s1_em_free(rows_y, years=ys)
            g1 = [2 * (C.s1_em_free(rows_y, free=(j,), years=ys)[1] - l0) for j in range(4)]
            res["largest gain"] = max([res["largest gain"]] + g1)
            j1 = int(np.argmax(g1))
            l1 = C.s1_em_free(rows_y, free=(j1,), years=ys)[1]
            res["largest second gain"] = max([res["largest second gain"]] +
                                             [2 * (C.s1_em_free(rows_y, free=(j1, j), years=ys)[1] - l1)
                                              for j in range(4) if j != j1])
        out[b] = res
    return out


WINDOWS = {"2016-2025": range(2016, 2026), "2016-2024": range(2016, 2025), "2018-2025": range(2018, 2026),
           "2019-2025": range(2019, 2026), "2020-2025": range(2020, 2026), "2021-2025": range(2021, 2026)}


def s1_more(TW):
    """The golden's freed triggers plus the next one a looser threshold frees (the 5 per cent test's set on the full
    history; a threshold calibrated per book on the history years frees the same trigger on the vehicle book): each
    book's 2027 share across the history windows, and the second gains after the golden's triggers."""
    out = {}
    for b in C.PANEL:
        rows = TW[b]
        gold, more = C.s1_freed(rows), C.s1_freed(rows, crit="lr5")
        _, l1 = C.s1_em_free(rows, free=gold)
        out[b] = {"gold": gold, "free": more,
                  "by window": {w: C.s1_em_free(rows, free=more, years=ys)[0] for w, ys in WINDOWS.items()},
                  "second gains": {j: 2 * (C.s1_em_free(rows, free=gold + (j,))[1] - l1) for j in range(4)
                                   if j not in gold}}
    return out


def share_pair(V, kinds, form="levels", start=2006):
    if tuple(kinds) == ("farm",):
        start = max(start, FARM_FROM)
    return C.s2_a_pair(V, kinds, form, start)


def share_with_intercept(V, kinds, start):
    """The smoothing share fitted on the national pairs with a common intercept: dv = c + a (x - v_lag)."""
    X, Y = [], []
    for k in kinds:
        v, x = V["nat_" + k]["appr"], V["nat_" + k]["txn"]
        i0 = C.qidx(start)
        v, x = v[i0:], x[i0:]
        Y.append(v[1:] - v[:-1])
        X.append(x[1:] - v[:-1])
    X, Y = np.concatenate(X), np.concatenate(Y)
    return float(np.linalg.lstsq(np.column_stack([np.ones_like(X), X]), Y, rcond=None)[0][1])


def share_forms(V):
    """Each smoothing share a careful analyst could fit on the national pairs, as a share for each property kind."""
    cre = ("office", "retail", "industrial")

    def both(ac, af):
        return lambda k: af if k == "farm" else ac
    forms = {"golden": both(share_pair(V, cre), share_pair(V, ("farm",))),
             "averaged transaction index": both(share_pair(V, cre, "smooth2"), share_pair(V, ("farm",), "smooth2"))}
    for y in (2010, 2014, 2018):
        forms["from %d" % y] = both(share_pair(V, cre, start=y), share_pair(V, ("farm",), start=y))
    own = {k: share_pair(V, (k,)) for k in cre + ("farm",)}
    forms["each sector's own"] = lambda k: own[k]
    forms["with an intercept"] = both(share_with_intercept(V, cre, 2006), share_with_intercept(V, ("farm",), FARM_FROM))
    return forms


def appraisal_basis(V, L, a_of):
    """Each appraisal read on the appraisal-based index at its date: its value times the market level at 2026Q4 over
    the appraisal-based level at its quarter (the golden reads an appraisal as the market level at its quarter)."""
    T = C.NQ - 1
    out = {}
    for b in ("CRE", "AGR"):
        d = L[b]
        m = {k: C.desmooth(V["loc_" + k]["appr"], a_of(k)) for k in set(str(x) for x in d["kind"])}
        mv = np.array([d["A"][i] * math.exp(m[str(d["kind"][i])][T] - V["loc_" + str(d["kind"][i])]["appr"][d["s"][i]])
                       for i in range(len(d["A"]))])
        short = np.maximum(0.0, d["B"] - (1 - C.SALE[b]) * mv)
        out[b] = float(short.sum() / d["B"].sum()) + C.WORKOUT
    return out


def ar1_pooled(V, kinds, years_from=2006):
    """The textbook reverse filter's share from one autocorrelation pooled over the kinds' appraisal returns."""
    num = den = 0.0
    for k in kinds:
        r = np.diff(V["loc_" + k]["appr"])[C.qidx(years_from):]
        r = r - r.mean()
        num += float((r[1:] * r[:-1]).sum())
        den += float((r * r).sum())
    return 1.0 - num / den


def pooling_test(V, start):
    """One smoothing share for the four national pairs from start against a commercial share and a farmland share:
    the shares and the F statistic on one and n - 2 degrees of freedom."""
    def stack(kinds):
        X, Y = [], []
        for k in kinds:
            v, x = V["nat_" + k]["appr"], V["nat_" + k]["txn"]
            i0 = C.qidx(start)
            v, x = v[i0:], x[i0:]
            Y.append(v[1:] - v[:-1])
            X.append(x[1:] - v[:-1])
        return np.concatenate(X), np.concatenate(Y)
    Xc, Yc = stack(("office", "retail", "industrial"))
    Xf, Yf = stack(("farm",))
    X, Y = np.concatenate([Xc, Xf]), np.concatenate([Yc, Yf])
    a0 = float((X * Y).sum() / (X * X).sum())
    ac, af = float((Xc * Yc).sum() / (Xc * Xc).sum()), float((Xf * Yf).sum() / (Xf * Xf).sum())
    ssr0 = float(((Y - a0 * X) ** 2).sum())
    ssr1 = float(((Yc - ac * Xc) ** 2).sum() + ((Yf - af * Xf) ** 2).sum())
    n = len(Y)
    return {"a": a0, "commercial": ac, "farmland": af, "F": (ssr0 - ssr1) / (ssr1 / (n - 2)), "df": n - 2}


def compute(target=TARGET):
    Wp, reg, Cc, D, spec, code, out, prices, R_of = core_on_pack(target)
    s1, sev, s3, off, a = Cc["s1"], Cc["sev"], Cc["s3"], Cc["office"], Cc["a"]
    R = Wp["R"]
    o = {"code": code, "report": out, "prices": prices, "spec": spec}
    gold = R_of("golden", "golden", "golden")
    o["returns"] = gold
    o["call"] = top(gold)
    o["inputs"] = {b: {"pd27": R_of.pd27(b, "golden"), "lgd": R_of.lgd(b, "golden"), "pd_lr": s3[b]["pd"],
                       "rho": s3[b]["golden"], "u": C.u_of(s3[b]["pd"], s3[b]["golden"]),
                       "margin": reg["margin"][b]} for b in C.BOOKS}
    for b in C.BOOKS:
        i = o["inputs"][b]
        i["capital"] = i["lgd"] * i["u"]
        i["el"] = i["pd27"] * i["lgd"]
    # the figures, their families and bands
    fams = {"F1": s1["PER"]["family"], "F2": s1["VEH"]["family"], "F3": [f["CRE"] for f in sev["family"]],
            "F4": off["family"], "F5": s3["AGR"]["family"], "F6": s3["CRE"]["family"]}
    golds = {"F1": s1["PER"]["golden"], "F2": s1["VEH"]["golden"], "F3": sev["golden"]["CRE"], "F4": off["golden"],
             "F5": s3["AGR"]["golden"], "F6": s3["CRE"]["golden"]}
    # rivals the determinism judge admitted (architecture 3, pass 1): the payment-deferral trigger freed after the
    # golden's (Personal inside F1's band; Vehicle and equipment accepted as a second interval beside F2's), and each
    # appraisal read on the appraisal-based index at its date (inside F3's band), each across its own forms
    o["s1_more"] = s1_more(Wp["TW"])
    forms = share_forms(Wp["V"])
    appr = {k: appraisal_basis(Wp["V"], Wp["L"], f) for k, f in forms.items()}
    o["s2_appr"] = {k: v["CRE"] for k, v in appr.items()}
    o["s2_appr_agr"] = appr["golden"]["AGR"]
    # the market basis at the shares fitted with an intercept (a form the judge ran; the golden fits through zero)
    ic = forms["with an intercept"]
    ic_sev = C.s2_routes(Wp["V"], Wp["L"], ic("office"), ic("farm"), "desmooth")
    o["s2_intercept"] = {"commercial share": ic("office"), "farmland share": ic("farm"), "sev": ic_sev,
                         "office": C.office_change(Wp["V"], ic("office"), "desmooth")}
    admitted = {"F1": list(o["s1_more"]["PER"]["by window"].values()),
                "F3": list(o["s2_appr"].values()) + [ic_sev["CRE"]], "F4": [o["s2_intercept"]["office"]]}
    o["fig"] = {k: {"golden": golds[k], "family": list(fams[k]), "admitted": admitted.get(k, []),
                    "band": band(golds[k], list(fams[k]) + admitted.get(k, []))} for k in golds}
    veh_more = list(o["s1_more"]["VEH"]["by window"].values())
    o["fig"]["F2"]["also"] = band(o["s1_more"]["VEH"]["by window"]["2016-2025"], veh_more)
    # every combination of the valid routes, one convention per step applied to every book (Growth Framework 4.10):
    # each consumer form (the family and the deferral-freed windows) by each collateral form (the family, the
    # appraisal basis at each share, the market basis with an intercept) by each correlation form
    s1_forms = list(range(len(s1["PER"]["family"]))) + [{b: o["s1_more"][b]["by window"][w] for b in C.PANEL}
                                                        for w in WINDOWS]
    s2_forms = list(range(len(sev["family"]))) + [appr[k] for k in appr] + [ic_sev]
    s3_forms = list(range(min(len(s3[b]["family"]) for b in C.BOOKS)))
    n1 = ["consumer family %d" % i for i in range(len(s1["PER"]["family"]))] + ["deferral freed as well, %s" % w
                                                                                 for w in WINDOWS]
    n2 = ["collateral family %d" % i for i in range(len(sev["family"]))] + ["appraisal basis, %s" % k for k in appr] + \
        ["market basis with an intercept"]
    grid = []
    for i1, c1 in enumerate(s1_forms):
        for i2, c2 in enumerate(s2_forms):
            for c3 in s3_forms:
                m = R_of(c1, c2, c3)
                grid.append((top(m), m[top(m)] - max(m[b] for b in C.BOOKS if b != top(m)),
                             (n1[i1], n2[i2], "correlation family %d" % c3)))
    near = min((g for g in grid if g[0] == "AGR"), key=lambda g: g[1])
    o["grid"] = {"size": len(grid), "calls": sorted(set(g[0] for g in grid)),
                 "nearest": near[1] if all(g[0] == "AGR" for g in grid) else None, "nearest at": list(near[2]),
                 "forms": [len(s1_forms), len(s2_forms), len(s3_forms)]}
    # every wrong route on each figure (the Alternative paths box, the effort passes, the bar block)
    wrong = {
        "F1": {"label shift, every class rate held": s1["PER"]["inv"], "history logit": s1["PER"]["logit"],
               "history logit with interactions": s1["PER"]["logit_int"],
               "proportional scaling": s1["PER"]["scale"], "logit with the snapshot share": s1["PER"]["share"],
               "logit recalibrated": s1["PER"]["calibrated"], "the 2026 realized rate carried": s1["PER"]["own2026"],
               "two or more triggers": s1["PER"]["cut2"]},
        "F2": {"label shift, every class rate held": s1["VEH"]["inv"], "history logit": s1["VEH"]["logit"],
               "history logit with interactions": s1["VEH"]["logit_int"],
               "proportional scaling": s1["VEH"]["scale"], "logit with the snapshot share": s1["VEH"]["share"],
               "logit recalibrated": s1["VEH"]["calibrated"], "the 2026 realized rate carried": s1["VEH"]["own2026"],
               "two or more triggers": s1["VEH"]["cut2"]},
        "F3": {"booked appraisal index": sev["face"]["CRE"], "national gap carried": sev["gap"]["CRE"],
               "national gap, four-quarter mean": sev["gap4"]["CRE"], "literature constant": sev["lit"]["CRE"],
               "textbook reverse filter": sev["ar1"]["CRE"], "national transaction index": sev["national"]["CRE"],
               "appraisals from 2023 at face": Cc["sev_cut"][2023]["CRE"]},
        "F4": {"booked appraisal index": off["face"], "national gap carried": off["gap"],
               "national gap, four-quarter mean": off["gap4"], "literature constant": off["lit"],
               "textbook reverse filter": off["ar1"], "national transaction index": off["national"]},
        "F5": {"Vasicek fit to the rates": s3["AGR"]["vasicek"], "raw dispersion": s3["AGR"]["raw"],
               "raw dispersion, loan-weighted": s3["AGR"]["raw_w"], "default correlation": s3["AGR"]["defcorr"],
               "Vasicek with its bootstrap": s3["AGR"]["generous"], "years with 200 loans or more": s3["AGR"]["cut"][200]},
        "F6": {"Vasicek fit to the rates": s3["CRE"]["vasicek"], "raw dispersion": s3["CRE"]["raw"],
               "raw dispersion, loan-weighted": s3["CRE"]["raw_w"], "default correlation": s3["CRE"]["defcorr"],
               "Vasicek with its bootstrap": s3["CRE"]["generous"], "years with 200 loans or more": s3["CRE"]["cut"][200]},
    }
    a_pool = ar1_pooled(Wp["V"], ("office", "retail", "industrial"))
    o["a_ar1_pool"] = a_pool
    wrong["F3"]["textbook reverse filter, pooled"] = C.s2_routes(Wp["V"], Wp["L"], a_pool, a["farm_ar1"], "desmooth")["CRE"]
    wrong["F4"]["textbook reverse filter, pooled"] = C.office_change(Wp["V"], a_pool, "desmooth")
    o["wrong"] = wrong
    pt = pooling_test(Wp["V"], FARM_FROM)
    sev4 = C.s2_routes(Wp["V"], Wp["L"], pt["a"], pt["a"], "desmooth")
    o["pool4"] = dict(pt, sev=sev4, returns=R_of("golden", {"CRE": sev4["CRE"], "AGR": sev4["AGR"]}, "golden"))
    wrong["F3"]["farmland pooled with the commercial pairs"] = sev4["CRE"]
    yld, tr = RD.budget_yield(target), RD.tape_rates(target)
    m_tape = {b: reg["margin"][b] + tr[b] - yld[b] for b in ("CRE", "AGR")}
    In = o["inputs"]

    def with_margins(mm):
        return {b: C.raroc(mm.get(b, In[b]["margin"]), In[b]["pd27"], In[b]["lgd"], In[b]["u"]) for b in C.BOOKS}
    o["tape_margin"] = {"yield": {b: yld[b] for b in ("CRE", "AGR")}, "tape": tr, "margin": m_tape,
                        "CRE alone": with_margins({"CRE": m_tape["CRE"]}), "both": with_margins(m_tape)}
    o["vb_default"] = {b: s3[b]["vb_default"] for b in ("AGR", "CRE")}
    o["a"] = a
    o["s1_freed"] = {b: [C.TRIG[j] for j in C.s1_freed(Wp["TW"][b])] for b in C.PANEL}
    o["s1_lr"] = {b: s1[b]["lr"] for b in C.PANEL}
    o["s1_oot"] = {b: s1[b]["oot"] for b in C.PANEL}
    o["s1_crit"] = {b: 2 * math.log(float((Wp["TW"][b][-1]["cd"] + Wp["TW"][b][-1]["cn"]).sum())) for b in C.PANEL}
    o["s1_step5"] = {b: s1[b]["stepwise5"] for b in C.PANEL}
    o["s1_step5_freed"] = {b: [C.TRIG[j] for j in C.s1_freed(Wp["TW"][b], crit="lr5")] for b in C.PANEL}
    o["placebo"] = placebo(Wp["TW"])
    o["lr_pd"] = {b: s3[b]["pd"] for b in C.BOOKS}
    o["lr_mean_annual"] = {b: float(np.mean(R[b]["d"] / R[b]["n"])) for b in C.BOOKS}
    # the decision on every route
    o["lattice"] = {}
    for k in ("S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "S1+S2+S3"):
        ss = k.split("+")
        o["lattice"][k] = R_of(*[HURRIED[x] if x in ss else "golden" for x in ("S1", "S2", "S3")])
    o["fixed_alone"] = {x: R_of(*["golden" if y == x else HURRIED[y] for y in ("S1", "S2", "S3")])
                        for x in ("S1", "S2", "S3")}
    # each named shortcut taken alone, the other two steps golden (the blocks' tempting routes)
    o["alone"] = {"S1 history logit": R_of("logit", "golden", "golden"),
                  "S1 label shift held": R_of("inv", "golden", "golden"),
                  "S1 2026 realized rate carried": R_of("own2026", "golden", "golden"),
                  "S2 booked appraisal index": R_of("golden", "face", "golden"),
                  "S2 national gap carried": R_of("golden", "gap", "golden"),
                  "S2 textbook reverse filter": R_of("golden", "ar1", "golden"),
                  "S3 Vasicek fit to the rates": R_of("golden", "golden", "vasicek"),
                  "S3 raw dispersion": R_of("golden", "golden", "raw")}
    o["core_lattice"] = D["lattice"]
    o["run"] = D["run"]
    o["rigorous"] = D["rigorous"]
    o["direct"] = D["direct"]
    o["over"] = D["over"]
    o["family"] = D["family"]
    o["careful"] = o["lattice"]["S1+S2+S3"]
    o["quick"] = R_of("own2026", "face", "raw")
    # each fitted input at its band's edges, the others golden
    pert = []
    for k, b, step in (("F1", "PER", 1), ("F2", "VEH", 1), ("F3", "CRE", 2), ("F5", "AGR", 3), ("F6", "CRE", 3)):
        for edge, x in zip(("low", "high"), o["fig"][k]["band"]):
            if step == 1:
                m = R_of({**{bb: s1[bb]["golden"] for bb in C.PANEL}, b: x}, "golden", "golden")
            elif step == 2:
                m = R_of("golden", {"CRE": x, "AGR": sev["golden"]["AGR"]}, "golden")
            else:
                m = R_of("golden", "golden", {**{bb: s3[bb]["golden"] for bb in C.BOOKS}, b: x})
            pert.append({"input": "%s at its band's %s edge (%s per cent)" % (k, edge, s(100 * x)), "answer": call(m),
                         "returns": m})
    for edge, x in zip(("low", "high"), o["fig"]["F2"]["also"]):
        m = R_of({**{bb: s1[bb]["golden"] for bb in C.PANEL}, "VEH": x}, "golden", "golden")
        pert.append({"input": "F2 at its accepted interval's %s edge (%s per cent)" % (edge, s(100 * x)),
                     "answer": call(m), "returns": m})
    o["perturbations"] = pert
    # one sentence each: the hint's literal execution
    o["hint_drop"] = {b: s1[b]["drop"] for b in C.PANEL}
    o["hint_logit_drop"] = {b: C.s1_apply(Wp["TW"][b], C.s1_logit(Wp["TW"][b], drop=(0,))) for b in C.PANEL}
    o["hint_consensus"] = {b: s1[b]["consensus"] for b in C.PANEL}
    o["hint_net"] = {b: C.mom_rho(Wp["R"][b]["n"], Wp["R"][b]["d"], net=True, weighted=True) for b in ("AGR", "CRE")}
    o["hint_net_unw"] = {b: s3[b]["net_unw"] for b in ("AGR", "CRE")}
    o["counts"] = {
        "panel_rows": None, "panel_2026": {b: Wp["TW"][b][-1]["n"] for b in C.PANEL},
        "tape": {b: len(Wp["L"][b]["A"]) for b in ("CRE", "AGR")},
        "record_years": len(C.YEARS),
        "loan_years": {b: int(R[b]["n"].sum()) for b in C.BOOKS}, "defaults": {b: int(R[b]["d"].sum()) for b in C.BOOKS},
        "agr_zero_years": int((R["AGR"]["d"] == 0).sum()), "cre_zero_years": int((R["CRE"]["d"] == 0).sum()),
    }
    o["balances"] = reg["balances"]
    o["fv"] = C.falsify_values(Cc)
    return o


def figures(o):
    I = o["inputs"]
    g = {k: v["golden"] for k, v in o["fig"].items()}
    bd = {k: v["band"] for k, v in o["fig"].items()}
    F = {
        "call": NAME[o["call"]], "call code": o["call"],
        "F1": s(100 * g["F1"]), "F2": s(100 * g["F2"]), "F3": s(100 * g["F3"]), "F4": s(100 * g["F4"], 1),
        "F5": s(100 * g["F5"]), "F6": s(100 * g["F6"]),
        "bands": {k: [s(100 * bd[k][0], 1 if k == "F4" else 2), s(100 * bd[k][1], 1 if k == "F4" else 2)] for k in bd},
        "bands also": {"F2": {"band": [s(100 * o["fig"]["F2"]["also"][0]), s(100 * o["fig"]["F2"]["also"][1])],
                              "where": "the payment-deferral trigger's class rates are freed as well"}},
        "returns": {NAME[b]: s(o["returns"][b], 3) for b in ORDER},
        "inputs": {NAME[b]: {"2027 default rate pct": s(100 * I[b]["pd27"]), "loss given default pct": s(100 * I[b]["lgd"]),
                             "long-run default rate pct": s(100 * I[b]["pd_lr"]), "asset correlation pct": s(100 * I[b]["rho"]),
                             "credit capital per dollar pct": s(100 * I[b]["capital"], 3),
                             "expected loss per dollar pct": s(100 * I[b]["el"], 3),
                             "net margin pct": s(100 * I[b]["margin"], 4), "return": s(o["returns"][b], 3)}
                   for b in ORDER},
        "agr severity": s(100 * I["AGR"]["lgd"]),
        "smoothing a": {"commercial": s(o["a"]["cre"], 3), "farmland": s(o["a"]["farm"], 3),
                        "commercial textbook": s(o["a"]["cre_ar1"], 3), "farmland textbook": s(o["a"]["farm_ar1"], 3),
                        "commercial textbook pooled": s(o["a_ar1_pool"], 3),
                        "four pairs pooled from 2012": s(o["pool4"]["a"], 3),
                        "commercial from 2012": s(o["pool4"]["commercial"], 3)},
        "farmland pooled": {"commercial loss pct": s(100 * o["pool4"]["sev"]["CRE"]),
                            "agricultural loss pct": s(100 * o["pool4"]["sev"]["AGR"]), "F": s(o["pool4"]["F"], 1),
                            "df": [1, o["pool4"]["df"]], "returns": {NAME[b]: s(v, 3) for b, v in o["pool4"]["returns"].items()},
                            "call": NAME[top(o["pool4"]["returns"])]},
        "tape margins": {"tape rate pct": {NAME[b]: s(100 * o["tape_margin"]["tape"][b]) for b in ("CRE", "AGR")},
                         "gross yield pct": {NAME[b]: s(100 * o["tape_margin"]["yield"][b]) for b in ("CRE", "AGR")},
                         "margin pct": {NAME[b]: s(100 * o["tape_margin"]["margin"][b], 3) for b in ("CRE", "AGR")},
                         "commercial alone": {"returns": {NAME[b]: s(v, 3) for b, v in o["tape_margin"]["CRE alone"].items()},
                                              "call": NAME[top(o["tape_margin"]["CRE alone"])]},
                         "both": {"returns": {NAME[b]: s(v, 3) for b, v in o["tape_margin"]["both"].items()},
                                  "call": NAME[top(o["tape_margin"]["both"])]}},
        "selection more": {b: {"freed": [C.TRIG[j] for j in v["free"]], "figure": s(100 * v["by window"]["2016-2025"]),
                               "range": [s(100 * min(v["by window"].values())), s(100 * max(v["by window"].values()))],
                               "second gains": {C.TRIG[j]: s(g, 2) for j, g in v["second gains"].items()}}
                           for b, v in o["s1_more"].items()},
        "smoothing with an intercept": {"commercial share": s(o["s2_intercept"]["commercial share"], 3),
                                        "farmland share": s(o["s2_intercept"]["farmland share"], 3),
                                        "commercial loss pct": s(100 * o["s2_intercept"]["sev"]["CRE"]),
                                        "agricultural loss pct": s(100 * o["s2_intercept"]["sev"]["AGR"]),
                                        "office move pct": s(100 * o["s2_intercept"]["office"], 1)},
        "appraisal basis": {"figure": s(100 * o["s2_appr"]["golden"]), "agricultural": s(100 * o["s2_appr_agr"]),
                            "range": [s(100 * min(o["s2_appr"].values())), s(100 * max(o["s2_appr"].values()))],
                            "forms": {k: s(100 * v) for k, v in o["s2_appr"].items()}},
        "freed triggers": o["s1_freed"],
        "criterion": {b: s(v, 2) for b, v in o["s1_crit"].items()},
        "criterion at 5 per cent, two rates": s(-2 * math.log(0.05), 2),
        "s3 family forms": list(C.S3_FORMS),
        "filed costs pct": {"commercial sale": s(100 * C.SALE["CRE"], 0), "agricultural sale": s(100 * C.SALE["AGR"], 0),
                            "value kept on a commercial sale": s(100 * (1 - C.SALE["CRE"]), 0),
                            "workout": s(100 * C.WORKOUT, 0)},
        "selection at 5 per cent": {b: {"figure": s(100 * o["s1_step5"][b]), "freed": o["s1_step5_freed"][b]}
                                    for b in C.PANEL},
        "selection placebo": {b: {"years": v["years"], "five per cent": v["five per cent"],
                                  "criterion": v["criterion"], "largest gain": s(v["largest gain"], 1),
                                  "largest second gain": s(v["largest second gain"], 2)}
                              for b, v in o["placebo"].items()},
        "likelihood ratios": {b: [s(x, 1) for x in o["s1_lr"][b]] for b in C.PANEL},
        "out of time 2025": {b: [s(o["s1_oot"][b][0], 1), o["s1_oot"][b][1]] for b in C.PANEL},
        "long-run mean of annual rates pct": {NAME[b]: s(100 * o["lr_mean_annual"][b]) for b in ORDER},
        "routes": {k: {name: s(100 * v, 1 if k == "F4" else 2) for name, v in d.items()} for k, d in o["wrong"].items()},
        "family range": {k: [s(100 * min(v["family"]), 1 if k == "F4" else 2),
                             s(100 * max(v["family"]), 1 if k == "F4" else 2)] for k, v in o["fig"].items()},
        "variational default prior pct": {b: s(100 * v) for b, v in o["vb_default"].items()},
        "route calls": {}, "route returns": {},
        "hint routes": {"moved trigger left out": {b: s(100 * v) for b, v in o["hint_drop"].items()},
                        "history logit without it": {b: s(100 * v) for b, v in o["hint_logit_drop"].items()},
                        "single-trigger consensus": {b: s(100 * v) for b, v in o["hint_consensus"].items()},
                        "moments net of binomial noise": {b: s(100 * v) for b, v in o["hint_net"].items()},
                        "moments net of binomial noise, unweighted": {b: s(100 * v)
                                                                      for b, v in o["hint_net_unw"].items()}},
        "counts": o["counts"],
        "balances": {NAME[b]: [v[0], "%.2f" % v[1]] for b, v in o["balances"].items()},
        "core prices": o["prices"],
        "falsification": {"s2 rmse": {k: s(v, 4) for k, v in [("golden", o["fv"]["s2"]["golden"])] +
                                      list(o["fv"]["s2"]["rivals"].items())},
                          "s3 zero years": {k: s(v, 1) for k, v in [("observed", o["fv"]["s3"]["truth"]),
                                                                     ("golden", o["fv"]["s3"]["golden"])] +
                                            list(o["fv"]["s3"]["rivals"].items())},
                          "s3 zero years by book": {
                              b: {k: s(v, 2) for k, v in [("observed", o["fv"]["s3_" + b]["truth"]),
                                                          ("golden", o["fv"]["s3_" + b]["golden"])] +
                                  list(o["fv"]["s3_" + b]["rivals"].items())} for b in ("AGR", "CRE")},
                          "s3 spread": {
                              b: {w: {"mean loans": s(v[0], 0), "spread pct": s(100 * v[1], 2),
                                      "counting alone pct": s(100 * v[2], 2)}
                                  for w, v in zip(("1990-2007", "2008-2026"), o["fv"]["s3_" + b]["spread"])}
                              for b in ("AGR", "CRE")}},
    }
    named = {"golden": o["returns"], "quick (last year's rate, booked index, raw dispersion)": o["quick"],
             "careful (label shift held, national gap, Vasicek)": o["careful"],
             "rigorous (history logit, reverse filter, Vasicek)": o["rigorous"]}
    for k, v in o["lattice"].items():
        named["lattice " + k] = v
    for k, v in o["fixed_alone"].items():
        named["fixed alone " + k] = v
    for k, v in o["alone"].items():
        named["alone " + k] = v
    for k, v in o["run"].items():
        named["run " + k] = v
    for k, v in o["over"].items():
        named["over-corrected " + k] = v
    for i, v in enumerate(o["family"]):
        named["family %d" % i] = v
    for k, v in named.items():
        F["route calls"][k] = NAME[top(v)]
        F["route returns"][k] = {NAME[b]: s(v[b], 3) for b in ORDER}
    F["perturbations"] = [{"input": p["input"], "call": p["answer"][0]} for p in o["perturbations"]]
    # effort keys: the golden as effort.json grades it
    F["effort R1"] = {NAME[b]: pct(o["lr_pd"][b]) for b in ORDER}
    F["effort R2"] = {"Personal loans": pct(g["F1"]), "Vehicle and equipment": pct(g["F2"])}
    F["effort R3"] = pct(g["F3"])
    F["effort R4"] = pct(g["F4"])
    F["effort R5"] = {"Agriculture": pct(g["F5"]), "Commercial real estate": pct(g["F6"])}
    F["effort R6"] = {NAME[b]: round(o["returns"][b], 3) for b in ORDER}
    F["effort R7"] = [NAME[o["call"]]]
    return F


def effort(o, F):
    g = {k: v["golden"] for k, v in o["fig"].items()}
    bd = {k: [round(100 * x, 2) for x in v["band"]] for k, v in o["fig"].items()}
    W = o["wrong"]
    fam_ret = o["family"]
    spread = {b: max(f[b] for f in fam_ret) - min(f[b] for f in fam_ret) for b in C.BOOKS}

    def tbl(d):
        return {NAME[b]: round(v, 3) for b, v in d.items()}
    res = [
        {"id": "R1", "name": "each book's long-run default rate, all defaults over all loan-years 1990 to 2026",
         "graded_as": "Step-by-Step only", "figure": "effort R1", "depends": [], "independent": "",
         "golden": F["effort R1"], "bands": {NAME[b]: [pct(o["lr_pd"][b]) - 0.01, pct(o["lr_pd"][b]) + 0.01] for b in ORDER},
         "passes": {"quick": {NAME[b]: pct(o["lr_mean_annual"][b]) for b in ORDER}, "careful": F["effort R1"],
                    "thorough": F["effort R1"]}},
        {"id": "R2", "name": "the share of the personal and vehicle books' performing loans that default during 2027",
         "graded_as": "Step 1 result", "step": "step1", "figure": "effort R2", "depends": [], "independent": "",
         "golden": F["effort R2"], "bands": {"Personal loans": bd["F1"], "Vehicle and equipment": bd["F2"]},
         "passes": {"quick": {"Personal loans": pct(W["F1"]["the 2026 realized rate carried"]),
                              "Vehicle and equipment": pct(W["F2"]["the 2026 realized rate carried"])},
                    "careful": {"Personal loans": pct(W["F1"]["label shift, every class rate held"]),
                                "Vehicle and equipment": pct(W["F2"]["label shift, every class rate held"])},
                    "thorough": F["effort R2"]},
         "precedent": ["L86", "L93"]},
        {"id": "R3", "name": "commercial real estate loss per dollar of balance on a default at today's market value",
         "graded_as": "Step 2 result", "step": "step2", "figure": "effort R3", "depends": [], "independent": "",
         "golden": F["effort R3"], "band": bd["F3"],
         "passes": {"quick": pct(W["F3"]["booked appraisal index"]), "careful": pct(W["F3"]["national gap carried"]),
                    "thorough": F["effort R3"]},
         "precedent": ["L22", "L95"]},
        {"id": "R4", "name": "how far local office property has moved in market value since the end of 2022",
         "graded_as": "Step 2 result", "step": "step2", "figure": "effort R4", "depends": [], "independent": "",
         "golden": F["effort R4"], "band": bd["F4"],
         "passes": {"quick": pct(W["F4"]["booked appraisal index"]), "careful": pct(W["F4"]["national gap carried"]),
                    "thorough": F["effort R4"]},
         "precedent": ["L95", "L22"]},
        {"id": "R5", "name": "the asset correlation of the agriculture and commercial real estate books",
         "graded_as": "Step 3 result", "step": "step3", "figure": "effort R5", "depends": [], "independent": "",
         "golden": F["effort R5"], "bands": {"Agriculture": bd["F5"], "Commercial real estate": bd["F6"]},
         "passes": {"quick": {"Agriculture": pct(W["F5"]["raw dispersion"]),
                              "Commercial real estate": pct(W["F6"]["raw dispersion"])},
                    "careful": {"Agriculture": pct(W["F5"]["Vasicek fit to the rates"]),
                                "Commercial real estate": pct(W["F6"]["Vasicek fit to the rates"])},
                    "thorough": F["effort R5"]},
         "precedent": ["L33", "L88"]},
        {"id": "R6", "name": "each book's 2027 return per dollar of credit capital", "graded_as": "Step-by-Step only",
         "figure": "effort R6", "depends": ["R1", "R2", "R3", "R5"], "independent": "",
         "golden": F["effort R6"],
         "bands": {NAME[b]: [round(o["returns"][b] - max(spread[b], 0.03 * o["returns"][b]), 3),
                             round(o["returns"][b] + max(spread[b], 0.03 * o["returns"][b]), 3)] for b in ORDER},
         "passes": {"quick": tbl(o["quick"]), "careful": tbl(o["careful"]), "thorough": F["effort R6"]},
         "precedent": ["L63"]},
        {"id": "R7", "name": "the book that takes the 2027 growth allowance", "graded_as": "Recommendation",
         "figure": "effort R7", "depends": ["R6"], "independent": "", "golden": F["effort R7"],
         "passes": {"quick": {"value": call(o["quick"]), "grade": "missed",
                              "why": "last year's rates, the booked index and the raw spread hand it to %s"
                                     % NAME[top(o["quick"])]},
                    "careful": {"value": call(o["careful"]), "grade": "missed",
                                "why": "label shift with every class rate held, the national gap and the Vasicek fit "
                                       "hand it to %s" % NAME[top(o["careful"])]},
                    "thorough": F["effort R7"]},
         "precedent": ["L26", "L63"]},
    ]
    fam_rows = [{"name": "family member %d" % i, "answer": call(f)} for i, f in enumerate(fam_ret)]
    shortcuts = [{"name": "lattice " + k, "answer": call(v)} for k, v in o["lattice"].items()]
    shortcuts += [{"name": "run " + k, "answer": call(v)} for k, v in o["run"].items()]
    shortcuts.append({"name": "rigorous standard route", "answer": call(o["rigorous"])})
    judg = [
        {"id": "S1", "kind": "stump", "step": "step1", "precedent": ["L86", "L93"],
         "name": "the 2026 default share from the trigger counts with the class rates that did not carry into 2026 "
                 "freed by a likelihood-ratio test on the 2026 counts",
         "dropped": {"answer": call(o["lattice"]["S1"]), "results_moved": ["R2"]},
         "alone": {"answer": call(o["fixed_alone"]["S1"]), "results_rescued": ["R2"]}},
        {"id": "S2", "kind": "stump", "step": "step2", "precedent": ["L95", "L22"],
         "name": "the local appraisal index desmoothed at the smoothing the national appraisal and transaction pair "
                 "identifies",
         "dropped": {"answer": call(o["lattice"]["S2"]), "results_moved": ["R3", "R4"]},
         "alone": {"answer": call(o["fixed_alone"]["S2"]), "results_rescued": ["R3", "R4"]}},
        {"id": "S3", "kind": "stump", "step": "step3", "precedent": ["L33", "L88"],
         "name": "the asset correlation by the probit-normal mixture likelihood on the counts, net of the binomial "
                 "noise in small books",
         "dropped": {"answer": call(o["lattice"]["S3"]), "results_moved": ["R5"]},
         "alone": {"answer": call(o["fixed_alone"]["S3"]), "results_rescued": ["R5"]}},
        {"id": "J4", "kind": "reflex", "step": "step1", "precedent": ["R01"],
         "name": "superseded re-keyed rows dropped; the snapshot dated 4 January 2021 read as December 2020's"},
        {"id": "J5", "kind": "reflex", "step": "step2", "precedent": ["R01"],
         "name": "day/month/year dates before the 2019 system change; the last full appraisal's date, not a desk "
                 "review's; the latest release of a revised quarter"},
        {"id": "J6", "kind": "reflex", "step": "step3", "precedent": ["R01"],
         "name": "transfer rows read as already inside the annual rows; the renamed vehicle book joined"},
    ]
    E = {
        "rubric": "v6",
        "steps": {"step1": {"title": "the share of the personal and vehicle books' performing loans that default "
                                     "during 2027", "hard": True, "share": 25.0},
                  "step2": {"title": "commercial real estate loss on default and the local office move at market "
                                     "value", "hard": True, "share": 25.0},
                  "step3": {"title": "the agriculture and commercial real estate books' asset correlations",
                            "hard": True, "share": 25.0}},
        "results": res,
        "hints": [
            {"sentence": "the dishonoured-payment trigger fires less among the loans heading for default in 2026 than "
                         "in the history", "rescues": ["R2"]},
            {"sentence": "the regional index is built from appraisals, and appraisals trail the market", "rescues": []},
            {"sentence": "most of the year-to-year spread of a small book's default rate is counting noise",
             "rescues": ["R5"]},
        ],
        "routes": [{"name": "the golden", "answer": [NAME[o["call"]]], "golden": True}] +
                  [{"name": "quick pass", "answer": call(o["quick"])},
                   {"name": "careful but hurried pass", "answer": call(o["careful"])}] + shortcuts,
        "forcing": {"kind": "set", "golden_answer": [NAME[o["call"]]], "golden_family": fam_rows,
                    "shortcuts": shortcuts,
                    "perturbations": [{"input": p["input"], "answer": p["answer"]} for p in o["perturbations"]]},
        "factorial": {"golden_answer": [NAME[o["call"]]], "reflex_route": {"answer": call(o["careful"])},
                      "judgments": judg},
        "core_prices": o["prices"],
    }
    return E


def pack_counts(target):
    """The row counts the Step-by-Step cites, read off the files as they ship."""
    import csv
    out = {}
    with open(os.path.join(target, WD.FILES["panel"]), newline="") as fh:
        rows = list(csv.DictReader(fh))
    out["panel_rows"] = len(rows)
    out["superseded_rows"] = sum(r["record_status"] != "ACTIVE" for r in rows)
    out["panel_history_loans"] = {b: sum(1 for r in rows if r["record_status"] == "ACTIVE" and
                                         RD.CODE[r["product"]] == b and r["default_within_12m"] in ("Y", "N"))
                                  for b in C.PANEL}
    with open(os.path.join(target, WD.FILES["tape"]), newline="") as fh:
        tape = list(csv.DictReader(fh))
    out["tape_rows"] = len(tape)
    out["desk_reviews"] = sum(r["last_valuation_event"] == "Desk review" for r in tape)
    out["old_dates"] = sum("/" in r["appraisal_date"] for r in tape)
    with open(os.path.join(target, WD.FILES["record"]), newline="") as fh:
        rec = list(csv.DictReader(fh))
    out["record_rows"] = len(rec)
    out["annual_rows"] = sum(r["row_type"] == "Annual" for r in rec)
    out["transfer_rows"] = sum(r["row_type"] != "Annual" for r in rec)
    with open(os.path.join(target, WD.FILES["national"]), newline="") as fh:
        nat = list(csv.DictReader(fh))
    out["national_rows"] = len(nat)
    keys = [(r["series_code"], r["period_end"]) for r in nat]
    out["revised_periods"] = len(keys) - len(set(keys))
    return out


def main():
    target = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else TARGET
    o = compute(target)
    F = figures(o)
    F["counts"].update(pack_counts(target))
    gaps = [f[o["call"]] - max(f[b] for b in C.BOOKS if b != o["call"]) for f in o["family"]]
    runner = max((b for b in C.BOOKS if b != o["call"]), key=lambda b: o["returns"][b])
    F["margin"] = {"runner-up": NAME[runner],
                   "golden gap": s(o["returns"][o["call"]] - o["returns"][runner], 3),
                   "family nearest gap": s(min(gaps), 3),
                   "grid nearest gap": s(o["grid"]["nearest"], 3), "grid size": o["grid"]["size"],
                   "grid forms": o["grid"]["forms"], "grid nearest at": o["grid"]["nearest at"],
                   "grid calls": [NAME[b] for b in o["grid"]["calls"]]}
    E = effort(o, F)
    with open(os.path.join(HERE, "figures.json"), "w") as fh:
        json.dump(F, fh, indent=1, sort_keys=True)
        fh.write("\n")
    with open(os.path.join(HERE, "effort.json"), "w") as fh:
        json.dump(E, fh, indent=1, sort_keys=True)
        fh.write("\n")
    for line in o["report"].splitlines():
        if line.startswith(("CORE ", "FAIL", "WARN")) or "| v6 rubric |" in line:
            print(line)
    print("call", F["call"], "| corelib", o["code"], "|", ", ".join("%s %s" % (k, F[k]) for k in ("F1", "F2", "F3", "F4",
                                                                                                   "F5", "F6")))
    print("returns", F["returns"])
    return 0 if o["code"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
