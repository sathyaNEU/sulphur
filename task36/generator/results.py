"""Every figure the answer blocks and the goldens state, computed from target/ through reader.py and core.py's own
estimators, written to generator/figures.json, with effort.json from the same objects.

core.py's main() is run on the world read back from the cut pack (its world builder swapped for the reader), so the
CORE PASS verdict, the battery and the prices are the cut pack's. The world's own truth (each home's true rating and
the simulated futures) is laid on the pack's homes for the members' truth only; no estimator reads it.

    python3 task36/generator/results.py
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
import reader  # noqa: E402
import world as WD  # noqa: E402

M = C.MEMBERS
S1_FIG = ("Linnet Rise", "Ferrier Fields")
S2_FIG = ("Calder Mount", "Hobart Green")
U_FIG = ("Ravel Court", "Mossgate")


def r2(x):
    return round(float(x), 2)


def band(g, fam):
    lo, hi = min(list(fam) + [g]), max(list(fam) + [g])
    w = hi - lo
    return [min(lo - 0.25 * w, g - 0.03 * abs(g)), max(hi + 0.25 * w, g + 0.03 * abs(g))]


def attach_truth(Wp):
    """The world's truth laid on the pack's homes (by property reference), for the members' truth only."""
    Wc = WD.world()
    refs = {h["ref"]: i for i, h in enumerate(WD.homes())}
    cidx = np.array([refs[r] for r in Wp["refs"]])
    assert (Wc["est"][cidx] == Wp["est"]).all() and (Wc["flat"][cidx] == Wp["flat"]).all()
    Wp["true_at"] = lambda i, m: Wc["true_at"](int(cidx[i]), m)
    Wp["start"] = Wc["start"][cidx]
    Wp["birth"] = Wc["birth"][cidx]
    Wp["cidx"] = cidx


def core_on_pack(Wp):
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
    prices = {}
    for lab, key in (("golden", "golden"), ("step1 lost alone", "S1"), ("step2 lost alone", "S2"),
                     ("step1 and step2 lost", "S1+S2"), ("reflex route (every stump lost)", "reflex"),
                     ("rigorous standard route", "rigorous"), ("calibrated run route", "calibrated"),
                     ("cutoff run route", "cutoff"), ("generous run route", "generous"),
                     ("hedge run route", "hedge")):
        m = re.search(r"^\| %s \| \w+ \| (\d+) \|" % re.escape(lab), out, re.M)
        prices[key] = int(m.group(1))
    return spec, code, out, prices, cap


def call_of(f):
    return [e for e in M if f[e] >= C.LINE]


