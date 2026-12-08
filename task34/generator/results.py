"""Every owed figure, computed from the cut pack. reader.py reads the files back into the loan-month arrays, and
core.py's estimators, loaded on their own and pointed at the pack's lending rates, price index and month-end states,
run on what the pack holds: the golden, the battery (every rebuild of each step crossed with the others'), every route
and lattice point, the first-miss check, the refused rebuilds with the data checks that refuse them, the rivals to step
3 that CR-POL-14 6.4 refuses (the loss tables and the two-stage realised-loss model) and the forcing rows. Nothing here
reads the world the pack was cut from. Writes nothing; make.py writes figures.json and effort.json from run()."""
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import reader  # noqa: E402

BOOKS = ["voo", "fhb", "con", "inv", "rur", "est"]
NAME = {"voo": "Variable owner-occupier", "fhb": "First home", "con": "Construction and land", "inv": "Investor",
        "rur": "Rural and lifestyle", "est": "Eastlake legacy"}
CODE = dict(zip(BOOKS, reader.BOOK_CODE))
IO_BOOKS = ["fhb", "con", "inv", "rur"]
CALLS = ("release", "hold", "top up")
MARGIN = 0.005                          # the band reaches half a per cent of the figure past the outermost rebuild
R1, R2 = 400, 600                       # replications: step 1, step 2 (the seed is the estimators' own, 3407 + 1)
SID = {1: "S1", 2: "S2", 3: "S3"}
KEYS = [(1,), (2,), (3,), (1, 2), (1, 3), (2, 3), (1, 2, 3)]
PRE = {1: "pd_pi", 2: "pd_io", 3: "sev"}
LAB1 = ["as filed", "one resume rate from the fourth month stopped", "a resume rate for each month to the sixth",
        "no split by repayment habit", "every rate fitted on the last 36 months", "redraws left out",
        "payout rates by book fitted apart for loans paying on time and for loans stopped or behind",
        "one resume rate from the fourth month stopped, no split by repayment habit and payout rates fitted apart by "
        "repayment state, together",
        "one resume rate from the fourth month stopped, no split by repayment habit, payout rates fitted apart by "
        "repayment state and every rate fitted on the last 36 months, together",
        "every rate fitted on the last 36 months with redraws left out",
        "the habit split and one instalment or more held in advance fitted together", "another simulation seed (3409)"]
TABLE_MONTHS = "months since conversion 0-3, 4-7, 8-13, 14-23 and 24-47"


def table_label(edges, ms):
    return ("a table of step-up band (edges %s) by %s, each cell the excess of its stops over the quiet rate, a cell "
            "under %d stops pooled with the months after it" % (", ".join("%.2f" % e for e in edges), TABLE_MONTHS, ms))


LAB2 = ["as filed", "the conversion effect in bands of months since conversion",
        "fitted on the first 36 months after conversion", "every rate fitted on 2023 to 2026",
        "every rate fitted from July 2022", None,            # the table at the filed edges, labelled in run()
        "defaults fitted directly, the step-up's effect decaying with months since conversion",
        "defaults fitted directly, the step-up's effect by band of months since conversion",
        "defaults fitted directly, the step-up's effect over the first two years after conversion",
        "another simulation seed (3409)"]
LAB3 = ["as filed", "the spread read from a table by years since valuation", "a fitted (lognormal) time to sale",
        "sale noise by property class", "the cure share by book", "the sale ratio by book",
        "sale costs as a share of the price",
        "the stray read at the balance date's age, the sale noise refitted at each sale's age at default",
        "the spread read from the sales themselves, a line on years since valuation for each class",
        "the spread read from the sales themselves, one intercept and a slope for each class",
        "the spread read from the sales themselves, a table by years since valuation and class"]
LAB3_CLOSED = "the cure share on every case closed by the balance date"
LAB3_MID = "each 2027 default dated at the middle of the year, the stray read six months older at every sale"
MID_YEAR = 0.5                          # years from the balance date to the middle of 2027


def call_of(m, carried, tol):
    """hold where the estimate lies between 80 and 120 per cent of the allowance carried, release below, top up above"""
    return {b: (CALLS[0] if m[b] < (1 - tol) * carried[b] else CALLS[2] if m[b] > (1 + tol) * carried[b] else CALLS[1])
            for b in BOOKS}


def answer(call):
    return ["%s: %s" % (NAME[b], call[b]) for b in BOOKS]


def letters(call):
    return " ".join({"release": "r", "hold": "h", "top up": "t"}[call[b]] for b in BOOKS)


def mid(a, b):
    return {k: 0.5 * (a[k] + b[k]) for k in a}


def r3(x):
    return float(round(float(x), 3))


def clean(x, nd=6):
    """JSON-ready: numpy to Python, floats to nd decimals"""
    if isinstance(x, dict):
        return {str(k): clean(v, nd) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v, nd) for v in x]
    if isinstance(x, np.ndarray):
        return [clean(v, nd) for v in x.tolist()]
    if isinstance(x, (bool, np.bool_)):
        return bool(x)
    if isinstance(x, (int, np.integer)):
        return int(x)
    if isinstance(x, (float, np.floating)):
        v = float(x)
        return None if math.isnan(v) else float(round(v, nd))
    return x


