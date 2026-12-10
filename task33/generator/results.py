"""Every figure the answer blocks and the golden files state, computed from the cut pack: reader.py parses target/
into the arrays core.py's estimators take, core.py's own world-builders and level functions are pointed at those
arrays (the 2027 truth columns stay the world's, for corelib's truth check only), and core.main() runs on the pack:
the golden, the lattice, the battery, the run routes, the referee and corelib's verdict. Writes figures.json and
effort.json from the same objects.

    python3 task33/generator/results.py            -> generator/figures.json, generator/effort.json, core_on_pack.txt
"""
import contextlib
import io
import itertools
import json
import math
import os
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
TOWNS = C.TOWNS


@contextlib.contextmanager
def on_pack(R=None):
    """core.py's module state pointed at the pack; restored on exit."""
    R = R or reader.read_all()
    CW0, RW0, PW0 = WD.WORLD()
    LV = WD.LEVELS()
    saved = {n: getattr(C, n) for n in ("T_REC", "C_REC", "CAMPAIGNS", "PLAN_2027", "SILT", "D_BASE", "DESIGN_DEPTH",
                                        "coastal_world", "river_world", "pluvial_world", "alert_level", "warn_level",
                                        "pluv_level", "river_truth")}
    inst0 = {k: C.PLUV[k]["inst"] for k in C.PLUV}
    tide, ch, lv = R["tides"], R["channel"], R["levels"]
    CW = {}
    for k in C.COAST:
        m, v = tide["msl"][k]
        off = WD.TIDE[k][2]
        CW[k] = dict(hw=tide["hw"][k], months=m, mm=v, Hf=CW0[k]["Hf"], mf=CW0[k]["mf"] + off,
                     sbw=CW0[k]["sbw"], sbs=CW0[k]["sbs"])
    RW = {k: {a: R["rivers"][k][a] for a in ("year", "fr", "x", "y")} for k in C.RIVER}
    PW = {}
    for k in C.PLUV:
        w = R["rain"][k]
        PW[k] = dict(t=w["t"], rec=w["rec"], rec_bin=w["rec_bin"], true60=w["true60"], chk_t=w["chk_t"], chk_i=w["chk_i"],
                     chk_v=w["chk_v"], big60=PW0[k]["big60"])
    orig_truth = C.river_truth
    try:
        C.T_REC, C.C_REC = tide["T"], tide["C"]
        C.CAMPAIGNS, C.PLAN_2027, C.SILT = ch["campaigns"], ch["plan"], ch["silt"]
        C.D_BASE, C.DESIGN_DEPTH = ch["base"], ch["design"]
        C.coastal_world = lambda: CW
        C.river_world = lambda: RW
        C.pluvial_world = lambda: PW
        C.alert_level = lambda k, W: lv["AL"][k]
        C.warn_level = lambda k: R["rivers"][k]["wl"]
        C.pluv_level = lambda k, W: lv["TL"][k]
        C.river_truth = lambda k, wl: orig_truth(k, LV["WL"][k])     # the 2027 truth on the world's own scale
        for k in C.PLUV:
            C.PLUV[k]["inst"] = R["rain"][k]["inst"]
        yield R, CW, RW, PW
    finally:
        for n, v in saved.items():
            setattr(C, n, v)
        for k in C.PLUV:
            C.PLUV[k]["inst"] = inst0[k]


def run_core(R=None):
    """core.main() on the pack: (spec, printout, exit)."""
    got = {}
    real = corelib.run

    def grab(spec):
        got["spec"] = spec
        return real(spec)

    buf = io.StringIO()
    with on_pack(R):
        corelib.run = grab
        try:
            with contextlib.redirect_stdout(buf):
                code = C.main()
        finally:
            corelib.run = real
    return got["spec"], buf.getvalue(), code


def run_core_world():
    got = {}
    real = corelib.run
    corelib.run = lambda spec: (got.__setitem__("spec", spec), 0)[1]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            C.main()
    finally:
        corelib.run = real
    return got["spec"]


# =============================================================================================== the figures
def r2(v):
    return round(float(v), 2)


