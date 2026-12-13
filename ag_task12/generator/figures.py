#!/usr/bin/env python3
"""Runs the estimators on the cut pack (target/) and writes generator/figures.json and generator/effort.json.

Every figure the answer blocks and the golden workbook state comes from here, computed on the shipped files through
packio's record scoping; the pack figures are asserted equal to core.py's figures on the simulated records."""
import itertools
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core  # noqa: E402
import estimators as E  # noqa: E402
import packio  # noqa: E402
import sim  # noqa: E402

LOTS = sim.LOTS
ROUTES = ("golden", "hurried", "rigorous", "generous", "one_fact", "over", "direct")


def ecl(a, b, c):
    return core.ecl(a, b, c)


def bidset(e, C):
    return [l for l in LOTS if e[l] < C[l]]


def tbl(d):
    return {l: float(d[l]) for l in LOTS}


def compute(target):
    w = packio.load(target)
    r1, r2, r3 = E.step1_all(w), E.step2_all(w), E.step3_all(w)
    # parity with core.py on the simulated records (cached by core.steps_for)
    c1, c2, c3 = core.steps_for(core.SEED)
    drift = 0.0
    for a, b in ((r1, c1), (r2, c2), (r3, c3)):
        for key in ROUTES:
            for l in LOTS:
                drift = max(drift, abs(a[key][l] - b[key][l]) / abs(b[key][l]))
    assert drift < 1e-9, "pack figures drift from core.py: %g" % drift
    spec, diag = core.build_core(core.SEED)
    C = dict(core.C_LOT)
    g = ecl(r1["golden"], r2["golden"], r3["golden"])
    call = bidset(g, C)
    assert call == bidset(diag["golden"], C)

    F = {"seed": core.SEED, "parity_max_relative_drift": drift, "c_lot": C, "call_bid": call,
         "call_decline": [l for l in LOTS if l not in call]}
    F["pd"] = {k: tbl(r1[k]) for k in ROUTES + ("unsigned", "cutoff_0.05", "cutoff_0.10", "cutoff_0.20")}
    F["lgd"] = {k: tbl(r2[k]) for k in ROUTES + ("calibrated", "cutoff_6", "cutoff_12", "cutoff_18")}
    F["ead"] = {k: tbl(r3[k]) for k in ROUTES + ("cutoff_1", "cutoff_2", "cutoff_3")}
    F["ecl"] = {"golden": tbl(g)}
    F["pd_golden"], F["lgd_golden"], F["ead_golden"] = tbl(r1["golden"]), tbl(r2["golden"]), tbl(r3["golden"])
    F["headroom"] = {l: C[l] - g[l] for l in LOTS}
    F["headroom_pct"] = {l: 100 * (C[l] - g[l]) / C[l] for l in LOTS}
    # each step's honest family and its envelope
    fam = {}
    for nm, r in (("pd", r1), ("lgd", r2), ("ead", r3)):
        fam[nm] = {"variants": {k: tbl(v) for k, v in sorted(r["variants"].items())},
                   "min": {l: min(v[l] for v in r["variants"].values()) for l in LOTS},
                   "max": {l: max(v[l] for v in r["variants"].values()) for l in LOTS}}
    F["family"] = fam
    # bands: the family's envelope, never tighter than 3 percent either side of the golden
    F["bands"] = {nm: {l: [min(fam[nm]["min"][l], r["golden"][l] * 0.97), max(fam[nm]["max"][l], r["golden"][l] * 1.03)]
                       for l in LOTS} for nm, r in (("pd", r1), ("lgd", r2), ("ead", r3))}
    # Cartesian battery
    v1 = [r1["variants"][k] for k in sorted(r1["variants"])]
    v2 = [r2["variants"][k] for k in sorted(r2["variants"])]
    v3 = [r3["variants"][k] for k in sorted(r3["variants"])]
    lo = {l: 1e9 for l in LOTS}
    hi = {l: -1e9 for l in LOTS}
    flips = 0
    for a, b, c in itertools.product(v1, v2, v3):
        e = ecl(a, b, c)
        if bidset(e, C) != call:
            flips += 1
        for l in LOTS:
            lo[l], hi[l] = min(lo[l], e[l]), max(hi[l], e[l])
    F["cartesian"] = {"total": len(v1) * len(v2) * len(v3), "flips": flips, "n_variants": [len(v1), len(v2), len(v3)],
                      "ecl_min": lo, "ecl_max": hi}
    # single-step and paired drops (hurried method on the dropped steps, golden elsewhere)
    pick = lambda r, on: r["hurried"] if on else r["golden"]  # noqa: E731
    lat = {}
    for n in (1, 2, 3):
        for comb in itertools.combinations(("S1", "S2", "S3"), n):
            e = ecl(pick(r1, "S1" in comb), pick(r2, "S2" in comb), pick(r3, "S3" in comb))
            lat["+".join(comb)] = {"ecl": tbl(e), "bid": bidset(e, C)}
    F["lattice"] = lat
    routes = {}
    for key in ("rigorous", "generous", "one_fact", "direct"):
        e = ecl(r1[key], r2[key], r3[key])
        routes[key] = {"ecl": tbl(e), "bid": bidset(e, C)}
    for k, (a, b, c) in {"S1_over": (r1["over"], r2["golden"], r3["golden"]),
                         "S2_over": (r1["golden"], r2["over"], r3["golden"]),
                         "S3_over": (r1["golden"], r2["golden"], r3["over"]),
                         "S1_rigorous": (r1["rigorous"], r2["golden"], r3["golden"]),
                         "S2_rigorous": (r1["golden"], r2["rigorous"], r3["golden"]),
                         "S3_rigorous": (r1["golden"], r2["golden"], r3["rigorous"]),
                         "S1_generous": (r1["generous"], r2["golden"], r3["golden"]),
                         "S2_generous": (r1["golden"], r2["generous"], r3["golden"]),
                         "S3_generous": (r1["golden"], r2["golden"], r3["generous"]),
                         "S1_one_fact": (r1["one_fact"], r2["golden"], r3["golden"]),
                         "S2_one_fact": (r1["golden"], r2["one_fact"], r3["golden"]),
                         "S3_one_fact": (r1["golden"], r2["golden"], r3["one_fact"])}.items():
        e = ecl(a, b, c)
        routes[k] = {"ecl": tbl(e), "bid": bidset(e, C)}
    F["routes"] = routes
    pert = {}
    for k, v in r1["perturb"].items():
        e = ecl(v, r2["golden"], r3["golden"])
        pert[k] = {"ecl": tbl(e), "bid": bidset(e, C)}
    for k, v in r2["perturb"].items():
        e = ecl(r1["golden"], v, r3["golden"])
        pert[k] = {"ecl": tbl(e), "bid": bidset(e, C)}
    for k, v in r3["perturb"].items():
        e = ecl(r1["golden"], r2["golden"], v)
        pert[k] = {"ecl": tbl(e), "bid": bidset(e, C)}
    F["perturbations"] = pert
    # step internals for the workbook and the write-up
    names = (["intercept"] + ["lot %s" % l for l in LOTS[1:]] + ["division %s" % d for d in sim.DIVS[1:]]
             + ["log revenue less 15.6", "GDP growth less 2.5", "cash rate change", "TWI log change",
                "net FX share x (1 - cover) x TWI log change"])
    F["s1"] = {"coef": dict(zip(names, [float(x) for x in r1["beta"]])), "fy28_cover_in_force": tbl(r1["h28_mean"]),
               "fy26_cover": tbl(r1["cover26_mean"]), "twi_log_change_fy28": sim.DTWI_FY28,
               "falsification": {k: (float(v) if not isinstance(v, dict) else {str(a): float(b) for a, b in v.items()})
                                 for k, v in r1["falsification"].items()}}
    F["s1"]["fy26_cover_pct"] = {l: 100.0 * v for l, v in F["s1"]["fy26_cover"].items()}
    F["s1"]["fy28_cover_pct"] = {l: 100.0 * v for l, v in F["s1"]["fy28_cover_in_force"].items()}
    # the governing documents' own constants as the write-up quotes them (term sheet 3.3, Schedule B)
    F["terms"] = {"cost_pct_of_price": 100 * sim.COST_PCT, "cost_fixed_aud": sim.COST_FIXED, "sale_lag_months": 12,
                  "twi_fy2027": sim.TWI[2027], "twi_fy2028": sim.TWI_FY28, "gdp_fy2028": sim.GDP_FY28,
                  "cash_rate_change_fy2028": sim.CASH_CHG_FY28,
                  # the method constants the Step-by-Step names (estimators.s1_falsification, step2_all grid)
                  "exporter_threshold_pct": 8.0, "importer_threshold_pct": -8.0, "ageing_grid_step": 0.0005}
    phi, wgt, dl = r2["params"]
    F["s2"] = {"phi": float(phi), "fresh_weight": float(wgt), "w": float(wgt),
               "ageing_per_year": float(dl), "n_disposals": int(r2["n_disposals"]),
               "anchored_share_current": float(r2["anchored_share_current"]),
               "falsification": {k: float(v) for k, v in r2["falsification"].items()}}
    p3 = r3["params"]
    bnames = ["intercept", "connected", "feed delivered share", "collections alerts withheld share"] + [
        "division %s" % d for d in sim.DIVS[1:]]
    F["s3"] = {"coef": dict(zip(bnames, [float(x) for x in p3["b"]])), "delta_full_overlap": float(p3["delta_full"]),
               "pilot_effect": float(p3["rct"]), "n_full_overlap": int(p3["n_full_overlap"]),
               "n_pilot": int(p3["n_pilot"]),
               "falsification": {k: float(v) for k, v in r3["falsification"].items()}}
    f1, f2, f3 = r1["falsification"], r2["falsification"], r3["falsification"]
    F["falsification_golden"] = f1["golden"] + 10 * f2["golden"] + 10 * f3["golden"]
    F["falsification"] = {"golden": f1["golden"] + 10 * f2["golden"] + 10 * f3["golden"],
                          "reflex": f1["pooled"] + 10 * f2["indexed_haircut"] + 10 * f3["history"],
                          "rigorous": f1["division"] + 10 * f2["origination_indexed"] + 10 * f3["pilot"],
                          "unsigned": f1["unsigned"] + 10 * f2["latest_raw"] + 10 * f3["never_connected"]}
    # lot profile from the tape
    B = w["B"]
    cur = w["current"]
    lots_c = B["lot"][cur]
    lim = B["limit"][cur]
    drawn = np.array([w["drawn_now"][int(i)] for i in cur])
    conn = (B["conn_m"][cur] >= 0) & (B["conn_m"][cur] <= w["extract_m"])
    F["lot_profile"] = {l: {"facilities": int((lots_c == l).sum()), "limit_aud_m": float(lim[lots_c == l].sum() / 1e6),
                            "drawn_aud_m": float(drawn[lots_c == l].sum() / 1e6),
                            "connected_share": float(conn[lots_c == l].mean())} for l in LOTS}
    F["counts"] = packio.counts(target)
    F["n_panel"] = len(w["panel"])
    F["n_defaulted_facilities"] = len(w["dfac"])
    F["n_current"] = int(len(cur))
    F["review_routes"] = review_routes(w, target, r1, r2, r3, C)
    # bands widened to every valid route the determinism review ran (determinism_check_report_pass2.md); the
    # wrong approaches are asserted outside them in checks.py
    for nm, env in REVIEW_ENVELOPE.items():
        for l in LOTS:
            lo_, hi_ = F["bands"][nm][l]
            F["bands"][nm][l] = [min(lo_, env[l][0]), max(hi_, env[l][1])]
    return F, (r1, r2, r3)