def run(target, log=None):
    log = log or (lambda *a: None)
    t0 = time.time()
    Wf, Wp, P, info = reader.build(target)
    M = reader.patch(reader.estimators(), P)
    T, PI, IO, SEED, TOL = M.T, M.PI, M.IO, M.SEED, M.TOL
    carried = reader.read_carried(target)
    log("read the pack: %.0f s" % (time.time() - t0))
    SS = M.state_at(Wp, T)
    S1 = M.sub(SS, np.isin(SS["typ"], PI))
    S2 = M.sub(SS, SS["typ"] == 2)
    S3 = M.sev_state(Wp)
    bal_pi = {b: float(SS["bal"][(SS["book"] == i) & (SS["typ"] != 2)].sum()) for i, b in enumerate(BOOKS)}
    bal_io = {b: float(SS["bal"][(SS["book"] == i) & (SS["typ"] == 2)].sum()) for i, b in enumerate(BOOKS)}

    def ecl(p1, p2, sv):
        """the policy's measure, AUD million: (balance x default rate, by repayment type) x the book's severity"""
        return {b: (bal_pi[b] * p1[b] + bal_io[b] * p2.get(b, 0.0)) * sv[b] / 1e10 for b in BOOKS}
    by_book, project, fit = M.by_book, M.project, M.fit_hazards

    # step 1: the golden and its admitted rebuilds -------------------------------------------------------------
    P0 = fit(Wf)
    Pnr = dict(P0)
    Pnr["redp"] = 0.0
    cp, cl_late, cl_info = _close_by_state(M, Wf)
    Pcs = dict(P0)
    Pcs["close"], Pcs["close_st"] = cp, cl_late
    Pc3 = fit(Wf, d_groups=[tuple(range(4, M.DMAX + 1))], vf_split=False)      # three choices taken together
    Pc3["close"], Pc3["close_st"] = cp, cl_late
    Pc4 = fit(Wf, d_groups=[tuple(range(4, M.DMAX + 1))], vf_split=False, base_from=25)
    Pc4["close"], Pc4["close_st"] = cp, cl_late
    Pc2 = fit(Wf, base_from=25)
    Pc2["redp"] = 0.0
    hz1 = [P0, fit(Wf, d_groups=[tuple(range(4, M.DMAX + 1))]),
           fit(Wf, d_groups=[(4,), (5,), (6,), tuple(range(7, M.DMAX + 1))]), fit(Wf, vf_split=False),
           fit(Wf, base_from=25), Pnr, Pcs, Pc3, Pc4, Pc2, fit(Wf, adv_term=True)]
    fam1 = [by_book(S1, project(S1, x, R=R1), PI) for x in hz1] + [by_book(S1, project(S1, P0, R=R1, seed=SEED + 2), PI)]
    r1 = M.pd_routes(Wp, SS, PI, 1)
    r1["over"] = by_book(S1, project(S1, P0, R=200, safe_from=1.0), PI)
    log("step 1: %.0f s" % (time.time() - t0))
    # step 2 ---------------------------------------------------------------------------------------------------
    Pb = fit(Wf, conv_form="steps")
    Pt = dict(P0)
    Pt["gk2"], cells2 = M.table_effect(Wf, P0)
    Pt["gk2_edges"] = M.TABLE_EDGES
    tabs, tab_cells = [], {}
    for edges in M.TABLE_BANDINGS:                       # the table at bandings drawn around the 2027 step-up,
        for ms in (30, 15):                              # thin cells pooled at 30 stops or at 15
            Px = dict(P0)
            Px["gk2"], cx = M.table_effect(Wf, P0, edges=edges, min_stops=ms)
            Px["gk2_edges"] = edges
            tabs.append(Px)
            tab_cells[(edges, ms)] = cx
    Pio = fit(Wf, io_only=True)
    hz2 = [P0, Pb, fit(Wf, kmax=36), fit(Wf, base_from=13), fit(Wf, base_from=7), Pt] + tabs + [Pio]
    hzd = _hazard_io(M, Wf, S2, P0)
    fam2 = ([by_book(S2, project(S2, x, R=R2), IO) for x in hz2] + [hzd["forms"][f] for f in ("C", "D", "B")]
            + [by_book(S2, project(S2, P0, R=R2, seed=SEED + 2), IO)])
    lab2 = list(LAB2)
    lab2[5] = table_label(M.TABLE_EDGES, 30)
    lab2[6:6] = [table_label(e, ms) for e in M.TABLE_BANDINGS for ms in (30, 15)] + [
        "base, resume and payout rates fitted on interest-only loans alone, with a level for converted loans"]
    assert len(lab2) == len(fam2)
    r2 = M.pd_routes(Wp, SS, IO, 2)
    r2["over"] = by_book(S2, project(S2, P0, R=200, over_io=True), IO)
    Pone, Plog = fit(Wf, dose_term=False), fit(Wf, conv_form="loglin")
    timing_only = by_book(S2, project(S2, Pone, R=300), IO)
    loglin = by_book(S2, project(S2, Plog, R=R2), IO)
    Pq = dict(P0)
    Pq["gk"] = np.zeros_like(P0["gk"])                   # no conversion effect: the paying rate alone
    conv = {nm: M.conv_check(Wf, x) for nm, x in (("as_filed", P0), ("loglin", Plog), ("one_effect", Pone),
                                                    ("paying_rate", Pq))}
    log("step 2: %.0f s" % (time.time() - t0))
    # step 3 ---------------------------------------------------------------------------------------------------
    F0 = M.fit_severity(Wp)
    fs3 = [F0, M.fit_severity(Wp, disp="table"), M.fit_severity(Wp, ts="lognormal"), M.fit_severity(Wp, sale_noise="class"),
           M.fit_severity(Wp, cure_by="book"), M.fit_severity(Wp, ratio_by="book"), M.fit_severity(Wp, costs="share"),
           M.fit_severity(Wp, clock="default"), M.fit_severity(Wp, disp="sales_line"),
           M.fit_severity(Wp, disp="sales_common"), M.fit_severity(Wp, disp="sales_table")] + [
               M.fit_severity(Wp, disp="sales_table", edges=e) for e in M.SALES_BANDINGS] + [
               M.fit_severity(Wp, cure_by="closed")]
    lab3 = LAB3 + ["the spread read from the sales themselves, a table by class with years since valuation cut at %s"
                   % ", ".join("%g" % x for x in e[1:-1]) for e in M.SALES_BANDINGS] + [LAB3_CLOSED]
    assert len(lab3) == len(fs3) == 15
    fam3 = [M.sev_by_book(S3, M.severity(S3, F)) for F in fs3]
    S3m = dict(S3)                                       # the sale clock: a 2027 default dated at 30 June 2027 rather
    S3m["age"] = S3["age"] + MID_YEAR                    # than at the balance date, every valuation half a year older
    fam3.append(M.sev_by_book(S3m, M.severity(S3m, F0)))
    lab3.append(LAB3_MID)
    assert len(lab3) == len(fam3) == 16
    tb = M.sev_tables(Wp, S3)
    rig3 = M.sev_by_book(S3, M.severity(S3, F0, "pooled"))
    kcal = M.sev_calibration(Wp, F0)
    r3 = {"hurried": M.sev_by_book(S3, tb["hurried"]), "direct": M.sev_by_book(S3, tb["direct"]), "rigorous": rig3,
          "shortcut": M.sev_by_book(S3, tb["shortcut"]), "over": M.sev_by_book(S3, M.severity(S3, F0, "double")),
          "calibrated": {b: rig3[b] * kcal for b in BOOKS}, "cutoff": M.sev_by_book(S3, M.severity(S3, F0, "none"))}
    log("step 3: %.0f s" % (time.time() - t0))
    G = {1: fam1[0], 2: fam2[0], 3: fam3[0]}
    RT = {1: r1, 2: r2, 3: r3}
    fams = {1: fam1, 2: fam2, 3: fam3}
    for k in (1, 2, 3):
        RT[k]["hedge"] = dict(RT[k]["rigorous"])          # the face value kept central, the signal a sensitivity
        RT[k]["half"] = mid(RT[k]["rigorous"], G[k])      # or half of it taken

    def members_with(over):
        use = {k: (RT[k][over[k]] if k in over else G[k]) for k in (1, 2, 3)}
        return ecl(use[1], use[2], use[3])
    golden = ecl(G[1], G[2], G[3])
    gcall = call_of(golden, carried, TOL)
    combos = [(a, b, c) for a in range(len(fam1)) for b in range(len(fam2)) for c in range(len(fam3))]
    famM = [ecl(fam1[a], fam2[b], fam3[c]) for a, b, c in combos]
    battery_same = all(call_of(m, carried, TOL) == gcall for m in famM)
    lattice = {"+".join(SID[k] for k in ks): members_with({k: "hurried" for k in ks}) for ks in KEYS}
    allr = lambda name: members_with({1: name, 2: name, 3: name})
    route_m = {"direct": allr("direct"), "rigorous": allr("rigorous"), "generous": allr("over"),
               "calibrated": allr("calibrated"), "hedge": allr("hedge"), "cutoff": allr("cutoff"),
               "hedge:half the signal taken": allr("half"), "cutoff:the shortcut tables": allr("shortcut")}
    hardr = lambda name: members_with({1: name, 2: name})          # step 3 made on CR-POL-14 6.4's basis
    route_b = {"direct": hardr("direct"), "rigorous": hardr("rigorous"), "generous": hardr("over"),
               "calibrated": hardr("calibrated"), "hedge": hardr("hedge"), "cutoff": hardr("cutoff"),
               "hedge:half the signal taken": hardr("half"), "cutoff:the shortcut tables": hardr("shortcut")}
    stump_m = {SID[k]: {"over": members_with({k: "over"}), "shortcut": members_with({k: "shortcut"}),
                        "hurried": members_with({k: "hurried"})} for k in (1, 2, 3)}
    fal = M.falsify(Wf)
    log("routes and the first-miss check: %.0f s" % (time.time() - t0))

    X = {"carried": carried, "tol": TOL, "seed_sim": SEED + 1, "seed_alt": SEED + 2, "reps": {"step1": R1, "step2": R2}}
    X["info"] = {k: v for k, v in info.items() if isinstance(v, (int, float, np.integer))}
    X["bal_pi"], X["bal_io"] = bal_pi, bal_io
    X["golden"] = {"step1": G[1], "step2": G[2], "step3": G[3]}
    assert len(LAB1) == len(fam1)
    X["families"] = {"step1": {"labels": LAB1, "values": fam1}, "step2": {"labels": lab2, "values": fam2},
                     "step3": {"labels": lab3, "values": fam3}}
    X["routes"] = {"step%d" % k: {nm: RT[k][nm] for nm in ("hurried", "direct", "rigorous", "shortcut", "over",
                                                           "calibrated", "cutoff", "half", "hedge")} for k in (1, 2, 3)}
    X["backtest"] = {"step1": r1["back_all"], "step2": r2["back_all"]}
    X["ecl"] = golden
    X["call"] = gcall
    X["answer"] = answer(gcall)
    X["ratio"] = {b: golden[b] / carried[b] for b in BOOKS}
    X["battery"] = {"n": len(combos), "same_call": battery_same,
                    "ratio_lo": {b: min(m[b] for m in famM) / carried[b] for b in BOOKS},
                    "ratio_hi": {b: max(m[b] for m in famM) / carried[b] for b in BOOKS},
                    "ecl_lo": {b: min(m[b] for m in famM) for b in BOOKS},
                    "ecl_hi": {b: max(m[b] for m in famM) for b in BOOKS}}
    X["lattice"] = {k: {"ecl": m, "call": call_of(m, carried, TOL)} for k, m in lattice.items()}
    X["route_members"] = {k: {"ecl": m, "call": call_of(m, carried, TOL)} for k, m in route_m.items()}
    X["route_members_basis"] = {k: {"ecl": m, "call": call_of(m, carried, TOL)} for k, m in route_b.items()}
    X["stump_members"] = {s: {k: {"ecl": m, "call": call_of(m, carried, TOL)} for k, m in d.items()}
                          for s, d in stump_m.items()}
    X["falsify"] = fal

    # the graded figures, each with its band: the battery's range and half a per cent of the figure beyond it (another
    # implementation's binning and rounding), never under 3 per cent of the figure each side
    figs = {}
    sent = {1: (("voo", "fhb", "con"), ("inv", "rur", "est")), 2: (("fhb", "con"), ("inv", "rur")),
            3: (("voo", "fhb", "con", "inv"), ("rur", "est"))}       # step 3: metropolitan, then regional security
    for k in (1, 2, 3):
        for si, bks in enumerate(sent[k]):
            for b in bks:
                g = G[k][b]
                vals = [f[b] for f in fams[k]]
                lo, hi = min(min(vals) - MARGIN * g, g * 0.97), max(max(vals) + MARGIN * g, g * 1.03)
                figs["%s_%s" % (PRE[k], b)] = {"step": "step%d" % k, "sentence": "s%d%s" % (k, "ab"[si]), "book": b,
                                                "golden": g, "band": [lo, hi], "family": vals,
                                                "routes": {nm: RT[k][nm][b] for nm in ("hurried", "direct", "rigorous",
                                                                                       "shortcut", "over", "calibrated",
                                                                                       "cutoff", "half")}}
    X["figures"] = figs

    # what the records hold, the fits, and the checks that refuse other rebuilds --------------------------------
    X.update(_backup(M, Wf, Wp, SS, S1, S2, S3, P0, Pb, F0, cells2, G, ecl, carried, TOL, timing_only, gcall))
    rows0 = conv["as_filed"][0]
    assert all([r[:2] for r in rows] == [r[:2] for r in rows0] for rows, _ in conv.values())
    X["conv_by_stepup"] = {"bands": [r[0] for r in rows0], "stops": [r[1] for r in rows0],
                           "expected_paying": [r[2] for r in conv["paying_rate"][0]],
                           "forms": {nm: {"expected": [r[2] for r in conv[nm][0]], "worst_se": conv[nm][1],
                                          "refused": conv[nm][1] > 3.0} for nm in ("as_filed", "loglin", "one_effect")}}
    X["conv_table"] = [{"edges": list(e), "pool_under": ms, "band_2027": int(np.digitize([M.DOSE[T - M.T0]], e)[0]),
                        "cells": [{"band": c[0], "from": c[1], "to": c[2], "stops": c[3], "expected": c[4]} for c in cx]}
                       for (e, ms), cx in tab_cells.items()]
    m_ = ecl(G[1], loglin, G[3])
    X["refused_loglin"] = {"rate": loglin, "A": Plog["A"], "tau": Plog["tau"],
                           "ratio": {b: m_[b] / carried[b] for b in BOOKS}, "call": call_of(m_, carried, TOL),
                           "same_call": call_of(m_, carried, TOL) == gcall}
    X.update(_rivals(M, Wf, Wp, S1, S3, P0, F0, G, ecl, carried, TOL, gcall, hzd, cp, cl_late, cl_info))
    X.update(_judge4(M, Wp, SS, S3, F0, G, ecl, carried, TOL, gcall, info))
    X["forcing"] = _forcing(M, S1, S2, S3, P0, F0, G, ecl, carried, TOL, gcall)
    X["off_basis"] = _off_basis(M, Wp, S3, F0, fs3[-1], G, RT, fam1, fam2, fam3, famM, hzd, ecl, carried, TOL, gcall,
                                bal_pi, bal_io)
    log("step 3 off the filed basis: %.0f s" % (time.time() - t0))
    X["elapsed"] = time.time() - t0
    log("done: %.0f s" % X["elapsed"])
    X["_objects"] = {"M": M, "Wf": Wf, "Wp": Wp, "SS": SS, "S1": S1, "S2": S2, "S3": S3, "P0": P0, "F0": F0}
    return X


