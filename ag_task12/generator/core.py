#!/usr/bin/env python3
"""core.py, architecture 9: Coralhaven Business Finance Corporation's FY2028 bid on the six lots of the Nordbrandt Bank Australia SME book.

The call: bid a lot when its FY2028 risk-adjusted contribution before credit loss (Schedule A of the term sheet)
exceeds its FY2028 expected credit loss, ECL = PD x LGD x EAD (term sheet section 3). Each member's figure is its ECL in
AUD M; its line is its Schedule A contribution, so a lot under its line is bid and a lot over it is declined.

  Step 1, FY2028 PD by lot: the FX term is the signed net position from the trade settlement file net of forward cover,
          and the FY2028 cover is what the forward register still holds after the seller stopped writing forwards.
  Step 2, FY2028 LGD by lot: revaluations lean on the prior figure; the disposal records give the weight on the fresh
          reading, so the latest two readings are unanchored before the CRE index carries them to the sale months.
  Step 3, FY2028 EAD by lot: the 2024 pilot withheld the feed from the collections queue only; the Tallyo outage took it
          from every reader, and with no feed after transfer the drawdown is the no-feed drawdown of a connected firm.

    python3 ag_task12/generator/core.py            # CORE PASS level 5, or CORE FAIL
    python3 ag_task12/generator/core.py --quick    # the main seed only (no seed sweep)
"""
import itertools
import os
import pickle
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", ".claude", "skills", "stumping"))
import corelib  # noqa: E402
import estimators as E  # noqa: E402
import sim  # noqa: E402

SEED = sim.SEED
MULTI_SEEDS = (SEED + 11, SEED + 23, SEED + 37, SEED + 51, SEED + 67)
LOTS = sim.LOTS
CACHE = os.environ.get("AG12_CACHE", "/tmp/ag12_core_cache")

# Schedule A of the term sheet: FY2028 risk-adjusted contribution before credit loss, AUD M (net interest income and
# fees less cost to serve less the capital charge), as the seller's data room and Coralhaven's pricing set them.
C_LOT = {"L1": 2.17, "L2": 1.15, "L3": 3.45, "L4": 2.75, "L5": 2.85, "L6": 2.55}


def ecl(pd_, lgd_, ead_):
    """FY2028 ECL by lot, AUD M: PD and LGD in percent, EAD in AUD M."""
    return {l: pd_[l] / 100.0 * lgd_[l] / 100.0 * ead_[l] for l in LOTS}


def steps_for(seed):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, "steps_%d.pkl" % seed)
    if os.path.exists(p) and os.path.getmtime(p) > max(os.path.getmtime(os.path.join(HERE, f))
                                                       for f in ("sim.py", "estimators.py")):
        with open(p, "rb") as fh:
            return pickle.load(fh)
    w = sim.simulate_world(seed)
    r = (E.step1_all(w), E.step2_all(w), E.step3_all(w))
    with open(p, "wb") as fh:
        pickle.dump(r, fh)
    return r


