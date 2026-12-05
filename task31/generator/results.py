"""core.py run on the cut pack: the world read back from target/ (reader.py) put in place of build_world, every estimator,
battery, route and band exactly as core.main computes them, corelib's grade on the result, the window-match family
priced on both rubrics, and the box rule measured. Nothing here is a second implementation of an estimate."""
import contextlib
import io
import os
import sys

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core  # noqa: E402
import corelib  # noqa: E402  (core.py puts the stumping skill on the path)
import boxrule  # noqa: E402
import reader  # noqa: E402
import render as RN  # noqa: E402
import numpy as np  # noqa: E402

TARGET = os.path.join(os.path.dirname(HERE), "target")


def on_pack(target=TARGET, box=True):
    W = core.build_world()
    Wp, P = reader.world(target, W)
    cap = {}
    orig_bw, orig_est = core.build_world, core.estimate

    def est(w):
        cap["r"] = orig_est(w)
        return cap["r"]

    core.build_world, core.estimate = (lambda seed=core.SEED: Wp), est
    try:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            spec = core.main(True)
        core_text = buf.getvalue()
        fam_fails = list(core.FAMILY_FAILS)
        band_fails = list(core.BAND_FAILS)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = corelib.run(spec)
        grade = buf.getvalue()
    finally:
        core.build_world, core.estimate = orig_bw, orig_est
    T, Pk, S, X = cap["r"]
    out = {"W": W, "Wp": Wp, "pack": P, "spec": spec, "T": T, "P": Pk, "S": S, "X": X, "core_text": core_text,
           "grade": grade, "rc": rc, "family_fails": fam_fails, "band_fails": band_fails}
    out["family"] = price_family(spec, T, S)
    if box:
        out["box"] = boxrule.measure(Wp, T, Pk, X, spec)
    return out


def price_family(spec, T, S):
    """Every route of the window-match family (forms x widths x S1 fitted or lost) priced on the house rubric and on
    v4 with error carried forward, the way core.main's price() does."""
    lat = {corelib._key(k.split("+")): v for k, v in spec["lattice"].items()}
    cfigs, _ = corelib._figures(spec, lat)
    golden = {m: spec["members"][m]["golden"] for m in core.MEMBERS}
    gcall = tuple(core.klass(golden[m]) for m in core.MEMBERS)
    rows = []
    for r, mem in spec["run_routes"].items():
        if "the window match, " not in r:
            continue
        right = tuple(core.klass(mem[m]) for m in core.MEMBERS) == gcall
        vals = {f["id"]: (mem[f["member"]] if f["member"] is not None else f["routes"].get(r)) for f in cfigs}
        rows.append({"route": r, "call_right": right,
                     "wrong": [m for m in core.MEMBERS if core.klass(mem[m]) != core.klass(golden[m])],
                     "house": corelib._score(cfigs, right, lambda f: vals[f["id"]]),
                     "v4": corelib._score_v4(cfigs, right, lambda f: vals[f["id"]])})
    return rows


CAP = {0: "none", 1: "one", 2: "two", 3: "three"}
C1V, C2V = "Corvendale", "Thrangill"