def _backup(M, Wf, Wp, SS, S1, S2, S3, P0, Pb, F0, cells2, G, ecl, carried, TOL, timing_only, gcall):
    T, PI, IO = M.T, M.PI, M.IO
    B = {}
    W = Wf
    act_all = W.LIFE >= 0
    C = M.case_table(Wp)
    B["counts"] = {
        "performing_loans": int(len(SS["bal"])), "register_loans": int(len(W.L["book"])),
        "loans_on_tape": int(len(np.unique(Wp.LIFE[Wp.LIFE >= 0]))), "loan_months": int((Wp.LIFE >= 0).sum()),
        "transition_months": int(act_all[1:].sum()),
        "first_stops": int(W.NSW[1:].sum()), "resumes": int(W.RSW[1:].sum()), "redraws": int(W.RED[1:].sum()),
        "defaults_on_tape": int((W.EV[1:] == 1).sum()), "payouts": int((W.EV[1:] == 2).sum()),
        "cases": int(len(W.cases)), "sales_settled": int((~C["cured"] & (C["tres"] <= T)).sum()),
        "open_cases": int((C["tres"] > T).sum()), "repeat_valuations": int(len(W.pairs)),
        "performing_balance": float(SS["bal"].sum()),
        "by_book": {b: {"pi_loans": int(((SS["book"] == i) & (SS["typ"] != 2)).sum()),
                        "io_loans": int(((SS["book"] == i) & (SS["typ"] == 2)).sum())} for i, b in enumerate(BOOKS)}}
    # payouts: each book's rate over 2023 to 2026, both repayment types (the rate every forecast uses), against the
    # interest-only loans' 2022 months, when they were rolled into new terms
    ts_ = np.arange(1, T + 1)
    lf_ = W.LIFE[ts_]
    act_ = lf_ >= 0
    a_ = M.attrs(W, np.where(act_, lf_, 0))
    ev2 = W.EV[ts_] == 2
    in22 = (ts_ <= 12)[:, None]

    def rate_(m):
        return float(ev2[m].sum() / m.sum()) if m.sum() else None
    B["payouts"] = {}
    for i, b in enumerate(BOOKS):
        bk = act_ & (a_["book"] == i)
        io_, pi_ = bk & (a_["typ"] == 2), bk & (a_["typ"] != 2)
        B["payouts"][b] = {"book_2023_26": rate_(bk & ~in22), "io_2022": rate_(io_ & in22),
                           "io_2023_26": rate_(io_ & ~in22), "pi_2023_26": rate_(pi_ & ~in22)}
    B["fitted"] = {"stop_by_book": {b: P0["qb"][i] for i, b in enumerate(BOOKS)}, "grade": list(P0["gg"][1:]),
                   "over_payer": float(P0["pv"][1]), "behind": float(P0["am"]),
                   "resume": {str(x): float(P0["r"][x]) for x in range(1, M.DMAX + 1)},
                   "redraw_rate": float(P0["redp"]), "redraw_left": float(P0["redkeep"]),
                   "payout_by_book": {b: float(P0["close"][i]) for i, b in enumerate(BOOKS)},
                   "conv_A": float(P0["A"]), "conv_tau": float(P0["tau"]), "conv_A_se": float(P0["conv_se"]["A_se"]),
                   "conv_tau_lo": list(P0["conv_se"]["tau_lo"]), "conv_tau_hi": list(P0["conv_se"]["tau_hi"]),
                   "conv_bands": {"%d-%d" % (lo, hi): float(Pb["gk"][lo]) for lo, hi in
                                  ((0, 4), (4, 8), (8, 14), (14, 24), (24, 48))},
                   "counts": {"stops_quiet_by_book": list(P0["cnt"]["qb"]), "stops_behind": P0["cnt"]["am"],
                              "stops_over_payers": P0["cnt"]["pv"],
                              "stopped_months_by_group": [[list(g), n] for g, n in P0["cnt"]["r"]]}}
    B["severity_fit"] = {"valuer_error": math.sqrt(F0["sig0sq"]), "stray_per_root_year": list(np.sqrt(F0["ssq"])),
                         "stray_var_per_year": list(F0["ssq"]), "stray_var_se": list(F0["se"]["ssq"]),
                         "sale_ratio": list(np.exp(F0["lnh"])), "sale_ratio_2se": list(2 * F0["se"]["lnh"]),
                         "sale_noise": math.sqrt(F0["sigs"][0]), "cure": float(F0["cure"][0]),
                         "pooled_sale_sd": list(F0["pooled_sd"]), "cost_fix": float(F0["cost_fix"]),
                         "cost_pct": float(F0["cost_pct"]),
                         "months_to_sale": {str(m): float(F0["pmf"][m]) for m in range(len(F0["pmf"])) if F0["pmf"][m] > 0},
                         "months_to_sale_mean": float((np.arange(len(F0["pmf"])) * F0["pmf"]).sum())}
    # the stray of repeat valuations by years apart (the check that refuses one spread for every valuation age)
    p = W.pairs
    lf = p[:, 0].astype(int)
    pcl = W.L["pcl"][lf]
    reg = (pcl == 2).astype(int)
    gap = (p[:, 3] - p[:, 1]) / 12.0
    x = np.log(p[:, 4] / p[:, 2]) - (M.lix(reg, p[:, 3].astype(int)) - M.lix(reg, p[:, 1].astype(int)))
    bins = [(0, 3), (3, 7), (7, 11), (11, 99)]
    B["stray_by_gap"] = [{"years": "%d-%d" % (a, b) if b < 99 else "%d+" % a, "pairs": int(((gap >= a) & (gap < b)).sum()),
                          "mean_sq": float((x[(gap >= a) & (gap < b)] ** 2).mean())} for a, b in bins]
    B["stray_by_gap_class"] = [{"class": c, "years": "%d-%d" % (a, b) if b < 99 else "%d+" % a,
                                "pairs": int(((gap >= a) & (gap < b) & (pcl == c)).sum()),
                                "mean_sq": float((x[(gap >= a) & (gap < b) & (pcl == c)] ** 2).mean())
                                if ((gap >= a) & (gap < b) & (pcl == c)).sum() else None}
                               for c in range(3) for a, b in bins]
    ts = np.arange(1, T + 1)                            # every month on the tape after the first
    act = W.LIFE[ts] >= 0
    # timing only: the conversions followed month by month with one effect whatever the step-up
    tm = ecl(G[1], G[2], G[3])
    io_only = ecl(G[1], timing_only, G[3])
    B["refused_timing_only"] = {"rate": timing_only, "inv_ecl": io_only["inv"], "inv_ratio": io_only["inv"] / carried["inv"],
                                "inv_call": call_of(io_only, carried, TOL)["inv"], "golden_inv_ecl": tm["inv"]}
    # one resume rate whatever the months stopped
    st = act & W.PRE_S[ts]
    dd = np.minimum(W.PRE_D[ts], M.DMAX)
    rsw = W.RSW[ts]
    grp = [("1", dd == 1), ("2", dd == 2), ("3", dd == 3), ("4 to 6", (dd >= 4) & (dd <= 6)), ("7 or more", dd >= 7)]
    Pc = dict(P0)
    flat = rsw[st].sum() / st.sum()
    Pc["r"] = np.r_[0.0, np.full(M.DMAX, flat)]
    one = M.by_book(S1, M.project(S1, Pc, R=R1), PI)
    m = ecl(one, G[2], G[3])
    B["refused_one_resume"] = {"flat": float(flat), "groups": [{"months": nm, "resumed": int(rsw[st & g].sum()),
                                                                 "stopped": int((st & g).sum())} for nm, g in grp],
                               "rate": one, "voo_ratio": m["voo"] / carried["voo"],
                               "call": call_of(m, carried, TOL), "same_call": call_of(m, carried, TOL) == gcall}
    # one sale ratio for every property class
    Fa = dict(F0)
    Fa["lnh"] = np.full(3, F0["y"].mean())
    one = M.sev_by_book(S3, M.severity(S3, Fa))
    m = ecl(G[1], G[2], one)
    B["refused_one_ratio"] = {"ratio": math.exp(F0["y"].mean()), "sev": one, "est_ratio": m["est"] / carried["est"],
                              "rur_ratio": m["rur"] / carried["rur"], "call": call_of(m, carried, TOL)}
    # one stray per year for every property class
    Xr = np.column_stack([np.ones(len(x)), gap])
    be = np.linalg.lstsq(Xr, x * x, rcond=None)[0]
    Fb = dict(F0)
    Fb["strayvar"] = lambda c, g: max(be[0] / 2.0, 1e-6) + be[1] * g
    one = M.sev_by_book(S3, M.severity(S3, Fb))
    m = ecl(G[1], G[2], one)
    B["refused_one_stray"] = {"per_year": float(be[1]), "sev": one, "est_ratio": m["est"] / carried["est"],
                              "call": call_of(m, carried, TOL)}
    # one spread for every valuation age: the whole observed sale spread with no age term (the rigorous route)
    B["refused_one_spread"] = {"sev": M.sev_by_book(S3, M.severity(S3, F0, "pooled"))}
    m = ecl(G[1], G[2], B["refused_one_spread"]["sev"])
    B["refused_one_spread"].update({"est_ratio": m["est"] / carried["est"], "call": call_of(m, carried, TOL)})
    # the 2027 scenario pinned: every repayment instruction reset to the instalment due
    ng = M.by_book(S1, M.project(S1, P0, R=200, no_gain=True), PI)
    m = ecl(ng, G[2], G[3])
    B["pinned_no_gain"] = {"rate": ng, "voo_ratio": m["voo"] / carried["voo"], "call": call_of(m, carried, TOL),
                           "others_same": all(call_of(m, carried, TOL)[b] == gcall[b] for b in BOOKS if b != "voo")}
    # the state at the balance date
    var = SS["typ"] == 0
    io = SS["typ"] == 2
    conv27 = io & (SS["ioend"] > T) & (SS["ioend"] <= T + 12)
    B["state"] = {"variable_loans": int(var.sum()), "advance_mean": float(SS["b"][var].clip(0).mean()),
                  "advance_share_1plus": float((SS["b"][var] >= 1).mean()),
                  "stopped_shown_current": int((SS["stopped"] & (SS["b"] >= 0)).sum()),
                  "io_loans": int(io.sum()), "io_converting_2027": int(conv27.sum()),
                  "io_converted_oct_dec_2026": int((io & (SS["ioend"] > T - 3) & (SS["ioend"] <= T)).sum()),
                  "stepup_2027": float(M.DOSE[T - M.T0]),
                  "valuation_age": {b: float(S3["age"][S3["book"] == i].mean()) for i, b in enumerate(BOOKS)},
                  "indexed_lvr": {b: float(np.average(S3["lvr"][S3["book"] == i], weights=S3["bal"][S3["book"] == i]))
                                  for i, b in enumerate(BOOKS)}}
    # the 2027 conversion schedule: interest-only loans performing at the balance date, by book and month
    sched = []
    for i, b in enumerate(BOOKS):
        mm = conv27 & (SS["book"] == i)
        if not mm.any():
            continue
        for kk in range(T + 1, T + 13):
            q = mm & (SS["ioend"] == kk)
            sched.append({"book": b, "month": kk - T, "loans": int(q.sum()), "balance": float(SS["bal"][q].sum())})
    B["conversions_2027"] = sched
    # conversions on the tape by year and the step-up each met
    conv_hist = []
    L = W.L
    tape_loans = np.unique(Wp.LIFE[Wp.LIFE >= 0])
    for yr, (a0, a1) in ((2022, (1, 12)), (2023, (13, 24)), (2024, (25, 36)), (2025, (37, 48)), (2026, (49, 60))):
        q = tape_loans[(L["typ"][tape_loans] == 2) & (L["ioend"][tape_loans] >= a0) & (L["ioend"][tape_loans] <= a1)]
        q = q[Wp.LIFE[L["ioend"][q], q] >= 0]     # a conversion: the loan is still on the tape in its expiry month
        conv_hist.append({"year": yr, "loans": int(len(q)), "stepup_mean": float(L["dose"][q].mean()) if len(q) else None})
    q = SS["ioend"][conv27]
    conv_hist.append({"year": 2027, "loans": int(conv27.sum()), "stepup_mean": float(M.DOSE[T - M.T0])})
    B["conversions_by_year"] = conv_hist
    full = C["tdef"] <= T - M.TS_MAX
    B["resolved"] = {"cases": int(full.sum()), "sales": int((full & ~C["cured"]).sum()),
                     "with_loss": int((full & (C["loss"] > 0)).sum()),
                     "regional_old_valuation_sales": int((full & ~C["cured"] & (C["reg"] == 1) & (C["age"] >= 10)).sum()),
                     "cure_share": float(C["cured"][full].mean())}
    # the shortfall build: each book's balance, valuation age, indexed loan-to-value and loss given default
    B["shortfall"] = {b: {"balance": float(S3["bal"][S3["book"] == i].sum()),
                          "age": float(np.average(S3["age"][S3["book"] == i], weights=S3["bal"][S3["book"] == i])),
                          "lvr": float(np.average(S3["lvr"][S3["book"] == i], weights=S3["bal"][S3["book"] == i])),
                          "sev": float(G[3][b])} for i, b in enumerate(BOOKS)}
    return B