def compute(Wp, L, counts):
    o = {}
    W, R = L["W"], L["R"]
    pool, est = R["pool"], W["est"]
    o["homes"] = {e: int((est == e).sum()) for e in M}
    o["pool"] = {e: int((pool & (est == e)).sum()) for e in M}
    o["pool no cert"] = {e: int((pool & (est == e) & np.isnan(R["last_x"])).sum()) for e in M}
    o["fell empty since April 2021"] = {e: int((~pool & (est == e) & W["occ"]).sum()) for e in M}
    o["void at extract"] = {e: int((~W["occ"] & (est == e)).sum()) for e in M}
    o["below"] = L["sh1"]
    o["fall"] = L["fall"]
    o["works"] = L["u_est"]
    o["gold"] = L["gold"]
    o["truth"] = {"N": L["tru"], "below": L["below"], "stay": L["stay"]}
    o["sig2"] = L["sig2"]
    o["pairs"] = len(L["pairs"])
    o["sig2 forms"] = {f: C.sig2_from_pairs(W, R, f) for f in ("all", "gap96", "gap60", "trim")}
    d = np.array([p[1] for p in L["pairs"]], float)
    o["pair diffs"] = {"mean": float(d.mean()), "sd": float(d.std(ddof=1)), "mean abs": float(np.abs(d).mean()),
                       "share 5 or more apart": float((np.abs(d) >= 5).mean())}
    # the groups' spreads behind step 1
    grp = {}
    x = R["last_x"]
    for g in sorted(set(zip(est, W["arch"]))):
        sel = pool & (est == g[0]) & (W["arch"] == g[1]) & ~np.isnan(x)
        xs = x[sel]
        v_ = float(xs.var(ddof=1))
        t2 = max(v_ - L["sig2"], 0.25)
        grp["%s, %s" % (g[0], g[1].split("|")[1])] = {"homes read": int(sel.sum()), "mean": float(xs.mean()),
                                                      "variance": v_, "spread variance": t2,
                                                      "weight on own reading": t2 / (t2 + L["sig2"])}
    o["groups"] = grp
    # the hazard fit: the yearly rate in each tenancy-length and age band (houses), and the flat multiplier
    Mh = L["M"]
    b = Mh["beta"]
    nd, na = len(Mh["dur"]), len(Mh["age"])
    o["hazard"] = {"base": float(math.exp(b[0])),
                   "length": {"%g+" % Mh["dur"][j]: float(math.exp(b[j])) if j else 1.0 for j in range(nd)},
                   "age": {"%g+" % Mh["age"][j]: float(math.exp(b[nd + j - 1])) if j else 1.0 for j in range(na)},
                   "flat": float(math.exp(b[nd + na - 1]))}
    E, D = L["E"], L["D"]
    o["register person-years"] = float(E.sum())
    o["register ends that left the home empty"] = float(D.sum())
    # the pool's profile: tenancy length and the lead tenant's age on 1 January 2025
    prof = {}
    for e in M:
        ii = np.where(pool & (est == e))[0]
        ln = (C.M_EXT - R["cur_start"][ii]) / 12.0
        ag = C.M_EXT / 12.0 - ((R["cur_by"][ii] - 1950) + 0.5)
        prof[e] = {"median tenancy years": float(np.median(ln)), "median age": float(np.median(ag)),
                   "share 75 or over": float((ag >= 75).mean())}
    o["pool profile"] = prof
    # routes on the estate figures
    pm_ = lambda v: C.pool_mean(W, R, v)
    o["s1 routes"] = {"face value": pm_(L["raw_last"]), "flat prior": pm_(L["flat_last"]),
                      "average of readings": pm_(L["avg_last"]), "double error": L["sh_over"]}
    o["s2 routes"] = {k: {e: 100.0 - v for e, v in pm_(sv).items()} for k, sv in
                      (("tenancy length only", L["s_km"]), ("age at start", L["s_start"]),
                       ("estate tenancy length", L["s_kme"]), ("own past pool 2020", L["s_an"]),
                       ("own past pool 2019", L["s_an19"]), ("turnover 2022-24", L["s_turn"]),
                       ("long tenancies 3+", L["s_long"][3]), ("age only", L["s_age"]))}
    o["s1 family"] = {k: v[0] for k, v in L["s1_forms"].items()}
    o["s2 family"] = {k: {e: 100.0 - v for e, v in pm_(sv).items()} for k, sv in L["s2_forms"].items()}
    N = lambda Pn, sv: C.combine(W, R, L["pm"], L["pv"], sv, P_now=Pn)
    Pg = C.Phi((C.CUT - (L["pm"] + L["u"])) / np.sqrt(L["pv"]))
    Pnow0 = C.Phi((C.CUT - L["pm"]) / np.sqrt(L["pv"]))
    o["routes"] = {"golden": L["gold"], "face value": L["lattice"]["S1"], "tenancy length only": L["lattice"]["S2"],
                   "face value, tenancy length only": L["lattice"]["S1+S2"], "nothing falls empty": N(Pg, L["s_one"]),
                   "works since left out": N(Pnow0, L["s"]), "turnover 2022-24": N(Pg, L["s_turn"]),
                   "face value, turnover 2022-24": N(L["raw_now"], L["s_turn"]),
                   "double error": L["over"]["S1"], "age at start": L["ofs"]["S2"],
                   "average of readings": L["ofs"]["S1"], "direct": L["direct"], "rigorous": L["rigorous"]}
    for k, v in L["run_routes"].items():
        o["routes"]["run: " + k] = v
    # the readings the blocks rule on: the band read at a cut of 69, the full assessment taken as one more reading,
    # every reading carried to today, the measures' effects read off the certificate pairs, a home with no
    # certificate counted with all its works, and the homes fallen empty since April 2021 read again below C
    H, pm, pv, u, s, sig2 = W["H"], L["pm"], L["pv"], L["u"], L["s"], L["sig2"]
    shp = lambda P: {e: 100.0 * float(np.nanmean(P[pool & (est == e)])) for e in M}
    fk = {}
    fk["cut 69"] = {"below": shp(C.Phi((69.0 - pm) / np.sqrt(pv))),
                    "2030": N(C.Phi((69.0 - (pm + u)) / np.sqrt(pv)), s)}
    fk["fresh reading"] = {"below": shp(C.Phi((C.CUT - pm) / np.sqrt(pv + sig2))),
                           "2030": N(C.Phi((C.CUT - (pm + u)) / np.sqrt(pv + sig2)), s)}
    gold_call = call_of(L["gold"])
    lo_, hi_ = 0.0, math.sqrt(sig2)
    for _ in range(40):
        mid = (lo_ + hi_) / 2
        if call_of(N(C.Phi((C.CUT - (pm + u)) / np.sqrt(pv + mid ** 2)), s)) == gold_call:
            lo_ = mid
        else:
            hi_ = mid
    fk["fresh reading"]["crossing sd"] = hi_
    wb = W["works_between"]
    zb, nn = {}, {}
    for i in np.where(pool)[0]:
        cc = R["cert_by"].get(int(i), [])
        if cc:
            z = [c[2] + wb([i], [c[1]], [10 ** 6])[0] for c in cc]
            zb[int(i)], nn[int(i)] = float(np.mean(z)), len(z)
    for grp_ in ("arch", "estate"):
        keys = W["arch"] if grp_ == "arch" else est
        pm_t, pv_t = np.full(H, np.nan), np.full(H, np.nan)
        for g in sorted(set(keys)):
            sel = [int(i) for i in np.where(pool & (keys == g))[0]]
            hz = [i for i in sel if i in zb]
            zz = np.array([zb[i] for i in hz])
            nv = np.array([nn[i] for i in hz], float)
            mu = float(zz.mean())
            t2 = max(float(zz.var(ddof=1)) - float((sig2 / nv).mean()), 0.25)
            for i in sel:
                if i in zb:
                    k_ = t2 / (t2 + sig2 / nn[i])
                    pm_t[i], pv_t[i] = mu + k_ * (zb[i] - mu), k_ * sig2 / nn[i]
                else:
                    pm_t[i], pv_t[i] = mu, t2
        fk["every reading to today, by " + grp_] = {
            "below": shp(C.Phi((C.CUT - (pm_t - u)) / np.sqrt(pv_t))),
            "2030": N(C.Phi((C.CUT - pm_t) / np.sqrt(pv_t)), s)}
    # each measure's effect from consecutive readings of one home with no void since April 2021 between
    keyset = sorted(set((w_[1], float(w_[3])) for w_ in W["works"]))
    kix = {k_: j for j, k_ in enumerate(keyset)}
    jobs = {}
    for w_ in W["works"]:
        jobs.setdefault(int(w_[0]), []).append((int(w_[2]), kix[(w_[1], float(w_[3]))]))
    vd = W["void_by_home"]
    X, y = [], []
    for i, cc in R["cert_by"].items():
        for a, b in zip(cc[:-1], cc[1:]):
            if any(a[1] <= v[1] < b[1] and v[1] >= C.M_VS for v in vd.get(i, [])):
                continue
            row = np.zeros(len(keyset))
            for m_, j in jobs.get(int(i), []):
                if a[1] < m_ <= b[1]:
                    row[j] += 1
            X.append(row)
            y.append(b[2] - a[2])
    X, y = np.array(X), np.array(y, float)
    used = X.sum(axis=0)
    est_j = [j for j in range(len(keyset)) if used[j] >= 30]
    fix_j = [j for j in range(len(keyset)) if used[j] < 30]
    tab = np.array([k_[1] for k_ in keyset])
    yy = y - X[:, fix_j] @ tab[fix_j]
    Xe = X[:, est_j]
    be = np.linalg.lstsq(Xe, yy, rcond=None)[0]
    res_var = float(((yy - Xe @ be) ** 2).sum()) / (len(yy) - len(be))
    se_e = np.sqrt(np.diag(np.linalg.inv(Xe.T @ Xe)) * res_var)
    beta, se = tab.copy(), np.zeros(len(keyset))
    beta[est_j], se[est_j] = be, se_e
    eff = {k_: float(beta[j]) for k_, j in kix.items()}
    u_pr = np.zeros(H)
    for i in np.where(pool)[0]:
        lm = R["last_m"][i]
        if lm >= 0:
            u_pr[i] = sum(eff[keyset[j]] for m_, j in jobs.get(int(i), []) if m_ > lm)
    fk["effects from pairs"] = {"works": {e: float(u_pr[pool & (est == e)].mean()) for e in M},
                                "2030": N(C.Phi((C.CUT - (pm + u_pr)) / np.sqrt(pv)), s),
                                "pairs": int(len(y)), "pairs with works": int((X.sum(axis=1) > 0).sum()),
                                "effects": {"%s, %g" % k_: [round(float(beta[j]), 2), round(float(se[j]), 2),
                                                            int(used[j])] for k_, j in kix.items()}}
    u_nc = u.copy()
    nocert = pool & np.isnan(R["last_x"])
    for i in np.where(nocert)[0]:
        u_nc[i] = wb([i], [-10 ** 6], [10 ** 6])[0]
    fk["no certificate, all works"] = {"works": {e: float(u_nc[pool & (est == e)].mean()) for e in M},
                                       "2030": N(C.Phi((C.CUT - (pm + u_nc)) / np.sqrt(pv)), s),
                                       "homes": int(nocert.sum())}
    latest_below, any_below = 0, 0
    for i, vv in vd.items():
        vs = [v[1] for v in vv if v[1] >= C.M_VS]
        if not vs:
            continue
        post = [c for c in R["cert_by"].get(i, []) if c[1] >= max(vs)]
        if post and post[-1][2] <= 68:
            latest_below += 1
        if any(c[2] <= 68 for c in post):
            any_below += 1
    fk["fell empty, read below C after"] = {"latest": latest_below, "any": any_below}
    o["forks"] = fk
    o["family"] = L["fam_N"]
    o["labels"] = list(L["s1_forms"]) + list(L["s2_forms"])
    o["falsification"] = L["falsification"]
    o["re-read pairs"] = len(L["below1"])
    o["re-read homes"] = len(set(int(p[0]) for p in L["below1"]))
    o["counts"] = counts
    o["n certs"] = len(W["certs"])
    o["n works"] = len(W["works"])
    # the reflex's step 1 readings at the deciding estates and the hurried readings of each step
    return o