def mods(x):
    return min(int(x // 500.0), 3)


def floor_to(x, dp):
    return float(np.floor(x * 10 ** dp + 1e-9) / 10 ** dp)


def ceil_to(x, dp):
    return float(np.ceil(x * 10 ** dp - 1e-9) / 10 ** dp)


def answer(fig):
    return ["%s: %d" % (m, mods(fig[m])) for m in core.MEMBERS]


def split_pct(v, share):
    """The split as the blocks state it: Thrangill's east gateway (Component 2), the west gateway elsewhere."""
    return 100.0 * ((1 - share) if v == C2V else share)


def bootstrap_reflex(R, reps=400):
    """The careful but hurried pass's range (R4): the reflex loads (rises as arrivals, raw entries as the split)
    resampled by day, season days for the rises and survey days for the entries, 2.5th to 97.5th percentiles."""
    rng = np.random.default_rng([core.SEED, 90])
    out = {}
    for v in core.VALLEYS:
        daily = sum(core.arr_rises(p["occ"]) for p in R["Wp"][v]["parks"])
        ew = np.array([len(ev["inW"]) for ev, _ in R["Wp"][v]["road"]], float)
        ee = np.array([len(ev["inE"]) for ev, _ in R["Wp"][v]["road"]], float)
        lw, le = [], []
        for _ in range(reps):
            a = daily[rng.integers(0, len(daily), len(daily))].mean()
            k = rng.integers(0, len(ew), len(ew))
            sh = ew[k].sum() / (ew[k].sum() + ee[k].sum())
            lw.append(a * sh)
            le.append(a * (1 - sh))
        for e, xs in (("West", lw), ("East", le)):
            out["%s %s" % (v, e)] = [floor_to(float(np.percentile(xs, 2.5)), 0), ceil_to(float(np.percentile(xs, 97.5)), 0)]
    return out


def process(R):
    """The Build brief's Process checks (a) to (d) on core's arrays and on the arrays read back from the pack."""
    W, Wp = R["W"], R["Wp"]
    out = {}
    for v in core.VALLEYS:
        st = core.WORLD[v]["streams"]
        road = core.WORLD[v]["road"]
        main = st[0][0]
        end = "W" if main == "WE" else "E"
        mi = 0 if main == "WE" else 1
        tr = np.array([[d[1]["WE"], d[1]["EW"]] for d in W[v]["road"]], float)
        arr = sum(p["arr_day"] for p in W[v]["parks"])[core.SURVEY0:core.SURVEY0 + core.RDAYS]
        rises = sum(core.arr_rises(p["occ"]) for p in Wp[v]["parks"])[core.SURVEY0:core.SURVEY0 + core.RDAYS]
        ent = np.array([len(ev["in" + end]) for ev, _ in Wp[v]["road"]], float)
        hrs = (np.concatenate([ev["in" + end] for ev, _ in Wp[v]["road"]]) // 3600).astype(int)
        outs = np.concatenate([ev["out" + end] for ev, _ in Wp[v]["road"]])
        out[v] = {"main": main, "gateway": "West" if end == "W" else "East",
                  "a_core": float(np.corrcoef(tr[:, mi], arr)[0, 1]),
                  "a_pack": float(np.corrcoef(ent, rises)[0, 1]),
                  "streams": len(st), "kinds": sorted(x[4] for x in st),
                  "ratio": float(tr[:, mi].sum() / tr[:, 1 - mi].sum()),
                  "busier_west": road[1] > 0.5, "peak_hour": int(np.bincount(hrs).argmax()),
                  "brief": road[5], "exits_before_14": float((outs < 14 * 3600).mean()),
                  "res_busier": road[6] if road[1] > 0.5 else 1 - road[6]}
    return out


def figures(R):
    """Every figure the answer blocks, the goldens and the checks state, from core.main's spec on the pack."""
    spec, T, P, S, X = R["spec"], R["T"], R["P"], R["S"], R["X"]
    figs = {f["id"]: f for f in spec["figures"]}
    gold = {m: spec["members"][m]["golden"] for m in core.MEMBERS}
    band = {m: figs["users_" + m.replace(" ", "_")]["band"] for m in core.MEMBERS}
    funded = [m for m in core.MEMBERS if gold[m] >= 1000.0]
    F = {"members": gold, "modules": {m: mods(gold[m]) for m in core.MEMBERS}, "answer": answer(gold),
         "member_band": band, "member_band_print": {m: [floor_to(b[0], 0), ceil_to(b[1], 0)] for m, b in band.items()},
         "lines": core.LINES, "funded": funded}
    F["margin_to_line"] = min(min(abs(x - l) for l in core.LINES) for f in [gold] +
                              [dict(zip(core.MEMBERS, [spec["members"][m]["family"][i] for m in core.MEMBERS]))
                               for i in range(core.NVAR)] for x in f.values())
    F["band_margin_to_line"] = min(min(abs(b - l) for l in core.LINES for b in band[m]) for m in core.MEMBERS)
    arr = {v: T[v]["golden"] for v in core.VALLEYS}
    arr_band = {v: (figs["C1_corvendale_arrivals_a_day"] if v == C1V else figs["arrivals_a_day_" + v])["band"]
                for v in core.VALLEYS}
    F["arrivals"], F["arrivals_band"] = arr, arr_band
    F["arrivals_band_print"] = {v: [floor_to(b[0], 0), ceil_to(b[1], 0)] for v, b in arr_band.items()}
    F["arrivals_se"] = {v: T[v]["se"] for v in core.VALLEYS}
    F["C1"] = T[C1V]["golden"]
    split = {v: split_pct(v, S[v]["golden"]) for v in core.VALLEYS}
    sp_band = {v: (figs["C2_thrangill_east_split_pct"] if v == C2V else figs["west_gateway_split_" + v])["band"]
               for v in core.VALLEYS}
    F["split"], F["split_band"] = split, sp_band
    F["split_band_print"] = {v: [floor_to(b[0], 1), ceil_to(b[1], 1)] for v, b in sp_band.items()}
    F["split_1dp"] = {v: round(x, 1) for v, x in split.items()}
    F["west_share"] = {v: S[v]["golden"] for v in core.VALLEYS}
    F["C2"] = split[C2V]
    F["busiest"] = {m: figs["busiest_hour_" + m.replace(" ", "_")]["golden"] for m in funded}
    F["busiest_band"] = {m: figs["busiest_hour_" + m.replace(" ", "_")]["band"] for m in funded}
    F["busiest_band_print"] = {m: [floor_to(b[0], 0), ceil_to(b[1], 0)] for m, b in F["busiest_band"].items()}
    F["busiest_valley"] = {v: P[v]["golden"] for v in core.VALLEYS}
    hour = {}
    for v in core.VALLEYS:
        prof = sum(core.slot_rates(p["occ"])[0] for p in R["Wp"][v]["parks"]).reshape(-1, core.PPH).sum(axis=1)
        hour[v] = 5 + int(np.argmax(prof))
        assert abs(float(prof.max()) - P[v]["golden"]) < 1e-6
    F["busiest_clock_hour"] = hour
    # the parts of each estimate
    parks = {}
    for v in core.VALLEYS:
        rows = []
        for code, wp in zip([p[0] for p in RN.PARKS[v]], R["Wp"][v]["parks"]):
            o = wp["occ"]
            rows.append({"code": code, "golden": float(core.arr_qv(o).mean()), "rises": float(core.arr_rises(o).mean()),
                         "peak": float(o.max())})
        assert abs(sum(r["golden"] for r in rows) - T[v]["golden"]) < 1e-6
        parks[v] = rows
    F["parks"] = parks
    F["through"] = {v: list(X[v]["through_golden"]) for v in core.VALLEYS}
    F["through_se"] = {v: list(X[v]["through_se"]) for v in core.VALLEYS}
    F["transit"] = {v: list(X[v]["transit"]) for v in core.VALLEYS}
    F["bell_sd"] = {v: list(X[v]["bell_sd"]) for v in core.VALLEYS}
    F["entries"] = {v: [X[v]["in_w"], X[v]["in_e"]] for v in core.VALLEYS}
    F["visiting"] = {v: [X[v]["in_w"] - X[v]["through_golden"][0], X[v]["in_e"] - X[v]["through_golden"][1]]
                     for v in core.VALLEYS}
    F["through_share_of_entries"] = {v: sum(X[v]["through_golden"]) / (X[v]["in_w"] + X[v]["in_e"])
                                     for v in core.VALLEYS}
    F["match"] = {v: list(X[v]["through_match"]) for v in core.VALLEYS}
    F["match_placebo"] = {v: list(X[v]["match_placebo"]) for v in core.VALLEYS}
    F["accum"] = {v: list(X[v]["accum"]) for v in core.VALLEYS}
    for v in core.VALLEYS:
        assert abs(S[v]["raw"] - X[v]["in_w"] / (X[v]["in_w"] + X[v]["in_e"])) < 1e-12
    # the rival estimators, valley by valley, on the same footing as the golden
    F["s1_rivals"] = {k: {v: T[v][k] for v in core.VALLEYS} for k in
                      ("rises", "rich", "fill", "across", "borrowed", "valleystay", "roadsub")}
    F["s2_rivals"] = {k: {v: split_pct(v, S[v][k]) for v in core.VALLEYS} for k in
                      ("raw", "accum", "regress", "match", "match07", "match12")}
    F["s1_family"] = {v: [T[v]["v%d" % i] for i in range(len(core.S1_VARIANTS))] for v in core.VALLEYS}
    F["s2_family"] = {v: [split_pct(v, S[v]["v%d" % i]) for i in range(core.NVAR)] for v in core.VALLEYS}
    fa = spec["falsification"]
    F["falsification"] = {"observed": fa["truth"], "golden": fa["golden"], "rivals": dict(fa["rivals"])}
    F["falsification_off"] = {"golden": abs(fa["golden"] - fa["truth"]),
                              "rivals": {k: abs(x - fa["truth"]) for k, x in fa["rivals"].items()}}
    # the named routes, each a full set of loads and the call
    named = {"golden": gold, "reflex": spec["lattice"]["S1+S2"], "lost S1": spec["lattice"]["S1"],
             "lost S2": spec["lattice"]["S2"]}
    for r in ("generous", "hedge", "cutoff"):
        named[r] = spec["run_routes"][r]
    for r, mem in spec["run_routes"].items():
        if ":" in r and "the window match, " not in r:
            named[r] = mem
    for r in ("rigorous", "rigorous_accumulation"):
        named[r] = {m: spec["members"][m]["routes"][r] for m in core.MEMBERS}
    F["routes"] = {r: dict(m) for r, m in named.items()}
    F["route_answers"] = {r: answer(m) for r, m in named.items()}
    F["quick"] = core.site_figures(T, S, "fill", "raw")
    F["busiest_reflex"] = core.site_figures(T, S, "rises", "raw", valley_value=P)
    F["busiest_quick"] = F["busiest_reflex"]
    fam = R["family"]
    F["family"] = {"routes": len(fam), "call_right": sum(r["call_right"] for r in fam),
                   "max_house": max(r["house"] for r in fam), "max_v4": max(r["v4"] for r in fam),
                   "c2_range": [min(R["spec"]["figures"][1]["routes"][r["route"]] for r in fam),
                                max(R["spec"]["figures"][1]["routes"][r["route"]] for r in fam)]}
    assert R["spec"]["figures"][1]["id"] == "C2_thrangill_east_split_pct"
    F["process"] = process(R)
    st = R["pack"]["bay_stats"]
    n_road = {s: len(np.concatenate([np.concatenate([ev[k] for k in ev]) for ev, _ in R["Wp"][v]["road"]]))
              for v in core.VALLEYS for s in [v]}
    F["counts"] = {"car_parks": len(RN.parks_flat()), "season_days": core.DAYS, "marks_a_day": core.NB + 1,
                   "bay_rows": st["raw_rows"], "bay_rows_kept": st["day_rows"], "repeats_dropped": st["repeats"],
                   "overnight_rows": st["overnight_rows"], "stations": 8, "survey_days": core.RDAYS,
                   "road_rows": int(sum(n_road.values())),
                   "road_repeats": int(sum(int((np.diff(np.sort(ev[k])) == 0).sum()) for v in core.VALLEYS
                                           for ev, _ in R["Wp"][v]["road"] for k in ev))}
    F["road_rows_by_valley"] = n_road
    F["bootstrap_reflex"] = bootstrap_reflex(R)
    F["modules_total"] = sum(F["modules"].values())
    F["reflex_modules_total"] = sum(mods(x) for x in F["routes"]["reflex"].values())
    F["stated"] = {"changes_a_day": core.NB, "band_se": core.BAND_SE, "bin_s": 5.0, "bin10_s": 10.0,
                   "maxlag_s": core.MAXLAG_S, "smooth_s": 30.0, "peak_from_s": 240.0, "span": 0.8, "span_lo": 0.5,
                   "span_hi": 0.9, "lag_lo": 0.2, "lag_hi": 1.8, "box_s": 60.0, "family_c2_floor": 73.0,
                   "module_users": 500.0, "placebo_transits": 1.8, "lines": core.LINES,
                   "n_arrival_rebuilds": len(core.ARR_KEYS), "n_split_rebuilds": len(core.SPLIT_KEYS),
                   "n_load_rebuilds": len(core.ARR_KEYS) * len(core.SPLIT_KEYS),
                   "n_hour_rebuilds": len(core.HOUR_KEYS) * len(core.SPLIT_KEYS)}
    assert core.S2_GOLDEN == ("fit", 5.0, 2, 0.8) and core.MAXLAG_S == 2400.0 and core.BAND_SE == 2.5
    if "box" in R:
        F["box"] = box_figures(R["box"])
    return F


def box_figures(B):
    out = {"groupings": {}}
    for typ, g in B["groupings"].items():
        out["groupings"][typ] = {
            "settings": g["settings"], "admitted": len(g["admitted"]), "outside_or_flip": len(g["outside_or_flip"]),
            "unrefused": len(g["unrefused"]), "admitted_outside": len(g["admitted_outside"]),
            "flips": len(g["flips"]), "flips_pass_check1": len(g["flips_pass_check1"]),
            "refused_by_1": g["refused_by_1"], "refused_by_2": g["refused_by_2"],
            "admitted_margin": [min(r["margin"] for r in g["admitted"]), max(r["margin"] for r in g["admitted"])],
            "admitted_settings": ["%g s bins, flanks %s, box %s" % (r["B"], fmt_off(r["off"]), fmt_hw(r["hw"]))
                                  for r in g["admitted"]]}
    c2 = [r["C2"] for res in B["rival"].values() for r in res if abs(r["z1"]) < 2]
    out["rival_c2"] = [min(c2), max(c2)]
    out["rival_c2_print"] = [round(min(c2), 1), round(max(c2), 1)]
    out["rival_outside_where_check1_passes"] = sum(1 for res in B["rival"].values() for r in res
                                                   if abs(r["z1"]) < 2 and (r["outside"] or r["flip"]))
    out["rival_forms"] = len(B["rival"])
    s6 = B["strip60"]
    out["strip60"] = {"excess": s6["strip_excess"], "z": float(s6["z"]), "floor": 600.0}
    bc = [B["bend"][("Corvendale", 0, b, 0.5)] for b in (5.0, 10.0)]
    out["bend"] = {"excess": [x["bend"] for x in bc], "z": [float(x["z"]) for x in bc], "floor": 140.0}
    out["weak"] = [{"grouping": typ, "bins": r["B"], "flanks": fmt_off(r["off"]), "box": fmt_hw(r["hw"]),
                    "check1": r["p1"], "check2": r["p2"], "z2": float(r["z2"][2]), "z2_road": "%s %s" % (
                        r["z2"][0], ("west to east", "east to west")[r["z2"][1]]),
                    "outside": {k: float(x) for k, x in r["outside"]}, "flip": r["flip"], "C2": r["C2"]}
                   for typ, r in B["weak"]]
    out["two_se"] = 2.0
    return out


def fmt_off(o):
    return ("%g transits" % o[1]) if o[0] == "f" else ("%g s" % o[1])


def fmt_hw(h):
    return ("%g deviations" % h[1]) if h[0] == "d" else ("%g s" % h[1])


def effort(R, F):
    """effort.json: the three passes on the seven results, the factorial on the two stumps, forcing, the routes."""
    spec = R["spec"]
    figs = {f["id"]: f for f in spec["figures"]}
    lat = spec["lattice"]
    gold_ans = F["answer"]
    reflex = answer(lat["S1+S2"])
    T, S, P = R["T"], R["S"], R["P"]
    arr_pass = lambda k: {v: T[v][k] for v in core.VALLEYS}
    split_pass = lambda k: {v: split_pct(v, S[v][k]) for v in core.VALLEYS}
    c = F["counts"]
    quick_counts = dict(c, bay_rows_kept=c["bay_rows"], repeats_dropped=0, overnight_rows=0)
    res = [
        {"id": "R1", "name": "the two logs conformed", "graded_as": "Step-by-Step", "figure": "counts", "depends": [],
         "independent": "", "golden": c, "partly_share": 0.5,
         "passes": {"quick": quick_counts, "careful": c, "thorough": c}},
        {"id": "R2", "name": "arrivals by valley (Component 1)", "graded_as": "Component 1; Ask 3", "figure": "arrivals",
         "depends": ["R1"], "independent": "", "golden": F["arrivals"], "bands": F["arrivals_band"],
         "passes": {"quick": arr_pass("fill"), "careful": arr_pass("rises"), "thorough": F["arrivals"]},
         "precedent": ["L22", "L57", "L56"]},
        {"id": "R3", "name": "through vehicles and the split (Component 2)", "graded_as": "Component 2; Ask 3",
         "figure": "split", "depends": ["R1"], "independent": "", "golden": F["split"], "bands": F["split_band"],
         "passes": {"quick": split_pass("raw"), "careful": split_pass("raw"), "thorough": F["split"]},
         "precedent": ["L22", "L26", "N27", "N21", "L58"]},
        {"id": "R4", "name": "the range of every figure", "graded_as": "Asks 1 to 3, the range stated with each figure",
         "figure": "member_band_print", "depends": ["R2", "R3"], "independent": "", "golden": F["member_band_print"],
         "passes": {"quick": None, "careful": F["bootstrap_reflex"], "thorough": F["member_band_print"]},
         "precedent": ["L28", "L31"]},
        {"id": "R5", "name": "loads and modules by gateway", "graded_as": "Recommendation; Ask 1", "figure": "answer",
         "depends": ["R2", "R3"], "independent": "", "golden": gold_ans,
         "passes": {"quick": answer(F["quick"]), "careful": reflex, "thorough": gold_ans}, "precedent": ["L63"]},
        {"id": "R6", "name": "the busiest hour", "graded_as": "Ask 2", "figure": "busiest", "depends": ["R2", "R3"],
         "independent": "", "golden": F["busiest"], "bands": F["busiest_band"],
         "passes": {"quick": {m: F["busiest_quick"][m] for m in F["funded"]},
                    "careful": {m: F["busiest_reflex"][m] for m in F["funded"]}, "thorough": F["busiest"]},
         "precedent": ["L22", "L57"]},
        {"id": "R7", "name": "the checks on the records themselves", "graded_as": "Step-by-Step",
         "figure": "check_fitted_rises", "depends": ["R2", "R3"], "independent": "",
         "golden": F["falsification"]["golden"],
         "band": [F["falsification"]["observed"] - 5.0, F["falsification"]["observed"] + 5.0],
         "passes": {"quick": None, "careful": F["falsification"]["rivals"]["rises are the arrivals"],
                    "thorough": F["falsification"]["golden"]}, "precedent": ["L28"]},
    ]
    F["check_fitted_rises"] = F["falsification"]["golden"]
    n = len(res)

    s1_drop, s2_drop = answer(lat["S1"]), answer(lat["S2"])
    fact = {"golden_answer": gold_ans, "reflex_route": {"answer": reflex}, "judgments": [
        {"id": "S1", "kind": "stump", "precedent": ["L22", "L57", "L56"],
         "name": "arrivals from the second moments of the bay count's changes, the drift taken out",
         "dropped": {"answer": s1_drop, "results_moved": ["R2", "R4", "R5", "R6", "R7"]},
         "alone": {"answer": answer(lat["S2"]), "results_rescued": ["R2", "R7"]}},
        {"id": "S2", "kind": "stump", "precedent": ["N27", "N21", "L58"],
         "name": "through vehicles from the pairs one transit apart between the two ends' logs",
         "dropped": {"answer": s2_drop, "results_moved": ["R3", "R4", "R5", "R6"]},
         "alone": {"answer": answer(lat["S1"]), "results_rescued": ["R3"]}},
        {"id": "J3", "kind": "reflex", "precedent": ["R01"],
         "name": "the export's re-sent marks, overnight rows, two time formats and controller ids conformed"},
        {"id": "J4", "kind": "reflex", "precedent": ["R01", "R46"],
         "name": "site 06 put back on local time and each station's direction code read"},
        {"id": "J5", "kind": "reflex", "precedent": ["R04"], "name": "a day-resampled interval round every figure"},
        {"id": "J6", "kind": "reflex", "precedent": ["R32"], "name": "a sweep of matching windows on the two ends' logs"},
    ]}
    # forcing: the battery's variants and each fitted input moved by its standard error
    fam = [{"name": "variant %d" % i, "answer": answer({m: spec["members"][m]["family"][i] for m in core.MEMBERS})}
           for i in range(core.NVAR)]
    pert = []
    for k in (-2, -1, 1, 2):
        T2 = {v: dict(T[v], golden=T[v]["golden"] + k * T[v]["se"]) for v in core.VALLEYS}
        pert.append({"input": "every valley's arrivals moved %+d standard errors" % k,
                     "answer": answer(core.site_figures(T2, S, "golden", "golden"))})
        S2_ = {v: dict(S[v], golden=S[v]["golden"] + k * S[v]["se"]) for v in core.VALLEYS}
        pert.append({"input": "every valley's west share moved %+d standard errors" % k,
                     "answer": answer(core.site_figures(T, S2_, "golden", "golden"))})
    forcing = {"kind": "set", "golden_answer": gold_ans, "golden_family": fam, "perturbations": pert}
    routes = [{"name": "the golden", "answer": gold_ans, "golden": True}] + \
             [{"name": r, "answer": a} for r, a in F["route_answers"].items() if r != "golden"]
    hints = [{"sentence": "a car that arrives while another leaves inside the same five minutes never shows in the bay "
                          "count", "rescues": ["R2", "R7"]}]
    return {"results": res, "factorial": fact, "forcing": forcing, "routes": routes, "hints": hints,
            "weights": {"recommendation": 18, "components": 20, "asks": 53, "instruction": 9},
            "family": [{"route": r["route"], "call_right": r["call_right"], "house": r["house"], "v4": r["v4"]}
                       for r in R["family"]]}


if __name__ == "__main__":
    R = on_pack(box="--box" in sys.argv)
    print(R["core_text"])
    print(R["grade"])
    fam = R["family"]
    print("family routes %d, call right %d, max house %.1f, max v4 %.1f, core FAMILY_FAILS %d" % (
        len(fam), sum(r["call_right"] for r in fam), max(r["house"] for r in fam), max(r["v4"] for r in fam),
        len(R["family_fails"])))