def build_core(seed=SEED, c_lot=None):
    r1, r2, r3 = steps_for(seed)
    c_lot = dict(c_lot or C_LOT)
    g1, g2, g3 = r1["golden"], r2["golden"], r3["golden"]
    golden = ecl(g1, g2, g3)
    truth = ecl(r1["truth"], r2["truth"], r3["truth"])

    v1 = [r1["variants"][k] for k in sorted(r1["variants"])]
    v2 = [r2["variants"][k] for k in sorted(r2["variants"])]
    v3 = [r3["variants"][k] for k in sorted(r3["variants"])]

    # the members' honest family: each step's rebuilds with the other two steps golden
    fam_maps = [ecl(a, g2, g3) for a in v1] + [ecl(g1, b, g3) for b in v2] + [ecl(g1, g2, c) for c in v3]
    # the Cartesian battery (every combination of rebuilds) must hold the call as well
    gcall = {l: golden[l] < c_lot[l] for l in LOTS}
    cart_flips, cart_total, cart_dev = 0, 0, {l: 0.0 for l in LOTS}
    for a, b, c in itertools.product(v1, v2, v3):
        e = ecl(a, b, c)
        cart_total += 1
        if any((e[l] < c_lot[l]) != gcall[l] for l in LOTS):
            cart_flips += 1
        for l in LOTS:
            cart_dev[l] = max(cart_dev[l], abs(e[l] - golden[l]))

    def mem_routes(l):
        return {"direct": ecl(r1["direct"], r2["direct"], r3["direct"])[l],
                "rigorous": ecl(r1["rigorous"], r2["rigorous"], r3["rigorous"])[l]}

    members = {l: {"lines": [c_lot[l]], "truth": truth[l], "golden": golden[l],
                   "family": [m[l] for m in fam_maps], "routes": mem_routes(l)} for l in LOTS}

    def pick(r, key, on):
        return r[key] if on else r["golden"]

    lattice = {}
    for n in (1, 2, 3):
        for comb in itertools.combinations(("S1", "S2", "S3"), n):
            lattice["+".join(comb)] = ecl(pick(r1, "hurried", "S1" in comb), pick(r2, "hurried", "S2" in comb),
                                          pick(r3, "hurried", "S3" in comb))

    run_routes = {
        "generous": ecl(r1["generous"], r2["generous"], r3["generous"]),
        "calibrated": ecl(r1["direct"], r2["calibrated"], r3["hurried"]),
        "hedge": ecl(r1["hedge"], r2["hedge"], r3["hedge"]),
        "cutoff": ecl(r1["cutoff_0.10"], r2["cutoff_12"], r3["cutoff_1"]),
        "cutoff:loose": ecl(r1["cutoff_0.05"], r2["cutoff_18"], r3["cutoff_3"]),
        "cutoff:strict": ecl(r1["cutoff_0.20"], r2["cutoff_6"], r3["cutoff_2"]),
    }

    stumps = {
        "S1": {
            "axis": "against",
            "opens": "L1",
            "said_out_loud": "A borrower's FX risk is its signed net trade position after the forward cover that is "
                             "still in force, and over FY2028 most of that cover runs off because the seller stopped "
                             "writing forwards in September 2026.",
            "steps_left": 4,
            "precedents": ["L130", "L136", "L140"],
            "sides": {"over": ecl(r1["over"], g2, g3)},
            "one_fact_shortcut": {"members": ecl(r1["one_fact"], g2, g3),
                                  "figures": {"F1_%s" % l: r1["one_fact"][l] for l in LOTS}},
        },
        "S2": {
            "axis": "when",
            "opens": "L3",
            "said_out_loud": "Each revaluation leans on the previous figure, so the latest valuation lags the market; "
                             "the disposal records give the weight on the fresh reading that unanchors it.",
            "steps_left": 4,
            "precedents": ["L80", "L141", "L139"],
            "sides": {"over": ecl(g1, r2["over"], g3)},
            "one_fact_shortcut": {"members": ecl(g1, r2["one_fact"], g3),
                                  "figures": {"F2_%s" % l: r2["one_fact"][l] for l in LOTS}},
        },
        "S3": {
            "axis": "who",
            "opens": "L3",
            "said_out_loud": "The 2024 pilot withheld the feed from the collections queue only, while the outage took "
                             "it from every reader, and a firm that connects draws harder whether or not the feed runs.",
            "steps_left": 4,
            "precedents": ["L73", "L78", "L79"],
            "sides": {"over": ecl(g1, g2, r3["over"])},
            "one_fact_shortcut": {"members": ecl(g1, g2, r3["one_fact"]),
                                  "figures": {"F3_%s" % l: r3["one_fact"][l] for l in LOTS}},
        },
    }

    steps = {
        "Step1": {"title": "FY2028 12-month PD by lot (limit-weighted, %)", "stumps": ["S1"], "share": 25.0},
        "Step2": {"title": "FY2028 LGD by lot (against limit, %)", "stumps": ["S2"], "share": 25.0},
        "Step3": {"title": "FY2028 EAD by lot (AUD M)", "stumps": ["S3"], "share": 25.0},
    }
    sent = {"L1": "A", "L2": "A", "L3": "A", "L4": "B", "L5": "B", "L6": "B"}
    routes_of = {
        1: (r1, {"rigorous": "rigorous", "direct": "direct", "generous": "generous", "calibrated": "direct",
                 "hedge": "hedge", "cutoff": "cutoff_0.10"}),
        2: (r2, {"rigorous": "rigorous", "direct": "direct", "generous": "generous", "calibrated": "calibrated",
                 "hedge": "hedge", "cutoff": "cutoff_12"}),
        3: (r3, {"rigorous": "rigorous", "direct": "direct", "generous": "generous", "calibrated": "hurried",
                 "hedge": "hedge", "cutoff": "cutoff_1"}),
    }
    figures = []
    for k, (r, rmap) in routes_of.items():
        vs = [r["variants"][n] for n in sorted(r["variants"])]
        for l in LOTS:
            figures.append({
                "id": "F%d_%s" % (k, l), "step": "Step%d" % k, "weight": 1.0, "sentence": "F%d%s" % (k, sent[l]),
                "golden": r["golden"][l], "family": [v[l] for v in vs],
                "lattice": {key: (r["hurried"][l] if ("S%d" % k) in key.split("+") else r["golden"][l])
                            for key in lattice},
                "routes": {name: r[src][l] for name, src in rmap.items()},
            })

    f1, f2, f3 = r1["falsification"], r2["falsification"], r3["falsification"]
    falsification = {
        "check": "Held-out composite: FY2016 and FY2021 exporter-importer default-rate gap error (pp), plus 10 x the "
                 "mean log error of falling-market disposal prices predicted from rising-market fits, plus 10 x the "
                 "CCF error on connected defaults whose whole window sat in the outage, each predicted out of sample",
        "observes_target": False,
        "truth": 0.0,
        "golden": f1["golden"] + 10 * f2["golden"] + 10 * f3["golden"],
        "rivals": {
            "reflex_pooled_haircut_history": f1["pooled"] + 10 * f2["indexed_haircut"] + 10 * f3["history"],
            "division_origination_pilot": f1["division"] + 10 * f2["origination_indexed"] + 10 * f3["pilot"],
            "unsigned_rawlatest_neverconnected": f1["unsigned"] + 10 * f2["latest_raw"] + 10 * f3["never_connected"],
        },
    }

    spec = {"task": "ag_task12", "rubric": "v6", "call": "lines", "profile": "each", "members": members,
            "stumps": stumps, "lattice": lattice, "steps": steps, "figures": figures, "run_routes": run_routes,
            "falsification": falsification}
    diag = {"r1": r1, "r2": r2, "r3": r3, "golden": golden, "truth": truth, "cart_flips": cart_flips,
            "cart_total": cart_total, "cart_dev": cart_dev, "gcall": gcall, "c_lot": c_lot}
    return spec, diag