# valid-route envelope from the stage 4 determinism review (probit link, FY2014/FY2021 hold-out, ageing clock and
# fitting-scale readings of the two-valuation model); PD and LGD in percent
REVIEW_ENVELOPE = {
    "pd": {"L1": (3.50, 4.10), "L2": (1.50, 1.64), "L3": (1.65, 1.83), "L4": (3.24, 3.82), "L5": (2.60, 2.95),
           "L6": (1.65, 1.81)},
    "lgd": {"L1": (10.5, 11.5), "L2": (9.2, 10.1), "L3": (32.4, 34.9), "L4": (9.9, 10.9), "L5": (13.2, 14.4),
            "L6": (18.7, 20.4)},
}


def review_routes(w, target, r1, r2, r3, C):
    """Two further wrong approaches the determinism review raised, each with the data check that rules it out:
    the net FX share scaled by FX turnover instead of revenue, and the LedgerLink connection term set to nil
    because consents lapse at completion."""
    import csv
    from sim import mi
    B, cur = w["B"], w["current"]
    T = E.step1_tables(w)
    fy, y = T["fy"], T["y"]
    gdp = np.array([sim.GDP[f] for f in fy])
    cash = np.array([sim.CASH_CHG[f] for f in fy])
    d = np.array([sim.dtwi(f) for f in fy])
    gpos = T["xgross"] > 0
    xt = np.where(gpos, T["xnet"] / np.where(gpos, T["xgross"], 1.0), 0.0)
    lim = B["limit"][cur].astype(float)
    lots_c, div_c = B["lot"][cur], B["div"][cur]
    rev_c = np.array([w["tape_rev"][int(i)] for i in cur])
    bid_c = B["bid"][cur]
    has26 = np.array([(int(b), 2026) in T["net"] for b in bid_c])
    net_c = np.where(has26, [T["net"].get((int(b), 2026), 0.0) for b in bid_c],
                     np.array([T["net"].get((int(b), 2027), 0.0) for b in bid_c]) / 0.75)
    gr_c = np.where(has26, [T["gross"].get((int(b), 2026), 0.0) for b in bid_c],
                    np.array([T["gross"].get((int(b), 2027), 0.0) for b in bid_c]) / 0.75)
    xt_c = np.where(gr_c > 0, net_c / np.where(gr_c > 0, gr_c, 1.0), 0.0)
    cov = {}
    for b_, side, tm, mm, notional in w["register"]:
        if mi(2027, 7) <= mm <= mi(2028, 6):
            cov[b_] = cov.get(b_, 0.0) + notional
    h28 = np.array([min(cov.get(int(b), 0.0) / abs(e), 1.0) if abs(e) > 0 else 0.0 for b, e in zip(bid_c, net_c)])
    n = len(cur)
    X = E.s1_features(T["lot"], T["div"], T["lrev"], gdp, cash, d, [xt * (1 - T["cover"]) * d], {})
    bt = E.logit_fit(X, y)
    Xc = E.s1_features(lots_c, div_c, np.log(rev_c), np.full(n, sim.GDP_FY28), np.full(n, sim.CASH_CHG_FY28),
                       np.full(n, sim.DTWI_FY28), [xt_c * (1 - h28) * sim.DTWI_FY28], {})
    pd_t = E.wmean_by_lot(E.sigmoid(Xc @ bt) * 100.0, lots_c, lim)
    e_t = ecl(pd_t, r2["golden"], r3["golden"])
    # both scalings in one logit: Wald z of each
    Xj = E.s1_features(T["lot"], T["div"], T["lrev"], gdp, cash, d,
                       [T["xnet"] * (1 - T["cover"]) * d, xt * (1 - T["cover"]) * d], {})
    bj = E.logit_fit(Xj, y)
    pj = E.sigmoid(Xj @ bj)
    se = np.sqrt(np.diag(np.linalg.inv(Xj.T @ (Xj * (pj * (1 - pj))[:, None]))))
    # connection term at nil
    b3 = r3["params"]["b"]
    drawn = np.array([w["drawn_now"][int(i)] for i in cur])
    Xn = np.column_stack([np.ones(n), np.zeros(n), np.zeros(n), np.zeros(n)]
                         + [(div_c == v).astype(float) for v in sim.DIVS[1:]])
    e_c = drawn + np.clip(Xn @ b3, 0, 1) * (lim - drawn)
    ead_n = {l: float(e_c[lots_c == l].sum() / 1e6) for l in LOTS}
    e_n = ecl(r1["golden"], r2["golden"], ead_n)
    # the pin: the Tallyo outage is the pack's own FY2028 state (no feed to any system) for connected borrowers;
    # their drawdown under it is predicted by the never-connected level (connection term at nil) and by the golden
    f3 = r3["falsification"]
    return {"turnover_fx": {"pd": tbl(pd_t), "coef": float(bt[-1]), "ecl": tbl(e_t), "bid": bidset(e_t, C),
                            "joint_z_revenue": float(bj[-2] / se[-2]), "joint_z_turnover": float(bj[-1] / se[-1])},
            "connection_nil": {"ead": ead_n, "ecl": tbl(e_n), "bid": bidset(e_n, C),
                               "outage_miss": float(f3["never_connected"]), "outage_miss_golden": float(f3["golden"]),
                               "outage_observed": float(f3["observed"]),
                               "n_outage": int(r3["params"]["n_full_overlap"])}}


