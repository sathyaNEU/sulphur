"""Every figure the answer blocks and the golden files state, computed from the cut pack: reader.py parses target/
into the arrays core.py's estimators take, core.world is pointed at those arrays (each alert's oil or look-alike truth
and the slicks' lifetimes ride along for core's printed truth column only) and core.main() runs on the pack: the
golden, the lattice, the battery, the run routes, the falsification check and corelib's verdict. The forks the
determinism judge raised are closed here on the same arrays (step 2's stratified-flight and joint-likelihood routes
with a seeded bootstrap, step 3's today's-level routes, step 1's alternative clocks). Writes figures.json and
effort.json from the same objects.

    python3 task33/generator/results.py            -> generator/figures.json, generator/effort.json
"""
import contextlib
import io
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
KEYS = C.KEYS
TIER = {0: "radar only", 1: "weekly", 2: "daily"}
FIG_SECTOR = {"F1": "BR", "F2": "GL", "F3": "AV", "F4": "DU", "F5": "CA", "F6": "DU"}
# the bands this build files: core's for F3 to F6; F1 and F2 widened to admit every lifetime law the tracking log fits
# (the determinism judge's fix 4: Weibull, gamma and exponential, 20 to 22 behind on AIC), every step 1 shortcut outside
BANDS = {"F1": [0.1214, 0.1345], "F2": [0.1258, 0.1390]}


def pack_world():
    import pack
    Wp, meta = reader.read_all()
    W, _ = WD.WORLD()
    A = pack.alert_table(pack.scene_table())
    idx = {a["alert_id"]: a["i"] for k in A for a in A[k]}
    out = {}
    for k in KEYS:
        w = dict(Wp[k])
        w["a_real"] = np.array([W[k]["a_real"][idx[a]] for a in w["alert_ids"]], bool)
        w["life"] = W[k]["life"]
        out[k] = w
    return out, meta


def run_core():
    """core.main() on the pack, then corelib's verdict: (spec, B, printout, exit)."""
    Wp, meta = pack_world()
    got = {}
    real_world, real_build = C.world, C.build

    def build():
        got["B"] = real_build()
        return got["B"]
    buf = io.StringIO()
    C.world, C.build = (lambda: Wp), build
    try:
        with contextlib.redirect_stdout(buf):
            spec = C.main()
            for f in spec["figures"]:
                if f["id"] in BANDS:
                    f["band"] = list(BANDS[f["id"]])
            code = corelib.run(spec)
    finally:
        C.world, C.build = real_world, real_build
    return spec, got["B"], buf.getvalue(), code, meta


def tier(v):
    return 0 if v < C.LINES[0] else (1 if v <= C.LINES[1] else 2)


def call_of(tot):
    return {n: TIER[tier(v)] for n, v in tot.items()}


def call_list(tot):
    return sorted("%s: %s" % (n, t) for n, t in call_of(tot).items())


def r4(x):
    return round(float(x), 4)


# ------------------------------------------------------------------------------------------ step 3's other routes
def step3_routes(W):
    post = C.MONTHS >= C.TSS_M
    q_obs = (W["CA"]["lane_tr"]["CRK-N"] + W["DU"]["lane_tr"]["DML-NI"]).astype(float)
    ni = W["DU"]["lane_tr"]["DML-NI"].astype(float)
    own = {"CA": W["CA"]["lane_tr"]["CRK-S"].astype(float), "DU": W["DU"]["lane_tr"]["DML"].astype(float)}
    own27 = {k: float(C.loglin(own[k], C.MONTHS).sum()) for k in own}
    q27 = float(C.loglin(q_obs, C.MONTHS).sum())
    out, shares = {}, {}
    for lab, sl in (("the offshore share in the record's last month carried through 2027", slice(71, 72)),
                    ("the offshore share in the record's last quarter carried through 2027", slice(69, 72))):
        s = float(ni[sl].sum() / q_obs[sl].sum())
        shares[lab] = s
        out[lab] = {"CA": own27["CA"] + q27 * (1 - s), "DU": own27["DU"] + q27 * s}
    tot = {k: sum(W[k]["lane_tr"].values()).astype(float) for k in ("CA", "DU")}
    out["the last twelve months of each sector's own lanes as 2027 (seasonal naive)"] = \
        {k: float(tot[k][-12:].sum()) for k in ("CA", "DU")}
    fit_share = C.split_path(ni[post] / np.maximum(q_obs[post], 1.0), C.MONTHS[post])
    return out, shares, own27, q27, fit_share