def _forcing(M, S1, S2, S3, P0, F0, G, ecl, carried, TOL, gcall):
    """each fitted input moved two standard errors either way (and, for the largest, the blunt 20 per cent), every
    other figure as filed: the six books' expected credit loss over the allowance carried, and the call"""
    PI, IO = M.PI, M.IO
    rows = []

    def show(label, step, fig):
        use = {1: G[1], 2: G[2], 3: G[3]}
        use[step] = fig
        m = ecl(use[1], use[2], use[3])
        c = call_of(m, carried, TOL)
        rows.append({"input": label, "step": step, "ratio": {b: m[b] / carried[b] for b in BOOKS}, "call": c,
                     "answer": answer(c), "same": c == gcall})

    def p1(label, **chg):
        P = dict(P0)
        P.update(chg)
        show(label, 1, M.by_book(S1, M.project(S1, P, R=60), PI))

    def p2(label, **chg):
        P = dict(P0)
        P.update(chg)
        show(label, 2, M.by_book(S2, M.project(S2, P, R=120), IO))

    def p3(label, **chg):
        F = dict(F0)
        s0, sq = chg.pop("sig0sq", F0["sig0sq"]), chg.pop("ssq", F0["ssq"])
        F.update(chg)
        F["strayvar"] = lambda c, g: s0 + sq[c] * g
        show(label, 3, M.sev_by_book(S3, M.severity(S3, F)))
    c = P0["cnt"]
    rel = 2.0 / np.sqrt(c["qb"])
    rse = np.zeros(M.DMAX + 1)
    for g, n in c["r"]:
        rse[list(g)] = 2.0 * math.sqrt(max(P0["r"][g[0]] * (1 - P0["r"][g[0]]), 1e-9) / max(n, 1))
    spread = {"stop_by_book_pct": list(100 * rel), "behind_pct": 200 / math.sqrt(c["am"]),
              "over_payer_pct": 200 / math.sqrt(c["pv"]), "resume": [rse[1], rse[2], rse[3], rse[4], rse[7]],
              "conv_pct": 200 * P0["conv_se"]["A_se"] / P0["A"], "tau_lo": P0["conv_se"]["tau_lo"][0],
              "tau_hi": P0["conv_se"]["tau_hi"][0], "stray_pct": list(200 * F0["se"]["ssq"] / F0["ssq"]),
              "valuer_pct": 200 * F0["se"]["sig0sq"] / F0["sig0sq"], "ratio": list(2 * F0["se"]["lnh"]),
              "noise_pct": 200 * F0["se"]["sigs"] / F0["sigs"][0], "cure_pts": 200 * F0["se"]["cure"]}
    for sg, nm in ((1, "up"), (-1, "down")):
        p1("step 1: stop hazards two standard errors %s" % nm, qb=P0["qb"] * (1 + sg * rel))
        p1("step 1: arrears multiplier two standard errors %s" % nm, am=P0["am"] * (1 + sg * 2 / math.sqrt(c["am"])))
        p1("step 1: over-payer multiplier two standard errors %s" % nm,
           pv=np.array([1.0, P0["pv"][1] * (1 + sg * 2 / math.sqrt(c["pv"]))]))
        p1("step 1: every resume rate two standard errors %s" % nm, r=np.clip(P0["r"] + sg * rse, 0.0, 1.0))
        p2("step 2: conversion effect two standard errors %s" % nm,
           gk=P0["gk"] * (1 + sg * 2 * P0["conv_se"]["A_se"] / P0["A"]))
        t2, A2 = P0["conv_se"]["tau_hi" if sg > 0 else "tau_lo"]
        p2("step 2: decay at the %s end of its range (%.1f months)" % ("long" if sg > 0 else "short", t2),
           gk=A2 * np.exp(-np.arange(M.GK_LEN) / t2))
        p3("step 3: stray per year two standard errors %s" % nm, ssq=F0["ssq"] + sg * 2 * F0["se"]["ssq"])
        p3("step 3: valuer's error two standard errors %s" % nm, sig0sq=F0["sig0sq"] + sg * 2 * F0["se"]["sig0sq"])
        p3("step 3: sale ratio two standard errors %s" % nm, lnh=F0["lnh"] + sg * 2 * F0["se"]["lnh"])
        p3("step 3: sale noise two standard errors %s" % nm, sigs=F0["sigs"] + sg * 2 * F0["se"]["sigs"])
        p3("step 3: cure share two standard errors %s" % nm, cure=F0["cure"] + sg * 2 * F0["se"]["cure"])
        p1("step 1: stop hazards 20 per cent %s" % nm, qb=P0["qb"] * (1 + sg * 0.2))
        p1("step 1: every resume rate 20 per cent %s" % nm, r=np.clip(P0["r"] * (1 + sg * 0.2), 0.0, 1.0))
        p2("step 2: conversion effect 20 per cent %s" % nm, gk=P0["gk"] * (1 + sg * 0.2))
        p3("step 3: stray per year 20 per cent %s" % nm, ssq=F0["ssq"] * (1 + sg * 0.2))
    two_se = [r for r in rows if "20 per cent" not in r["input"]]
    return {"rows": rows, "spread": spread, "two_se_all_same": all(r["same"] for r in two_se)}


# ------------------------------------------------------------------------------------------- figures.json
TYPE_NAME = {"pi": "Principal and interest", "io": "Interest only"}
ACTION = {"release": "Release", "hold": "Hold", "top up": "Top up"}
CONSTANTS = [3, 5, 8, 12, 20, 24, 25, 30, 36, 80, 120, 2006, 2017, 2019, 2021, 2022, 2023, 2024, 2025, 2026, 2027,
             3408, 3409, 400, 600, 294, 0.8, 1.2]


def _close_by_state(M, Wf):
    """the monthly payout rate by book over the golden's window (January 2023 on), apart for loans paying on time and
    for loans stopped or behind"""
    ts = np.arange(13, M.T + 1)
    lf = Wf.LIFE[ts]
    act = lf >= 0
    a = M.attrs(Wf, np.where(act, lf, 0))
    paying = act & ~Wf.PRE_S[ts] & (Wf.PRE_B[ts] >= 0)
    late = act & ~paying
    out = Wf.EV[ts] == 2
    rate = lambda m: np.array([out[m & (a["book"] == i)].sum() / max((m & (a["book"] == i)).sum(), 1) for i in range(6)])
    return rate(paying), rate(late), {"late_months": int(late.sum()), "late_payouts": int(out[late].sum()),
                                      "paying_months": int(paying.sum()), "paying_payouts": int(out[paying].sum())}


HZ_BANDS = ((0, 5), (6, 11), (12, 23), (24, 59))
HZ_IO_BOOKS = (1, 2, 3, 4)


def _hazard_io(M, Wf, S2, P0):
    """the 2027 default rate of interest-only loans from a default hazard fitted directly on the tape's interest-only
    loan-months: Poisson, by book, grade and band of months since conversion (0 to 5, 6 to 11, 12 to 23, 24 to 59, 60 on,
    against the months before), the step-up's effect in one of four forms; each loan followed through 2027 with its
    payout rate as fitted, the step-up of a 2027 conversion at the rate held at its balance-date level. And the check
    that refuses one effect for every month since conversion: defaults by step-up in months 24 to 59 after it."""
    T = M.T
    ts = np.arange(1, T + 1)
    lf = Wf.LIFE[ts]
    act = lf >= 0
    a = M.attrs(Wf, np.where(act, lf, 0))
    io = act & (a["typ"] == 2)
    k = (ts[:, None] - a["ioend"])[io]
    dose, book, grade = a["dose"][io], a["book"][io], a["grade"][io]
    ev = (Wf.EV[ts] == 1)[io].astype(float)

    def X_of(form, bk, gr, kk, ds, tau=12.0):
        cols = [(bk == i).astype(float) for i in HZ_IO_BOOKS] + [(gr == g).astype(float) for g in (1, 3)]
        cols += [((kk >= lo) & (kk <= hi)).astype(float) for lo, hi in HZ_BANDS] + [(kk >= 60).astype(float)]
        post = kk >= 0
        if form == "A":
            cols.append(ds * post)
        elif form == "B":
            cols.append(ds * ((kk >= 0) & (kk < 24)))
        elif form == "C":
            cols.append(ds * np.where(post, np.exp(-np.clip(kk, 0, None) / tau), 0.0))
        else:
            cols += [ds * ((kk >= lo) & (kk <= hi)) for lo, hi in HZ_BANDS]
        return np.column_stack(cols)

    def fit(X):
        b = np.zeros(X.shape[1])
        b[:len(HZ_IO_BOOKS)] = math.log(ev.mean())
        for _ in range(60):
            mu = np.exp(np.clip(X @ b, -30.0, 5.0))
            step = np.linalg.solve(X.T @ (X * mu[:, None]) + 1e-9 * np.eye(len(b)), X.T @ (ev - mu))
            b += step
            if np.abs(step).max() < 1e-10:
                break
        mu = np.exp(X @ b)
        return b, float((ev * np.log(mu) - mu).sum())
    d27 = np.where(S2["ioend"] > T, M.DOSE[T - M.T0], S2["dose"])

    def follow(form, b, tau=12.0, payouts=True):
        alive, p = np.ones(len(S2["bal"])), np.zeros(len(S2["bal"]))
        q = P0["close"][S2["book"]] if payouts else 0.0           # a loan repaid first cannot reach default (5.2)
        for m in range(1, M.H + 1):
            h = np.exp(X_of(form, S2["book"], S2["grade"], (T + m) - S2["ioend"], d27, tau) @ b)
            p += alive * h
            alive *= 1.0 - h - q
        return M.by_book(S2, p, M.IO)
    out = {"forms": {}, "loglik": {}, "effect": {}, "no_payouts": {}}
    for form in ("A", "B", "D"):
        b, ll = fit(X_of(form, book, grade, k, dose))
        out["forms"][form], out["loglik"][form] = follow(form, b), ll
        out["no_payouts"][form] = follow(form, b, payouts=False)
        out["effect"][form] = [float(x) for x in b[len(HZ_IO_BOOKS) + 2 + len(HZ_BANDS) + 1:]]
        if form == "A":
            bA = b
    best = None
    for tau in np.arange(3.0, 61.0, 1.0):
        b, ll = fit(X_of("C", book, grade, k, dose, tau))
        if best is None or ll > best[0]:
            best = (ll, float(tau), b)
    out["forms"]["C"], out["loglik"]["C"], out["tau"] = follow("C", best[2], best[1]), best[0], best[1]
    out["no_payouts"]["C"] = follow("C", best[2], best[1], payouts=False)
    out["effect"]["C"] = [float(best[2][-1])]
    muA = np.exp(X_of("A", book, grade, k, dose) @ bA)
    out["check"] = []
    for lo, hi, dlo, dhi in ((24, 59, 0.0, 0.20), (24, 59, 0.45, 9.0), (0, 11, 0.0, 0.20), (0, 11, 0.45, 9.0)):
        m = (k >= lo) & (k <= hi) & (dose > dlo) & (dose <= dhi)
        out["check"].append({"months": "%d-%d" % (lo, hi), "stepup_from": dlo, "stepup_to": min(dhi, 1.0),
                             "loan_months": int(m.sum()), "defaults": int(ev[m].sum()),
                             "per_1000": float(1000.0 * ev[m].sum() / m.sum()), "one_effect_expects": float(muA[m].sum())})
    out["loan_months"], out["defaults"] = int(io.sum()), int(ev.sum())
    return out