def effort(F):
    C = F["c_lot"]
    call = F["call_bid"]

    def res(rid, name, step, area_fig, key, prec):
        return {"id": rid, "name": name, "step": step, "graded_as": "%s result" % step.replace("Step", "Step "),
                "figure": area_fig, "depends": [], "independent": "", "golden": F[key]["golden"],
                "bands": F["bands"][key],
                "passes": {"quick": F[key]["direct"], "careful": F[key]["hurried"], "thorough": F[key]["golden"]},
                "precedent": prec}

    R = [res("R1", "FY2028 probability of default by lot", "Step1", "pd_golden", "pd", ["L130", "L140", "L136"]),
         res("R2", "FY2028 loss given default by lot", "Step2", "lgd_golden", "lgd", ["L80", "L141", "L139"]),
         res("R3", "FY2028 exposure at default by lot", "Step3", "ead_golden", "ead", ["L78", "L79", "L73"])]
    R[0]["independent"] = ("credit_review_panel_fy2014_fy2026.csv, trade_settlement_statistics_fy2014_fy2027.csv, "
                           "forward_contract_register_20270331.csv, macro_financial_year_series.csv, "
                           "cutoff_loan_tape_20270331.csv")
    R[1]["independent"] = ("collateral_valuation_history.csv, workout_realisations.csv, "
                           "cre_capital_value_index_quarterly.csv, cre_index_projection_2027q2_2029q2.csv, "
                           "cutoff_loan_tape_20270331.csv")
    R[2]["independent"] = ("defaulted_revolving_facilities.csv, ledgerlink_consent_register.csv, "
                           "ledgerlink_feed_delivery_log_monthly.csv, collections_alert_pilot_2024_assignment.csv, "
                           "cutoff_loan_tape_20270331.csv")
    fz = F["falsification"]
    R.append({"id": "R4", "name": "held-out checks on the three estimates", "graded_as": "Step-by-Step",
              "figure": "falsification_golden", "depends": [], "independent": "historical records only",
              "golden": fz["golden"], "band": [0.0, fz["golden"] * 2.0], "partly": [fz["golden"] * 2.0, fz["golden"] * 4.0],
              "passes": {"quick": fz["reflex"], "careful": fz["golden"], "thorough": fz["golden"]},
              "precedent": ["N02", "N27"]})
    reflex = F["lattice"]["S1+S2+S3"]["bid"]
    R.append({"id": "R5", "name": "lots to bid for", "graded_as": "Recommendation", "figure": "call_bid",
              "depends": ["R1", "R2", "R3"], "independent": "", "golden": call,
              "passes": {"quick": reflex, "careful": reflex, "thorough": call}, "precedent": ["L63"]})
    lat = F["lattice"]
    fact = {"profile": "each", "golden_answer": call, "reflex_route": {"answer": reflex}, "judgments": [
        {"id": "S1", "name": "signed net FX position after the forward cover still in force over FY2028",
         "kind": "stump", "step": "Step1", "precedent": ["L130", "L140", "L136"],
         "dropped": {"answer": lat["S1"]["bid"], "results_moved": ["R1"]},
         "alone": {"answer": lat["S2+S3"]["bid"], "results_rescued": ["R1"]}},
        {"id": "S2", "name": "revaluations unanchored from the prior figure before indexing to the sale months",
         "kind": "stump", "step": "Step2", "precedent": ["L80", "L141", "L139"],
         "dropped": {"answer": lat["S2"]["bid"], "results_moved": ["R2"]},
         "alone": {"answer": lat["S1+S3"]["bid"], "results_rescued": ["R2"]}},
        {"id": "S3", "name": "feed effect read from the outage that reached every reader, net of the connection "
                             "uplift, and set to nil after transfer", "kind": "stump", "step": "Step3",
         "precedent": ["L78", "L79", "L73"],
         "dropped": {"answer": lat["S3"]["bid"], "results_moved": ["R3"]},
         "alone": {"answer": lat["S1+S2"]["bid"], "results_rescued": ["R3"]}},
        {"id": "R_HYG", "name": "record scoping: repeated ids, voided and superseded rows, date and amount formats",
         "kind": "reflex", "precedent": ["R01", "R02"],
         "dropped": {"answer": call, "results_moved": []}, "alone": {"answer": reflex, "results_rescued": []}}],
        "pairs": [{"steps": ["Step1", "Step2"], "answer": lat["S1+S2"]["bid"]},
                  {"steps": ["Step1", "Step3"], "answer": lat["S1+S3"]["bid"]},
                  {"steps": ["Step2", "Step3"], "answer": lat["S2+S3"]["bid"]}]}
    fam_names = sorted(F["family"]["pd"]["variants"])
    fam2 = sorted(F["family"]["lgd"]["variants"])
    fam3 = sorted(F["family"]["ead"]["variants"])
    gfam = []
    for k in range(12):
        a, b, c = fam_names[k % len(fam_names)], fam2[(k * 5) % len(fam2)], fam3[(k * 7) % len(fam3)]
        e = ecl(F["family"]["pd"]["variants"][a], F["family"]["lgd"]["variants"][b], F["family"]["ead"]["variants"][c])
        gfam.append({"name": "PD %s + LGD %s + EAD %s" % (a, b, c), "answer": bidset(e, C)})
    forcing = {"kind": "set", "golden_answer": call, "golden_family": gfam,
               "shortcuts": [{"name": "Reflex route", "answer": reflex},
                             {"name": "Rigorous standard route", "answer": F["routes"]["rigorous"]["bid"]},
                             {"name": "Drop S1 alone", "answer": lat["S1"]["bid"]},
                             {"name": "Drop S2 alone", "answer": lat["S2"]["bid"]},
                             {"name": "Drop S3 alone", "answer": lat["S3"]["bid"]}],
               "perturbations": [{"input": k, "answer": v["bid"]} for k, v in F["perturbations"].items()]}
    return {"rubric": "v6",
            "steps": {"Step1": {"title": "FY2028 probability of default by lot (%)", "hard": True, "share": 25.0},
                      "Step2": {"title": "FY2028 loss given default by lot (%)", "hard": True, "share": 25.0},
                      "Step3": {"title": "FY2028 exposure at default by lot (AUD M)", "hard": True, "share": 25.0}},
            "results": R,
            "hints": [{"sentence": "Each borrower's FX exposure is its signed net settlement position less the "
                                   "forward cover still running in FY2028.", "rescues": ["R1"]},
                      {"sentence": "Revaluations lean on the previous valuation, and the disposals measure how much.",
                       "rescues": ["R2"]},
                      {"sentence": "The 2024 pilot touched one reader of the feed; the Tallyo outage touched all of "
                                   "them, and connected firms draw harder regardless.", "rescues": ["R3"]}],
            "routes": [{"name": "Golden", "answer": call, "golden": True},
                       {"name": "Reflex route", "answer": reflex},
                       {"name": "Rigorous standard route", "answer": F["routes"]["rigorous"]["bid"]},
                       {"name": "Drop S1 alone", "answer": lat["S1"]["bid"]},
                       {"name": "Drop S2 alone", "answer": lat["S2"]["bid"]},
                       {"name": "Drop S3 alone", "answer": lat["S3"]["bid"]}],
            "factorial": fact, "forcing": forcing}


def main():
    if "--effort-only" in sys.argv:   # figures.json already computed from the pack: rewrite effort.json alone
        F = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
        with open(os.path.join(HERE, "effort.json"), "w") as fh:
            json.dump(effort(F), fh, indent=1)
            fh.write("\n")
        return
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    target = args[0] if args else os.path.join(HERE, "..", "target")
    F, _ = compute(target)
    with open(os.path.join(HERE, "figures.json"), "w") as fh:
        json.dump(F, fh, indent=1, sort_keys=False)
        fh.write("\n")
    with open(os.path.join(HERE, "effort.json"), "w") as fh:
        json.dump(effort(F), fh, indent=1)
        fh.write("\n")
    print("figures.json and effort.json written; call bid", F["call_bid"], "parity drift %.2g" % F["parity_max_relative_drift"])


if __name__ == "__main__":
    main()