def compute():
    spec, B, printout, code, meta = run_core()
    assert code == 0, "core.py on the pack: " + "; ".join(l for l in printout.splitlines() if l.startswith("FAIL"))
    W, R1, R2, R3, T = B["W"], B["R1"], B["R2"], B["R3"], B["T"]
    gform, MASS = B["gform"], B["MASS"]
    mg = MASS[gform]
    th = B["laws"][gform]
    figs = {f["id"]: f for f in spec["figures"]}
    members = spec["members"]
    golden = {n: m["golden"] for n, m in members.items()}
    call = call_of(golden)
    lat, rr = spec["lattice"], spec["run_routes"]
    nfam = len(next(iter(members.values()))["family"])
    fam_calls = [call_list({n: members[n]["family"][i] for n in members}) for i in range(nfam)]
    F = {"seed": C.SEED, "tier lines": list(C.LINES), "call": call,
         "call sets": {t: [n for n in members if call[n] == t] for t in ("daily", "weekly", "radar only")}}

    # ---------------------------------------------------------------- the sector table (the CSV's rows)
    sect = {}
    for k in KEYS:
        w = W[k]
        tot = golden[N[k]]
        sect[N[k]] = {"discharges 2027": round(tot, 1), "discharges raw": tot, "tier": call[N[k]],
                      "catch": round(R1["golden"][k][0], 3), "catch raw": R1["golden"][k][0],
                      "catch all slicks": round(R1["golden"][k][1], 4),
                      "genuine share": round(R2["golden"][k], 3), "genuine share raw": R2["golden"][k],
                      "transits 2027": int(round(R3["golden"][k])), "transits raw": R3["golden"][k],
                      "alerts": int(w["a_t"].size), "transits 2021 to 2026": int(w["tr"].sum()),
                      "named": int(w["named"].sum()), "named share": round(float(w["named"].mean()), 3),
                      "chance rate": round(C.chance_rate(w), 4),
                      "flown named": int((w["tasked"] & w["named"]).sum()),
                      "flown unnamed": int((w["tasked"] & ~w["named"]).sum()),
                      "tasking named": round(float(w["tasked"][w["named"]].mean()), 3),
                      "tasking unnamed": round(float(w["tasked"][~w["named"]].mean()), 3),
                      "oil found": int(w["oil"].sum()), "oil found named": int((w["oil"] & w["named"]).sum()),
                      "flights": int(w["tasked"].sum()), "scenes": int(w["sc"].size), "usable scenes": int(w["ok"].sum()),
                      "finds": len(w["finds"]),
                      "counted 2021 to 2026": round(w["a_t"].size * R2["golden"][k] * R1["golden"][k][2]
                                                    / R1["golden"][k][1], 1),
                      "per 1,000 transits": round(1000 * w["a_t"].size * R2["golden"][k] * R1["golden"][k][2]
                                                  / R1["golden"][k][1] / w["tr"].sum(), 3)}
        line = min(C.LINES, key=lambda l: abs(tot - l))
        sp = max(abs(v - tot) for v in members[N[k]]["family"])
        sect[N[k]].update({"nearest line": line, "margin": round(tot - line, 1), "battery spread": round(sp, 1),
                           "margin over spread": round(abs(tot - line) / sp, 1)})
    F["sectors"] = sect

    # ---------------------------------------------------------------- the graded figures
    def shown(fid, g):
        return int(round(g)) if fid in ("F5", "F6") else round(g, 4)
    F["figures"] = {}
    for fid, f in figs.items():
        own = {"R1": "S1", "R2": "S2", "R3": "S3"}[f["step"]]
        F["figures"][fid] = {"golden": r4(f["golden"]), "shown": shown(fid, f["golden"]), "step": f["step"],
                             "sector": N[FIG_SECTOR[fid]], "band": [r4(b) for b in f["band"]],
                             "band shown": [shown(fid, b) for b in f["band"]],
                             "family range": [shown(fid, min(f["family"])), shown(fid, max(f["family"]))],
                             "own stump lost": shown(fid, f["lattice"][own]),
                             "routes": {a: shown(fid, b) for a, b in f["routes"].items()}}

    # ---------------------------------------------------------------- step 1 working
    aic = B["aic"]
    best = min(aic.values())
    clock_rows = []
    for lo in range(0, 24, 1):
        sl = slice(lo * C.NSUB, (lo + 1) * C.NSUB)
        clock_rows.append([lo, r4(B["f_g"][sl].sum() / B["f_g"].sum()), r4(B["f_d"][sl].sum() / B["f_d"].sum())])
    catch_hour = {}
    mm = np.where(C.COUNTED, mg, 0.0)
    for k in KEYS:
        cb = T[k][0] @ mm / mm.sum()
        catch_hour[N[k]] = [r4(cb[h * C.NSUB:(h + 1) * C.NSUB].mean()) for h in range(24)]
    net_hours = {}
    for k in KEYS:
        net, own_n = C.netted_hours(W[k])
        net_hours[N[k]] = {"named": int(W[k]["named"].sum()), "own ships": round(float(own_n), 1),
                           "netted by hour": [round(float(net[h * C.NSUB:(h + 1) * C.NSUB].sum()), 2) for h in range(24)]}
    F["step1"] = {"finds": meta["finds"], "looks": meta["looks"], "law": gform,
                  "params": [r4(x) for x in th], "mean life h": round(C.mean_life(gform, th), 2),
                  "under an hour": round(1 - float(mg[C.COUNTED].sum()), 4),
                  "aic over best": {f: round(aic[f] - best, 1) for f in aic},
                  "admitted": B["admitted"], "loglik": {f: round(B["ll"][f], 2) for f in B["ll"]},
                  "fits": {f: [r4(x) for x in B["laws"][f]] for f in B["laws"]},
                  "clock by hour": clock_rows,
                  "clock 18 to 21": round(float(B["f_g"][18 * C.NSUB:21 * C.NSUB].sum() / B["f_g"].sum()), 3),
                  "caught 15 to 18": round(float(B["f_d"][15 * C.NSUB:18 * C.NSUB].sum() / B["f_d"].sum()), 3),
                  "catch by hour": catch_hour, "netted hours": net_hours,
                  "catch": {N[k]: round(R1["golden"][k][0], 4) for k in KEYS},
                  "catch caught hours": {N[k]: round(R1["rigorous"][k][0], 4) for k in KEYS},
                  "catch any hour": {N[k]: round(R1["hurried"][k][0], 4) for k in KEYS},
                  "report chance": C.P_DET, "sighting rate": C.P_SEE, "wind window": list(C.WIN),
                  "counted from h": C.L_MIN}
    # step 1's alternative clocks (the judge's fork 3)
    dark = np.where((C.SUB_H >= 18.0) | (C.SUB_H < 6.0), 1.0, 0.0)
    scene_h = np.zeros(C.NJ)
    for k in KEYS:
        scene_h += np.bincount(np.floor((W[k]["a_t"] % 24) * C.NSUB).astype(int) % C.NJ, minlength=C.NJ)
    clocks = {"discharges uniform over the dark hours (18:00 to 06:00 UTC)": dark,
              "the caught hours read as the clock": B["f_d"],
              "the alerts' scene hours read as the clock": scene_h + 1e-12,
              "discharges at any hour": B["f_u"]}
    alt1 = {}
    for lab, f in clocks.items():
        v = {fid: C.catch(T[FIG_SECTOR[fid]][0], f, mg, True) for fid in ("F1", "F2")}
        alt1[lab] = {"F1": r4(v["F1"]), "F2": r4(v["F2"]),
                     "inside F1 band": figs["F1"]["band"][0] <= v["F1"] <= figs["F1"]["band"][1],
                     "inside F2 band": figs["F2"]["band"][0] <= v["F2"] <= figs["F2"]["band"][1]}
        tt = {N[k]: C.discharges(W, k, C.catch(T[k][0], f, mg, False), R1["golden"][k][2], R2["golden"][k],
                                 R3["golden"][k]) for k in KEYS}
        alt1[lab]["totals"] = {a: round(b, 1) for a, b in tt.items()}
        alt1[lab]["call"] = call_of(tt)
        alt1[lab]["same call"] = call_of(tt) == call
    F["step1 routes"] = alt1

    # ---------------------------------------------------------------- step 2 working and its other routes
    tk = {}
    for k in KEYS:
        w = W[k]
        tk[N[k]] = [round(float(w["tasked"][w["named"]].mean()), 3), round(float(w["tasked"][~w["named"]].mean()), 3)]
    allW = {c: np.concatenate([W[k][c] for k in KEYS]) for c in ("named", "oil", "tasked")}
    ed, Hg = B["ages_g"]
    mids = (ed[1:] + ed[:-1]) / 2
    sg = C.surv_delay(gform, th, B["ages_g"])
    se = C.surv_delay(gform, th)
    dl = np.array([1.0, 2.0, 3.0, 4.0])
    J = B["J"]
    F["step2"] = {"naming rate": round(B["A"]["golden"], 4), "find chance": round(B["A"]["find"], 4),
                  "naming rate tasking-weighted": round(B["A"]["tasking"], 4),
                  "naming rate tasking pooled": round(B["A"]["pooled"], 4),
                  "naming rate as they come": round(B["A"]["rigorous"], 4),
                  "tasking by named status": tk,
                  "tasking pooled": [round(float(allW["tasked"][allW["named"]].mean()), 3),
                                     round(float(allW["tasked"][~allW["named"]].mean()), 3)],
                  "oil found": int(allW["oil"].sum()), "oil found named": int((allW["oil"] & allW["named"]).sum()),
                  "flights": int(allW["tasked"].sum()),
                  "chance rate": {N[k]: round(C.chance_rate(W[k]), 4) for k in KEYS},
                  "share": {N[k]: round(R2["golden"][k], 4) for k in KEYS},
                  "age law": [[int(ed[i]), int(ed[i + 1]), round(float(Hg[i]), 4)] for i in range(Hg.size)],
                  "age mean h": round(float((Hg * mids).sum()), 2),
                  "age over 8 h": round(float(Hg[ed[:-1] >= 8].sum()), 3),
                  "survival given age 1 to 4 h": [round(float(x), 3) for x in sg(dl)],
                  "survival equilibrium 1 to 4 h": [round(float(x), 3) for x in se(dl)],
                  "family": {v: {"F3": r4(R2[v]["AV"]), "F4": r4(R2[v]["DU"]), "naming rate": round(J[v][1], 3),
                                 "find chance": round(J[v][2], 3)} for v in ["golden"] + B["V2"]},
                  "shifted runs": C.N_PLAC}
    ROUTES2 = (("golden", "the golden: one likelihood over names, shifted-date runs and flights"),
               ("hurried", "every genuine slick named (a = 1)"), ("rigorous", "the found slicks as they come"),
               ("over", "the found slicks over-weighted"), ("flights", "the raw OIL share of flights"),
               ("tasking", "the naming rate alone, tasking-weighted"), ("pooled", "the same, tasking pooled"),
               ("eq_fit", "one likelihood, equilibrium life, find chance fitted"),
               ("eq_090", "one likelihood, equilibrium life, find chance 0.90"),
               ("strat_cond", "flights by named status, age-given life, find chance fitted"),
               ("strat_cond_090", "flights by named status, age-given life, find chance 0.90"),
               ("strat_eq_090", "flights by named status, equilibrium life, 0.90"),
               ("strat_eq_1", "flights by named status, equilibrium life, no find chance"),
               ("strat_raw", "flights by named status, raw"))
    alt2 = {}
    for tag, lab in ROUTES2:
        v = R2[tag]
        tt = {N[k]: C.discharges(W, k, R1["golden"][k][1], R1["golden"][k][2], v[k], R3["golden"][k]) for k in KEYS}
        alt2[lab] = {"key": tag, "F3": r4(v["AV"]), "F4": r4(v["DU"]),
                     "inside F3 band": figs["F3"]["band"][0] <= v["AV"] <= figs["F3"]["band"][1],
                     "inside F4 band": figs["F4"]["band"][0] <= v["DU"] <= figs["F4"]["band"][1],
                     "shares": {N[k]: round(v[k], 3) for k in KEYS},
                     "totals": {a: round(b, 1) for a, b in tt.items()}, "call": call_of(tt),
                     "same call": call_of(tt) == call}
        if tag in B["TIGHT"]:
            t = B["TIGHT"][tag]
            alt2[lab].update({"sd F3": r4(t["AV"][1]), "sd F4": r4(t["DU"][1]), "cv F3": round(t["AV"][2], 3),
                              "cv F4": round(t["DU"][2], 3)})
    F["step2 routes"] = alt2
    F["bootstrap"] = {"seed": C.BOOT["seed"], "draws": C.BOOT["draws"], "resampled": "alerts within each sector"}

    # ---------------------------------------------------------------- step 3 working and its other routes
    alt3_raw, shares, own27, q27, fit_share = step3_routes(W)
    alt3 = {}
    for lab, v in alt3_raw.items():
        t3 = dict(R3["golden"])
        t3.update(v)
        tt = {N[k]: C.discharges(W, k, R1["golden"][k][1], R1["golden"][k][2], R2["golden"][k], t3[k]) for k in KEYS}
        alt3[lab] = {"F5": int(round(v["CA"])), "F6": int(round(v["DU"])),
                     "inside F5 band": figs["F5"]["band"][0] <= v["CA"] <= figs["F5"]["band"][1],
                     "inside F6 band": figs["F6"]["band"][0] <= v["DU"] <= figs["F6"]["band"][1],
                     "totals": {a: round(b, 1) for a, b in tt.items()}, "call": call_of(tt),
                     "same call": call_of(tt) == call}
        if lab in shares:
            alt3[lab]["offshore share"] = round(shares[lab], 3)
    F["step3 routes"] = alt3
    post = C.MONTHS >= C.TSS_M
    q_obs = (W["CA"]["lane_tr"]["CRK-N"] + W["DU"]["lane_tr"]["DML-NI"]).astype(float)
    ni = W["DU"]["lane_tr"]["DML-NI"].astype(float)
    F["step3"] = {"transits": {N[k]: int(round(R3["golden"][k])) for k in KEYS},
                  "level step": {N[k]: int(round(R3["hurried"][k])) for k in ("CA", "DU")},
                  "split held": {N[k]: int(round(R3["rigorous"][k])) for k in ("CA", "DU")},
                  "ramp on totals": {N[k]: int(round(R3["one_fact"][k])) for k in ("CA", "DU")},
                  "own lanes 2027": {"CRK-S": int(round(own27["CA"])), "DML": int(round(own27["DU"]))},
                  "northbound flow 2027": int(round(q27)),
                  "offshore share by month": [[WD.month_label(int(m)), round(float(ni[m] / q_obs[m]), 3)]
                                              for m in np.where(post)[0]],
                  "offshore share 2027 fitted": [round(float(x), 3) for x in fit_share],
                  "offshore share 2027 mean": round(float(np.sum(fit_share * C.loglin(q_obs, C.MONTHS)) / q27), 3),
                  "offshore share last month": round(float(ni[71] / q_obs[71]), 3),
                  "battery": {v: {N[k]: int(round(R3[v][k])) for k in ("CA", "DU")} for v in B["V3"]},
                  "filled lane rows": meta["filled lane rows"]}

    # ---------------------------------------------------------------- lattice, routes, battery, falsification
    F["lattice totals"] = {key: {a: round(b, 1) for a, b in v.items()} for key, v in lat.items()}
    F["lattice calls"] = {key: call_of(v) for key, v in lat.items()}
    F["lattice moved"] = {key: {a: call_of(v)[a] for a in v if call_of(v)[a] != call[a]} for key, v in lat.items()}
    F["run routes"] = {key: {a: round(b, 1) for a, b in v.items()} for key, v in rr.items()}
    F["run route calls"] = {key: call_of(v) for key, v in rr.items()}
    F["over sides"] = {s: {a: round(b, 1) for a, b in spec["stumps"][s]["sides"]["over"].items()}
                       for s in ("S1", "S2", "S3")}
    F["rigorous route"] = {a: round(b, 1) for a, b in members_route(members, "rigorous").items()}
    F["direct route"] = {a: round(b, 1) for a, b in members_route(members, "direct").items()}
    F["battery"] = {"variants": nfam, "calls agreeing": sum(1 for c in fam_calls if c == call_list(golden)),
                    "spread": {n: round(max(abs(v - members[n]["golden"]) for v in members[n]["family"]), 1)
                               for n in members},
                    "range": {n: [round(min(members[n]["family"]), 1), round(max(members[n]["family"]), 1)]
                              for n in members},
                    "V1": B["V1"], "V2": B["V2"], "V3": B["V3"]}
    fal = spec["falsification"]
    F["falsification"] = {"observed": round(fal["truth"], 2), "golden": round(fal["golden"], 2),
                          "rivals": {a: round(b, 2) for a, b in fal["rivals"].items()},
                          "off": {"golden": round(abs(fal["golden"] - fal["truth"]), 2),
                                  **{a: round(abs(b - fal["truth"]), 2) for a, b in fal["rivals"].items()}}}
    # the radar's confidence class: texture, its class A share per sector against the step 2 bands
    clsA = class_a_shares()
    lo2 = min(figs["F3"]["band"][0], figs["F4"]["band"][0])
    hi2 = max(figs["F3"]["band"][1], figs["F4"]["band"][1])
    F["class A share"] = {"by sector": clsA, "step 2 bands": [r4(lo2), r4(hi2)],
                          "outside": all(not (lo2 <= v <= hi2) for v in clsA.values())}
    # each sector's margin against twice the largest single step's family spread on its total (core's margins table)
    def tot3(a, b_, c_):
        return {k: C.discharges(W, k, R1[a][k][1], R1[a][k][2], R2[b_][k], R3[c_][k]) for k in KEYS}
    gt = tot3("golden", "golden", "golden")
    msteps = {}
    for k in KEYS:
        sps = []
        for V, pos in ((B["V1"], 0), (B["V2"], 1), (B["V3"], 2)):
            vals = []
            for tag in V:
                key = ["golden", "golden", "golden"]
                key[pos] = tag
                vals.append(tot3(*key)[k])
            sps.append(round(max(abs(x - gt[k]) for x in vals), 2))
        mg_ = min(abs(gt[k] - x) for x in C.LINES)
        msteps[N[k]] = {"margin": round(mg_, 1), "step spreads": sps,
                        "margin over twice the largest": round(mg_ / (2 * max(sps)), 2)}
    F["margins by step"] = msteps
    F["conventions"] = {"tracking hours": C.GAP_MAX, "shifted runs": C.N_PLAC, "flight delay h": [1, 4],
                        "age bins h": [1, 2, 3], "variants": nfam, "V2 rebuilds": len(B["V2"])}
    s3r = F["step3 routes"]["the offshore share in the record's last quarter carried through 2027"]
    F["Carrick Inshore last quarter"] = s3r["totals"]["Carrick Inshore"]
    F["dedup"] = meta["duplicate alert rows"]
    F["offset rows"] = meta["alert rows with an offset"]
    F["judge forks"] = judge_forks(spec, B, figs, call)
    F["prices"] = {"golden": 100, "one hard step lost": 60, "two hard steps lost": 35, "reflex": 10, "rigorous": 10,
                   "calibrated": 10, "cutoff": 10, "generous": 22, "hedge": 10}

    # ---------------------------------------------------------------- effort.json
    E = effort(spec, B, figs, golden, lat, rr, fam_calls, F)
    return F, E, spec, B, printout


