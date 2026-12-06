"""submission.md: the tags and the four answer blocks, every figure taken from figures.json as the generator wrote it
and every word that stands for a fitted value asserted against that value here (a fit read another way moves its
second decimal, so the blocks give it in words)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core  # noqa: E402
import deliver  # noqa: E402

DESKS, KINDS = core.DESKS, core.KINDS
KIND = {"slip": "keying slips", "warning": "missed warnings", "judgement": "judgement errors"}
FOUR = ["Cross-border", "Tax and statutory", "Suppliers", "Payroll"]
ORD = ["first", "second", "third", "fourth", "fifth", "sixth"]
NUMW = {2: "two", 3: "three", 4: "four", 5: "five"}


def f2(x):
    return "%.2f" % x


def band(b):
    return "%s to %s" % (f2(b[0]), f2(b[1]))


def words(F, X):
    """The fitted values the blocks give in words, each asserted against the figure it stands for."""
    cm = X["cm"]
    sh = X["D"]["shape"]
    st = X["D"]["strengths"]
    W = {}
    # the bench's catch: a fresh approver stops about three in four keying slips, a little over half the missed
    # warnings, about a quarter of the judgement errors; in the fifth stint about a third fewer of each
    assert 0.72 <= cm[0, 0] <= 0.78 and 0.51 <= cm[1, 0] <= 0.58 and 0.22 <= cm[2, 0] <= 0.28
    fall5 = 1 - cm[:, 4] / cm[:, 0]
    assert all(0.28 <= x <= 0.38 for x in fall5), fall5
    assert all(cm[k, 0] >= cm[k, 1] >= cm[k, 2] >= cm[k, 3] >= cm[k, 4] for k in range(3))
    W["catch"] = ("a fresh approver stops about three in four keying slips on the checked half, a little over half the "
                  "missed warnings and about a quarter of the judgement errors, and each falls stint by stint to about "
                  "a third less in the fifth")
    # the shape over the watch: the fifth stint highest, the third next, the first after it, the second and fourth
    # lowest
    order = sorted(range(5), key=lambda j: -sh[j])
    assert order[:3] == [4, 2, 0] and max(sh[1], sh[3]) < 0.1 and sh[2] < 0.6 * sh[4], sh
    W["shape"] = ("the fifth stint of the watch runs highest at every desk, the third next and the first after it, "
                  "with the second and fourth lowest")
    # the strengths: Treasury's makers tire most and Same-day's least
    assert max(range(6), key=lambda d: st[d]) == 5 and min(range(6), key=lambda d: st[d]) == 4, st
    W["strength"] = "Treasury's makers tire most over a watch and Same-day's least"
    sk = X["sk"]
    assert 0.65 <= sk[0] <= 0.75 and 0.15 <= sk[2] <= 0.25, sk
    W["surfacing"] = "about seven in ten keying slips against two in ten judgement errors"
    # Tax's 2027 keying: the roster plan's stints with keying are the three highest of the shape
    nz = [j for j, v in enumerate(core.W27K[3]) if v > 0]
    assert sorted(nz) == sorted(order[:3]), (nz, order)
    # the held desks' runs: the longest morning or afternoon batch, in words
    Lh = X["W"]["L"][X["W"]["run"] < 2]
    assert 6.0 < Lh.max() <= 6.5, Lh.max()
    W["run_max"] = "six and a half"
    W["tax_roster"] = ("the 2027 roster puts all of Tax and statutory's keying in the first, third and fifth stints "
                       "of the watch")
    # the fill rule behind the two shortcuts (core.curve_own): a stint a desk's points never fall in takes the rate of
    # the nearest stint they do. On the submit stamps no batch at a held desk sits in stint 1, and at Cross-border none
    # in stint 2 either; at the windows' midpoints none at Suppliers, Payroll, Tax and statutory or Treasury sits in
    # stint 5, and none at Cross-border in stint 1
    _, ex1 = core.curve_assign(X["W"], 1.0)
    _, ex5 = core.curve_assign(X["W"], 0.5)
    tx, xb = DESKS.index("Tax and statutory"), DESKS.index("Cross-border")
    held = [d for d in range(core.ND) if DESKS[d] != "Same-day"]
    assert all(ex1[d, 0] == 0 for d in held) and ex1[xb, 1] == 0 and ex1[xb, 2] > 0
    assert all(ex1[d, 1] > 0 for d in held if d != xb) and (ex1[DESKS.index("Same-day")] > 0).all()
    assert all(ex5[d, 4] == 0 and ex5[d, 3] > 0 for d in held if d != xb) and ex5[xb, 0] == 0 and ex5[xb, 1] > 0
    assert ex5[xb, 4] < 2000 and core.W27K[xb, 4] == 0            # Cross-border plans no 2027 keying in stint 5
    assert (ex1[tx] > 0).tolist() == [False, True, True, True, True]
    assert (ex5[tx] > 0).tolist() == [True, True, True, True, False]
    W["fill_stamp"] = "stint 1, which no submit stamp falls in, taken at stint 2's rate"
    W["fill_mid"] = "rates by the stint of the window's midpoint cell by cell, the empty fifth stint taken at the fourth's"
    W["fill_stamp_all"] = ("each desk's rates read cell by cell at the stint of the submit stamp, a stint no stamp falls "
                           "in taken at the nearest stamped stint's rate: stint 1 at stint 2's, and at Cross-border "
                           "stints 1 and 2 at stint 3's")
    W["fill_mid_all"] = ("rates by the stint of the window's midpoint cell by cell, the empty fifth stint taken at the "
                         "fourth's and Cross-border's empty first at its second's")
    return W


def write(path, F, X):
    W = words(F, X)
    dk = F["desks_2027"]
    call = F["call"]
    rank = sorted(DESKS, key=lambda m: -dk[m]["leaving"])
    third = rank[2]
    assert set(rank[:2]) == set(call)
    rev = F["direct_reversals_per_1000"]
    hur = F["hurried"]
    lat = F["lattice"]
    c = F["r1_counts"]
    sk = F["surfacing_by_kind"]
    fz = X["D"]["falsification"]
    rep = {m: v["judgement"] for m, v in F["by_kind_reported"].items()}
    places = lambda ms: " and ".join(ORD[rank.index(m)] for m in ms)
    pair_today = sorted(sorted(DESKS, key=lambda m: -rev[m])[:2], key=lambda m: -rev[m])
    assert pair_today == ["Suppliers", "Payroll"]
    L = []
    a = L.append
    a("# task32: Tullyvane Payment Services, the South hub's desks in 2027")
    a("")
    a("## Tags")
    a("")
    a("**Domain:** Human Factors & Ergonomics, Workload, vigilance & fatigue modeling.")
    a("**Analytical objective:** Comparative Analysis & Explanation.")
    a("")
    a("## Final Recommendation")
    a("")
    a("Put the release bench's spare cover on Cross-border and Tax and statutory, which will let the most wrong "
      "payments leave in 2027 (%s and %s per 1,000 payments keyed, with %s next at %s). This rejects Suppliers and "
      "Payroll, the pair with the most reversals per 1,000 today (%s and %s), because only some of the wrong payments "
      "that leave are ever reversed, %s, and because a payment's submit stamp is not the hour it was keyed, which is "
      "what the 2027 roster moves." % (
          f2(dk["Cross-border"]["leaving"]), f2(dk["Tax and statutory"]["leaving"]), third, f2(dk[third]["leaving"]),
          f2(rev["Suppliers"]), f2(rev["Payroll"]), W["surfacing"]))
    a("")
    a("## Supplementary Questions")
    a("")
    a("### %s" % deliver.FILES["wb"])
    a("")
    a("First sheet: the pair, the wrong payments that left South to date and Tax and statutory's slips in 2027, "
      "then the six desks ranked on 2027 leaving with bands; sheet Desks 2027 holds each desk's made and leaving, "
      "sheet By kind the four desks' leaving by kind (the cells that rest on few reversals marked as such), then the "
      "bridge, the working and each shortcut's result.")
    a("")
    a("1. Each desk's 2027 wrong payments made and leaving, per 1,000 payments keyed at the desk:")
    letters = "abcdefghijklmnopqrstuvwxyz"
    i = 0
    for m in DESKS:
        for what in ("made", "leaving"):
            a("   %s. %s, %s: %s (band %s)." % (letters[i], m, what, f2(dk[m][what]), band(dk[m][what + "_band"])))
            i += 1
    a("2. What will leave in 2027 by kind of error, per 1,000 payments keyed, at the pair named and at the pair with "
      "the most reversals per 1,000 today (Suppliers and Payroll):")
    i = 0
    for m in FOUR:
        for k in KINDS:
            if k not in F["by_kind_2027"][m]:
                continue
            v = F["by_kind_2027"][m][k]
            a("   %s. %s, %s: %s (band %s)." % (letters[i], m, KIND[k], f2(v["value"]), band(v["band"])))
            i += 1
    thin = [m for m in FOUR if m in F["by_kind_reported"]]
    assert i == 9 and sorted(thin) == sorted(["Tax and statutory", "Suppliers", "Payroll"])
    a("   The workbook's By kind sheet also carries judgement errors at %s, %s and %s." % tuple(thin))
    a("")
    a("### %s" % deliver.FILES["deck"])
    a("")
    a("Four slides: the pair first, with each desk's 2027 made and leaving beside its reversals today; then what the "
      "bench stops and releases by desk, the four desks' leaving by kind, and the pair each shortcut files.")
    a("")
    a("## Critical Components")
    a("")
    a("1. The wrong payments that left South over 2024 to 2026 number **%s per 1,000 payments keyed** (band **%s**)." % (
        f2(F["left_2026"]), band(F["left_2026_band"])))
    a("2. The Tax and statutory desk's keying slips will run in 2027 at **%s times** their rate to date (band **%s**)."
      % (f2(F["tax_slips_2027_over_2026"]), band(F["tax_slips_2027_over_2026_band"])))
    a("")
    a("## Step-by-Step")
    a("")
    steps = [
        "Conformed the records: `batch_ledger_2024_2026.csv` holds {b:,} batches and {p} million payments keyed from "
        "January 2024 to December 2026, {ck} per cent of them sent to the second check (the hashed half, QS-4 section "
        "5.1); desk codes through `desk_codes.csv`, TAX and TXS both Tax and statutory; `rejections_2024_2026.csv` "
        "holds {rj:,} payments the bench stopped; `reversals_2024_2026.csv` holds {rr:,} rows, {dup:,} of them a "
        "payment reference already booked, so {rv:,} reversals; kind codes read in either case, and every batch "
        "joined to its maker's watch (`maker_id`) and its approver's (`released_by`) in "
        "`watch_register_2024_2026.csv`, every time to the second.".format(
            b=c["batches"], p=c["payments (millions)"], ck=c["hashed half (per cent)"], rj=c["rejections"],
            rr=F["reversal_rows"], dup=F["reversals_booked_twice"], rv=c["reversals"]),
        "Read the reversals as what leaves, the shallow route: reversals per 1,000 keyed over 2024 to 2026 are "
        "Suppliers {s}, Payroll {p}, Tax and statutory {t}, Cross-border {x}, Same-day {d} and Treasury {r}, and {h} "
        "for South, which ranks Suppliers and Payroll first.".format(
            s=f2(rev["Suppliers"]), p=f2(rev["Payroll"]), t=f2(rev["Tax and statutory"]), x=f2(rev["Cross-border"]),
            d=f2(rev["Same-day"]), r=f2(rev["Treasury"]), h=f2(hur["left_2026"])),
        "The bench's catch share by kind and release stint: the approver in `released_by` checks the routed half and "
        "then releases the batch at `released_at` (QS-4 section 5.1), so a batch's release stint is the two-hour "
        "stint of that approver's watch at the release time, counted from the approver's own `clocked_on`, the fifth "
        "holding any time past the tenth hour (section 4.1); in each kind and release stint, all desks together, one "
        "less the checked payments' reversal rate over the unchecked payments', then fitted by least squares as a "
        "level by kind times a factor by stint, each cell weighted by its unchecked reversals and the factor "
        "averaging one over the first two stints: {catch}. Carried to each desk's release shares in the 2027 bench "
        "plan.".format(catch=W["catch"]),
        "The share of leaving wrong payments ever reversed, by kind: the check's fall in reversals on the checked half "
        "(in each desk and release stint, the unchecked reversals times checked over unchecked payments, less the "
        "checked reversals) against the payments the bench rejected, summed over desks and stints. Rejections run "
        "{r0}, {r1} and {r2} times that fall, so the share is {s0} for keying slips, {s1} for missed warnings and {s2} "
        "for judgement errors. Each kind's reversals over its share give {left} wrong payments per 1,000 keyed that "
        "left South over 2024 to 2026, where the reversals alone give {h} and one share for all kinds ({sp}) gives "
        "{one}.".format(r0=f2(F["rejections_over_fall"][0]), r1=f2(F["rejections_over_fall"][1]),
                        r2=f2(F["rejections_over_fall"][2]), s0=f2(sk[0]), s1=f2(sk[1]), s2=f2(sk[2]),
                        left=f2(F["left_2026"]), h=f2(hur["left_2026"]), sp=f2(F["surfacing_pooled"]),
                        one=f2(hur["left_2026_one_pooled_share"])),
        "The keying hours: every payment carries its batch's submit time, and at Suppliers, Payroll, Cross-border, "
        "Tax and statutory and Treasury a maker keys a morning batch and, after a break, an afternoon batch, each of "
        "up to {runmax} hours, so no stamp there falls in the first stint of the watch; Same-day's batches close "
        "within the hour. Each batch's unchecked payments are spread evenly over its window (`opened_at` to "
        "`submitted_at`, in hours from its maker's `clocked_on`), giving its exposure in each stint; batch by batch, "
        "the unchecked reversals are fitted as Poisson counts whose mean is the unchecked payments times a level plus "
        "a strength times the window's exposure to one shape over the five stints for the whole hub (0 at its lowest "
        "stint, 1 at its highest), with a level and a strength, each zero or above, for every desk in each of two "
        "groups (keying slips with missed warnings; judgement errors), the levels, strengths and shape solved in turn "
        "until none moves, and each kind then takes its share of its group's unchecked reversals at its desk: "
        "{shape}, and {strength}.".format(runmax=W["run_max"], shape=W["shape"], strength=W["strength"]),
        "The 2027 rates: the fitted rate by stint carried to the roster plan's keying shares by stint, over each "
        "kind's share ever reversed, gives each desk's wrong payments made; less the half the bench checks times its "
        "catch at the bench plan's release stints, what will leave. {roster}, so its keying slips run at {m} times "
        "their rate to date, where the slips read cell by cell at the stint of their submit stamp give {ms} ({fs}) "
        "and each batch keyed at the middle of its window gives {mm} ({fm}). Judgement errors leaving at Suppliers, Payroll and Tax and statutory come "
        "to {j0}, {j1} and {j2} per 1,000 keyed, but each rests on few unchecked reversals over the three years "
        "({u0}, {u1} and {u2}, against {fewest:,} or more in every other cell asked for) and the rebuilds run {r0}, "
        "{r1} and {r2}, so the workbook reports them and they are not stated as answers.".format(
            roster=W["tax_roster"][0].upper() + W["tax_roster"][1:], m=f2(F["tax_slips_2027_over_2026"]),
            ms=f2(hur["tax_slips_stamps"]), mm=f2(hur["tax_slips_midpoint"]), fs=W["fill_stamp"],
            fm=W["fill_mid"],
            j0=f2(rep["Suppliers"]["value"]), j1=f2(rep["Payroll"]["value"]), j2=f2(rep["Tax and statutory"]["value"]),
            u0=rep["Suppliers"]["reversals_unchecked"], u1=rep["Payroll"]["reversals_unchecked"],
            u2=rep["Tax and statutory"]["reversals_unchecked"], fewest=F["fewest_in_a_graded_cell"],
            r0=band(rep["Suppliers"]["rebuilds"]), r1=band(rep["Payroll"]["rebuilds"]),
            r2=band(rep["Tax and statutory"]["rebuilds"])),
        "Checked the fits against the bench's own rejections, which the keying and catch fits never read: in the "
        "afternoon batches at Suppliers, Payroll, Cross-border and Tax and statutory submitted within six and a half "
        "hours of clock-on, the bench rejected {o} keying slips per 1,000 checked payments; each batch's slips made, "
        "from its window's exposure to the fitted rate by stint over the share reversed, times the catch at its "
        "release stint, predict {g}, against {dp} with each desk's share reversed taken over all kinds and {pf} with "
        "one share reversed for every kind (both with the bench's catch by kind and release stint read cell by cell), "
        "{s2} with the keying course read on the submit stamps (each desk's rates by the stint of the stamp, each "
        "batch keyed in the stint of its stamp) and {s1} with reversals read as what leaves (the bench's catch by kind "
        "and release stint read cell by cell).".format(
            o=f2(fz["truth"]), g=f2(fz["golden"]), dp=f2(fz["rivals"]["a desk's own pooled share"]),
            pf=f2(fz["rivals"]["one pooled factor"]), s2=f2(fz["rivals"]["keying lost"]),
            s1=f2(fz["rivals"]["surfacing lost"])),
        "Ranked the desks on 2027 leaving per 1,000 keyed: Tax and statutory {t} and Cross-border {x}, then {th} at "
        "{tv}, {gap} below the second desk; Suppliers and Payroll come {pl}. Rebuilt under {n} variants (the share "
        "reversed by kind, by kind and desk additive on the log-odds, halfway between the two, by desk and kind cell, "
        "and by cells shrunk to the kind; the catch as a level by stint or cell by cell; the keying fit as above, "
        "with the kinds fitted apart, with keying leaning late in each window by a tenth, desk by desk with no "
        "common shape, and with the strengths partially pooled), and under {na} further rebuilds (keying leaning "
        "early, and late, in each window by 0.15; each desk's stint rates fitted on their own with the kinds apart; "
        "and the unchecked reversals, the bench's rejections and the checked half's reversals fitted together as "
        "counts on one curve, with the share reversed and the catch held, as one shape for the hub with the kinds "
        "apart or as stint rates desk by desk), every one files the same pair, its lowest figure for the pair {e} "
        "above its highest for any other desk.".format(
            t=f2(dk["Tax and statutory"]["leaving"]), x=f2(dk["Cross-border"]["leaving"]), th=third,
            tv=f2(dk[third]["leaving"]), gap=f2(F["margin_second_over_third"]), pl=places(["Suppliers", "Payroll"]),
            n=F["battery"]["variants"], na=NUMW[len(F["admitted"])], e=f2(F["rebuilds_edge"])),
    ]
    for j, s_ in enumerate(steps, 1):
        a("%d. %s" % (j, s_))
    a("")
    s1, s2, s12 = lat["S1"], lat["S2"], lat["S1+S2"]
    a("No other conclusion survives. The two decisive steps stand apart: with reversals read as what leaves and the "
      "keying hours fitted, the wrong payments that left South are %s per 1,000, Tax and statutory's slips %s times, "
      "and the pair %s; with the share reversed fitted and the submit stamp read as the keying hour (%s), %s, %s times "
      "and %s; with both, %s, %s times and %s. One share reversed for every kind puts what left South at %s and files "
      "%s; each batch keyed at the middle of its window (%s) puts Tax and statutory's slips at %s and files %s; the "
      "reversals as they stand file %s."
      % (f2(s1["left_2026"]), f2(s1["tax_slips_2027_over_2026"]), " and ".join(s1["call"]), W["fill_stamp_all"],
         f2(s2["left_2026"]), f2(s2["tax_slips_2027_over_2026"]), " and ".join(s2["call"]),
         f2(s12["left_2026"]), f2(s12["tax_slips_2027_over_2026"]), " and ".join(s12["call"]),
         f2(hur["left_2026_one_pooled_share"]), " and ".join(F["routes_calls"]["one pooled share"]),
         W["fill_mid_all"], f2(hur["tax_slips_midpoint"]), " and ".join(F["routes_calls"]["the middle of the window"]),
         " and ".join(sorted(pair_today))))
    text = "\n".join(L) + "\n"
    assert "\u2014" not in text and "\u2013" not in text
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return text
