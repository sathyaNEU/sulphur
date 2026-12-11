"""Every figure the answer blocks and the golden files state, computed from the cut pack: reader.py parses target/
into the arrays core.py's estimators take, core.world is pointed at those arrays (the alerts' oil or look-alike truth
rides along for core's printed truth column only) and core.main() runs on the pack: the golden, the lattice, the
battery, the run routes, the falsification check and corelib's verdict. Writes figures.json and effort.json from the
same objects.

    python3 task33/generator/results.py            -> generator/figures.json, generator/effort.json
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

N = C.NAMES
KEYS = C.KEYS
TIER = {0: "radar only", 1: "weekly", 2: "daily"}
FIG_SECTOR = {"F1": None, "F2": "GL", "F3": "AV", "F4": "BR", "F5": "CA", "F6": "DU"}


def pack_world():
    """The reader's arrays, with each alert's world truth (oil or look-alike) attached for core's truth column."""
    import pack
    Wp, meta = reader.read_all()
    W, _ = WD.WORLD()
    A = pack.alert_table(pack.scene_table())
    idx = {a["alert_id"]: a["i"] for k in A for a in A[k]}
    out = {}
    for k in KEYS:
        w = dict(Wp[k])
        w["a_real"] = np.array([W[k]["a_real"][idx[a]] for a in w["alert_ids"]], bool)
        out[k] = w
    return out, meta


def run_core():
    """core.main() on the pack: (spec, B, printout, exit)."""
    Wp, meta = pack_world()
    got = {}
    real_run, real_world, real_build = corelib.run, C.world, C.build

    def grab(spec):
        got["spec"] = spec
        return real_run(spec)

    def build():
        got["B"] = real_build()
        return got["B"]
    buf = io.StringIO()
    corelib.run, C.world, C.build = grab, (lambda: Wp), build
    try:
        with contextlib.redirect_stdout(buf):
            code = C.main()
    finally:
        corelib.run, C.world, C.build = real_run, real_world, real_build
    return got["spec"], got["B"], buf.getvalue(), code, meta


def median_life(form, th):
    """The lifetime law's median, by bisection on core's own distribution function."""
    lo, hi = 1e-6, 1e5
    for _ in range(200):
        mid = math.sqrt(lo * hi)
        if float(C.cdf(form, th, mid)) < 0.5:
            lo = mid
        else:
            hi = mid
    return math.sqrt(lo * hi)


def tier(v):
    return 0 if v < C.LINES[0] else (1 if v <= C.LINES[1] else 2)


def call_of(tot):
    return {n: TIER[tier(v)] for n, v in tot.items()}


def call_list(tot):
    return sorted("%s: %s" % (n, t) for n, t in call_of(tot).items())


def floor_to(x, d):
    f = 10 ** d
    return math.floor(x * f) / f


def ceil_to(x, d):
    f = 10 ** d
    return math.ceil(x * f) / f