def figures(o, prices, spec):
    gold = o["gold"]
    fig = {"call": call_of(gold), "out": [e for e in M if e not in call_of(gold)], "line pct": C.LINE}
    fig["estates"] = {e: {"homes": o["homes"][e], "pool": o["pool"][e], "below pct": r2(o["below"][e]),
                          "fall empty pct": r2(o["fall"][e]), "works points": r2(o["works"][e]),
                          "still below 2030 pct": r2(gold[e]), "programme": "in" if gold[e] >= C.LINE else "out",
                          "fell empty since April 2021": o["fell empty since April 2021"][e],
                          "void at extract": o["void at extract"][e], "pool without certificate": o["pool no cert"][e]}
                      for e in M}
    fig["pool total"] = int(sum(o["pool"].values()))
    fig["homes total"] = int(sum(o["homes"].values()))
    g = {}
    for e in S1_FIG:
        k = "below_" + e.split()[0].lower()
        fam = [v[e] for v in o["s1 family"].values()]
        b = band(o["below"][e], fam)
        g[k] = {"golden": r2(o["below"][e]), "band": [r2(b[0]), r2(b[1])], "family lo": r2(min(fam)),
                "family hi": r2(max(fam)), "face value": r2(o["s1 routes"]["face value"][e])}
    for e in S2_FIG:
        k = "empty_" + e.split()[0].lower()
        fam = [v[e] for v in o["s2 family"].values()]
        b = band(o["fall"][e], fam)
        g[k] = {"golden": r2(o["fall"][e]), "band": [r2(b[0]), r2(b[1])], "family lo": r2(min(fam)),
                "family hi": r2(max(fam)), "tenancy length only": r2(o["s2 routes"]["tenancy length only"][e])}
    for e in U_FIG:
        k = "works_" + e.split()[0].lower()
        b = band(o["works"][e], [])
        g[k] = {"golden": r2(o["works"][e]), "band": [r2(b[0]), r2(b[1])], "hurried": 0.0}
    fig["graded"] = g
    fig["error variance"] = {"golden": r2(o["sig2"]), "clean pairs": o["pairs"],
                             "forms": {k: r2(v) for k, v in o["sig2 forms"].items()},
                             "pair differences": {k: round(v, 3) for k, v in o["pair diffs"].items()},
                             "pairs five or more apart pct": round(100 * o["pair diffs"]["share 5 or more apart"], 1)}
    fig["groups"] = {k: {kk: (round(vv, 3) if isinstance(vv, float) else vv) for kk, vv in v.items()}
                     for k, v in o["groups"].items()}
    fig["hazard"] = {"base per year": round(o["hazard"]["base"], 4),
                     "length multipliers": {k: round(v, 3) for k, v in o["hazard"]["length"].items()},
                     "age multipliers": {k: round(v, 3) for k, v in o["hazard"]["age"].items()},
                     "flat multiplier": round(o["hazard"]["flat"], 3),
                     "person-years 2010-24": round(o["register person-years"], 1),
                     "ends that left the home empty 2010-24": int(round(o["register ends that left the home empty"]))}
    fig["pool profile"] = {e: dict({k: round(v, 3) for k, v in p.items()},
                                   **{"share 75 or over pct": round(100 * p["share 75 or over"], 1)})
                           for e, p in o["pool profile"].items()}
    fig["step 1 routes"] = {k: {e: r2(v[e]) for e in M} for k, v in o["s1 routes"].items()}
    fig["step 1 family"] = {k: {e: r2(v[e]) for e in M} for k, v in o["s1 family"].items()}
    fig["step 2 routes"] = {k: {e: r2(v[e]) for e in M} for k, v in o["s2 routes"].items()}
    fig["step 2 family"] = {k: {e: r2(v[e]) for e in M} for k, v in o["s2 family"].items()}
    fig["step 1 family 2030"] = {lab: {e: r2(o["family"][e][i]) for e in M} for i, lab in enumerate(o["labels"])
                                 if lab in o["s1 family"]}
    fig["routes"] = {k: {e: round(float(v[e]), 1) for e in M} for k, v in o["routes"].items()}
    fig["route calls"] = {k: call_of(v) for k, v in o["routes"].items()}
    fal = o["falsification"]
    fig["re-read check"] = {"pairs": o["re-read pairs"], "homes": o["re-read homes"],
                            "observed pct": round(fal["truth"], 1),
                            "golden model pct": round(fal["golden"], 1),
                            "face value pct": round(fal["rivals"]["face value"], 1),
                            "flat prior pct": round(fal["rivals"]["flat prior"], 1)}
    fam = o["family"]
    near = {e: min(abs(v - C.LINE) for v in fam[e] + [gold[e]]) for e in M}
    ne = min(near, key=near.get)
    j = int(np.argmin([abs(v - C.LINE) for v in fam[ne]]))
    fig["battery"] = {"readings": len(o["labels"]), "lo": {e: round(min(fam[e]), 2) for e in M},
                      "hi": {e: round(max(fam[e]), 2) for e in M}, "nearest": {e: round(near[e], 2) for e in M},
                      "nearest estate": ne, "nearest reading": round(fam[ne][j], 2), "nearest label": o["labels"][j],
                      "every reading files the call": all(call_of({e: fam[e][i] for e in M}) == fig["call"]
                                                          for i in range(len(o["labels"])))}
    fig["truth"] = {k: {e: round(v[e], 1) for e in M} for k, v in o["truth"].items()}
    fk = o["forks"]
    fig["forks"] = {}
    for k, v in fk.items():
        if k == "fell empty, read below C after":
            fig["forks"][k] = dict(v)
            continue
        d = {kk: ({e: r2(vv[e]) for e in M} if isinstance(vv, dict) and kk != "effects" else vv)
             for kk, vv in v.items()}
        if "2030" in v:
            d["call"] = call_of(v["2030"])
        if "crossing sd" in v:
            d["crossing sd"] = round(v["crossing sd"], 1)
        fig["forks"][k] = d
    # the nearest approach over the battery and the defensible readings run beside it
    extra = ["every reading to today, by arch", "every reading to today, by estate", "no certificate, all works"]
    allv = [(o["labels"][i], {e: fam[e][i] for e in M}) for i in range(len(o["labels"]))] + \
           [(k, fk[k]["2030"]) for k in extra]
    best = min(((abs(v[e] - C.LINE), lab, e, v[e]) for lab, v in allv for e in M), key=lambda t: t[0])
    fig["margin"] = {"variants": len(allv), "every variant files the call": all(call_of(v) == fig["call"]
                                                                                for _, v in allv),
                     "nearest estate": best[2], "nearest reading": round(best[3], 2), "nearest label": best[1],
                     "nearest short": round(C.LINE - best[3], 2), "nearest side": "above" if best[3] >= C.LINE
                     else "below", "nearest gap": round(abs(C.LINE - best[3]), 2),
                     "golden nearest estate": min((e for e in M if gold[e] < C.LINE), key=lambda e: C.LINE - gold[e]),
                     "spread": {e: [round(min(v[e] for _, v in allv), 2), round(max(v[e] for _, v in allv), 2)]
                                for e in M}}
    fig["margin"]["golden nearest short"] = round(C.LINE - gold[fig["margin"]["golden nearest estate"]], 2)
    fig["assembly"] = dict(o["counts"])
    fig["assembly"]["certificates read"] = o["n certs"]
    fig["conventions"] = {"cut SAP": C.CUT, "band C": [69, 80], "line pct": C.LINE, "void standard": "2021-04-01",
                          "horizon months": C.HORIZON, "fit years": [2010, 2024],
                          "length bands": [float(x) for x in C.DUR_EDGES], "age bands": [float(x) for x in C.AGE_EDGES],
                          "band floor pct": 3}
    fig["v6 prices"] = prices
    fig["effort R1"] = {e: o["pool"][e] for e in M}
    fig["effort R2"] = {e: r2(o["below"][e]) for e in S1_FIG}
    fig["effort R3"] = {e: r2(o["fall"][e]) for e in S2_FIG}
    fig["effort R4"] = {e: r2(o["works"][e]) for e in U_FIG}
    fig["effort R5"] = {"second readings at C or above, model pct": round(fal["golden"], 1)}
    fig["effort R6"] = fig["call"]
    return fig