def _rivals(M, Wf, Wp, S1, S3, P0, F0, G, ecl, carried, TOL, gcall, hzd, cp, cl_late, cl_info):
    """the rebuilds the judge's reading raised, each with the figure it files and the check or line that rules on it"""
    T = M.T
    B = {}
    # step 2: the direct default hazards (three in the family above), and one effect for every month refused
    B["hazard_io"] = {"tau": hzd["tau"], "loan_months": hzd["loan_months"], "defaults": hzd["defaults"],
                      "effect": hzd["effect"], "loglik": hzd["loglik"], "check": hzd["check"],
                      "rate": {f: hzd["forms"][f] for f in ("A", "B", "C", "D")}}
    m = ecl(G[1], hzd["forms"]["A"], G[3])
    B["refused_one_hazard"] = {"rate": hzd["forms"]["A"], "ratio": {b: m[b] / carried[b] for b in BOOKS},
                               "call": call_of(m, carried, TOL), "same_call": call_of(m, carried, TOL) == gcall}
    m = ecl(G[1], hzd["no_payouts"]["C"], G[3])
    B["refused_no_payouts"] = {"rate": {f: hzd["no_payouts"][f] for f in ("A", "B", "C", "D")},
                               "ratio": {b: m[b] / carried[b] for b in BOOKS},
                               "call": call_of(m, carried, TOL), "same_call": call_of(m, carried, TOL) == gcall}
    # step 1: who over-pays at the balance date, and the stops after the July 2026 cut by kind of over-payer
    var = S1["typ"] == 0
    above = Wp.GAIN[T][S1["slot"]] > 1e-4
    B["over_payers"] = {"variable_loans": int(var.sum()), "instruction_above": int((var & above).sum()),
                        "standing": int((var & S1["vf"]).sum()), "multiplier": float(P0["pv"][1])}
    gap = Wp.L["over_gap"][S1["slot"]]                   # the widest line, in dollars, at which each loan over-pays
    lines = (0.015, 0.02, 0.05, 0.10, 0.50, 1.00, 2.00)
    B["over_payers"]["by_line"] = {"dollars": list(lines), "standing": [int((var & (gap > c)).sum()) for c in lines]}
    assert B["over_payers"]["by_line"]["standing"][1] == B["over_payers"]["standing"]
    ts = np.arange(56, T + 1)                            # August to December 2026: the first instalments after the cut
    lf = Wf.LIFE[ts]
    act = lf >= 0
    a = M.attrs(Wf, np.where(act, lf, 0))
    quiet = act & ~Wf.PRE_S[ts] & (Wf.PRE_B[ts] >= 0) & (a["typ"] == 0)
    gn = Wf.GAIN[ts] > 1e-4
    base = P0["qb"][a["book"]] * P0["gg"][a["grade"]]
    rows = []
    for nm, mm in (("standing", quiet & a["vf"]), ("cut_only", quiet & ~a["vf"] & gn), ("at_instalment", quiet & ~a["vf"] & ~gn)):
        rows.append({"kind": nm, "loan_months": int(mm.sum()), "stops": int(Wf.NSW[ts][mm].sum()),
                     "per_100": float(100.0 * Wf.NSW[ts][mm].sum() / mm.sum()), "expected_base": float(base[mm].sum()),
                     "expected_multiplier": float(base[mm].sum() * P0["pv"][1])})
    B["over_payers"]["after_cut"] = rows
    S1b = dict(S1)
    S1b["vf"] = np.where(var, above | S1["vf"], S1["vf"])
    every = M.by_book(S1b, M.project(S1b, P0, R=R1), M.PI)
    m = ecl(every, G[2], G[3])
    B["refused_every_over"] = {"rate": every, "ratio": {b: m[b] / carried[b] for b in BOOKS},
                               "call": call_of(m, carried, TOL), "same_call": call_of(m, carried, TOL) == gcall}
    B["payout_by_state"] = {"paying": {b: float(cp[i]) for i, b in enumerate(BOOKS)},
                            "stopped_or_behind": {b: float(cl_late[i]) for i, b in enumerate(BOOKS)}, **cl_info}
    # step 3: the clock the stray is read on, and the month the sale ratio's valuation is indexed to
    C = M.case_table(Wp)
    sold = ~C["cured"] & (C["tres"] <= T)
    res = F0["y"] - F0["lnh"][C["pcl"][sold]]
    gs = ((C["tres"] - C["tval"]) / 12.0)[sold]
    gd = ((C["tdef"] - C["tval"]) / 12.0)[sold]
    pc = C["pcl"][sold]
    Fd = M.fit_severity(Wp, clock="default")
    B["sale_clock"] = {"sales": int(sold.sum()), "noise_var_sale": float(F0["sigs"][0]), "noise_var_default": float(Fd["sigs"][0]),
                       "mean_sq_observed": float((res ** 2).mean()),
                       "mean_sq_at_sale": float((F0["strayvar"](pc, gs) + F0["sigs"][pc]).mean()),
                       "mean_sq_mixed": float((F0["strayvar"](pc, gd) + F0["sigs"][pc]).mean()),
                       "months_to_sale_mean": float(((C["tres"] - C["tdef"])[sold]).mean())}
    # the clock: calendar months from the default month to the month the case closed on its sale, the months its
    # default-interest postings run, against a day count to the sale proceeds' posting
    cx = Wp.case_extra
    cal = (C["tres"] - C["tdef"])[sold]
    rate = (Wp.cases[:, 7][sold] / np.maximum(cal, 1)) / (0.08 / 12.0 * C["bal"][sold])
    early = sold & (C["tdef"] <= M.T - M.TS_MAX)
    B["sale_clock"].update({"din_match": int((cx["din_postings"][sold] == cal).sum()),
                            "din_rate_max_dev": float(np.abs(rate - 1.0).max()),
                            "calendar_mean_early": float((C["tres"] - C["tdef"])[early].mean()),
                            "day_count_mean_early": float((cx["sale_days"][early] / 30.4375).mean()),
                            "early_sales": int(early.sum())})
    assert B["sale_clock"]["din_match"] == B["sale_clock"]["sales"] and B["sale_clock"]["din_rate_max_dev"] < 1e-4
    # the day count's own losses: each early sale's months on the day count, split between the months either side
    # (the odd sale under the shortest workout is held at it)
    x = cx["sale_days"][early] / 30.4375
    lo = np.floor(x).astype(int)
    pmf = np.zeros(M.TS_MAX + 2)
    np.add.at(pmf, lo, 1.0 - (x - lo))
    np.add.at(pmf, lo + 1, x - lo)
    pmf[M.TS_MIN] += pmf[:M.TS_MIN].sum()
    pmf[M.TS_MAX] += pmf[M.TS_MAX + 1:].sum()
    Fdc = dict(F0)
    Fdc["pmf"] = pmf[:M.TS_MAX + 1] / pmf[M.TS_MIN:M.TS_MAX + 1].sum()
    Fdc["pmf"][:M.TS_MIN] = 0.0
    dc = M.sev_by_book(S3, M.severity(S3, Fdc))
    m = ecl(G[1], G[2], dc)
    B["refused_day_count"] = {"sev": dc, "months_mean": float((np.arange(M.TS_MAX + 1) * Fdc["pmf"]).sum()),
                              "ratio": {b: m[b] / carried[b] for b in BOOKS},
                              "call": call_of(m, carried, TOL), "same_call": call_of(m, carried, TOL) == gcall}
    Fm = dict(F0)
    Fm["clock"] = "default"
    mixed = M.sev_by_book(S3, M.severity(S3, Fm))
    m = ecl(G[1], G[2], mixed)
    B["refused_clock_mixed"] = {"sev": mixed, "ratio": {b: m[b] / carried[b] for b in BOOKS},
                                "call": call_of(m, carried, TOL), "same_call": call_of(m, carried, TOL) == gcall}
    yd = np.log(C["price"][sold]) - (np.log(C["vrec"][sold]) + M.lix(C["reg"][sold], C["tdef"][sold])
                                     - M.lix(C["reg"][sold], C["tval"][sold]))
    lnh_d = np.array([yd[pc == c].mean() for c in range(3)])
    mv = M.lix(C["reg"][sold], C["tres"][sold]) - M.lix(C["reg"][sold], C["tdef"][sold])
    B["ratio_month"] = {"ratio_sale": list(np.exp(F0["lnh"])), "ratio_default": list(np.exp(lnh_d)),
                        "index_move_mean": float(np.exp(mv.mean()) - 1.0)}
    Fr = dict(F0)
    Fr["lnh"] = lnh_d
    rd = M.sev_by_book(S3, M.severity(S3, Fr))
    m = ecl(G[1], G[2], rd)
    B["refused_ratio_default"] = {"sev": rd, "ratio": {b: m[b] / carried[b] for b in BOOKS},
                                  "call": call_of(m, carried, TOL), "same_call": call_of(m, carried, TOL) == gcall}
    return B


def _sev_mean_centred(M, S, F, ratio):
    """step 3's expected shortfall with the lognormal centred so that its mean, not its median, is the class's
    arithmetic sale ratio times the indexed valuation at every valuation age"""
    el = np.zeros(len(S["bal"]))
    kap = 1.0 - F["cost_pct"]
    crate = M.DEFAULT_RATE / 1200.0
    for m in range(M.TS_MIN, M.TS_MAX + 1):
        w = F["pmf"][m]
        if w <= 0:
            continue
        debt = S["bal"] * (1.0 + crate * m) + F["cost_fix"]
        v = F["strayvar"](S["pcl"], S["age"] + m / 12.0) + F["sigs"][S["pcl"]]
        mu = np.log(S["vidx"]) + np.log(ratio[S["pcl"]]) - v / 2.0
        sd = np.sqrt(v)
        z = (np.log(debt / kap) - mu) / sd
        el += w * (debt * M.ncdf(z) - kap * np.exp(mu + v / 2.0) * M.ncdf(z - sd))
    return (1.0 - F["cure"][S["book"]]) * el / S["bal"]