def compute():
    spec, B, printout, code, meta = run_core()
    assert code == 0, "core.py on the pack: " + "; ".join(l for l in printout.splitlines() if l.startswith("FAIL"))
    W, LAW, EL, CATCH, PPV, TR = B["W"], B["LAW"], B["EL"], B["CATCH"], B["PPV"], B["TR"]
    figs = {f["id"]: f for f in spec["figures"]}
    members = spec["members"]
    golden = {n: m["golden"] for n, m in members.items()}
    call = call_of(golden)
    lat = spec["lattice"]
    rr = spec["run_routes"]
    nfam = len(next(iter(members.values()))["family"])
    fam_calls = [call_list({n: members[n]["family"][i] for n in members}) for i in range(nfam)]
    F = {}
    # ---------------------------------------------------------------- the call and the sector table
    sect = {}
    for k in KEYS:
        w = W[k]
        tot = golden[N[k]]
        sect[N[k]] = {"alerts": int(w["a_t"].size), "catch": round(CATCH["golden"][k], 3),
                      "genuine share": round(PPV["golden"][k], 3), "transits 2027": int(round(TR["golden"][k])),
                      "transits 2027 shown": int(round(TR["golden"][k], -1)),
                      "transits 2021 to 2026": int(w["tr"].sum()), "discharges 2027": round(tot, 1),
                      "discharges raw": tot, "tier": call[N[k]],
                      "chance rate": round(C.chance_rate(w), 3), "named share": round(float(w["match"].mean()), 3),
                      "flag share": round(PPV["flag"][k], 3), "flights share": round(PPV["flights"][k], 3),
                      "catch read as lifetime": round(CATCH["hurried"][k], 3),
                      "transits average": int(round(TR["mean"][k])),
                      "verified": int(w["ver"].sum()), "confirmed": int(w["conf"].sum()),
                      "usable scenes": int(w["ok"].sum()), "scenes": int(w["sc"].size),
                      "finds": len(w["finds"])}
    F["call"] = call
    F["tier lines"] = list(C.LINES)
    F["sectors"] = sect
    F["call sets"] = {t: [n for n in members if call[n] == t] for t in ("daily", "weekly", "radar only")}
    # the matching runs and the verification flights fitted together by likelihood (filed, not graded): each alert
    # is genuine with its sector's share; a genuine alert names a vessel with chance a + (1 - a) c, a chance one with
    # c (the shifted-date runs enter the likelihood too); a flight finds a genuine slick at the sighting rate times
    # its remaining life at the flight's delay, by day 0.90 and outside 08:00 to 16:00 a rate fitted freely
    from scipy import optimize as _opt, special as _sp
    def joint_fit(form, th, WW=None):
        WW = W if WW is None else WW
        idx, nm, fl, oil, q0, dy, ks, ns = [], [], [], [], [], [], [], []
        for i, k in enumerate(KEYS):
            w = WW[k]
            m = w["a_t"].size
            v = np.asarray(w["ver"], bool)
            d = np.where(v, w["delay"], 0.0)
            idx.append(np.full(m, i)); nm.append(np.asarray(w["match"], float)); fl.append(v)
            oil.append(np.asarray(w["conf"], bool)); q0.append(np.where(v, C.surv_eq(form, th, d), 0.0))
            hod = np.mod(w["a_t"] + d, 24.0)
            dy.append((hod >= 8.0) & (hod < 16.0))
            ks.append(float(w["plac"].sum())); ns.append(float(w["plac"].size))
        idx, nm, fl, oil, q0, dy = (np.concatenate(x) for x in (idx, nm, fl, oil, q0, dy))
        ks, ns = np.array(ks), np.array(ns)

        def nll(x):
            g = _sp.expit(x[:7])[idx]
            a = _sp.expit(x[7])
            c = _sp.expit(x[8:15])
            cs = c[idx]
            q = q0 * np.where(dy, C.P_SEE, _sp.expit(x[15]))
            pg = a + (1 - a) * cs
            lg = np.where(nm == 1, pg, 1 - pg) * np.where(fl, np.where(oil, q, 1 - q), 1.0)
            ln = np.where(nm == 1, cs, 1 - cs) * np.where(fl, np.where(oil, 0.0, 1.0), 1.0)
            return -(np.log(g * lg + (1 - g) * ln).sum() + (ks * np.log(c) + (ns - ks) * np.log(1 - c)).sum())
        x0 = np.concatenate([np.zeros(7), [0.2], np.full(7, -2.0), [1.0]])
        r = _opt.minimize(nll, x0, method="BFGS")
        return {k: float(_sp.expit(r.x[i])) for i, k in enumerate(KEYS)}, float(_sp.expit(r.x[15]))
    jg, jn = joint_fit(*LAW["golden"])
    jtot = {N[k]: C.discharges(W, k, CATCH["golden"][k], jg[k], TR["golden"][k]) for k in KEYS}
    jlaw = [joint_fit(*LAW[v])[0] for v in B["V1"]]
    F["joint route"] = {"share": {N[k]: round(jg[k], 3) for k in KEYS}, "night rate": round(jn, 3),
                        "totals": {a: round(b, 1) for a, b in jtot.items()}, "call": call_of(jtot),
                        "same call": call_of(jtot) == call,
                        "law range": {N[k]: [round(min(j[k] for j in jlaw), 3), round(max(j[k] for j in jlaw), 3)]
                                      for k in ("AV", "BR")}}
    # how tightly each estimate of the genuine share is supported: alerts resampled within each sector (seed 1,
    # 200 draws), the matching run netted for chance, the survival-corrected flights and the joint fit
    rng = np.random.default_rng(1)
    def m_run(WW):
        num = sum(float(WW[k]["match"][WW[k]["conf"]].sum() - WW[k]["conf"].sum() * C.chance_rate(WW[k])) for k in KEYS)
        den = sum(float(WW[k]["conf"].sum() * (1 - C.chance_rate(WW[k]))) for k in KEYS)
        a = num / den
        return {k: (float(WW[k]["match"].mean()) - C.chance_rate(WW[k])) / (a * (1 - C.chance_rate(WW[k]))) for k in KEYS}
    def f_run(WW):
        out = {}
        for k in KEYS:
            v = np.asarray(WW[k]["ver"], bool)
            se = C.surv_eq(*LAW["golden"], WW[k]["delay"][v])
            out[k] = float(WW[k]["conf"].sum() / np.sum(C.P_SEE * se))
        return out
    assert all(abs(m_run(W)[k] - PPV["golden"][k]) < 1e-9 for k in KEYS)
    draws = {"matching": [], "flights": [], "joint": []}
    for _ in range(200):
        WW = {}
        for k in KEYS:
            w = W[k]
            ii = rng.integers(0, w["a_t"].size, w["a_t"].size)
            WW[k] = {c: (w[c][ii] if c in ("a_t", "match", "pas", "plac", "plac_off", "ver", "delay", "conf", "a_real") else w[c]) for c in w}
        draws["matching"].append(m_run(WW))
        draws["flights"].append(f_run(WW))
        draws["joint"].append(joint_fit(*LAW["golden"], WW)[0])
    F["genuine share spread"] = {"seed": 1, "draws": 200,
                                 **{lab: {N[k]: round(float(np.std([d[k] for d in v], ddof=1)), 3) for k in KEYS}
                                    for lab, v in draws.items()}}
    # the joint fit is a defensible estimate of step 2's shares (SF19): its range across the lifetime laws widens
    # F3's and F4's bands, with the audit's 3% floor beyond it
    for fid, k in (("F3", "AV"), ("F4", "BR")):
        jl, jh = min(j[k] for j in jlaw), max(j[k] for j in jlaw)
        b = figs[fid]["band"]
        figs[fid]["band"] = [round(min(b[0], jl * (1 - corelib.BAND_FLOOR)), 4),
                             round(max(b[1], jh * (1 + corelib.BAND_FLOOR)), 4)]
    # ---------------------------------------------------------------- the graded figures
    def shown(fid, g):
        if fid in ("F5", "F6"):
            return int(round(g, -1))
        return round(g, 3)

    def band_shown(fid, b):
        if fid in ("F5", "F6"):
            return [int(math.floor(b[0] / 10) * 10), int(math.ceil(b[1] / 10) * 10)]
        return [floor_to(b[0], 3), ceil_to(b[1], 3)]

    F["figures"] = {}
    for fid, f in figs.items():
        own = {"R1": "S1", "R2": "S2"}.get(f["step"])
        F["figures"][fid] = {"golden": f["golden"], "shown": shown(fid, f["golden"]), "band": f["band"],
                             "band shown": band_shown(fid, f["band"]), "step": f["step"],
                             "sector": N[FIG_SECTOR[fid]] if FIG_SECTOR[fid] else None,
                             "own stump lost": (round(f["lattice"][own], 3) if own else None),
                             "routes": {a: (shown(fid, b) if b is not None else None) for a, b in f["routes"].items()},
                             "family range": [shown(fid, min(f["family"])), shown(fid, max(f["family"]))]}
    # ---------------------------------------------------------------- step 1 working
    th_g, th_n = B["th_g"], B["th_n"]
    lt = {}
    for name in ("golden", "hurried", "rigorous", "v_weibull", "v_w36", "v_24", "v_36", "v_w24", "cut24", "over"):
        lt[name] = {"median h": round(median_life(*LAW[name]), 2), "12 h share": round(EL[name], 3),
                    "Glasson Outer catch": round(CATCH[name]["GL"], 3)}
    m = re.search(r"lognormal loglik (-?[\d.]+), Weibull (-?[\d.]+), Erlang-2 (-?[\d.]+)", printout)
    F["step1"] = {"finds": meta["finds"], "lognormal": [round(th_g[0], 3), round(th_g[1], 3)],
                  "read as lifetime": [round(th_n[0], 3), round(th_n[1], 3)],
                  "loglik": {"lognormal": float(m.group(1)), "Weibull": float(m.group(2)),
                             "Erlang-2": float(m.group(3))},
                  "Erlang-2 below": round(float(m.group(1)) - float(m.group(3)), 1),
                  "laws": lt, "re-sighting half-life h": round(B["half"], 2),
                  "quadrature": "exact over births and the law's mass", "seed": C.SEED,
                  "checks": int(sum(len(f[0]) + 1 for k in KEYS for f in W[k]["finds"])),
                  "report chance": C.P_DET, "sighting rate": C.P_SEE, "tracking hours": C.GAP_MAX,
                  "counted from h": C.L_MIN}
    # ---------------------------------------------------------------- step 2 working
    conf_all = sum(int(W[k]["conf"].sum()) for k in KEYS)
    conf_named = sum(int((W[k]["conf"] & W[k]["match"]).sum()) for k in KEYS)
    F["step2"] = {"attribution": round(C.a_hat(W), 3), "attribution unnetted": round(C.a_hat(W, net=False), 3),
                  "confirmed": conf_all, "confirmed named": conf_named,
                  "confirmed unnamed share": round(1 - conf_named / conf_all, 2),
                  "shifted runs": C.N_PLAC,
                  "half-run range": {N[k]: [round(min(PPV[v][k] for v in B["V2"]), 3),
                                            round(max(PPV[v][k] for v in B["V2"]), 3)] for k in ("AV", "BR")}}
    # ---------------------------------------------------------------- step 3 working
    F["step3"] = {kind: {N[k]: int(round(TR[kind][k], 0 if kind == "mean" else -1)) for k in ("CA", "DU")}
                  for kind in ("golden", "dummies", "post_only", "last12", "last12_flat", "mean")}
    F["step3"]["filled lane rows"] = meta["filled lane rows"]
    # ---------------------------------------------------------------- lattice, routes, battery, falsification
    F["lattice totals"] = {key: {a: round(b, 1) for a, b in v.items()} for key, v in lat.items()}
    F["lattice calls"] = {key: call_of(v) for key, v in lat.items()}
    F["lattice moved"] = {key: {a: call_of(v)[a] for a in v if call_of(v)[a] != call[a]} for key, v in lat.items()}
    F["run routes"] = {key: {a: round(b, 1) for a, b in v.items()} for key, v in rr.items()}
    F["run route calls"] = {key: call_of(v) for key, v in rr.items()}
    F["over sides"] = {s: {a: round(b, 1) for a, b in spec["stumps"][s]["sides"]["over"].items()} for s in ("S1", "S2")}
    F["battery"] = {"variants": nfam, "calls agreeing": sum(1 for c in fam_calls if c == call_list(golden)),
                    "spread": {n: round(max(abs(v - members[n]["golden"]) for v in members[n]["family"]), 1)
                               for n in members}}
    near = {}
    for n in members:
        g = members[n]["golden"]
        line = min(C.LINES, key=lambda l: abs(g - l))
        sp = max(abs(v - g) for v in members[n]["family"])
        near[n] = {"line": line, "distance": round(g - line, 1), "spreads": round(abs(g - line) / sp, 1)}
    F["nearest"] = near
    fal = spec["falsification"]
    F["falsification"] = {"observed": round(fal["truth"], 2), "golden": round(fal["golden"], 2),
                          "rivals": {a: round(b, 2) for a, b in fal["rivals"].items()},
                          "alerts": conf_named}
    # the falsification method, as core prints it
    mm = re.search(r"falsification method: flights ([\d.]+) to ([\d.]+) h after the scene.*?the world's law ([\d.]+); "
                   r"the honest family (\{.*?\}); without the flight's survival ([\d.]+); without chance names ([\d.]+)",
                   printout)
    hon = {a: float(b) for a, b in re.findall(r"'(v_\w+)': (?:np\.float64\()?([\d.]+)", mm.group(4))}
    mo = re.search(r"chance-ship offset from the shifted-date runs ([\d.]+) h", printout)
    F["falsification"].update({
        "delay range h": [round(float(mm.group(1)), 2), round(float(mm.group(2)), 2)],
        "world law": round(float(mm.group(3)), 2), "honest forms": hon,
        "honest range": [round(min(hon.values()), 2), round(max(hon.values()), 2)],
        "without survival": round(float(mm.group(5)), 2), "without chance names": round(float(mm.group(6)), 2),
        "chance offset h": round(float(mo.group(1)), 2), "attribution": round(C.a_hat(W), 3),
        "off": {"golden": round(abs(fal["golden"] - fal["truth"]), 2),
                **{a: round(abs(b - fal["truth"]), 2) for a, b in fal["rivals"].items()}}})
    # the battery's variants by name, and the largest moves on Glasson Outer
    LAWNAME = {"weibull": "Weibull", "w": "Weibull", "ll": "log-logistic", "ga": "gamma", "mx": "two-exponential "
               "mixture", "gg": "generalised gamma"}

    def v1name(v):
        if v == "v_weibull":
            return "Weibull, 48 h"
        if v in ("v_24", "v_36"):
            return "lognormal, %s h" % v[2:]
        tag = v[2:].rstrip("0123456789")
        cut = v[2 + len(tag):] or "48"
        return "%s, %s h" % (LAWNAME[tag], cut)
    V1, V2, V3 = B["V1"], B["V2"], B["V3"]
    vnames = ["lifetime " + v1name(v) for v in V1[1:]] + ["shifted-date half %d" % i for i in range(1, len(V2))] + \
        ["transits " + v for v in V3[1:]] + \
        ["crossed: %s; half %d; transits %s" % (v1name(V1[(i % (len(V1) - 1)) + 1]), (i * 2 % (len(V2) - 1)) + 1,
                                                V3[(i % (len(V3) - 1)) + 1]) for i in range(6)]
    assert len(vnames) == nfam
    glf = members["Glasson Outer"]["family"]
    ilo, ihi = int(np.argmin(glf)), int(np.argmax(glf))
    F["battery"]["Glasson Outer low"] = {"variant": vnames[ilo], "total": round(glf[ilo], 1),
                                         "move": round(round(glf[ilo], 1) - round(golden["Glasson Outer"], 1), 1),
                                         "gap": abs(round(round(glf[ilo], 1) - round(golden["Glasson Outer"], 1), 1))}
    F["battery"]["Glasson Outer high"] = {"variant": vnames[ihi], "total": round(glf[ihi], 1),
                                          "move": round(round(glf[ihi], 1) - round(golden["Glasson Outer"], 1), 1),
                                         "gap": abs(round(round(glf[ihi], 1) - round(golden["Glasson Outer"], 1), 1))}
    F["battery"]["laws"] = len(V1)
    F["battery"]["names"] = vnames
    F["step1"]["family F1"] = {v1name(v) if v != "golden" else "lognormal, 48 h": round(EL[v], 3) for v in V1}
    F["step1"]["family F2"] = {v1name(v) if v != "golden" else "lognormal, 48 h": round(CATCH[v]["GL"], 3) for v in V1}
    # the 2021 to 2026 average transits carried through (the hurried transits route)
    avg = {N[k]: C.discharges(W, k, CATCH["golden"][k], PPV["golden"][k], TR["mean"][k]) for k in KEYS}
    F["average transits route"] = {"totals": {a: round(b, 1) for a, b in avg.items()}, "call": call_of(avg),
                                   "moved": {a: t for a, t in call_of(avg).items() if t != call[a]}}
    # route 6: the last twelve months grown a year by the fitted trend
    F["step3"]["last12 exact"] = {N[k]: int(round(TR["last12"][k])) for k in ("CA", "DU")}
    F["step3"]["last12 growth"] = {N[k]: round(TR["last12"][k] / float(W[k]["tr"][-12:].sum()), 3) for k in ("CA", "DU")}
    # the survival-corrected verification-flight route (filed, not graded): confirmed over the flights' expected
    # finds, each flight finding a genuine slick at the sighting rate times its remaining life after the report
    th_g = B["th_g"]
    fl, fl_tot, night = {}, {}, 0
    for k in KEYS:
        w = W[k]
        v = w["ver"]
        se = C.surv_eq("lognormal", th_g, w["delay"][v])
        fl[k] = float(w["conf"].sum() / np.sum(C.P_SEE * se))
        fl_tot[N[k]] = C.discharges(W, k, CATCH["golden"][k], fl[k], TR["golden"][k])
        hod = np.mod(w["a_t"][v] + w["delay"][v], 24.0)
        night += int(((hod < 8.0) | (hod >= 16.0)).sum())
    nver = sum(int(W[k]["ver"].sum()) for k in KEYS)
    F["flight route"] = {"share": {N[k]: round(fl[k], 3) for k in KEYS}, "totals": {a: round(b, 1) for a, b in fl_tot.items()},
                         "call": call_of(fl_tot), "same call": call_of(fl_tot) == call,
                         "flights": nver, "outside 08 to 16": night,
                         "verified": {N[k]: int(W[k]["ver"].sum()) for k in KEYS},
                         "confirmed": {N[k]: int(W[k]["conf"].sum()) for k in KEYS},
                         "raw share": {N[k]: round(float(W[k]["conf"].sum() / W[k]["ver"].sum()), 3) for k in KEYS}}
    # the naming rate of genuine slicks per sector in place of one for the record
    ah = C.a_hat(W)
    qk, pk, chi = {}, {}, 0.0
    for k in KEYS:
        w = W[k]
        cm = w["conf"]
        n, x, c = int(cm.sum()), int(w["match"][cm].sum()), C.chance_rate(w)
        qk[N[k]] = (x - n * c) / (n * (1 - c))
        pk[N[k]] = (float(w["match"].mean()) - c) / (qk[N[k]] * (1 - c))
        p = c + (1 - c) * ah
        chi += (x - n * p) ** 2 / (n * p * (1 - p))
    pval = math.exp(-chi / 2) * (1 + chi / 2 + (chi / 2) ** 2 / 2)      # chi-square on 6 df, upper tail
    F["naming per sector"] = {"rate": {a: round(b, 3) for a, b in qk.items()},
                              "genuine share": {a: round(b, 3) for a, b in pk.items()},
                              "Fenwick Shoal named of confirmed": [int((W["FE"]["match"] & W["FE"]["conf"]).sum()),
                                                                   int(W["FE"]["conf"].sum())],
                              "chi-square": round(chi, 2), "df": 6, "p": round(pval, 2), "pooled rate": round(ah, 3),
                              "Fenwick Shoal shown": round(pk["Fenwick Shoal"], 2)}
    # perturbations of the fitted inputs (the attribution share, the catch, the transits)
    pert = []
    for lab, fa, fc, ft in (("attribution share -10%", 0.9, 1, 1), ("attribution share +10%", 1.1, 1, 1),
                            ("radar's catch -5%", 1, 0.95, 1), ("radar's catch +5%", 1, 1.05, 1),
                            ("2027 transits -3%", 1, 1, 0.97), ("2027 transits +3%", 1, 1, 1.03)):
        tt = {N[k]: C.discharges(W, k, CATCH["golden"][k] * fc, min(1.0, PPV["golden"][k] / fa), TR["golden"][k] * ft)
              for k in KEYS}
        pert.append({"input": lab, "answer": call_list(tt), "totals": {a: round(b, 1) for a, b in tt.items()}})
    F["perturbations"] = pert
    F["prices"] = {"golden": 100, "one hard step lost": 58, "both hard steps lost": 30, "reflex": 30,
                   "rigorous": 30, "generous": 44, "calibrated": 30, "cutoff": 30, "hedge": 30}
    F["seed"] = C.SEED
    F["conventions"] = {"miss per usable scene": round(1 - C.P_DET, 2), "wind window": list(C.WIN), "lines": C.LINES}
    F["dedup"] = meta["duplicate alert rows"]
    F["offset rows"] = meta["alert rows with an offset"]

    # ---------------------------------------------------------------- effort.json
    def fval(fid, key):
        f = figs[fid]
        own = {"R1": "S1", "R2": "S2"}.get(f["step"])
        if key == "reflex":
            return round(f["lattice"]["S1+S2"], 4) if own else round(f["golden"], 4)
        return round(f["routes"][key], 4)

    def by_sector(ids, key):
        return {(N[FIG_SECTOR[i]] if FIG_SECTOR[i] else "all sectors"): (fval(i, key) if key != "golden" else
                                                                       round(figs[i]["golden"], 4)) for i in ids}

    def bands(ids):
        return {(N[FIG_SECTOR[i]] if FIG_SECTOR[i] else "all sectors"): [round(b, 4) for b in figs[i]["band"]]
                for i in ids}

    gold = {s: by_sector(ids, "golden") for s, ids in (("R2", ("F1", "F2")), ("R4", ("F3", "F4")),
                                                       ("R5", ("F5", "F6")))}
    F["effort R2"], F["effort R4"], F["effort R5"] = gold["R2"], gold["R4"], gold["R5"]
    med = {n: lt[n]["median h"] for n in lt}
    v1 = [med[v] for v in ("golden", "v_weibull", "v_w36", "v_24", "v_36", "v_w24")]
    r1g = {"median life h": med["golden"]}
    r1b = {"median life h": [round(min(v1) * 0.97, 2), round(max(v1) * 1.03, 2)]}
    a_fam = [C.a_hat(W, cols) for cols in (tuple(range(0, 10)), tuple(range(10, 20)), tuple(range(5, 15)),
                                           tuple(range(0, 20, 2)), tuple(range(1, 20, 2)))] + [C.a_hat(W)]
    r3g = {"attribution": round(C.a_hat(W), 4)}
    r3b = {"attribution": [round(min(a_fam) * 0.97, 4), round(max(a_fam) * 1.03, 4)]}
    F["effort R1"], F["effort R3"] = r1g, r3g
    F["effort R6"] = call_list(golden)
    reflex_call = call_list(lat["S1+S2"])
    hedge_call = call_list(rr["hedge"])
    results = [
        {"id": "R1", "name": "the residual-life law of the found slicks inverted to the lifetime of counted slicks",
         "graded_as": "Step 1 working (Step-by-Step only)", "figure": "effort R1", "depends": [], "golden": r1g,
         "bands": r1b, "precedent": ["L14", "L28"],
         "passes": {"quick": {"median life h": med["hurried"]}, "careful": {"median life h": med["hurried"]},
                    "thorough": r1g}},
        {"id": "R2", "name": "the share of counted slicks lasting 12 hours or more and Glasson Outer's catch",
         "graded_as": "Independent step 1 result", "step": "step1", "figure": "effort R2", "depends": ["R1"],
         "independent": "the step's own files", "golden": gold["R2"], "bands": bands(("F1", "F2")),
         "precedent": ["L11", "L14"],
         "passes": {"quick": by_sector(("F1", "F2"), "hedge"), "careful": by_sector(("F1", "F2"), "reflex"),
                    "thorough": gold["R2"]}},
        {"id": "R3", "name": "the chance rate from the shifted-date runs and the netted matched share of confirmed oil",
         "graded_as": "Step 2 working (Step-by-Step only)", "figure": "effort R3", "depends": [], "golden": r3g,
         "bands": r3b,
         "passes": {"quick": {"attribution": round(C.a_hat(W, net=False), 4)}, "careful": r3g, "thorough": r3g}},
        {"id": "R4", "name": "the genuine share of Avon Lane's and Brannock Deep's alerts", "graded_as":
            "Independent step 2 result", "step": "step2", "figure": "effort R4", "depends": ["R3"],
         "independent": "the step's own files", "golden": gold["R4"], "bands": bands(("F3", "F4")),
         "precedent": ["L47", "L71"],
         "passes": {"quick": by_sector(("F3", "F4"), "hedge"), "careful": by_sector(("F3", "F4"), "reflex"),
                    "thorough": gold["R4"]}},
        {"id": "R5", "name": "the 2027 transits of Carrick Inshore and Dunmore Lane", "graded_as":
            "Independent step 3 result", "step": "step3", "figure": "effort R5", "depends": [],
         "golden": gold["R5"], "bands": bands(("F5", "F6")),
         "passes": {"quick": by_sector(("F5", "F6"), "hedge"), "careful": by_sector(("F5", "F6"), "reflex"),
                    "thorough": gold["R5"]}},
        {"id": "R6", "name": "each sector's 2027 patrol tier", "graded_as": "Recommendation", "figure": "effort R6",
         "depends": ["R2", "R4", "R5"], "golden": call_list(golden), "precedent": ["L28", "L11"],
         "passes": {"quick": hedge_call, "careful": reflex_call, "thorough": call_list(golden)}},
    ]
    stump_names = {"S1": "the tracking log fitted as the residual life of slicks found alive and inverted to the "
                         "lifetime, carried through each sector's scene schedule, not the re-sightings read as lives",
                   "S2": "the genuine share netted for the chance vessel matches the shifted-date runs show and "
                         "scaled by the matched share of confirmed oil, not the named-vessel or confirmed share"}
    moved = {"S1": ["R1", "R2"], "S2": ["R3", "R4"]}
    lat_calls = {key: call_list(v) for key, v in lat.items()}
    judg = []
    for i, s in enumerate(("S1", "S2"), 1):
        judg.append({"id": "J%d" % i, "name": stump_names[s], "kind": "stump", "step": "step%d" % i,
                     "precedent": spec["stumps"][s]["precedents"],
                     "dropped": {"answer": lat_calls[s], "results_moved": moved[s]},
                     "alone": {"answer": lat_calls["S2" if s == "S1" else "S1"], "results_rescued": moved[s]}})
    judg += [{"id": "J3", "name": "the re-processed alert deliveries dropped by alert id", "kind": "reflex",
              "step": "step2", "precedent": ["R01"]},
             {"id": "J4", "name": "the 2023 deliveries' local times put back on UTC through the scene catalogue",
              "kind": "reflex", "step": "step2", "precedent": ["R29"]},
             {"id": "J5", "name": "the lane codes renamed at the scheme summed to sector totals", "kind": "reflex",
              "step": "step3", "precedent": ["R01"]}]
    routes = [{"name": "the golden", "answer": call_list(golden), "golden": True}]
    routes += [{"name": "lattice " + k, "answer": v} for k, v in sorted(lat_calls.items())]
    routes += [{"name": "run route " + k, "answer": call_list(v)} for k, v in sorted(rr.items())]
    E = {"rubric": "v6",
         "steps": {"step1": {"title": "how long a slick lasts and the share of each sector's discharges the radar "
                                      "reported", "hard": True, "share": 27.5},
                   "step2": {"title": "the share of each sector's radar alerts that were genuine oil", "hard": True,
                             "share": 27.5},
                   "step3": {"title": "each sector's 2027 transits after the July 2025 scheme", "hard": False,
                             "share": 20.0}},
         "results": results,
         "hints": [{"sentence": spec["stumps"][s]["said_out_loud"], "rescues": moved[s]} for s in ("S1", "S2")],
         "routes": routes,
         "factorial": {"golden_answer": call_list(golden), "reflex_route": {"answer": reflex_call},
                       "profile": "each", "judgments": judg,
                       "pairs": [{"steps": ["step1", "step2"], "answer": lat_calls["S1+S2"]}]},
         "forcing": {"kind": "set", "golden_answer": call_list(golden),
                     "golden_family": [{"name": "battery variant %d" % (i + 1), "answer": c}
                                       for i, c in enumerate(fam_calls)],
                     "shortcuts": [{"name": k, "answer": v} for k, v in sorted(lat_calls.items())],
                     "perturbations": [{"input": p["input"], "answer": p["answer"]} for p in pert]},
         "core_prices": {"golden": 100, "S1": 58, "S2": 58, "S1+S2": 30, "reflex": 30}}
    return F, E, spec, B, printout


def write():
    F, E, spec, B, printout = compute()
    with open(os.path.join(HERE, "figures.json"), "w") as f:
        json.dump(F, f, indent=1, sort_keys=True)
        f.write("\n")
    with open(os.path.join(HERE, "effort.json"), "w") as f:
        json.dump(E, f, indent=1, sort_keys=True)
        f.write("\n")
    return F, E, spec, B, printout


if __name__ == "__main__":
    F, E, spec, B, printout = write()
    print("call:", F["call"])
    for fid, f in sorted(F["figures"].items()):
        print(fid, f["sector"], f["shown"], f["band shown"], "own stump lost", f["own stump lost"], f["routes"])
    print("falsification:", F["falsification"])
    print("nearest:", F["nearest"])
    print(printout.strip().splitlines()[-1])
