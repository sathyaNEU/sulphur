"""Every graded figure from target/: the pack read back (reader.py), core.py's estimators run on it, the figures held
against core.py run on the world, then figures.json (what the answer blocks and the goldens state) and effort.json
(the effort test on the cut pack) written.

    python3 task22/generator/results.py                 -> reads task22/target/, writes generator/figures.json, effort.json
    python3 task22/generator/results.py --target <dir>  -> reads another cut
    python3 task22/generator/results.py --fast          -> skips the comparison with core.py on the world
"""
import csv
import datetime as dt
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.dont_write_bytecode = True
import reader  # noqa: E402

TASK = os.path.dirname(HERE)
TARGET = os.path.join(TASK, "target")
FILES = {
    "ledger": "outage_tickets_2019-10_2026-09.csv",
    "calls": "member_outage_calls_2019-10_2026-09.csv",
    "scada": "scada_breaker_events.csv",
    "switching": "dispatch_switching_log_2019-2026.xlsx",
    "connectivity": "connectivity_model_2026-09-30.csv",
    "customers": "service_locations_2026-09-30.csv",
    "register": "device_register.xlsx",
    "med": "med_declarations_2019-2026.csv",
    "codes": "outage_system_code_lists.csv",
}
TOL = 0.005                      # the brief: every graded figure within half a per cent of core.py's on the world
STEP_TITLE = {"1": "breaker lockouts: who the breaker fed, each section to its own restoration",
              "2": "recloser bank lockouts: the customers on the phases that opened",
              "3": "fuse and transformer outages: from the loss of supply, not the first call"}
HINT_S1 = "a bank lockout takes out only the phases whose units opened, and the ledger counts every service behind the bank"
HINT_S2 = ("the ledger starts a fuse or transformer outage at its first call, and the services had been dark before "
           "anyone called")


def plain(o):
    """numpy scalars as JSON numbers"""
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.bool_):
        return bool(o)
    raise TypeError(type(o).__name__)


def r0(x):
    return int(round(float(x)))


def r1(x):
    return round(float(x), 1)


def r3(x):
    return round(float(x), 3)


def r4(x):
    return round(float(x), 4)


def listed(G, x):
    return sorted(G["call_of"](x))


def says(names):
    names = list(names)
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def stated_band(g, lo, hi, up=0.03):
    """The band the answer blocks state: the battery's span and every rival the step's own record admits, never under
    three per cent of the figure below it and `up` above it, rounded outward to whole units."""
    return [int(math.floor(min(lo, g - 0.03 * abs(g)))), int(math.ceil(max(hi, g + up * abs(g))))]


# The stated bands' edges beyond the battery, from the determinism judge's rebuilds at stage 4 (2026-12-08).
# Step 3's upper edge carries seven per cent: the golden's 5-minute grid starts on the point 1.99 minutes before the
# first call, and a grid started at the call itself or a finer one runs 1.5 to 2.4 per cent higher, on top of the valid
# routes' own spread (up to 6.4 per cent above). Step 2's edges carry the judge's rebuilds of readings a run may take:
# the prior held at its starting shares (Ash Creek 1 480), the stray rate at 0.005 and an even prior in another rebuild
# (Mesquite Flat 2 1,182; Pinnacle 1 2,637 and 2,697), repeat outage reports counted (Turkey Creek 2 277), and a
# margin under the most likely out-set (Cienega 1) and over the stray rate at 0.005 (Sand Tank 1).
UPPER_FLOOR = {"1": 0.03, "2": 0.03, "3": 0.07}
EDGES = {"2": {"Ash Creek 1": (None, 500), "Mesquite Flat 2": (1035, 1185), "Pinnacle 1": (None, 2700),
               "Turkey Creek 2": (None, 277), "Cienega 1": (1450, None), "Sand Tank 1": (None, 565)}}


def band_of(st, name, g, lo, hi):
    b = stated_band(g, lo, hi, UPPER_FLOOR[st])
    e = EDGES.get(st, {}).get(name)
    if e:
        b = [b[0] if e[0] is None else min(b[0], e[0]), b[1] if e[1] is None else max(b[1], e[1])]
    return b


def rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def pack_counts(target, G):
    """The assembly the Step-by-Step reports, counted on the shipped files."""
    t = lambda k: os.path.join(target, FILES[k])
    out = {}
    led = rows(t("ledger"))
    out["ledger rows"] = len(led)
    last = {}
    for r in led:
        if r["ticket_no"] not in last or int(r["rev"]) > int(last[r["ticket_no"]]["rev"]):
            last[r["ticket_no"]] = r
    out["tickets"] = len(last)
    out["re-opened tickets"] = sum(int(r["rev"]) > 1 for r in last.values())
    for cls in ("UNPL", "PLAN", "MBR"):
        out["%s tickets" % cls] = sum(r["ticket_class"] == cls for r in last.values())
    mins = reader.minutes
    unpl = [r for r in last.values() if r["ticket_class"] == "UNPL"]
    out["unplanned tickets of five minutes or less"] = sum(mins(r["restored_mst"]) - mins(r["opened_mst"]) <= 5.0
                                                          for r in unpl)
    declared = G["DECLARED"]
    sus = [r for r in unpl if mins(r["restored_mst"]) - mins(r["opened_mst"]) > 5.0]
    on_day = [r for r in sus if dt.date.fromisoformat(r["opened_mst"][:10]) in declared]
    out["sustained unplanned tickets"] = len(sus)
    out["opened on a declared major event day"] = len(on_day)
    idx = [r for r in sus if dt.date.fromisoformat(r["opened_mst"][:10]) not in declared]
    out["tickets in the index and the fits"] = len(idx)
    for code, lab in (("BKR", "breaker"), ("REC", "bank"), (("FUSE", "XFMR"), "fuse and transformer")):
        codes = code if isinstance(code, tuple) else (code,)
        out["%s tickets in the index" % lab] = sum(r["device_type"] in codes for r in idx)
        out["%s tickets in the reporting year" % lab] = sum(r["device_type"] in codes and r["opened_mst"] >= "2025-10-01"
                                                             for r in idx)
    out["old-style device names"] = sum(r["device_id"].startswith(("G", "XF")) and "-" in r["device_id"]
                                        and r["device_type"] in ("FUSE", "XFMR") for r in last.values())
    calls = rows(t("calls"))
    out["call rows"] = len(calls)
    for ct in ("OUT", "CB", "ST"):
        out["%s calls" % ct] = sum(r["call_type"] == ct for r in calls)
    out["prefixed service locations"] = sum("-" in r["service_location"] for r in calls)
    seen, redial = set(), 0
    for r in sorted((r for r in calls if r["call_type"] == "OUT"), key=lambda r: r["received_mst"]):
        k = (r["ticket_no"], reader.bare(r["service_location"]))
        redial += k in seen
        seen.add(k)
    out["repeat outage reports"] = redial
    out["first outage reports on index tickets"] = int(len(G["CALLS"]))
    sc = rows(t("scada"))
    out["scada rows"] = len(sc)
    out["breaker lockouts in SCADA"] = len(G["LOCKOUTS"])
    out["reclosed and held outside declared days"] = int(len(G["MOMENT"]))
    out["manual operations"] = sum(r["initiated_by"] != "PROT" for r in sc)
    out["switching orders"] = len(G["ORDERS"])
    cust = rows(t("customers"))
    for st in ("ACTIVE", "RETIRED", "PENDING"):
        out["%s service locations" % st.lower()] = sum(r["status"] == st for r in cust)
    out["connectivity rows"] = len(rows(t("connectivity")))
    out["laterals"] = int(G["NL"])
    out["recloser banks"] = len(G["BANK_ZONE"])
    return out