def _judge4(M, Wp, SS, S3, F0, G, ecl, carried, TOL, gcall, info):
    """judge pass 4's rebuilds, each with the figure that rules on it: the lognormal centred on the arithmetic sale
    ratio, who held instalments in advance in the cohorts the history routes learn from, the debit an interest-only
    loan pays through its conversion, and the cuts the realised-loss routes take, rebuilt here from the named cuts"""
    T = M.T
    B = {}
    # step 3: the log sale ratio on the years from valuation to sale, by class. A lognormal whose mean, not its median,
    # holds each class's ratio at every age needs the log ratio to fall by half the stray each year
    C = M.case_table(Wp)
    sold = ~C["cured"] & (C["tres"] <= T)
    gs = ((C["tres"] - C["tval"]) / 12.0)[sold]
    y, pc = F0["y"], F0["ycl"]
    assert len(y) == len(gs)
    mm = {"slope": [], "se": [], "needs": [], "fall_needed": [], "arith_ratio": [], "geo_ratio": [], "sales": []}
    for c in range(3):
        m = pc == c
        Xc = np.column_stack([np.ones(m.sum()), gs[m]])
        bb = np.linalg.lstsq(Xc, y[m], rcond=None)[0]
        r = y[m] - Xc @ bb
        mm["slope"].append(float(bb[1]))
        mm["se"].append(float(np.sqrt((r ** 2).sum() / (m.sum() - 2) / ((gs[m] - gs[m].mean()) ** 2).sum())))
        mm["needs"].append(float(-F0["ssq"][c] / 2.0))
        mm["fall_needed"].append(float(F0["ssq"][c] / 2.0))
        mm["arith_ratio"].append(float(np.exp(y[m]).mean()))
        mm["geo_ratio"].append(float(np.exp(y[m].mean())))
        mm["sales"].append(int(m.sum()))
    mm["z"] = [(s - n) / e for s, n, e in zip(mm["slope"], mm["needs"], mm["se"])]
    sev = M.sev_by_book(S3, _sev_mean_centred(M, S3, F0, np.array(mm["arith_ratio"])))
    m_ = ecl(G[1], G[2], sev)
    mm.update({"sev": sev, "ratio": {b: m_[b] / carried[b] for b in BOOKS}, "call": call_of(m_, carried, TOL),
               "same_call": call_of(m_, carried, TOL) == gcall})
    B["mean_centred"] = mm
    # step 1: in the cohorts the history routes learn from, who held instalments in advance; and who holds them today
    rows = []
    for t in M.COHORTS:
        S = M.state_at(Wp, t)
        ahead = np.isin(S["typ"], M.PI) & (S["b"] > 1e-9)
        rows.append({"month": int(t), "ahead": int(ahead.sum()), "ahead_not_standing": int((ahead & ~S["vf"]).sum())})
    ahead = np.isin(SS["typ"], M.PI) & (SS["b"] > 1e-9)
    B["advance_holders"] = {"cohorts": rows, "today_ahead": int(ahead.sum()),
                            "today_not_standing": int((ahead & ~SS["vf"]).sum()),
                            "cohort_ahead_lo": min(r["ahead"] for r in rows),
                            "cohort_ahead_hi": max(r["ahead"] for r in rows),
                            "cohort_not_standing": sum(r["ahead_not_standing"] for r in rows)}
    # step 2: the debit an interest-only loan pays, month by month on the tape (reader.io_instruction)
    B["io_instruction"] = {k[3:]: int(v) for k, v in info.items() if k.startswith("io_")}
    # the realised-loss routes CR-POL-14 6.4 refuses, rebuilt from the cuts the box names and held to core.py's tables
    full = C["tdef"] <= T - M.TS_MAX
    closed = C["tres"] <= T
    lvr_cuts = [float(x) for x in M.LVR_EDGES[1:-1]]
    age_cuts = [float(x) for x in M.AGE_EDGES[1:-1]]
    min_cases = 30

    def rate(m, fall):
        return C["loss"][m].sum() / C["bal"][m].sum() if m.sum() >= min_cases else fall
    lb, ab = np.digitize(C["lvr"], lvr_cuts), np.digitize(C["age"], age_cuts)
    slb, sab = np.digitize(S3["lvr"], lvr_cuts), np.digitize(S3["age"], age_cuts)
    hur, sho = np.zeros(len(S3["bal"])), np.zeros(len(S3["bal"]))
    for reg in (0, 1):
        allr = rate(full & (C["reg"] == reg), 0.0)
        for j in range(len(lvr_cuts) + 1):
            r1 = rate(full & (C["reg"] == reg) & (lb == j), allr)
            hur[(S3["reg"] == reg) & (slb == j)] = r1
            for a in range(len(age_cuts) + 1):
                sho[(S3["reg"] == reg) & (slb == j) & (sab == a)] = rate(
                    full & (C["reg"] == reg) & (lb == j) & (ab == a), r1)
    own = np.array([C["loss"][closed & (C["book"] == i)].sum() / C["bal"][closed & (C["book"] == i)].sum()
                    for i in range(6)])[S3["book"]]
    tb = M.sev_tables(Wp, S3)
    for k, v in (("hurried", hur), ("shortcut", sho), ("direct", own)):
        assert np.allclose(v, tb[k]), k
    import inspect
    sp = inspect.signature(M.fit_severity).parameters
    B["table_cuts"] = {"lvr_cuts": lvr_cuts, "age_cuts": age_cuts, "min_cases": min_cases,
                       "resolved_cases": int(full.sum()), "closed_cases": int(closed.sum()),
                       "sales_cuts": [[float(x) for x in sp["edges"].default[1:-1]]]
                       + [[float(x) for x in e[1:-1]] for e in M.SALES_BANDINGS],
                       "min_sales": int(sp["min_cell"].default)}
    return B


def _off_basis(M, Wp, S3, F0, Fclosed, G, RT, fam1, fam2, fam3, famM, hzd, ecl, carried, TOL, gcall, bal_pi, bal_io):
    """step 3 off the basis CR-POL-14 6.4 files, each rival with the six books over the allowance carried (steps 1 and 2
    as reviewed) and the call it would file: the loss record's tables, and the two-stage realised-loss model (the
    chance of a shortfall times its size) in core.py's twelve specifications, run exactly as core.py runs them; the
    settled sales' own check between that model and the filed basis; and Investor's room above its 80 per cent line.
    None of them is a member of step 3's family: the policy files the basis."""
    rat = lambda m: {b: m[b] / carried[b] for b in BOOKS}
    out = {"tables": {}, "two_stage": [], "sales": [], "inv_room": {}}
    for nm in ("hurried", "shortcut", "direct", "rigorous"):
        m = ecl(G[1], G[2], RT[3][nm])
        out["tables"][nm] = {"sev": RT[3][nm], "ratio": rat(m), "call": call_of(m, carried, TOL)}
    for lab, kw in M.TWO_STAGE:
        sv = M.sev_by_book(S3, M.two_stage(Wp, S3, **kw))
        m = ecl(G[1], G[2], sv)
        wide = [ecl(x1, x2, sv) for x1 in fam1 for x2 in fam2]          # every admitted form of steps 1 and 2
        out["two_stage"].append({"label": lab, "aged": "use_age" not in kw, "sev": sv, "ratio": rat(m),
                                 "call": call_of(m, carried, TOL),
                                 "ratio_lo": {b: min(w[b] for w in wide) / carried[b] for b in BOOKS},
                                 "ratio_hi": {b: max(w[b] for w in wide) / carried[b] for b in BOOKS},
                                 "moves_somewhere": {b: any(call_of(w, carried, TOL)[b] != gcall[b] for w in wide)
                                                     for b in BOOKS}})
    # what the settled sales of the resolved cohorts can rule on: realised loss against each model's own expectation
    C = M.case_table(Wp)
    fs = ~C["cured"] & (C["tres"] <= M.T) & (C["tdef"] <= M.T - M.TS_MAX)
    sc = M.structural_cases(Wp, F0)
    tl, tg = M.two_stage(Wp, S3, cases=True), M.two_stage(Wp, S3, sev="log", cases=True)
    reg = C["reg"] == 1
    for key, mm in (("regional_10plus", reg & (C["age"] >= 10)), ("regional_10_13", reg & (C["age"] >= 10) & (C["age"] < 13)),
                    ("regional_13plus", reg & (C["age"] >= 13)), ("every_sale", np.ones(len(fs), bool))):
        mm = mm & fs
        bal, a = float(C["bal"][mm].sum()), float(C["loss"][mm].sum())
        se = math.sqrt(float(((C["loss"][mm] - a / bal * C["bal"][mm]) ** 2).sum())) / bal
        out["sales"].append({"cell": key, "sales": int(mm.sum()), "with_loss": int((C["loss"][mm] > 0).sum()),
                             "realised_pct": 100 * a / bal, "se_pct": 100 * se,
                             "filed_pct": 100 * float(sc[mm].sum()) / bal,
                             "two_stage_linear_pct": 100 * float(tl[mm].sum()) / bal,
                             "two_stage_log_pct": 100 * float(tg[mm].sum()) / bal})
    # Investor's room above the 80 per cent line, against the lowest forms on file and the refused one-effect hazard
    lo1 = {b: min(x[b] for x in fam1) for b in BOOKS}
    lo3 = {b: min(x[b] for x in fam3) for b in BOOKS}
    hzA = hzd["forms"]["A"]
    need = lambda p1, sv: ((1 - TOL) * carried["inv"] * 1e10 / sv - bal_pi["inv"] * p1) / bal_io["inv"]
    out["inv_room"] = {"lowest_crossing": min(m["inv"] for m in famM) / carried["inv"],
                       "one_hazard_rate": hzA["inv"], "one_hazard_ratio": ecl(G[1], hzA, G[3])["inv"] / carried["inv"],
                       "one_hazard_ratio_low13": ecl(lo1, hzA, lo3)["inv"] / carried["inv"],
                       "io_rate_at_80": need(G[1]["inv"], G[3]["inv"]),
                       "io_rate_at_80_low13": need(lo1["inv"], lo3["inv"]),
                       "lowest_io": min(x["inv"] for x in fam2)}
    out["cure_closed"] = float(Fclosed["cure"][0])
    out["cure_resolved"] = float(F0["cure"][0])
    return out


def down3(x):
    return math.floor(float(x) * 1000 + 1e-9) / 1000.0


def up3(x):
    return math.ceil(float(x) * 1000 - 1e-9) / 1000.0