def effort(o, fig):
    gc = fig["call"]
    g = fig["graded"]
    s1r, s2r = o["s1 routes"], o["s2 routes"]
    res = [
        {"id": "R1", "name": "each estate's homes not fallen empty since 1 April 2021", "graded_as": "Step-by-Step only",
         "figure": "effort R1", "depends": [], "independent": "", "golden": fig["effort R1"],
         "passes": {"quick": dict(fig["effort R1"]), "careful": dict(fig["effort R1"]),
                    "thorough": dict(fig["effort R1"])}},
        {"id": "R2", "name": "the share of those homes below band C at their last assessment, as a full assessment "
                            "would rate them", "graded_as": "Step 1 result", "step": "step1", "figure": "effort R2",
         "depends": [], "independent": "", "golden": fig["effort R2"],
         "bands": {e: g["below_" + e.split()[0].lower()]["band"] for e in S1_FIG},
         "passes": {"quick": {e: r2(s1r["face value"][e]) for e in S1_FIG},
                    "careful": {e: r2(s1r["face value"][e]) for e in S1_FIG},
                    "thorough": dict(fig["effort R2"])}, "precedent": ["L20", "N49", "L33"]},
        {"id": "R3", "name": "the share of those homes that will fall empty before 1 January 2030",
         "graded_as": "Step 2 result", "step": "step2", "figure": "effort R3", "depends": [], "independent": "",
         "golden": fig["effort R3"], "bands": {e: g["empty_" + e.split()[0].lower()]["band"] for e in S2_FIG},
         "passes": {"quick": {e: r2(s2r["turnover 2022-24"][e]) for e in S2_FIG},
                    "careful": {e: r2(s2r["tenancy length only"][e]) for e in S2_FIG},
                    "thorough": dict(fig["effort R3"])}, "precedent": ["L14", "L60", "L58"]},
        {"id": "R4", "name": "the SAP points works since each such home's last assessment have added, on average",
         "graded_as": "Step 3 result", "step": "step3", "figure": "effort R4", "depends": [], "independent": "",
         "golden": fig["effort R4"], "bands": {e: g["works_" + e.split()[0].lower()]["band"] for e in U_FIG},
         "passes": {"quick": {e: 0.0 for e in U_FIG}, "careful": dict(fig["effort R4"]),
                    "thorough": dict(fig["effort R4"])}},
        {"id": "R5", "name": "the re-read check: second readings at C or above among homes read below C with nothing "
                            "done between, as the reading model predicts", "graded_as": "Step-by-Step only",
         "figure": "effort R5", "depends": ["R2"], "independent": "", "golden": fig["effort R5"],
         "bands": {"second readings at C or above, model pct": [23.0, 29.0]},
         "passes": {"quick": None, "careful": {"second readings at C or above, model pct": 0.0},
                    "thorough": dict(fig["effort R5"])}, "precedent": ["L28", "L29"]},
        {"id": "R6", "name": "the programme set", "graded_as": "Recommendation", "figure": "effort R6",
         "depends": ["R2", "R3", "R4"], "independent": "", "golden": gc,
         "passes": {"quick": {"value": sorted(sorted(M, key=lambda e: -s1r["face value"][e])[:3]), "grade": "missed",
                              "why": "the v6 recommendation item grades the programme set whole; a set that differs "
                                     "from the golden by one estate or more is the wrong call"},
                    "careful": {"value": call_of(o["routes"]["face value, tenancy length only"]), "grade": "missed",
                                "why": "the v6 recommendation item grades the programme set whole; this set adds "
                                       "Linnet Rise, Calder Mount and Ravel Court, the wrong call"},
                    "thorough": gc},
         "precedent": ["L26", "L27"]},
    ]
    fam_rows = [{"name": lab, "answer": call_of({e: o["family"][e][i] for e in M})}
                for i, lab in enumerate(o["labels"])]
    shortcuts = [{"name": k, "answer": call_of(v)} for k, v in o["routes"].items() if k != "golden"]
    pert = [{"input": "error variance %s" % k, "answer": call_of(o["routes"]["golden"])} for k in o["sig2 forms"]]
    E = {
        "rubric": "v6",
        "steps": {"step1": {"title": "each estate's unlet homes below band C at their last assessment, as a full "
                                     "assessment would rate them", "hard": True, "share": 27.5},
                  "step2": {"title": "each estate's unlet homes that will fall empty before 1 January 2030",
                            "hard": True, "share": 27.5},
                  "step3": {"title": "the SAP points works since each unlet home's last assessment have added",
                            "hard": False, "share": 20.0}},
        "results": res,
        "hints": [{"sentence": "a certificate is one assessor's reading, and two readings of a home with nothing done "
                               "between differ by several points", "rescues": ["R5"]},
                  {"sentence": "a tenancy ends at a rate set by both its length and the tenant's age", "rescues": []}],
        "factorial": {
            "golden_answer": gc,
            "reflex_route": {"answer": call_of(o["routes"]["face value, tenancy length only"])},
            "judgments": [
                {"id": "S1", "kind": "stump", "step": "step1",
                 "name": "the share below C read through the certificates' own reading error, fitted from repeat "
                         "readings with nothing done between", "precedent": ["N49", "L33"],
                 "dropped": {"answer": call_of(o["routes"]["face value"]), "results_moved": ["R2"]},
                 "alone": {"answer": call_of(o["routes"]["tenancy length only"]), "results_rescued": ["R2"]}},
                {"id": "S2", "kind": "stump", "step": "step2",
                 "name": "the unlet homes run forward on tenancy length and the tenant's age reached, fitted on the "
                         "register's person-years", "precedent": ["L14", "L58"],
                 "dropped": {"answer": call_of(o["routes"]["tenancy length only"]), "results_moved": ["R3"]},
                 "alone": {"answer": call_of(o["routes"]["face value"]), "results_rescued": ["R3"]}},
                {"id": "J3", "kind": "reflex", "step": "step1",
                 "name": "superseded lodgements dropped; successions and exchanges read as passing the home on",
                 "precedent": ["R01"]}]},
        "forcing": {"kind": "set", "golden_answer": gc, "golden_family": fam_rows,
                    "shortcuts": [s for s in shortcuts if s["answer"] != gc], "perturbations": pert},
        "routes": [{"name": "the golden", "answer": gc, "golden": True}] + [s for s in shortcuts if s["answer"] != gc],
        "core_prices": fig["v6 prices"],
    }
    return E