def show(spec, diag):
    golden, truth = diag["golden"], diag["truth"]
    r1, r2, r3 = diag["r1"], diag["r2"], diag["r3"]
    print("AG_TASK12 arch 9: Coralhaven Business Finance Corporation, six Nordbrandt SME lots, bid when FY2028 ECL < Schedule A contribution")
    print("lot  C_lot   golden_ECL  truth_ECL  call     margin  cart_dev  margin/cart")
    for l in LOTS:
        m = abs(diag["c_lot"][l] - golden[l])
        print("%s  %5.2f   %8.3f   %8.3f   %-7s %6.3f  %7.3f   %5.2f" % (
            l, diag["c_lot"][l], golden[l], truth[l], "BID" if diag["gcall"][l] else "DECLINE", m, diag["cart_dev"][l],
            m / max(diag["cart_dev"][l], 1e-9)))
    print("Cartesian battery: %d/%d combinations flip a lot" % (diag["cart_flips"], diag["cart_total"]))
    for name, r, unit in (("PD %", r1, 3), ("LGD %", r2, 3), ("EAD M", r3, 1)):
        print("--", name)
        for key in ("truth", "golden", "hurried", "rigorous", "direct", "generous", "one_fact", "over"):
            print("   %-9s" % key + " ".join("%s %9.*f" % (l, unit, r[key][l]) for l in LOTS))
    print("-- lattice calls (BID set)")
    for k, v in spec["lattice"].items():
        print("   %-9s %s" % (k, sorted(l for l in LOTS if v[l] < diag["c_lot"][l])))
    for k, v in spec["run_routes"].items():
        print("   %-13s %s" % (k, sorted(l for l in LOTS if v[l] < diag["c_lot"][l])))


def main():
    quick = "--quick" in sys.argv
    spec, diag = build_core(SEED)
    show(spec, diag)
    seed_ok = 0
    if not quick:
        print("-- seed sweep")
        # each seed is a different world, so Schedule A is re-set at the same ratio to that world's true ECL:
        # the sweep tests the mechanism (stumps flip, golden holds the call), not one world's lines
        ratio = {l: C_LOT[l] / diag["truth"][l] for l in LOTS}
        for sd in MULTI_SEEDS:
            t = build_core(sd)[1]["truth"]
            sp, dg = build_core(sd, {l: round(ratio[l] * t[l], 2) for l in LOTS})
            rows, lvl = corelib.check(sp)
            same = dg["gcall"] == diag["gcall"]
            ok = lvl == 5 and same and dg["cart_flips"] == 0
            seed_ok += int(ok)
            print("   seed %d: level %d, call %s, Cartesian flips %d%s" % (
                sd, lvl, "same" if same else "MOVED", dg["cart_flips"],
                "" if ok else "  FAILS: %s" % [r[0] for r in rows if r[1] == "FAIL"]))
    rc = corelib.run(spec)
    if rc != 0:
        return rc
    if diag["cart_flips"]:
        print("Cartesian battery moves the call")
        return 1
    if not quick:
        # the shipped seed must pass at level 5 (corelib.run above); the sweep is a robustness read on other
        # worlds and must hold on a strict majority of them, with the count printed and disclosed in the note
        print("seed sweep: %d/%d worlds hold level 5, the same call and no Cartesian flip" % (seed_ok, len(MULTI_SEEDS)))
        if seed_ok * 2 <= len(MULTI_SEEDS):
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