def figures(X):
    """every figure the answer blocks and the golden files state, at the precision they state it; nothing typed"""
    O = X["_objects"]
    SS = O["SS"]
    car = X["carried"]
    F = {"as_at": "2026-12-31", "books": {b: NAME[b] for b in BOOKS}, "codes": {b: CODE[b] for b in BOOKS}}
    F["call"] = {NAME[b]: X["call"][b] for b in BOOKS}
    F["call_letters"] = letters(X["call"])
    F["answer"] = X["answer"]
    # the sixteen graded figures, each with its band: the battery's range, never under 3 per cent each side
    for k, pre in PRE.items():
        bks = IO_BOOKS if k == 2 else BOOKS
        F[pre] = {NAME[b]: r3(X["golden"]["step%d" % k][b]) for b in bks}
        F[pre + "_band"] = {NAME[b]: [down3(X["figures"]["%s_%s" % (pre, b)]["band"][0]),
                                      up3(X["figures"]["%s_%s" % (pre, b)]["band"][1])] for b in bks}
        F[pre + "_sentence"] = {NAME[b]: X["figures"]["%s_%s" % (pre, b)]["sentence"] for b in bks}
        F["step%d_family" % k] = [{"label": lab, "values": {NAME[b]: r3(v[b]) for b in bks}}
                                  for lab, v in zip(X["families"]["step%d" % k]["labels"],
                                                    X["families"]["step%d" % k]["values"])]
        F["step%d_routes" % k] = {nm: {NAME[b]: r3(v[b]) for b in bks} for nm, v in X["routes"]["step%d" % k].items()}
    # the schedule lines: balance x default rate x loss given default, at the rates the review states
    lines, book_ecl = [], {}
    for b in BOOKS:
        tot = 0.0
        for t, bal, rate in (("pi", X["bal_pi"][b], F["pd_pi"][NAME[b]]),
                             ("io", X["bal_io"][b], F["pd_io"].get(NAME[b]))):
            if bal <= 0:
                continue
            bal = round(bal, 2)
            e = round(bal * rate / 100.0 * F["sev"][NAME[b]] / 100.0, 2)
            tot += e
            lines.append({"book": NAME[b], "code": CODE[b], "type": TYPE_NAME[t], "balance": bal, "rate": rate,
                          "lgd": F["sev"][NAME[b]], "ecl": e, "carried": round(car[b] * 1e6, 2)})
        book_ecl[b] = round(tot, 2)
    ratio = {b: book_ecl[b] / (car[b] * 1e6) for b in BOOKS}
    call = {b: ("release" if ratio[b] < 1 - X["tol"] else "top up" if ratio[b] > 1 + X["tol"] else "hold") for b in BOOKS}
    assert call == X["call"], (call, X["call"])
    for ln in lines:
        b = [k for k in BOOKS if NAME[k] == ln["book"]][0]
        ln["action"] = ACTION[call[b]]
    F["lines"] = lines
    F["ecl_aud"] = {NAME[b]: book_ecl[b] for b in BOOKS}
    F["ecl_m"] = {NAME[b]: r3(book_ecl[b] / 1e6) for b in BOOKS}
    F["ecl_total_m"] = r3(sum(book_ecl.values()) / 1e6)
    F["carried_aud"] = {NAME[b]: round(car[b] * 1e6, 2) for b in BOOKS}
    F["carried_m"] = {NAME[b]: r3(car[b]) for b in BOOKS}
    F["carried_total_m"] = r3(sum(car.values()))
    F["ratio"] = {NAME[b]: r3(ratio[b]) for b in BOOKS}
    F["ratio_pct"] = {NAME[b]: round(100 * ratio[b], 1) for b in BOOKS}
    F["line_80_m"] = {NAME[b]: r3(0.8 * car[b]) for b in BOOKS}
    F["line_120_m"] = {NAME[b]: r3(1.2 * car[b]) for b in BOOKS}
    F["balance_pi_m"] = {NAME[b]: round(X["bal_pi"][b] / 1e6, 1) for b in BOOKS}
    F["balance_io_m"] = {NAME[b]: round(X["bal_io"][b] / 1e6, 1) for b in IO_BOOKS}
    F["balance_total_m"] = round((sum(X["bal_pi"].values()) + sum(X["bal_io"].values())) / 1e6, 1)
    # the battery and the lattice
    bt = X["battery"]
    F["battery"] = {"n": bt["n"], "same_call": bt["same_call"],
                    "ratio_lo": {NAME[b]: r3(bt["ratio_lo"][b]) for b in BOOKS},
                    "ratio_hi": {NAME[b]: r3(bt["ratio_hi"][b]) for b in BOOKS}}
    F["lattice"] = {k: {"letters": letters(v["call"]), "answer": answer(v["call"]),
                        "ratio": {NAME[b]: r3(v["ecl"][b] / car[b]) for b in BOOKS},
                        "ecl_m": {NAME[b]: r3(v["ecl"][b]) for b in BOOKS}} for k, v in X["lattice"].items()}
    F["whole_routes"] = {k: {"letters": letters(v["call"]), "answer": answer(v["call"]),
                             "ratio": {NAME[b]: r3(v["ecl"][b] / car[b]) for b in BOOKS},
                             "ecl_m": {NAME[b]: r3(v["ecl"][b]) for b in BOOKS}} for k, v in X["route_members"].items()}
    F["whole_routes_basis"] = {k: {"letters": letters(v["call"]), "answer": answer(v["call"]),
                                   "ratio": {NAME[b]: r3(v["ecl"][b] / car[b]) for b in BOOKS}}
                               for k, v in X["route_members_basis"].items()}
    F["off_basis"] = off_basis_figures(X["off_basis"])
    F["stump_routes"] = {s: {k: {"letters": letters(v["call"]), "answer": answer(v["call"]),
                                 "ratio": {NAME[b]: r3(v["ecl"][b] / car[b]) for b in BOOKS}} for k, v in d.items()}
                         for s, d in X["stump_members"].items()}
    # the panel every route rebuilds, and the first-miss check
    stopped = int(SS["stopped"].sum())
    F["r1_panel"] = {"performing_loans": int(len(SS["bal"])), "performing_balance_m": F["balance_total_m"],
                     **{"pi_%s" % b: F["balance_pi_m"][NAME[b]] for b in BOOKS},
                     **{"io_%s" % b: F["balance_io_m"][NAME[b]] for b in IO_BOOKS},
                     "stopped_loans": stopped}
    F["r1_tape_arrears"] = int((SS["b"] < 0).sum())
    fa = X["falsify"]
    F["first_miss_check"] = {"n": int(fa["n"]), "observed": int(fa["truth"]), "predicted": round(float(fa["golden"]), 1)}
    F["first_miss_roll"] = round(float(fa["roll"]), 1)
    F["first_miss"] = clean({k: v for k, v in fa.items()}, 4)
    F["backtest"] = clean(X["backtest"], 4)
    # the backup: what the records hold, the fits, the refused rebuilds with their checks
    keep = ("counts", "fitted", "severity_fit", "stray_by_gap", "stray_by_gap_class", "conv_by_stepup", "conv_table",
            "refused_timing_only", "refused_one_resume", "refused_one_ratio", "refused_one_stray", "refused_one_spread",
            "pinned_no_gain", "state", "conversions_2027", "conversions_by_year", "resolved", "shortfall",
            "hazard_io", "refused_one_hazard", "refused_no_payouts", "over_payers", "refused_every_over", "payout_by_state", "payouts", "sale_clock",
            "refused_clock_mixed", "refused_day_count", "ratio_month", "refused_ratio_default", "refused_loglin",
            "mean_centred", "advance_holders", "io_instruction", "table_cuts")
    F["backup"] = clean({k: X[k] for k in keep}, 6)
    F["forcing"] = clean({"two_se_all_same": X["forcing"]["two_se_all_same"], "spread": X["forcing"]["spread"],
                          "rows": [{"input": r["input"], "step": r["step"], "letters": letters(r["call"]),
                                    "same": r["same"], "ratio": {NAME[b]: r["ratio"][b] for b in BOOKS}}
                                   for r in X["forcing"]["rows"]]}, 4)
    F["seeds"] = {"simulation": X["seed_sim"], "alternate": X["seed_alt"], "replications_step1": X["reps"]["step1"],
                  "replications_step2": X["reps"]["step2"]}
    F["tolerance"] = {"hold_from_pct": 80, "hold_to_pct": 120}
    F["constants"] = CONSTANTS
    F = clean(F, 6)
    F["derived"] = derive(F)
    return F


TABLE_LABEL = {"hurried": "the loss record by region and loan-to-value band",
               "shortcut": "the loss table with valuation-age bands",
               "direct": "each book's own realised loss rate",
               "rigorous": "the shortfall with one sale spread per class"}


def off_basis_figures(ob):
    """figures.json's record of step 3 off CR-POL-14 6.4's basis: every rival refused, at the precision stated"""
    pct = lambda r: {NAME[b]: round(100 * r[b], 1) for b in BOOKS}
    sev = lambda d: {NAME[b]: r3(d[b]) for b in BOOKS}
    out = {"tables": {nm: {"label": TABLE_LABEL[nm], "sev": sev(v["sev"]), "ratio_pct": pct(v["ratio"]),
                           "letters": letters(v["call"]), "call": {NAME[b]: v["call"][b] for b in BOOKS}}
                      for nm, v in ob["tables"].items()},
           "two_stage": [{"label": x["label"], "aged": x["aged"], "sev": sev(x["sev"]), "ratio_pct": pct(x["ratio"]),
                          "letters": letters(x["call"]), "call": {NAME[b]: x["call"][b] for b in BOOKS},
                          "ratio_lo_pct": pct(x["ratio_lo"]), "ratio_hi_pct": pct(x["ratio_hi"]),
                          "moves_somewhere": {NAME[b]: x["moves_somewhere"][b] for b in BOOKS}}
                         for x in ob["two_stage"]]}
    aged = [x for x in out["two_stage"] if x["aged"]]
    unaged = [x for x in out["two_stage"] if not x["aged"]]
    rng = lambda xs: [min(xs), max(xs)]
    out["aged"] = {"n": len(aged),
                   "sev": {b: rng([x["sev"][b] for x in aged]) for b in NAME.values()},
                   "ratio_pct": {b: rng([x["ratio_pct"][b] for x in aged]) for b in NAME.values()},
                   "wide_pct": {b: [min(x["ratio_lo_pct"][b] for x in aged), max(x["ratio_hi_pct"][b] for x in aged)]
                                for b in NAME.values()},
                   "release": {b: sum(x["call"][b] == "release" for x in aged) for b in NAME.values()},
                   "top_up": {b: sum(x["call"][b] == "top up" for x in aged) for b in NAME.values()},
                   "moved_wide": {b: sum(x["moves_somewhere"][b] for x in aged) for b in NAME.values()}}
    out["unaged"] = {"n": len(unaged), "sev": {b: [x["sev"][b] for x in unaged] for b in NAME.values()},
                     "ratio_pct": {b: [x["ratio_pct"][b] for x in unaged] for b in NAME.values()},
                     "calls": {b: [x["call"][b] for x in unaged] for b in NAME.values()}}
    out["sales"] = {c["cell"]: {"sales": c["sales"], "with_loss": c["with_loss"],
                                **{k: round(c[k], 2) for k in ("realised_pct", "se_pct", "filed_pct",
                                                              "two_stage_linear_pct", "two_stage_log_pct")}}
                    for c in ob["sales"]}
    ir = ob["inv_room"]
    out["inv_room"] = {"lowest_crossing_pct": round(100 * ir["lowest_crossing"], 1),
                       "one_hazard_rate": r3(ir["one_hazard_rate"]), "one_hazard_pct": round(100 * ir["one_hazard_ratio"], 1),
                       "one_hazard_low13_pct": round(100 * ir["one_hazard_ratio_low13"], 1),
                       "io_rate_at_80": r3(ir["io_rate_at_80"]), "io_rate_at_80_low13": r3(ir["io_rate_at_80_low13"]),
                       "lowest_io": r3(ir["lowest_io"])}
    out["cure_closed"], out["cure_resolved"] = r3(ob["cure_closed"]), r3(ob["cure_resolved"])
    return out


def derive(F):
    """the figures the write-up states in another unit than figures() keeps them (a share as a per cent, two standard
    errors, a margin to the nearer line), computed from the figures above and never typed"""
    B = F["backup"]
    D = {"pi_loans": sum(v["pi_loans"] for v in B["counts"]["by_book"].values()),
         "io_loans": sum(v["io_loans"] for v in B["counts"]["by_book"].values()),
         "advance_share_pct": round(100 * B["state"]["advance_share_1plus"], 1),
         "cost_pct_pct": round(100 * B["severity_fit"]["cost_pct"], 2),
         "conv_A_2se": round(2 * B["fitted"]["conv_A_se"], 2),
         "battery_pct": {b: [round(100 * F["battery"]["ratio_lo"][b], 1), round(100 * F["battery"]["ratio_hi"][b], 1)]
                         for b in F["battery"]["ratio_lo"]},
         "lattice_pct": {k: {b: round(100 * v, 1) for b, v in L["ratio"].items()} for k, L in F["lattice"].items()},
         "whole_routes_pct": {k: {b: round(100 * v, 1) for b, v in L["ratio"].items()}
                              for k, L in F["whole_routes"].items()},
         "margin_pts": {b: round(min(abs(v - 80.0), abs(v - 120.0)), 1) for b, v in F["ratio_pct"].items()},
         "refused_pct": {"timing_only_inv": round(100 * B["refused_timing_only"]["inv_ratio"], 1),
                         "one_spread_est": round(100 * B["refused_one_spread"]["est_ratio"], 1),
                         "one_ratio_est": round(100 * B["refused_one_ratio"]["est_ratio"], 1),
                         "one_stray_est": round(100 * B["refused_one_stray"]["est_ratio"], 1),
                         "one_resume_voo": round(100 * B["refused_one_resume"]["voo_ratio"], 1),
                         "every_over_voo": round(100 * B["refused_every_over"]["ratio"]["voo"], 1),
                         "reset_to_due_voo": round(100 * B["pinned_no_gain"]["voo_ratio"], 1),
                         "advance_band_voo": round(100 * F["stump_routes"]["S1"]["shortcut"]["ratio"][
                             "Variable owner-occupier"], 1)},
         "valuer_error_var": round(B["severity_fit"]["valuer_error"] ** 2, 4),
         "days_past_due": 90}
    return clean(D, 6)