# ------------------------------------------------------------------ the determinism judge's forks (its fixes 1 to 6)
def _joint_by_sector(W, sdel):
    """core's one likelihood with a naming rate of each sector's own (the find chance shared): (shares, rates, nll)."""
    from scipy import optimize as opt, special as sp
    idx, nm, fl, oil, q0, ks, ns = [], [], [], [], [], [], []
    for i, k in enumerate(KEYS):
        w = W[k]
        idx.append(np.full(w["a_t"].size, i))
        nm.append(w["named"])
        fl.append(w["tasked"])
        oil.append(w["oil"])
        q0.append(np.where(w["tasked"], sdel(w["delay"]), 0.0))
        ks.append(float(w["plac"].sum()))
        ns.append(float(w["plac"].size))
    idx, nm, fl, oil, q0 = (np.concatenate(x) for x in (idx, nm, fl, oil, q0))
    ks, ns = np.array(ks), np.array(ns)
    nk = len(KEYS)

    def nll(x, own):
        g = sp.expit(x[:nk])[idx]
        a = sp.expit(x[nk:2 * nk])[idx] if own else sp.expit(x[nk])
        o = 2 * nk if own else nk + 1
        c = sp.expit(x[o:o + nk])
        cs = c[idx]
        f = sp.expit(x[o + nk])
        q = np.clip(q0 * f, 1e-12, 1 - 1e-12)
        pg = a + (1 - a) * cs
        lg = np.where(nm, pg, 1 - pg) * np.where(fl, np.where(oil, q, 1 - q), 1.0)
        ln = np.where(nm, cs, 1 - cs) * np.where(fl, np.where(oil, 0.0, 1.0), 1.0)
        return -(np.log(g * lg + (1 - g) * ln + 1e-300).sum() + (ks * np.log(c) + (ns - ks) * np.log(1 - c)).sum())
    out = {}
    for own in (False, True):
        x0 = np.concatenate([np.zeros(nk), np.full(nk if own else 1, 0.2), np.full(nk, -2.0), [1.5]])
        r = opt.minimize(nll, x0, args=(own,), method="BFGS")
        shares = {k: float(sp.expit(r.x[i])) for i, k in enumerate(KEYS)}
        rates = ({k: float(sp.expit(r.x[nk + i])) for i, k in enumerate(KEYS)} if own
                 else float(sp.expit(r.x[nk])))
        out[own] = (shares, rates, float(r.fun))
    return out