def call_of(tot_by_name, line=C.LINE):
    return sorted(n for n, v in tot_by_name.items() if v >= line)


def band_text(b):
    return "%.2f to %.2f" % (math.floor(b[0] * 100) / 100.0, math.ceil(b[1] * 100) / 100.0)


def compute():
    R = reader.read_all()
    spec, printout, code = run_core(R)
    assert code == 0, "core.py on the pack: " + [l for l in printout.splitlines() if l.startswith("FAIL")][0]
    F = {}
    lv = R["levels"]
    with on_pack(R) as (_, CW, RW, PW):
        AL, TL = lv["AL"], lv["TL"]
        WL = {k: R["rivers"][k]["wl"] for k in C.RIVER}

        def coast(k, **kw):
            if k not in C.COAST:
                return 0.0
            if not C.COAST[k]["deep"] and kw.get("kind", "golden") in ("golden", "design"):
                kw = dict(kw, kind="const")
            return C.coastal_est(CW[k], AL[k], **kw)

        def river(k, kind="golden", **kw):
            if k not in C.RIVER:
                return 0.0
            if k in ("F", "H"):
                return C.river_est(RW[k], WL[k], "long", **{a: b for a, b in kw.items() if a in ("tail", "local")})
            return C.river_est(RW[k], WL[k], kind, **kw)

        def pluv(k, kind="golden", **kw):
            return C.pluv_est(PW[k], C.PLUV[k], TL[k], kind, **kw)

        G = {k: (coast(k), river(k), pluv(k)) for k in TOWNS}
        tot = {N[k]: sum(G[k]) for k in TOWNS}
        call = call_of(tot)
        # each step's working figures
        amp = {}
        for k in ("B", "C", "D"):
            msl = C.msl_fit(CW[k])
            tq, aq = C.quarter_amps(CW[k], msl)
            dq = C.survey_depth(tq)
            b, a0 = np.polyfit(dq, aq, 1)
            _, af = C.tide_model(CW[k], "golden", msl=msl)
            _, ao = C.tide_model(CW[k], "office", msl=msl)
            _, al_ = C.tide_model(CW[k], "latest", msl=msl)
            forms = [float(np.polyfit(np.log(dq), aq, 1)[0] / np.mean(dq)), float(b)]
            amp[N[k]] = {"slope m per m": float(b), "quarters": int(tq.size), "r": float(np.corrcoef(dq, aq)[0, 1]),
                         "2027 mean amplitude m": float(np.mean(af)), "office amplitude m": float(ao[0]),
                         "latest year amplitude m": float(al_[0]), "slope forms": forms}
        depth2027 = float(np.mean(C.depth(C.T_FWD)))
        depth2026 = float(np.mean(C.depth(np.linspace(2026.0, 2027.0, 400))))
        rivx = {}
        for k in ("B", "E"):
            w = RW[k]
            ov, fr = w["year"] >= C.OV0, w["fr"]
            xo, yo, xl = w["x"][ov & fr], w["y"][ov & fr], w["x"][fr & ~ov]
            mx, sx_ = float(np.mean(xo)), float(np.std(xo, ddof=1))
            my, sy = float(np.mean(yo)), float(np.std(yo, ddof=1))
            rho = float(np.corrcoef(xo, yo)[0, 1])
            y_move = my + sy / sx_ * (xl - mx)
            y_ols = my + rho * sy / sx_ * (xl - mx)
            e_move, e_ols = np.concatenate([yo, y_move]), np.concatenate([yo, y_ols])
            rivx[N[k]] = {"paired floods": int(yo.size), "extended floods": int(xl.size),
                          "town-only floods": int(np.sum(ov & ~fr)), "correlation": rho,
                          "move sd": float(np.std(e_move, ddof=1)), "move mean": float(np.mean(e_move)),
                          "ols sd": float(np.std(e_ols, ddof=1)), "ols mean": float(np.mean(e_ols)),
                          "town own sd": sy, "town own mean": my,
                          "frontal per year": float(e_move.size / (C.Y1 - C.Y0)),
                          "town-only per year": float(np.sum(ov & ~fr) / (C.Y1 - C.OV0)),
                          "ols town-only kept": 0}
        wear = {}
        for k in TOWNS:
            w, p = PW[k], C.PLUV[k]
            kf = C.fit_k(w, p, "anchored")
            kl = C.fit_k(w, p, "linear")
            km = C.fit_k(w, p, "mean")
            wear[N[k]] = {"wear per year": float(kf(p["inst"] + 1.0) - C.K_MAKER),
                          "free wear per year": float(kl(p["inst"] + 1.0) - kl(p["inst"])),
                          "free renewal loss": float(kl(p["inst"])),
                          "loss end 2026": float(kf(2027.0)), "checks' average loss": float(km(2027.0)[()]),
                          "storms": int(w["t"].size), "checks": int(w["chk_t"].size),
                          "renewal": float(p["inst"])}
        # routes and valid routes, step by step
        hourly = {N[k]: pluv(k, kind="hourly") for k in ("C", "E")}
        valid = {
            "log depth relation": {N[k]: coast(k, form="log") for k in ("B", "C")},
            "quadratic depth relation": {N[k]: coast(k, form="quad") for k in ("B", "C")},
            "monthly analyses": {N[k]: coast(k, per=12) for k in ("B", "C")},
            "MOVE.2": {N[k]: river(k, kind="move2") for k in ("B", "E")},
            "empirical exceedance": {N[k]: river(k, tail="emp", local="emp") for k in ("B", "E")},
            "free straight wear": {N[k]: pluv(k, form="linear") for k in ("C", "E")},
            "empirical 60-minute tail": {N[k]: pluv(k, tail="emp") for k in ("C", "E")},
            "5-minute inversion": {N[k]: pluv(k, grain=5) for k in ("C", "E")},
        }
        binned = {}
        for k in ("C", "E"):
            w = dict(PW[k])
            w["rec"] = w["rec_bin"]
            binned[N[k]] = C.pluv_est(w, C.PLUV[k], TL[k])
        valid["tips binned by the minute"] = binned
        nominal = {N[k]: pluv(k, kind="nominal") for k in TOWNS}
        maker = {N[k]: pluv(k, kind="maker") for k in ("C", "E")}
        office = {N[k]: coast(k, kind="office") for k in ("B", "C", "D")}
        latest = {N[k]: coast(k, kind="latest") for k in ("B", "C")}
        design = {N[k]: coast(k, kind="design") for k in ("B", "C", "D")}
        ols = {N[k]: river(k, kind="ols") for k in ("B", "E")}
        ols_noise = {N[k]: river(k, kind="ols_noise") for k in ("B", "E")}
        direct = {N[k]: river(k, kind="direct") for k in ("B", "E")}
        held = {N[k]: pluv(k, form="mean") for k in ("C", "E")}
        coast_direct = {N[k]: C.coastal_direct(CW[k], AL[k]) for k in ("B", "C")}
        # perturbations of the fitted inputs
        pert = []
        for lab, name, fac in (("siltation rate -20%", "SILT", 0.8), ("siltation rate +20%", "SILT", 1.2),
                               ("new-bucket loss -20%", "K_MAKER", 0.8), ("new-bucket loss +20%", "K_MAKER", 1.2)):
            old = getattr(C, name)
            setattr(C, name, old * fac)
            try:
                tt = {N[k]: coast(k) + river(k) + pluv(k) for k in TOWNS}
            finally:
                setattr(C, name, old)
            pert.append({"input": lab, "answer": call_of(tt), "totals": {a: r2(b) for a, b in tt.items()}})

    figs = {f["id"]: f for f in spec["figures"]}
    lat = spec["lattice"]
    rr = spec["run_routes"]
    members = spec["members"]
    nfam = len(next(iter(members.values()))["family"])
    fam_calls = [sorted(n for n in members if members[n]["family"][i] >= C.LINE) for i in range(nfam)]
    calls = {key: call_of(v) for key, v in lat.items()}
    run_calls = {key: call_of(v) for key, v in rr.items()}
    refusals = [l.strip() for l in printout.split("battery refusals:")[1].split("\n\n")[0].splitlines() if l.strip()]
    ref = spec["referee"]
    gold_err = abs(ref["golden"] - ref["truth"])

    F["call"] = call
    F["call sentence"] = ", ".join(call[:-1]) + " and " + call[-1]
    F["off the list"] = [N[k] for k in TOWNS if N[k] not in call]
    F["line"] = C.LINE
    F["towns"] = {N[k]: {"coastal alert tides": r2(G[k][0]), "river alert floods": r2(G[k][1]),
                         "surface-water alert storms": r2(G[k][2]), "total": r2(sum(G[k]))} for k in TOWNS}
    F["towns raw"] = {N[k]: [float(v) for v in G[k]] for k in TOWNS}
    F["figures"] = {fid: {"golden": round(f["golden"], 4), "shown": r2(f["golden"]), "band": [round(b, 4) for b in f["band"]],
                          "band shown": band_text(f["band"]), "step": f["step"],
                          "own stump lost": round(f["lattice"][{"R1": "S1", "R2": "S2", "R3": "S3"}[f["step"]]], 4),
                          "own stump lost shown": r2(f["lattice"][{"R1": "S1", "R2": "S2", "R3": "S3"}[f["step"]]]),
                          "routes": {a: (r2(b) if b is not None else None) for a, b in f["routes"].items()},
                          "family range": [r2(min(f["family"])), r2(max(f["family"]))]}
                    for fid, f in figs.items()}
    F["lattice totals"] = {key: {a: r2(b) for a, b in v.items()} for key, v in lat.items()}
    F["lattice calls"] = calls
    F["run routes"] = {key: {a: r2(b) for a, b in v.items()} for key, v in rr.items()}
    F["run route calls"] = run_calls
    F["battery"] = {"variants": nfam, "calls agreeing": sum(1 for c in fam_calls if c == call),
                    "spread by town": {n: r2(max(abs(v - members[n]["golden"]) for v in members[n]["family"]))
                                       for n in members}}
    F["battery calls"] = fam_calls
    F["nearest approach"] = {n: r2(members[n]["golden"] - C.LINE) for n in members}
    F["refusals"] = refusals
    F["referee"] = {"truth": r2(ref["truth"]), "golden": r2(ref["golden"]), "golden error": r2(gold_err),
                    "rivals": {a: r2(b) for a, b in ref["rivals"].items()},
                    "rival errors": {a: r2(abs(b - ref["truth"])) for a, b in ref["rivals"].items()},
                    "storms": int(np.sum(~np.isnan(R["rain"]["G"]["true60"])))}
    F["hourly"] = {a: r2(b) for a, b in hourly.items()}
    F["valid routes"] = {a: {n: r2(v) for n, v in b.items()} for a, b in valid.items()}
    F["shortcuts"] = {"office tables": {a: r2(b) for a, b in office.items()},
                      "latest year": {a: r2(b) for a, b in latest.items()},
                      "design depth": {a: r2(b) for a, b in design.items()},
                      "last five years counted": {a: r2(b) for a, b in coast_direct.items()},
                      "ordinary regression": {a: r2(b) for a, b in ols.items()},
                      "regression with its residual spread": {a: r2(b) for a, b in ols_noise.items()},
                      "town gauge's own years": {a: r2(b) for a, b in direct.items()},
                      "tips as logged": {a: r2(b) for a, b in nominal.items()},
                      "maker's correction": {a: r2(b) for a, b in maker.items()},
                      "checks' average loss held": {a: r2(b) for a, b in held.items()},
                      "checks' average loss on the hour": {a: r2(b) for a, b in hourly.items()}}
    F["tide"] = {"amplitude": {a: {c: (round(d, 5) if isinstance(d, float) else d) for c, d in b.items()}
                               for a, b in amp.items()},
                 "2027 mean depth m": r2(depth2027), "2026 mean depth m": r2(depth2026),
                 "siltation m per year": r2(R["channel"]["silt"]), "plan depth m": R["channel"]["plan"][0][1],
                 "design depth m": R["channel"]["design"], "alert levels": lv["AL"],
                 "cycles kept": int(R["tides"]["C"].size), "duplicate rows": R["tides"]["duplicates"]}
    F["river"] = {"extension": {a: {c: (round(d, 4) if isinstance(d, float) else d) for c, d in b.items()}
                                for a, b in rivx.items()},
                  "warning flows": {N[k]: v[1] for k, v in lv["WQ"].items()}, "record years": C.Y1 - C.Y0,
                  "town years": C.Y1 - C.OV0}
    F["rain"] = {"wear": {a: {c: (round(d, 6) if isinstance(d, float) else d) for c, d in b.items()}
                          for a, b in wear.items()},
                 "thresholds": {N[k]: v for k, v in lv["TL"].items()}, "maker loss": C.K_MAKER,
                 "duplicate tips": R["rain_meta"]["duplicates"], "tips on UTC+1": R["rain_meta"]["shifted"]}
    F["conventions"] = {"mm a tip": C.TIP, "storm gap hours": 6, "flood separation hours": 72,
                        "pairing window hours": 48, "tail from share of threshold": 0.55,
                        "surge tail percentile": 97, "capital campaigns": len(R["channel"]["campaigns"]),
                        "first upstream year": C.Y0, "the list line": C.LINE}
    F["perturbations"] = pert
    F["prices"] = {"golden": 100, "one hard step lost": 75, "two hard steps lost": 35, "reflex": 10}
    F["steps left out"] = {"S1": lat["S1"], "S2": lat["S2"], "S3": lat["S3"]}

    # ------------------------------------------------------------------------------------- effort.json
    def fig_dict(ids, key):
        return {N[{"F1": "B", "F2": "C", "F3": "B", "F4": "E", "F5": "C", "F6": "E"}[i]]: figs[i][key] for i in ids}

    TOWN_OF = {"F1": "B", "F2": "C", "F3": "B", "F4": "E", "F5": "C", "F6": "E"}

    def route_fig(ids, key):
        return {N[TOWN_OF[i]]: round(figs[i]["lattice"][key] if key in figs[i]["lattice"] else figs[i]["routes"][key], 4)
                for i in ids}

    def bands(ids):
        return {N[TOWN_OF[i]]: [round(b, 4) for b in figs[i]["band"]] for i in ids}

    gold = {s: {N[TOWN_OF[i]]: round(figs[i]["golden"], 4) for i in ids}
            for s, ids in (("R2", ("F1", "F2")), ("R4", ("F3", "F4")), ("R6", ("F5", "F6")))}
    F["effort R2"], F["effort R4"], F["effort R6"] = gold["R2"], gold["R4"], gold["R6"]
    r1g = {n: round(amp[n]["slope m per m"], 5) for n in ("Brackley Quay", "Carran")}
    r1b = {n: [round(min(amp[n]["slope forms"]) * 0.8, 5), round(max(amp[n]["slope forms"]) * 1.2, 5)] for n in r1g}
    r3g = {}
    r3b = {}
    for n in ("Brackley Quay", "Elmsford"):
        x = rivx[n]
        r3g[n + " sd"] = round(x["move sd"], 4)
        r3g[n + " mean"] = round(x["move mean"], 4)
        r3b[n + " sd"] = [round(x["move sd"] - 0.02, 4), round(x["move sd"] + 0.02, 4)]
        r3b[n + " mean"] = [round(x["move mean"] - 0.03, 4), round(x["move mean"] + 0.03, 4)]
    r5g = {n: round(wear[n]["wear per year"], 6) for n in ("Carran", "Elmsford")}
    r5b = {n: [round(min(wear[n]["wear per year"], wear[n]["free wear per year"]) * 0.85, 6),
               round(max(wear[n]["wear per year"], wear[n]["free wear per year"]) * 1.15, 6)] for n in r5g}
    F["effort R1"], F["effort R3"], F["effort R5"], F["effort R7"] = r1g, r3g, r5g, call
    hedge_fig = lambda ids: {N[TOWN_OF[i]]: round(figs[i]["routes"]["hedge"], 4) for i in ids}
    reflex_fig = lambda ids: {N[TOWN_OF[i]]: round(figs[i]["lattice"]["S1+S2+S3"], 4) for i in ids}
    results = [
        {"id": "R1", "name": "the quarterly tidal amplitude against the surveyed channel depth", "graded_as":
            "Step 1 working (Step-by-Step only)", "figure": "effort R1", "depends": [], "golden": r1g, "bands": r1b,
         "passes": {"quick": {n: 0.0 for n in r1g}, "careful": r1g, "thorough": r1g}},
        {"id": "R2", "name": "expected 2027 coastal alert tides", "graded_as": "Step 1 result", "step": "step1",
         "figure": "effort R2", "depends": ["R1"], "independent": "the step's own files", "golden": gold["R2"],
         "bands": bands(("F1", "F2")), "precedent": ["L120", "L100"],
         "passes": {"quick": hedge_fig(("F1", "F2")), "careful": reflex_fig(("F1", "F2")), "thorough": gold["R2"]}},
        {"id": "R3", "name": "the young gauges' flood record extended, tributary floods kept", "graded_as":
            "Step 2 working (Step-by-Step only)", "figure": "effort R3", "depends": [], "golden": r3g, "bands": r3b,
         "partly_share": 0.75, "precedent": ["L20", "L121"],
         "passes": {"quick": {n + s: round(rivx[n]["town own " + s.strip()], 4) for n in ("Brackley Quay", "Elmsford")
                              for s in (" sd", " mean")},
                    "careful": {n + s: round(rivx[n]["ols " + s.strip()], 4) for n in ("Brackley Quay", "Elmsford")
                                for s in (" sd", " mean")},
                    "thorough": r3g}},
        {"id": "R4", "name": "expected 2027 river alert floods", "graded_as": "Step 2 result", "step": "step2",
         "figure": "effort R4", "depends": ["R3"], "golden": gold["R4"], "bands": bands(("F3", "F4")),
         "precedent": ["L20", "N25"],
         "passes": {"quick": hedge_fig(("F3", "F4")), "careful": reflex_fig(("F3", "F4")), "thorough": gold["R4"]}},
        {"id": "R5", "name": "each rain gauge's tip loss path from its pivot renewal", "graded_as":
            "Step 3 working (Step-by-Step only)", "figure": "effort R5", "depends": [], "golden": r5g, "bands": r5b,
         "passes": {"quick": {n: 0.0 for n in r5g}, "careful": r5g, "thorough": r5g}},
        {"id": "R6", "name": "expected 2027 surface-water alert storms", "graded_as": "Step 3 result", "step": "step3",
         "figure": "effort R6", "depends": ["R5"], "golden": gold["R6"], "bands": bands(("F5", "F6")),
         "precedent": ["L114", "L28"],
         "passes": {"quick": hedge_fig(("F5", "F6")), "careful": reflex_fig(("F5", "F6")), "thorough": gold["R6"]}},
        {"id": "R7", "name": "the 2027 frequent-alert list", "graded_as": "Recommendation", "figure": "effort R7",
         "depends": ["R2", "R4", "R6"], "golden": call, "precedent": ["L11"],
         "passes": {"quick": run_calls["hedge"], "careful": calls["S1+S2+S3"], "thorough": call}},
    ]
    stump_names = {"S1": "the 2027 tide read off the amplitude's fitted relation to the surveyed depth at the plan's "
                         "11.5 m, not the office's 2022 constants or the latest year",
                   "S2": "the young town gauges extended on the 40-year upstream gauge with a variance-keeping line and "
                         "the town-only floods at their own rate, not an ordinary regression on paired peaks",
                   "S3": "each bucket's loss path from the manual's new-bucket figure at the pivot's renewal along the "
                         "wear the field checks show, inverted minute by minute, not the tips, the maker's figure or "
                         "one average loss"}
    step_of = {"S1": "step1", "S2": "step2", "S3": "step3"}
    moved = {"S1": ["R1", "R2"], "S2": ["R3", "R4"], "S3": ["R5", "R6"]}
    alone_key = {"S1": "S2+S3", "S2": "S1+S3", "S3": "S1+S2"}
    judg = []
    for i, s in enumerate(("S1", "S2", "S3"), 1):
        judg.append({"id": "J%d" % i, "name": stump_names[s], "kind": "stump", "step": step_of[s],
                     "precedent": spec["stumps"][s]["precedents"],
                     "dropped": {"answer": calls[s], "results_moved": moved[s]},
                     "alone": {"answer": calls[alone_key[s]], "results_rescued": moved[s]}})
    judg += [{"id": "J4", "name": "the modem retries' repeated high waters and the re-uploaded tips dropped", "kind": "reflex",
              "step": "step1", "precedent": ["R01"]},
             {"id": "J5", "name": "Dunlin Bay's old gauge zero reduced to chart datum by the register", "kind": "reflex",
              "step": "step1", "precedent": ["R19"]},
             {"id": "J6", "name": "the loggers' UTC+1 spells put back on UTC and the field checks' mm/min rates put in mm/h",
              "kind": "reflex", "step": "step3", "precedent": ["R29"]},
             {"id": "J7", "name": "the former station codes mapped through the river gauge register", "kind": "reflex",
              "step": "step2", "precedent": ["R01"]}]
    pairs = [{"steps": ["step1", "step2"], "answer": calls["S1+S2"]}, {"steps": ["step1", "step3"], "answer": calls["S1+S3"]},
             {"steps": ["step2", "step3"], "answer": calls["S2+S3"]}]
    routes = [{"name": "the golden", "answer": call, "golden": True}]
    routes += [{"name": "lattice " + k, "answer": v} for k, v in sorted(calls.items())]
    routes += [{"name": "run route " + k, "answer": v} for k, v in sorted(run_calls.items())]
    E = {"rubric": "v6",
         "steps": {"step1": {"title": "the 2027 coastal alert tides on the redredged firth", "hard": True, "share": 25},
                   "step2": {"title": "the 2027 river alert floods at the young town gauges", "hard": True, "share": 25},
                   "step3": {"title": "the 2027 surface-water alert storms from the tips", "hard": True, "share": 25}},
         "results": results,
         "hints": [{"sentence": spec["stumps"][s]["said_out_loud"], "rescues": moved[s]} for s in ("S1", "S2", "S3")],
         "routes": routes,
         "factorial": {"golden_answer": call, "reflex_route": {"answer": calls["S1+S2+S3"]}, "profile": "pairs",
                       "judgments": judg, "pairs": pairs},
         "forcing": {"kind": "set", "golden_answer": call,
                     "golden_family": [{"name": "battery variant %d" % (i + 1), "answer": c} for i, c in enumerate(fam_calls)],
                     "shortcuts": [{"name": k, "answer": v} for k, v in sorted(calls.items())],
                     "perturbations": [{"input": p["input"], "answer": p["answer"]} for p in pert]},
         "core_prices": {"golden": 100, "S1": 75, "S2": 75, "S3": 75, "S1+S2": 35, "S1+S3": 35, "S2+S3": 35, "reflex": 10}}
    return F, E, spec, printout


def write():
    F, E, spec, printout = compute()
    with open(os.path.join(HERE, "figures.json"), "w") as f:
        json.dump(F, f, indent=1, sort_keys=True)
        f.write("\n")
    with open(os.path.join(HERE, "effort.json"), "w") as f:
        json.dump(E, f, indent=1, sort_keys=True)
        f.write("\n")
    return F, E, spec, printout


if __name__ == "__main__":
    F, E, spec, printout = write()
    print(printout.split("\n\n")[1] if "\n\n" in printout else "")
    print("call:", F["call"])
    for fid, f in sorted(F["figures"].items()):
        print(fid, f["shown"], f["band shown"], "own stump lost", f["own stump lost shown"])
    print("referee:", F["referee"])
    print("hourly:", F["hourly"])
    print(printout.strip().splitlines()[-1])