def main():
    Wp, counts = reader.read()
    attach_truth(Wp)
    spec, code, out, prices, L = core_on_pack(Wp)
    cache = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".cache")
    os.makedirs(cache, exist_ok=True)
    with open(os.path.join(cache, "task36_core_on_pack.txt"), "w") as f:
        f.write(out)
    assert code == 0, "core.py's checks fail on the cut pack:\n" + out[-3000:]
    o = compute(Wp, L, counts)
    fig = figures(o, prices, spec)
    fig["core on the cut pack"] = re.search(r"^CORE \w+.*$", out, re.M).group(0).strip()
    E = effort(o, fig)
    with open(os.path.join(HERE, "figures.json"), "w") as f:
        json.dump(fig, f, indent=1, sort_keys=True)
    with open(os.path.join(HERE, "effort.json"), "w") as f:
        json.dump(E, f, indent=1, sort_keys=True)
    print(fig["core on the cut pack"], "| call", fig["call"], "| v6", prices)
    for k, v in fig["graded"].items():
        print(k, v)
    print("estates", {e: v["still below 2030 pct"] for e, v in fig["estates"].items()})
    print("battery", fig["battery"]["readings"], fig["battery"]["nearest"], fig["battery"]["every reading files the call"])


if __name__ == "__main__":
    main()