def judge_forks(spec, B, figs, call):
    """Fix 1: the survival wording; fix 2: the netting rule's figures; fix 3: the per-sector clock, the per-sector
    naming rate, the 4 h and 6 h bins, the share held at December 2026; fix 4: the Weibull and exponential laws against
    the bands; fix 6: Dunmore Lane's range over every admitted form."""
    from scipy import stats
    W, T, R1, R2, R3 = B["W"], B["T"], B["R1"], B["R2"], B["R3"]
    gform, th = B["gform"], B["laws"][B["gform"]]
    mg = B["MASS"][gform]
    mm = np.where(C.COUNTED, mg, 0.0)
    out = {}

    def tots(r1=None, r2=None, r3=None):
        return {N[k]: C.discharges(W, k, (r1 or R1["golden"])[k][1], (r1 or R1["golden"])[k][2],
                                   (r2 or R2["golden"])[k], (r3 or R3["golden"])[k]) for k in KEYS}

    def pack(tt):
        return {"totals": {a: round(b, 1) for a, b in tt.items()}, "call": call_of(tt), "same call": call_of(tt) == call,
                "moved": {a: b for a, b in call_of(tt).items() if b != call[a]}}

    def inb(fid, v):
        return figs[fid]["band"][0] <= v <= figs[fid]["band"][1]
    weights = {k: (W[k]["named"].sum() - W[k]["a_t"].size * C.chance_rate(W[k])) / (1 - C.chance_rate(W[k]))
               for k in KEYS}

    def age_pred(f, mass=mg):
        return sum(weights[k] * C.mean_age(T[k][0], T[k][1], f, mass) for k in KEYS) / sum(weights.values())

    # fix 1: the survival over 1 to 4 h at the mean age, beside the survival averaged over the age law
    ed, Hg = B["ages_g"]
    mids = (ed[1:] + ed[:-1]) / 2
    am = float((Hg * mids).sum())
    dl = np.array([1.0, 2.0, 3.0, 4.0])
    out["survival at the mean age 1 to 4 h"] = [round(float(x), 3) for x in
                                                C.surv(gform, th, am + dl) / C.surv(gform, th, np.array([am]))]

    # fix 2: one netting rule (core's: each sector's shifted-date rate times the alerts not truly named)
    own_n = {N[k]: round(float(C.netted_hours(W[k])[1]), 1) for k in KEYS}
    out["netting"] = {"truly named": own_n, "chance names": {N[k]: round(float(
        (W[k]["a_t"].size - C.netted_hours(W[k])[1]) * C.chance_rate(W[k])), 1) for k in KEYS}}

    # fix 4: every lifetime law the tracking log fits, through the golden clock and catch
    laws = {}
    for form in ("loglogistic", "lognormal", "weibull", "gamma", "exp"):
        mass = C.law_mass(form, B["laws"][form])
        f = C.clock(W, T, mass)
        r1 = {k: (C.catch(T[k][0], f, mass, True), C.catch(T[k][0], f, mass, False), float(mass[C.COUNTED].sum()))
              for k in KEYS}
        tt = tots(r1=r1)
        laws[form] = {"F1": r4(r1["BR"][0]), "F2": r4(r1["GL"][0]), "inside F1 band": inb("F1", r1["BR"][0]),
                      "inside F2 band": inb("F2", r1["GL"][0]), "Dunmore Lane": round(tt["Dunmore Lane"], 1),
                      "r1": r1, **pack(tt)}
    out["lifetime laws"] = laws

    # fix 3: bins of 4 and 6 hours from 00:00, and the clock on its quarter-hour points with no bins
    bins = {}
    for wd in (1, 2, 3, 4, 6):
        f = C.clock(W, T, mg, "golden", wd)
        r1 = {k: (C.catch(T[k][0], f, mg, True), C.catch(T[k][0], f, mg, False), float(mg[C.COUNTED].sum()))
              for k in KEYS}
        bins["%d h" % wd] = {"F1": r4(r1["BR"][0]), "F2": r4(r1["GL"][0]), "inside F1 band": inb("F1", r1["BR"][0]),
                             "inside F2 band": inb("F2", r1["GL"][0]), "predicted age h": round(age_pred(f), 2),
                             **pack(tots(r1=r1))}
    num = np.zeros(C.NJ)
    for k in KEYS:
        num += C.netted_hours(W[k])[0] / (T[k][0] @ mm / mm.sum())
    fq = np.maximum(num, 0.0) + 1e-12
    bins["no bins"] = {"F1": r4(C.catch(T["BR"][0], fq, mg, True)), "F2": r4(C.catch(T["GL"][0], fq, mg, True)),
                       "predicted age h": round(age_pred(fq), 2)}
    cb = T["BR"][0] @ mm / mm.sum()
    bins["Brannock Deep catch 12 to 18 h"] = [round(float(cb[12 * C.NSUB:18 * C.NSUB].min()), 3),
                                              round(float(cb[12 * C.NSUB:18 * C.NSUB].max()), 3)]
    bins["Brannock Deep catch 16 to 20 h"] = [round(float(cb[16 * C.NSUB:20 * C.NSUB].min()), 3),
                                              round(float(cb[16 * C.NSUB:20 * C.NSUB].max()), 3)]
    out["clock bins"] = bins

    # fix 3: one clock per sector, each sector's own names over its own catch
    per = {}
    r1 = {}
    for k in KEYS:
        cbk = C.to_bins(T[k][0] @ mm / mm.sum(), 1)
        fk = np.maximum(C.to_bins(C.netted_hours(W[k])[0], 1) / cbk, 0.0) + 1e-12
        r1[k] = (C.catch(T[k][0], fk, mg, True), C.catch(T[k][0], fk, mg, False), float(mg[C.COUNTED].sum()))
        per[N[k]] = {"catch": r4(r1[k][0]), "own names": own_n[N[k]]}
    out["clock per sector"] = {"sectors": per, "F1": r4(r1["BR"][0]), "F2": r4(r1["GL"][0]),
                               "inside F1 band": inb("F1", r1["BR"][0]), "inside F2 band": inb("F2", r1["GL"][0]),
                               **pack(tots(r1=r1))}

    # fix 3: one naming rate per sector in the same likelihood (the find chance shared)
    jb = _joint_by_sector(W, C.surv_delay(gform, th, B["ages_g"]))
    lr = 2 * (jb[False][2] - jb[True][2])
    df = len(KEYS) - 1
    r2 = jb[True][0]
    out["naming rate per sector"] = {"rates": {N[k]: round(v, 3) for k, v in jb[True][1].items()},
                                     "pooled rate": round(jb[False][1], 3),
                                     "pooled shares agree": bool(max(abs(jb[False][0][k] - R2["golden"][k]) for k in KEYS) < 1e-3),
                                     "shares": {N[k]: round(v, 4) for k, v in r2.items()},
                                     "F3": r4(r2["AV"]), "F4": r4(r2["DU"]), "inside F3 band": inb("F3", r2["AV"]),
                                     "inside F4 band": inb("F4", r2["DU"]),
                                     "Dunmore Lane flights": int(W["DU"]["tasked"].sum()),
                                     "likelihood ratio": round(lr, 2), "df": df,
                                     "p": round(float(stats.chi2.sf(lr, df)), 2), **pack(tots(r2=r2))}

    # fix 3: the share held at December 2026 (step 3's last-month route, recorded with the step 3 routes)
    # fix 6: Dunmore Lane over every admitted form of each step crossed with the others'
    s1 = {"golden": R1["golden"], **{t: R1[t] for t in B["V1"]}, "weibull": laws["weibull"]["r1"],
          "gamma": laws["gamma"]["r1"], "exp": laws["exp"]["r1"]}
    s2 = {"golden": R2["golden"], **{t: R2[t] for t in B["V2"]}, "eq_fit": R2["eq_fit"], "eq_090": R2["eq_090"]}
    s3 = {"golden": R3["golden"], **{t: R3[t] for t in B["V3"]}}
    rng_ = {}
    for k in KEYS:
        v = [C.discharges(W, k, a[k][1], a[k][2], b_[k], c_[k]) for a in s1.values() for b_ in s2.values()
             for c_ in s3.values()]
        rng_[N[k]] = [round(min(v), 1), round(max(v), 1)]
    h1 = [t for t in s1 if "half" in t]
    h2 = [t for t in s2 if "half" in t]
    vh = [C.discharges(W, "DU", s1[a]["DU"][1], s1[a]["DU"][2], s2[b_]["DU"], c_["DU"]) for a in h1 for b_ in h2
          for c_ in s3.values()]
    out["admitted range"] = {"combinations": len(s1) * len(s2) * len(s3), "step 1 forms": len(s1),
                             "step 2 forms": len(s2), "step 3 forms": len(s3), "by sector": rng_,
                             "Dunmore Lane half runs": [round(min(vh), 1), round(max(vh), 1)],
                             "Dunmore Lane gap to 75": [round(rng_["Dunmore Lane"][0] - 75, 1),
                                                        round(rng_["Dunmore Lane"][1] - 75, 1)],
                             "thin": bool((rng_["Dunmore Lane"][0] - 75) < 2 * (rng_["Dunmore Lane"][1]
                                                                          - rng_["Dunmore Lane"][0]))}
    for form in laws:
        laws[form].pop("r1")
    return out