def main():
    target = sys.argv[sys.argv.index("--target") + 1] if "--target" in sys.argv else TARGET
    G = reader.load(target, dict(FILES))
    corelib = G["corelib"]
    NAMES, NC, LINE = G["NAMES"], G["NC"], G["LINE"]
    saidi, figures_of, call_of = G["saidi"], G["figures_of"], G["call_of"]
    GOLD = G["GOLD"]
    gcall = listed(G, GOLD)
    spec, admit = G["build_spec"]()
    figs, _ = corelib._figures(spec, {})
    steps = corelib._steps(spec)
    shares = corelib._shares(steps)
    gtuple = tuple(call_of(GOLD))

    def price(pname, bname, s_cm=None):
        v = G["fig_values"](pname, bname)
        if s_cm is not None:
            v = dict(v, **{"1": s_cm})
        val = G["fig_ids"](v)
        call = call_of(saidi(pname, bname, s_cm))
        return float(corelib._score_v6(figs, shares, call == gtuple, lambda f: val[f["id"]]))

    # ------------------------------------------------------------------ the comparison with core.py on the world
    if "--fast" not in sys.argv:
        import core as C
        bad = []
        for nm, a, b in (("breaker customer-minutes", G["S_GOLD"], C.S_GOLD), ("bank customers interrupted", G["CI_G"], C.CI_G),
                         ("fuse and transformer customer-minutes", G["FCM_G"], C.FCM_G), ("SAIDI", GOLD, C.GOLD)):
            a, b = np.asarray(a, float), np.asarray(b, float)
            off = np.abs(a - b) > TOL * np.maximum(np.abs(b), 1.0)
            if off.any():
                bad.append("%s: %s" % (nm, ", ".join("%s %.1f against %.1f" % (NAMES[c], a[c], b[c])
                                                        for c in np.flatnonzero(off))))
        if list(C.call_of(C.GOLD)) != list(call_of(GOLD)):
            bad.append("the list: %s against %s" % (call_of(GOLD), C.call_of(C.GOLD)))
        cspec, _ = C.build_spec()
        cb = {f["id"]: f for f in cspec["figures"]}
        for f in spec["figures"]:
            c = cb.get(f["id"])
            if c is None:
                bad.append("%s is not one of core.py's figures" % f["id"])
                continue
            lo = min(c["golden"] - 1.5 * (c["golden"] - c["band"][0]), c["golden"] - 0.03 * abs(c["golden"]))
            hi = max(c["golden"] + 1.5 * (c["band"][1] - c["golden"]), c["golden"] + 0.03 * abs(c["golden"]))
            if not lo <= f["golden"] <= hi:
                bad.append("%s %.1f is outside core.py's band %.1f to %.1f" % (f["id"], f["golden"], lo, hi))
        fam_bad = [p + " / " + b for (p, b), x in zip(G["FAMILY"], G["FAM"]) if tuple(call_of(x)) != gtuple]
        if fam_bad:
            bad.append("rebuilds that move the list on the pack: %s" % "; ".join(fam_bad))
        if len(G["FAMILY"]) != len(C.FAMILY):
            bad.append("the battery holds %d rebuilds on the pack against core.py's %d" % (len(G["FAMILY"]), len(C.FAMILY)))
        assert not bad, "the pack's figures differ from core.py's on the world: " + " | ".join(bad)
        worst = max(float(np.max(np.abs(np.asarray(G[k], float) - np.asarray(getattr(C, k), float))
                                 / np.maximum(np.abs(np.asarray(getattr(C, k), float)), 1.0)))
                    for k in ("S_GOLD", "CI_G", "FCM_G", "GOLD"))
        print("the pack's figures equal core.py's on the world to %.4f per cent; the list and the %d rebuilds the same"
              % (100 * worst, len(G["FAMILY"])))

    # ------------------------------------------------------------------ the three steps' figures
    S_GOLD, S_FACE, CI_G, FCM_G = G["S_GOLD"], G["S_FACE"], G["CI_G"], G["FCM_G"]
    CI_F, _ = figures_of("face", "golden")
    _, FCM_R = figures_of("golden", "recorded")
    ledger_of = {"1": S_FACE, "2": CI_F, "3": FCM_R}
    tag_step = {"breaker": "1", "banks": "2", "fuses": "3"}
    by_id = {}
    for f in spec["figures"]:
        tag, nm = f["id"].split("_", 1)
        c = next(k for k in range(NC) if NAMES[k].replace(" ", "") == nm)
        st = tag_step[tag]
        by_id[f["id"]] = (st, c, f)
    fig = {"call": says(gcall), "call list": gcall, "line": LINE, "circuits": list(NAMES),
           "customers": {NAMES[c]: int(G["NCUST"][c]) for c in range(NC)},
           "customers in all": int(G["NCUST"].sum()), "codes": {NAMES[c]: G["CODES"][c] for c in range(NC)}}
    stepfig = {"1": {}, "2": {}, "3": {}}
    for fid, (st, c, f) in by_id.items():
        g = f["golden"]
        stepfig[st][NAMES[c]] = {"golden": r0(g), "raw": r3(g), "band": band_of(st, NAMES[c], g, f["band"][0], f["band"][1]),
                                 "ledger": r0(ledger_of[st][c]), "id": fid,
                                 "sentence": "on the list" if NAMES[c] in gcall else "off the list"}
    fig["steps"] = stepfig
    fig["step 1 none"] = [NAMES[c] for c in range(NC) if NAMES[c] not in stepfig["1"]]
    fig["ledger over conformed, bank customers interrupted"] = [r3(np.min(CI_F / CI_G)), r3(np.max(CI_F / CI_G))]
    fig["ledger over conformed, fuse and transformer customer-minutes"] = [r3(np.min(FCM_R / FCM_G)),
                                                                           r3(np.max(FCM_R / FCM_G))]
    fig["breaker ledger, all circuits"] = {NAMES[c]: r0(S_FACE[c]) for c in range(NC) if S_FACE[c] > 0}

    # ------------------------------------------------------------------ the Combine (shown, never graded)
    FAM = np.array(G["FAM"])
    REFLEX = saidi("face", "recorded")
    DIRECT = G["DIRECT"]
    rl = G["r_lag"]("golden", "golden")
    bank_cm = G["by_circuit"](G["R_RY"], lambda i: G["P_ALL"]["golden"][i] * (G["EV"][i]["dur"] + rl[i]))
    fig["saidi"] = {NAMES[c]: {"golden": r1(GOLD[c]), "family": [r1(FAM[:, c].min()), r1(FAM[:, c].max())],
                               "margin": r1(GOLD[c] - LINE), "ledger": r1(REFLEX[c]), "direct": r1(DIRECT[c]),
                               "bank customer-minutes": r0(bank_cm[c]), "bank customer-minutes raw": r3(bank_cm[c]),
                               "customer-minutes": r0(GOLD[c] * G["NCUST"][c]), "raw": round(float(GOLD[c]), 6),
                               "customer-minutes raw": r3(GOLD[c] * G["NCUST"][c])} for c in range(NC)}
    fig["system saidi"] = r1(float((GOLD * G["NCUST"]).sum() / G["NCUST"].sum()))
    fig["ledger list"] = listed(G, REFLEX)
    fig["direct list"] = listed(G, DIRECT)
    fig["rejected"] = says(sorted(set(fig["ledger list"]) - set(gcall)))
    fig["missed by the ledger"] = says(sorted(set(gcall) - set(fig["ledger list"])))
    fig["variants"] = len(G["FAMILY"])
    gi = [c for c in range(NC) if NAMES[c] in gcall]
    oth = [c for c in range(NC) if c not in gi]
    fig["nearest approach"] = {"listed": r1(FAM[:, gi].min()), "unlisted": r1(FAM[:, oth].max())}

    # the steps left out, alone and in pairs: a step left out takes the ledger's figure for it
    left = [("step 1", saidi("golden", "golden", S_FACE)), ("step 2", saidi("face", "golden")),
            ("step 3", saidi("golden", "recorded")), ("steps 1 and 2", saidi("face", "golden", S_FACE)),
            ("steps 1 and 3", saidi("golden", "recorded", S_FACE)), ("steps 2 and 3", REFLEX), ("all three", DIRECT)]
    lp = {"step 1": ("golden", "golden", S_FACE), "step 2": ("face", "golden", None), "step 3": ("golden", "recorded", None),
          "steps 1 and 2": ("face", "golden", S_FACE), "steps 1 and 3": ("golden", "recorded", S_FACE),
          "steps 2 and 3": ("face", "recorded", None), "all three": ("face", "recorded", S_FACE)}
    fig["steps left out"] = {k: {"saidi": {NAMES[c]: r1(x[c]) for c in range(NC)}, "list": listed(G, x),
                                 "count": len(call_of(x)), "score": r1(price(*lp[k]))} for k, x in left}

    # ------------------------------------------------------------------ the routes
    R = {"reflex": ("face", "recorded"), "rigorous": ("face", "scada"), "generous": ("third", "nodefl"),
         "calibrated": ("face", "scal"), "hedge": ("face", "recorded"), "cutoff": ("callers", "cut 5-8 from 23"),
         "S1": ("face", "golden"), "S2": ("golden", "recorded"), "one fact S1": ("third", "golden"),
         "one fact S2": ("golden", "gaps"), "S1 over": ("callers", "golden"), "S2 over": ("golden", "nodefl")}
    routes = {}
    for k, (p, b) in R.items():
        x = saidi(p, b)
        ci, fcm = figures_of(p, b)
        routes[k] = {"setting": [p, b], "list": listed(G, x), "score": r1(price(p, b)),
                     "saidi": {NAMES[c]: r1(x[c]) for c in range(NC)},
                     "bank customers interrupted": {NAMES[c]: r0(ci[c]) for c in range(NC)},
                     "fuse and transformer customer-minutes": {NAMES[c]: r0(fcm[c]) for c in range(NC)}}
    fig["routes"] = routes

    # the valid rebuilds the Alternative Answers box names, and the battery's spread of each step's figures
    def bandcount(st, vals):
        """How many of a step's figures a rebuild lands inside the stated bands."""
        return sum(stepfig[st][NAMES[c]]["band"][0] <= vals[c] <= stepfig[st][NAMES[c]]["band"][1]
                   for c in range(NC) if NAMES[c] in stepfig[st])

    valid = {}
    for p in G["PN"][1:]:
        x = saidi(p, "golden")
        ci, _ = figures_of(p, "golden")
        valid["step 2: " + p] = {"saidi": {NAMES[c]: r1(x[c]) for c in range(NC)}, "list": listed(G, x),
                                 "bank customers interrupted": {NAMES[c]: r0(ci[c]) for c in range(NC)},
                                 "inside": bandcount("2", ci)}
    for b in G["BN"][1:]:
        x = saidi("golden", b)
        _, fcm = figures_of("golden", b)
        off = [abs(fcm[c] / FCM_G[c] - 1.0) for c in range(NC)]
        valid["step 3: " + b] = {"saidi": {NAMES[c]: r1(x[c]) for c in range(NC)}, "list": listed(G, x),
                                 "fuse and transformer customer-minutes": {NAMES[c]: r0(fcm[c]) for c in range(NC)},
                                 "inside": bandcount("3", fcm),
                                 "off by 3 per cent or more": sum(o >= 0.03 for o in off),
                                 "largest per cent off": r1(100 * max(off)), "smallest per cent off": r1(100 * min(off))}
    fig["valid routes"] = valid
    fig["refused"] = {k: list(v) for k, v in G["REFUSED"].items()}
    fig["battery"] = {"step 2": list(G["PN"]), "step 3": list(G["BN"]),
                      "rows": [{"step 2": p, "step 3": b, "saidi": {NAMES[c]: r1(x[c]) for c in range(NC)},
                                "list": listed(G, x)} for (p, b), x in zip(G["FAMILY"], G["FAM"])]}

    # every rival of a hard step on that step's own record
    def table_of(tests):
        return [{"statistic": t[0], "record": r4(t[1]), "rival": r4(t[2]), "z": None if t[3] is None else r1(t[3]),
                 "rejects": bool(t[4])} for t in tests]
    p_names = ["golden"] + list(G["P_RIV"])
    b_names = ["golden", "recorded", "scada", "gaps", "const", "nodefl", "scal"] + [
        b for b in G["B_RULES"] if b.startswith("rate at") or b.startswith("cut ")]
    rivals = {}
    for p in p_names:
        x = saidi(p, "golden")
        ci, _ = figures_of(p, "golden")
        rivals["step 2: " + p] = {"tests": table_of(G["p_tests"](p)), "rejected": bool(G["rejected_p"](p)),
                                  "saidi": {NAMES[c]: r1(x[c]) for c in range(NC)}, "list": listed(G, x),
                                  "inside": bandcount("2", ci), "score": r1(price(p, "golden"))}
    for b in b_names:
        x = saidi("golden", b)
        _, fcm = figures_of("golden", b)
        rivals["step 3: " + b] = {"tests": table_of(G["b_tests"](b)), "rejected": bool(G["rejected_b"](b)),
                                  "saidi": {NAMES[c]: r1(x[c]) for c in range(NC)}, "list": listed(G, x),
                                  "inside": bandcount("3", fcm), "score": r1(price("golden", b))}
    fig["rivals"] = rivals

    # ------------------------------------------------------------------ the fits and the record tests (R2, R4, R6)
    SUB_SIZE = G["SUB_SIZE"]
    size = np.zeros(3, int)
    for ci in range(NC):
        for k in G["P_INFO"][ci]["W"].argmax(1):
            size[SUB_SIZE[k] - 1] += 1
    fig["bank lockouts in the archive"] = int(size.sum())
    fig["units opened, most likely out-set"] = {"one": int(size[0]), "two": int(size[1]), "three": int(size[2])}
    exp_units = np.zeros(3)
    for ci in range(NC):
        Wt = G["P_INFO"][ci]["W"]
        for s in (1, 2, 3):
            exp_units[s - 1] += float(Wt[:, SUB_SIZE == s].sum())
    fig["units opened, expected"] = {"one": r1(exp_units[0]), "two": r1(exp_units[1]), "three": r1(exp_units[2])}
    g = G["B_MODEL"]["golden"]
    hz = {}
    for wk, lab in ((0, "weekday"), (1, "weekend")):
        hz[lab] = {"%02d:00" % h: r3(g["h"][g["btab"][h, wk]]) for h in range(24)}
    fig["calling rate, calls an hour a household"] = hz
    fig["share left after confirmation"] = r3(g["delta"])
    fig["minutes to the phone where SCADA timed the trip"] = round(float(G["S_LAG"]), 2)
    fig["calling, 00:00 to 05:00"] = r3(g["h"][g["btab"][2, 0]])
    fig["calling, 07:00"] = r3(g["h"][g["btab"][7, 0]])
    fig["calling, 17:00 to 21:00"] = [r3(min(g["h"][g["btab"][h, 0]] for h in range(17, 21))),
                                      r3(max(g["h"][g["btab"][h, 0]] for h in range(17, 21)))]
    pt = G["p_tests"]("golden")
    bt = {t[0]: t for t in G["b_tests"]("golden")}
    obs, pred, nsm = G["small_group_share"]("golden")
    clock = G["clock_pred"]("golden")
    fig["tests"] = {
        "like pairs": {"pairs": int(pt[0][0].split("share of ")[1].rstrip(")")), "differ": r3(pt[0][2]),
                       "limit": pt[0][1]},
        "under the laterals that called twice": {"share": r3(pt[1][2]), "limit": pt[1][1]},
        "no whole number of phases": {"share": r3(pt[2][2]), "limit": pt[2][1]},
        "first reports of one to three services": {"blocks": ["%02d:00 to %02d:00" % b for b in G["BLOCKS"]],
                                                   "record": [r3(v) for v in G["CLOCK_OBS"]],
                                                   "golden": [r3(v) for v in clock],
                                                   "faults": [r3(v) for v in G["CLOCK_FAULT"]],
                                                   "outages": len(G["SMALL"])},
        "held-out year": {"ratio": r4(G["held_out_ratio"]("golden")),
                          "off by": r4(abs(G["held_out_ratio"]("golden") - 1.0)),
                          "generous": r4(G["held_out_ratio"]("nodefl")), "calibrated": r4(G["held_out_ratio"]("scal"))},
        "small laterals inside 90 minutes": {"record": r3(obs), "golden": r3(pred), "laterals": int(nsm)},
        "later calls before the confirmation": {"ratio": r4(next(t for k, t in bt.items() if k.startswith(
            "later calls before the confirmation, over"))[2])},
        "later calls after the confirmation": {"ratio": r4(next(t for k, t in bt.items() if k.startswith(
            "later calls after"))[2])},
    }
    fig["stray calls a service a lockout"] = None
    num = den = 0.0
    for ci in range(NC):
        f = G["P_INFO"][ci]
        outside = (1.0 - f["W"] @ G["SUB_HAS"][:, f["z"]]) * f["S"]
        num += float((f["Y"] * outside).sum())
        den += float((G["LAT_N"][f["lats"]][None, :] * outside).sum())
    fig["stray calls a service a lockout"] = r4(num / den)
    fig["conventions"] = {"stray rate": 0.002, "stray rate battery": [0.001, 0.005], "restarts": 16, "seed": int(G["SEED"]),
                          "prior on units": [0.8, 0.12, 0.08], "prior updated on lockouts with calls": 10,
                          "look back hours": 36, "grid minutes": 5, "fault clock smoothing hours": 3,
                          "small laterals": [3, 10], "small lateral minutes": 90, "pair overlap": 0.6,
                          "pair differ": 0.15, "pair differ per cent": 15, "big lateral": 12, "sustained minutes": 5,
                          "line": LINE, "stream base": 700, "calls on a lateral before it counts as out": 2,
                          "whole phase within per cent": 10}
    fig["policy"] = 412
    fig["calling hours"] = {"small hours": "00:00 to 05:00", "morning": "07:00", "evening": "17:00 to 21:00"}

    # ------------------------------------------------------------------ the forcing: each fitted input moved by a fifth
    pert = []
    g0 = G["B_MODEL"]["golden"]
    moves = [("share left after confirmation x 0.8", G["b_model"](delta=g0["delta"] * 0.8)),
             ("share left after confirmation x 1.2", G["b_model"](delta=g0["delta"] * 1.2))]
    for fct in (0.8, 1.2):
        m = dict(g0)
        m["h"] = g0["h"] * fct
        m["fwd"] = {}
        moves.append(("calling rate x %.1f" % fct, m))
        m = dict(g0)
        m["react"] = g0["react"] * fct
        m["fwd"] = {}
        moves.append(("minutes to the phone x %.1f" % fct, m))
    for name, m in moves:
        G["B_MODEL"][name] = m
        G["F_LAG"][name] = G["lags"](name, G["F_RY"], G["N_F"])
        x = saidi("golden", name)
        j = int(np.argmin(np.abs(x - LINE)))
        pert.append({"input": name, "answer": listed(G, x), "nearest": NAMES[j], "saidi": r1(x[j])})
    for name in ("stray rate halved", "stray rate 0.005", "even prior on units"):
        x = saidi(name, "golden")
        j = int(np.argmin(np.abs(x - LINE)))
        pert.append({"input": name, "answer": listed(G, x), "nearest": NAMES[j], "saidi": r1(x[j])})
    fig["perturbations"] = pert

    # ------------------------------------------------------------------ each start at its posterior median or mode
    # The box's second tempting wrong approach: each outage dated at the median or the most likely point of its start's
    # posterior instead of the mean, summed. The posterior is core.py's lag_posterior for the golden model, rebuilt here
    # with its weights (its mean is asserted to be the golden's start); the bank lockouts' starts are dated the same way
    # at their expected customers interrupted. Against it, the year's total drawn jointly from every outage's posterior.
    g0 = G["B_MODEL"]["golden"]
    cum0 = np.concatenate([[0.0], np.cumsum(g0["h"][g0["hb"]])])
    kk = np.arange(0, int(g0["horizon"] / 5.0) + 1) * 5.0
    rl0 = G["r_lag"]("golden", "golden")

    def posterior(i, n):
        t1 = G["EV"][i]["created"] - g0["react"]
        s = t1 - kk
        s = s[s >= 0]
        hs = np.interp(s, G["HGRID"], cum0)
        w = g0["prior"][((s / 60.0) % 24).astype(int)] * np.exp(-n * (hs[0] - hs))
        return g0["react"] + kk[:len(s)], w / w.sum()

    post = {}
    for i in G["F_RY"]:
        post[i] = (G["N_F"][i],) + posterior(i, G["N_F"][i])
        assert abs(float((post[i][1] * post[i][2]).sum()) - G["F_LAG"]["golden"][i]) < 1e-6, i
    for i in G["R_RY"]:
        n = max(G["P_ALL"]["golden"][i], 1.0)
        post[i] = (G["P_ALL"]["golden"][i],) + posterior(i, n)
        assert abs(float((post[i][1] * post[i][2]).sum()) - rl0[i]) < 1e-6, i

    def at(pick):
        lag = {i: pick(l, w) for i, (_, l, w) in post.items()}
        fcm = G["by_circuit"](G["F_RY"], lambda i: G["N_F"][i] * (G["EV"][i]["dur"] + lag[i]))
        bcm = G["by_circuit"](G["R_RY"], lambda i: G["P_ALL"]["golden"][i] * (G["EV"][i]["dur"] + lag[i]))
        x = (S_GOLD + bcm + fcm) / G["NCUST"]
        return {"saidi": {NAMES[c]: r1(x[c]) for c in range(NC)}, "list": listed(G, x),
                "fuse and transformer customer-minutes": {NAMES[c]: r0(fcm[c]) for c in range(NC)},
                "inside": bandcount("3", fcm)}

    fig["starts at a point of the posterior"] = {
        "median": at(lambda l, w: float(l[int(np.searchsorted(np.cumsum(w), 0.5))])),
        "most likely": at(lambda l, w: float(l[int(np.argmax(w))]))}
    DRAW_SEED, DRAWS = [int(G["SEED"]), 900], 4000
    rng = np.random.default_rng(DRAW_SEED)
    tot = np.zeros((DRAWS, NC))
    for c in range(NC):
        tot[:, c] = S_GOLD[c]
    for i, (n, l, w) in sorted(post.items()):
        c = G["EV"][i]["c"]
        tot[:, c] += n * (G["EV"][i]["dur"] + l[rng.choice(len(w), size=DRAWS, p=w)])
    tot = tot / G["NCUST"][None, :]
    tk = NAMES.index("Turkey Creek 2")
    fig["starts drawn jointly"] = {"seed": DRAW_SEED, "draws": DRAWS, "circuit": "Turkey Creek 2",
                                   "median": r1(np.median(tot[:, tk])),
                                   "5th and 95th percentiles": [r1(np.percentile(tot[:, tk], 5)),
                                                                r1(np.percentile(tot[:, tk], 95))],
                                   "over the line": r3(float((tot[:, tk] > LINE).mean())),
                                   "lists on the draws' medians": listed(G, np.median(tot, 0))}

    # ------------------------------------------------------------------ step 1 on the switching log's entered times
    # (the judge's second pass, 2026-12-08: a reading that moves the call, ruled out by SCADA's own close times)
    A = reader.read(target, dict(FILES), mess=["entered"])
    x = saidi("golden", "golden", A["S_GOLD"])
    from openpyxl import load_workbook
    sc = {}
    for r in rows(os.path.join(target, FILES["scada"])):
        if r["status"] == "CLOSE":
            sc.setdefault(r["point"], set()).add(r["event_time_mst"])
    steps_ = []
    wb = load_workbook(os.path.join(target, FILES["switching"]), read_only=True)
    for ws in wb.worksheets:
        hdr = None
        for r in ws.iter_rows(values_only=True):
            if hdr is None:
                hdr = list(r) if r and r[0] == "Order" else None
                continue
            if r[0] is not None:
                steps_.append(dict(zip(hdr, r)))
    wb.close()
    stamp = lambda t: t.strftime("%Y-%m-%d %H:%M:%S")
    lock = {d["Order"] for d in steps_ if d["Operation"] == "LOCKOUT"}
    closes = [d for d in steps_ if d["Order"] in lock and str(d["Device"]).endswith("-CB") and d["Operation"] == "CLOSE"]
    assert len(closes) == len(lock)
    fig["entered times"] = {
        "saidi": {NAMES[c]: r1(x[c]) for c in range(NC)}, "list": listed(G, x),
        "breaker customer-minutes": {NAMES[c]: r0(A["S_GOLD"][c]) for c in range(NC) if A["S_GOLD"][c] > 0},
        "lockouts' breaker closes": len(closes),
        "at the performed time": sum(stamp(d["Performed (MST)"]) in sc.get(d["Device"], ()) for d in closes),
        "at the entered time": sum(stamp(d["Entered (MST)"]) in sc.get(d["Device"], ()) for d in closes),
        "entered later, median minutes": r1(float(np.median([(d["Entered (MST)"] - d["Performed (MST)"]).total_seconds()
                                                             / 60.0 for d in closes])))}
    og = G["own_gap"]
    fig["gaps on the year"] = {"outages": len(G["F_RY"]),
                               "starts 00:00 to 05:00": r3(G["block_share"](np.array(
                                   [G["EV"][i]["created"] - og(i) for i in G["F_RY"]]))[0])}

    # ------------------------------------------------------------------ v6 prices on the pack
    prices = {"golden": price("golden", "golden"), "S1": price("face", "golden"), "S2": price("golden", "recorded"),
              "S1+S2": price("face", "recorded")}
    for k in ("rigorous", "generous", "calibrated", "hedge", "cutoff"):
        prices[k] = price(*R[k])
    prices["direct"] = price("face", "recorded", S_FACE)
    fig["v6"] = {k: r1(v) for k, v in prices.items()}
    fig["assembly"] = pack_counts(target, G)

    # ------------------------------------------------------------------ effort.json
    def cells(st, vals):
        return {nm: float(vals[next(c for c in range(NC) if NAMES[c] == nm)]) for nm in stepfig[st]}

    def golden_cells(st):
        return {nm: d["golden"] for nm, d in stepfig[st].items()}

    def band_cells(st):
        return {nm: d["band"] for nm, d in stepfig[st].items()}
    units = dict(fig["units opened, most likely out-set"])
    rates = {"share left after confirmation": fig["share left after confirmation"],
             "calling, 00:00 to 05:00": fig["calling, 00:00 to 05:00"], "calling, 07:00": fig["calling, 07:00"]}
    checks = {"like pairs that differ": fig["tests"]["like pairs"]["differ"],
              "held-out year off by": fig["tests"]["held-out year"]["off by"],
              "small laterals inside 90 minutes": fig["tests"]["small laterals inside 90 minutes"]["golden"]}
    whole = "the call is graded whole: %s filed for %s, and the recommendation item carries no partial credit"
    res = [
        {"id": "R1", "name": "breaker lockouts by home circuit", "graded_as": "Step 1 result; Ask 1", "step": "1",
         "figure": "effort R1", "depends": [], "independent": "", "golden": golden_cells("1"), "bands": band_cells("1"),
         "passes": {"quick": cells("1", S_FACE), "careful": golden_cells("1"), "thorough": golden_cells("1")}},
        {"id": "R2", "name": "phase classes and units opened", "graded_as": "Step-by-Step sub-steps (Independent step 2)",
         "step": "2", "figure": "effort R2", "depends": [], "independent": "", "golden": units,
         "passes": {"quick": None, "careful": None, "thorough": dict(units)}, "precedent": ["L56", "L03"]},
        {"id": "R3", "name": "customers interrupted on bank lockouts", "graded_as": "Step 2 result; Ask 2", "step": "2",
         "figure": "effort R3", "depends": ["R2"], "independent": "", "golden": golden_cells("2"), "bands": band_cells("2"),
         "passes": {"quick": cells("2", CI_F), "careful": cells("2", CI_F), "thorough": golden_cells("2")},
         "precedent": ["L56", "L57", "L03"]},
        {"id": "R4", "name": "the calling rate and the share left", "graded_as": "Step-by-Step sub-steps (Independent step 3)",
         "step": "3", "figure": "effort R4", "depends": [], "independent": "", "golden": rates,
         "passes": {"quick": None, "careful": None, "thorough": dict(rates)}, "precedent": ["L60", "L53"]},
        {"id": "R5", "name": "fuse and transformer customer-minutes", "graded_as": "Step 3 result; Ask 3", "step": "3",
         "figure": "effort R5", "depends": ["R4"], "independent": "", "golden": golden_cells("3"), "bands": band_cells("3"),
         "passes": {"quick": cells("3", FCM_R), "careful": cells("3", FCM_R), "thorough": golden_cells("3")},
         "precedent": ["L53", "L57", "L60", "L26"]},
        {"id": "R6", "name": "each fit against its own record", "graded_as": "Step-by-Step sub-steps (steps 2 and 3)",
         "figure": "effort R6", "depends": ["R2", "R4"], "independent": "", "golden": checks,
         "passes": {"quick": None, "careful": None, "thorough": dict(checks)}, "precedent": ["L28"]},
        {"id": "R7", "name": "the list", "graded_as": "Recommendation", "figure": "effort R7",
         "depends": ["R1", "R3", "R5"], "independent": "", "golden": gcall,
         "passes": {"quick": {"value": fig["direct list"], "grade": "missed",
                              "why": whole % (says(fig["direct list"]), says(gcall))},
                    "careful": {"value": fig["ledger list"], "grade": "missed",
                                "why": whole % (says(fig["ledger list"]), says(gcall))},
                    "thorough": gcall}, "precedent": ["L56", "L03"]},
    ]
    for r in res:
        fig["effort " + r["id"]] = r["golden"]
    fam_rows = [{"name": "step 2: %s; step 3: %s" % (p, b), "answer": listed(G, x)} for (p, b), x in zip(G["FAMILY"], G["FAM"])]
    shortcuts = [{"name": k, "answer": routes[k]["list"]} for k in
                 ("reflex", "S1", "S2", "rigorous", "generous", "calibrated", "cutoff", "one fact S1", "one fact S2",
                  "S1 over", "S2 over")]
    shortcuts.append({"name": "direct", "answer": fig["direct list"]})
    E = {
        "rubric": "v6",
        "steps": {"1": {"title": STEP_TITLE["1"], "hard": False, "share": 20.0},
                  "2": {"title": STEP_TITLE["2"], "hard": True, "share": 27.5},
                  "3": {"title": STEP_TITLE["3"], "hard": True, "share": 27.5}},
        "results": res,
        "hints": [{"sentence": HINT_S1, "rescues": ["R2", "R3"]}, {"sentence": HINT_S2, "rescues": ["R4", "R5"]}],
        "factorial": {
            "golden_answer": gcall,
            "reflex_route": {"answer": fig["ledger list"]},
            "judgments": [
                {"id": "S1", "kind": "stump", "step": "2", "name": "who lost supply on a recloser bank lockout: the units "
                 "that opened, from who called together", "precedent": spec["stumps"]["S1"]["precedents"],
                 "dropped": {"answer": routes["S1"]["list"], "results_moved": ["R2", "R3"]},
                 "alone": {"answer": routes["S2"]["list"], "results_rescued": ["R2", "R3"]}},
                {"id": "S2", "kind": "stump", "step": "3", "name": "when a fuse or transformer outage began: the wait "
                 "behind the first call from the fitted calling", "precedent": spec["stumps"]["S2"]["precedents"],
                 "dropped": {"answer": routes["S2"]["list"], "results_moved": ["R4", "R5"]},
                 "alone": {"answer": routes["S1"]["list"], "results_rescued": ["R4", "R5"]}},
                {"id": "J3", "kind": "reflex", "step": "1", "name": "the switching log replayed for the breaker lockouts",
                 "precedent": ["R38", "R46"]},
                {"id": "J4", "kind": "reflex", "name": "duplicates, key formats, call types, ticket classes, re-opened "
                 "tickets", "precedent": ["R01"]},
                {"id": "J5", "kind": "reflex", "name": "the exclusions and the denominator the policy states",
                 "precedent": ["R51"]}]},
        "forcing": {"kind": "set", "golden_answer": gcall, "golden_family": fam_rows, "shortcuts": shortcuts,
                    "perturbations": [{"input": p["input"], "answer": p["answer"]} for p in pert]},
        "routes": [{"name": "the golden", "answer": gcall, "golden": True}] +
                  [{"name": s["name"], "answer": s["answer"]} for s in shortcuts],
        "core_prices": {k: r1(v) for k, v in prices.items()},
    }
    with open(os.path.join(HERE, "figures.json"), "w") as f:
        json.dump(fig, f, indent=1, sort_keys=True, default=plain)
    with open(os.path.join(HERE, "effort.json"), "w") as f:
        json.dump(E, f, indent=1, sort_keys=True, default=plain)
    print("the list: %s | v6 %s" % (fig["call"], fig["v6"]))
    for st in ("1", "2", "3"):
        print("step %s: " % st + "; ".join("%s %s %s (ledger %s)" % (nm, d["golden"], d["band"], d["ledger"])
                                          for nm, d in stepfig[st].items()))
    print("SAIDI: " + "; ".join("%s %.1f" % (nm, d["golden"]) for nm, d in fig["saidi"].items()))
    print("perturbations: " + "; ".join("%s %s %.1f" % (p["input"], p["nearest"], p["saidi"]) for p in pert))


if __name__ == "__main__":
    main()