def effort(X, F):
    """effort.json on the v6 rubric: three passes computed from the generator's own routes on the cut pack"""
    car = X["carried"]
    gold = F["answer"]
    lat = X["lattice"]
    reflex = answer(lat["S1+S2+S3"]["call"])
    direct = answer(X["route_members"]["direct"]["call"])
    vals = lambda k, nm: {NAME[b]: r3(X["routes"]["step%d" % k][nm][b]) for b in (IO_BOOKS if k == 2 else BOOKS)}
    quick_panel = dict(F["r1_panel"])
    quick_panel["stopped_loans"] = F["r1_tape_arrears"]
    pb = {c: [v - 0.5, v + 0.5] for c, v in F["r1_panel"].items() if c.startswith(("pi_", "io_", "performing_balance"))}
    res = [
        {"id": "R1", "name": "the loan-month panel", "graded_as": "Step-by-Step sub-steps (no criterion)",
         "figure": "r1_panel", "depends": [], "independent": "", "golden": F["r1_panel"], "bands": pb,
         "passes": {"quick": quick_panel, "careful": F["r1_panel"], "thorough": F["r1_panel"]}},
        {"id": "R2", "name": "principal-and-interest default rate", "graded_as": "Supplementary Questions 2",
         "figure": "pd_pi", "depends": ["R1"], "independent": "", "golden": F["pd_pi"], "bands": F["pd_pi_band"],
         "partly_share": 0.5, "step": "1", "precedent": ["L59", "N35", "L57"],
         "passes": {"quick": vals(1, "direct"), "careful": vals(1, "hurried"), "thorough": F["pd_pi"]}},
        {"id": "R3", "name": "interest-only default rate", "graded_as": "Supplementary Questions 3",
         "figure": "pd_io", "depends": ["R1"], "independent": "", "golden": F["pd_io"], "bands": F["pd_io_band"],
         "partly_share": 0.5, "step": "2", "precedent": ["L61", "L26"],
         "passes": {"quick": vals(2, "direct"), "careful": vals(2, "hurried"), "thorough": F["pd_io"]}},
        {"id": "R4", "name": "loss given default", "graded_as": "Supplementary Questions 4",
         "figure": "sev", "depends": ["R1"], "independent": "", "golden": F["sev"], "bands": F["sev_band"],
         "partly_share": 0.5, "step": "3", "precedent": ["L57", "N35", "L56"],
         "passes": {"quick": vals(3, "direct"), "careful": vals(3, "hurried"), "thorough": F["sev"]}},
        {"id": "R5", "name": "the first-miss check", "graded_as": "Step-by-Step sub-step (no criterion)",
         "figure": "first_miss_check", "depends": ["R1"], "independent": "", "golden": F["first_miss_check"],
         "bands": {"predicted": [F["first_miss_check"]["observed"] - 5, F["first_miss_check"]["observed"] + 5]},
         "precedent": ["L28", "L37"],
         "passes": {"quick": {"predicted": F["first_miss_roll"]}, "careful": {"predicted": F["first_miss_roll"]},
                    "thorough": F["first_miss_check"]}},
        {"id": "R6", "name": "the call", "graded_as": "Recommendation", "figure": "answer", "depends": ["R2", "R3", "R4"],
         "independent": "", "golden": gold, "precedent": ["L63", "L60", "N33"],
         "passes": {"quick": direct, "careful": reflex, "thorough": gold}},
    ]
    steps = {"1": {"title": "the 2027 default rate of principal-and-interest loans, by book", "hard": True, "share": 27.5},
             "2": {"title": "the 2027 default rate of interest-only loans, by book", "hard": True, "share": 27.5},
             "3": {"title": "the loss given default, by book, on the basis the policy files (CR-POL-14 6.4)",
                   "hard": False, "share": 20}}
    hints = [{"sentence": "interest-only loans default mostly in the months after they convert, by the size of the "
                          "step-up, and far more convert in 2027 at a larger step-up than in any year on the tape",
              "rescues": ["R3"]},
             {"sentence": "an instalment a borrower does not pay is met from the instalments they hold in advance, so "
                          "the arrears clock starts late", "rescues": []},
             {"sentence": "a valuation drifts from the indexed value more the older it is", "rescues": []}]
    routes = [{"name": "the golden", "answer": gold, "golden": True},
              {"name": "the reflex route (every stump hurried)", "answer": reflex}]
    for k, v in X["route_members_basis"].items():          # steps 1 and 2 the route's way, step 3 on the filed basis
        routes.append({"name": "whole route: %s" % k, "answer": answer(v["call"])})
    for k, v in X["route_members"].items():                # step 3 read off the record as well
        routes.append({"name": "whole route, step 3 off the filed basis: %s" % k, "answer": answer(v["call"])})
    sid = {"S1": "1", "S2": "2"}
    alone = {"S1": "S2+S3", "S2": "S1+S3"}         # fixed alone on the careful pass, which also reads step 3 off the record
    names = {"S1": "default as a first passage through each loan's own payments in advance, with a resume rate by "
                   "months stopped",
             "S2": "the conversion effect fitted jointly on step-up and months since conversion, each conversion "
                   "followed through 2027",
             }
    prec = {"S1": ["N02", "N13", "N33", "L61"], "S2": ["L59", "L60", "L58", "L65"]}
    moved = {"S1": ["R2", "R5", "R6"], "S2": ["R3", "R6"]}
    js = []
    for s in ("S1", "S2"):
        js.append({"id": s, "name": names[s], "kind": "stump", "step": sid[s], "precedent": prec[s],
                   "dropped": {"answer": answer(lat[s]["call"]), "results_moved": moved[s]},
                   "alone": {"answer": answer(lat[alone[s]]["call"]), "results_rescued": ["R%d" % (int(sid[s]) + 1)]}})
    js += [{"id": "J3", "name": "loss given default as the expected shortfall of the sale price about each security's "
                                "indexed valuation, the basis CR-POL-14 6.4 files, its spread measured on the repeat "
                                "valuations and the sales (one sale spread per class is the hurried form, refused by the "
                                "stray table)", "kind": "reflex", "precedent": []},
           {"id": "J4", "name": "one row per loan and month: repeated tape rows, the re-keyed Eastlake loans, reversed "
                                "and re-presented debits", "kind": "reflex", "precedent": ["R01"]},
           {"id": "J5", "name": "payout and default as competing exits; loss rates from defaults old enough to have "
                                "every exit on file", "kind": "reflex", "precedent": ["R07", "R22"]},
           {"id": "J6", "name": "valuations indexed to the balance date on the region's index", "kind": "reflex",
            "precedent": []},
           {"id": "J7", "name": "a twelve-month back-test and an interval on whatever rates are fitted",
            "kind": "reflex", "precedent": ["R03", "R04"]},
           {"id": "J8", "name": "the policy's measure, default definition, tolerance and 2027 settings as filed",
            "kind": "reflex", "precedent": []}]
    fam = []
    for k, pre in PRE.items():
        for lab, v in zip(X["families"]["step%d" % k]["labels"], X["families"]["step%d" % k]["values"]):
            use = {j: X["golden"]["step%d" % j] for j in (1, 2, 3)}
            use[k] = v
            m = {b: (X["bal_pi"][b] * use[1][b] + X["bal_io"][b] * use[2].get(b, 0.0)) * use[3][b] / 1e10
                 for b in BOOKS}
            fam.append({"name": "step %d: %s" % (k, lab), "answer": answer(call_of(m, car, X["tol"]))})
    fam.append({"name": "all %d crossings of the three families" % X["battery"]["n"],
                "answer": gold if X["battery"]["same_call"] else ["differs"]})
    rows = X["forcing"]["rows"]
    pert = [{"input": r["input"], "answer": r["answer"]} for r in rows if "20 per cent" not in r["input"]]
    blunt = [{"input": r["input"], "answer": r["answer"], "same": r["same"]} for r in rows if "20 per cent" in r["input"]]
    E = {"rubric": "v6", "steps": steps, "results": res, "hints": hints, "routes": routes,
         "forcing": {"kind": "set", "golden_answer": gold, "golden_family": fam, "perturbations": pert,
                     "blunt_moves": blunt},
         "factorial": {"golden_answer": gold, "reflex_route": {"answer": reflex}, "judgments": js}}
    return clean(E, 6)


def summary(X):
    """the lines a reader checks against the design note"""
    f = lambda d, fmt="%.3f": " ".join(("%s " + fmt) % (k, d[k]) for k in d)
    out = []
    for k in (1, 2, 3):
        out.append("STEP %d golden   %s" % (k, f(X["golden"]["step%d" % k])))
        for nm in ("hurried", "direct", "rigorous", "shortcut", "over", "calibrated", "cutoff"):
            out.append("       %-10s %s" % (nm, f(X["routes"]["step%d" % k][nm])))
    for fid, v in sorted(X["figures"].items()):
        out.append("FIGURE %-10s %.3f  band %.3f to %.3f" % (fid, v["golden"], v["band"][0], v["band"][1]))
    out.append("ECL     %s" % f(X["ecl"]))
    out.append("RATIO   %s" % f(X["ratio"]))
    out.append("CALL    %s   battery %d, same call %s, ratio lo %s, hi %s" % (
        letters(X["call"]), X["battery"]["n"], X["battery"]["same_call"], f(X["battery"]["ratio_lo"]),
        f(X["battery"]["ratio_hi"])))
    for k, v in X["lattice"].items():
        out.append("LOST %-9s %s  %s" % (k, letters(v["call"]), f({b: v["ecl"][b] / X["carried"][b] for b in BOOKS})))
    for k, v in X["route_members"].items():
        out.append("ROUTE %-28s %s  %s" % (k[:28], letters(v["call"]), f({b: v["ecl"][b] / X["carried"][b] for b in BOOKS})))
    for s, d in X["stump_members"].items():
        for k, v in d.items():
            out.append("STUMP %s %-9s %s" % (s, k, letters(v["call"])))
    fa = X["falsify"]
    out.append("CHECK  n %d truth %d golden %.1f roll %.1f" % (fa["n"], fa["truth"], fa["golden"], fa["roll"]))
    out.append("FORCING two standard errors all same: %s" % X["forcing"]["two_se_all_same"])
    for r in X["forcing"]["rows"]:
        if not r["same"]:
            out.append("  MOVES %s %s" % (r["input"], letters(r["call"])))
    return "\n".join(out)


if __name__ == "__main__":
    tgt = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), "target")
    X = run(tgt, log=lambda s: print(s, flush=True))
    print(summary(X))