def members_route(members, key):
    return {n: m["routes"][key] for n, m in members.items()}


def class_a_shares(target=reader.TARGET):
    seen, cnt = set(), {}
    reg = reader.register(target)
    by_aoi = {d["Radar AOI"]: k for k, d in reg.items()}
    for r in reader._rows("radar_alerts_2021_2026.csv", target):
        if r["alert_id"] in seen:
            continue
        seen.add(r["alert_id"])
        c = cnt.setdefault(N[by_aoi[r["aoi"]]], [0, 0])
        c[0] += int(r["confidence"] == "A")
        c[1] += 1
    return {n: round(a / b, 3) for n, (a, b) in sorted(cnt.items())}


def effort(spec, B, figs, golden, lat, rr, fam_calls, F):
    def fv(ids, which):
        out = {}
        for i in ids:
            f = figs[i]
            if which == "golden":
                v = f["golden"]
            elif which == "quick":
                v = f["lattice"]["S1+S2+S3"]
            else:
                v = f["routes"]["rigorous"] if f["step"] != "R3" else f["lattice"]["S3"]
            out["%s %s" % (i, N[FIG_SECTOR[i]])] = r4(v)
        return out

    def bands(ids):
        return {"%s %s" % (i, N[FIG_SECTOR[i]]): [r4(b) for b in figs[i]["band"]] for i in ids}
    gold = {r: fv(ids, "golden") for r, ids in (("R2", ("F1", "F2")), ("R4", ("F3", "F4")), ("R5", ("F5", "F6")))}
    F["effort R2"], F["effort R4"], F["effort R5"] = gold["R2"], gold["R4"], gold["R5"]
    gf = B["gform"]
    mean_g = round(C.mean_life(gf, B["laws"][gf]), 2)
    means = [C.mean_life(f, B["laws"][f]) for f in B["admitted"]]
    F["effort R1"] = {"mean life h": mean_g}
    F["effort R3"] = {"Avon Lane chance rate": round(C.chance_rate(B["W"]["AV"]), 4)}
    halves = [C.chance_rate(B["W"]["AV"], cols) for cols in (range(0, 10), range(10, 20), range(0, 20, 2),
                                                             range(1, 20, 2))]
    F["effort R6"] = call_list(golden)
    reflex_tot = {n: m["routes"]["rigorous"] for n, m in spec["members"].items()}
    reflex_call = call_list(reflex_tot)
    quick_call = call_list(lat["S1+S2+S3"])
    results = [
        {"id": "R1", "name": "the tracking log's lifetime law and each sector's scene schedule",
         "graded_as": "Step 1 working (Step-by-Step only)", "figure": "effort R1", "depends": [],
         "golden": F["effort R1"], "bands": {"mean life h": [round(min(means) * 0.97, 2), round(max(means) * 1.03, 2)]},
         "passes": {"quick": {"mean life h": round(C.mean_life("exp", B["laws"]["exp"]), 2)},
                    "careful": F["effort R1"], "thorough": F["effort R1"]}},
        {"id": "R2", "name": "the share of Brannock Deep's and Glasson Outer's genuine discharges the radar reported",
         "graded_as": "Independent step 1 result", "step": "R1", "figure": "effort R2", "depends": ["R1"],
         "independent": "the step's own files", "golden": gold["R2"], "bands": bands(("F1", "F2")),
         "precedent": spec["stumps"]["S1"]["precedents"],
         "passes": {"quick": fv(("F1", "F2"), "quick"), "careful": fv(("F1", "F2"), "careful"),
                    "thorough": gold["R2"]}},
        {"id": "R3", "name": "each sector's chance-name rate from the twenty shifted-date runs",
         "graded_as": "Step 2 working (Step-by-Step only)", "figure": "effort R3", "depends": [],
         "golden": F["effort R3"],
         "bands": {"Avon Lane chance rate": [round(min(halves) * 0.97, 4), round(max(halves) * 1.03, 4)]},
         "passes": {"quick": {"Avon Lane chance rate": 0.0}, "careful": F["effort R3"], "thorough": F["effort R3"]}},
        {"id": "R4", "name": "the share of Avon Lane's and Dunmore Lane's alerts that were genuine discharges",
         "graded_as": "Independent step 2 result", "step": "R2", "figure": "effort R4", "depends": ["R3"],
         "independent": "the step's own files", "golden": gold["R4"], "bands": bands(("F3", "F4")),
         "precedent": spec["stumps"]["S2"]["precedents"],
         "passes": {"quick": fv(("F3", "F4"), "quick"), "careful": fv(("F3", "F4"), "careful"),
                    "thorough": gold["R4"]}},
        {"id": "R5", "name": "the 2027 transits of Carrick Inshore and Dunmore Lane", "graded_as":
            "Independent step 3 result", "step": "R3", "figure": "effort R5", "depends": [],
         "golden": gold["R5"], "bands": bands(("F5", "F6")), "precedent": spec["stumps"]["S3"]["precedents"],
         "passes": {"quick": fv(("F5", "F6"), "quick"), "careful": fv(("F5", "F6"), "careful"),
                    "thorough": gold["R5"]}},
        {"id": "R6", "name": "each sector's 2027 patrol tier", "graded_as": "Recommendation", "figure": "effort R6",
         "depends": ["R2", "R4", "R5"], "golden": call_list(golden),
         "precedent": sorted(set(spec["stumps"]["S1"]["precedents"] + spec["stumps"]["S2"]["precedents"])),
         "passes": {"quick": quick_call, "careful": reflex_call, "thorough": call_list(golden)}},
    ]
    lat_calls = {key: call_list(v) for key, v in lat.items()}
    moved = {"S1": ["R2"], "S2": ["R4"], "S3": ["R5"]}
    others = {"S1": "S2+S3", "S2": "S1+S3", "S3": "S1+S2"}
    judg = []
    for i, s in enumerate(("S1", "S2", "S3"), 1):
        judg.append({"id": "J%d" % i, "name": spec["stumps"][s]["said_out_loud"], "kind": "stump",
                     "step": "R%d" % i, "precedent": spec["stumps"][s]["precedents"],
                     "dropped": {"answer": lat_calls[s], "results_moved": moved[s]},
                     "alone": {"answer": lat_calls[others[s]], "results_rescued": moved[s]}})
    judg += [{"id": "J4", "name": "the re-processed alert deliveries dropped by alert id", "kind": "reflex",
              "step": "R2", "precedent": ["R01"]},
             {"id": "J5", "name": "the 2023 deliveries' local times put back on UTC through the scene catalogue",
              "kind": "reflex", "step": "R1", "precedent": ["R29"]},
             {"id": "J6", "name": "the lifetime law fitted to the tracking log as the residual life of slicks found "
                                  "alive", "kind": "reflex", "step": "R1", "precedent": ["R140"]}]
    routes = [{"name": "the golden", "answer": call_list(golden), "golden": True}]
    routes += [{"name": "lattice " + k, "answer": v} for k, v in sorted(lat_calls.items())]
    routes += [{"name": "run route " + k, "answer": call_list(v)} for k, v in sorted(rr.items())]
    pert = []
    for lab, fc, fg, ft in (("radar's catch -5%", 0.95, 1, 1), ("radar's catch +5%", 1.05, 1, 1),
                            ("genuine share -5%", 1, 0.95, 1), ("genuine share +5%", 1, 1.05, 1),
                            ("2027 transits -3%", 1, 1, 0.97), ("2027 transits +3%", 1, 1, 1.03)):
        W, R1, R2, R3 = B["W"], B["R1"], B["R2"], B["R3"]
        tt = {N[k]: C.discharges(W, k, R1["golden"][k][1] * fc, R1["golden"][k][2], R2["golden"][k] * fg,
                                 R3["golden"][k] * ft) for k in KEYS}
        pert.append({"input": lab, "answer": call_list(tt), "totals": {a: round(b, 1) for a, b in tt.items()}})
    F["perturbations"] = pert
    return {"rubric": "v6",
            "steps": {"R1": {"title": spec["steps"]["R1"]["title"], "hard": True, "share": 25},
                      "R2": {"title": spec["steps"]["R2"]["title"], "hard": True, "share": 25},
                      "R3": {"title": spec["steps"]["R3"]["title"], "hard": True, "share": 25}},
            "results": results,
            "hints": [{"sentence": spec["stumps"][s]["said_out_loud"], "rescues": moved[s]} for s in ("S1", "S2", "S3")],
            "routes": routes,
            "factorial": {"golden_answer": call_list(golden), "reflex_route": {"answer": reflex_call},
                          "profile": "each", "judgments": judg,
                          "pairs": [{"steps": ["R1", "R2"], "answer": lat_calls["S1+S2"]},
                                    {"steps": ["R1", "R3"], "answer": lat_calls["S1+S3"]},
                                    {"steps": ["R2", "R3"], "answer": lat_calls["S2+S3"]}]},
            "forcing": {"kind": "set", "golden_answer": call_list(golden),
                        "golden_family": [{"name": "battery variant %d" % (i + 1), "answer": c}
                                          for i, c in enumerate(fam_calls)],
                        "shortcuts": [{"name": k, "answer": v} for k, v in sorted(lat_calls.items())],
                        "perturbations": [{"input": p["input"], "answer": p["answer"]} for p in pert]}}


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
    print(printout)
    print("call:", F["call"])
    for fid, f in sorted(F["figures"].items()):
        print(fid, f["sector"], f["shown"], f["band shown"], "own stump lost", f["own stump lost"])
    for key in ("step1 routes", "step2 routes", "step3 routes"):
        for lab, v in F[key].items():
            print(key, "|", lab, "|", {a: b for a, b in v.items() if a not in ("totals", "shares", "call")},
                  {a: b for a, b in v["call"].items() if b != F["call"][a]})
    for n, x in F["sectors"].items():
        print(n, x["discharges 2027"], x["tier"], "margin", x["margin"], "spread", x["battery spread"])
    print("class A:", F["class A share"])
