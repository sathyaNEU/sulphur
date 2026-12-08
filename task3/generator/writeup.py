"""submission.md: the Tags and the four answer blocks of 2026-12-07 (Final Recommendation, Supplementary Questions,
Step-by-Step with three independent steps and a Combine, Alternative Answers / Paths), every figure from
figures.json (F), nothing typed."""
import core

NAMES = core.NAMES
FILES = {"csv": "corridor_lost_fares_2027.csv", "wb": "inspection_program_2027.xlsx"}


def k(x):
    return "{:,}".format(int(round(x)))


def one(x):
    return "%.1f" % x


def two(x):
    return "%.2f" % x


def three(x):
    return "%.3f" % x


def listing(names, conj="and"):
    names = list(names)
    return ", ".join(names[:-1]) + " %s " % conj + names[-1] if len(names) > 1 else names[0]


def letters(lines):
    return ["   %s. %s" % ("abcdefghij"[i], t) for i, t in enumerate(lines)]


def row(S, key, name):
    rows = S[key]["rows"]
    hit = [x for x in rows if x["name"] == name]
    assert len(hit) == 1, (key, name)
    return hit[0]


def inside(vals, bands):
    return sum(1 for n, v in zip(NAMES, vals) if bands[n][0] <= v <= bands[n][1])


def write(path, F):
    S = F["steps"]
    call, rej = F["call"], F["rejected"]
    rec = F["recorded_call"]
    gain = [n for n in call if n not in rec]
    c = F["corridors"]
    b1, b2, f3 = F["boardings_2026"], F["no_fare_pct"], F["factor_2027"]
    B1, B2 = F["boardings_2026_bands"], F["no_fare_pct_bands"]
    cr, cc, pc = S["counter_record"], S["counter_check"], S["condition_check"]
    cb, eb = S["counter_rebuilds"], S["condition_rebuilds"]
    m1, m2 = "Ashby", "Garrow"
    L = []
    w = L.append

    w("# task3: Harrowmere Regional Transit Commission, where fare inspection pays for itself in 2027")
    w("")
    w("## Tags")
    w("")
    w("**Domain:** Other, Urban & Regional Science (Municipal service-demand & resource allocation).")
    w("**Analytical objective:** Opportunity Sizing & Decision Support.")
    w("")

    # ---------------------------------------------------------------------------------------- Final Recommendation
    w("## Final Recommendation")
    w("")
    w("Fund next year's fare inspection program on %s, and not on %s. This rejects funding %s alone, which is what the "
      "counter record and the check log give when read as they stand: the door counters miss passages when a door is "
      "busy and the check log records fewer riders without a fare once a team is about, so %s clear their lines only "
      "once both are put right." % (listing(call), listing(rej, "or"), listing(rec), listing(gain)))
    w("")

    # ------------------------------------------------------------------------------------ Supplementary Questions
    w("## Supplementary Questions")
    w("")
    w("### %s" % FILES["csv"])
    w("")
    w("One row per corridor in alphabetical order: its routes, boardings carried in 2026 (thousand), the share of its "
      "riders who travel without a valid fare when they see no inspector about (per cent), the 2027 boardings factor, "
      "the fare revenue it will lose in 2027 (CAD thousand), its line under the funding rule (CAD thousand) and "
      "whether it is funded.")
    w("")
    w("1. The boardings each corridor carried in 2026, in thousand:")
    L.extend(letters(["%s: %s (band %s to %s)." % (n, k(b1[n]), k(B1[n][0]), k(B1[n][1])) for n in NAMES]))
    w("2. The share of each corridor's riders who travel without a valid fare when they see no inspector about, in "
      "per cent:")
    L.extend(letters(["%s: %s (band %s to %s)." % (n, two(b2[n]), two(B2[n][0]), two(B2[n][1])) for n in NAMES]))
    w("3. The factor by which the 2027 service plan changes each corridor's boardings:")
    L.extend(letters(["%s: %s." % (n, three(f3[n])) for n in NAMES]))
    w("")
    w("### %s" % FILES["wb"])
    w("")
    w("First sheet the call and the eight corridors with the three figures, lost revenue, cost, line and whether "
      "funded; then one sheet per step (boardings recorded and restored by corridor and time band; the share "
      "recorded and with no inspector about by corridor and time band; each route's timetable change, the months "
      "it runs, its weight and the corridor's factor), lost revenue against the line by corridor with a chart, every "
      "other reading against the records' own checks, and every rebuild with its test and verdict.")
    w("")

    # -------------------------------------------------------------------------------------------- Step-by-Step
    w("## Step-by-Step")
    w("")
    w("### Independent step 1: Boardings each corridor carried in 2026")
    w("")
    w("1. Conformed `apc_stop_counts_2026.csv`: of %s stop rows, %s are runs out of service and %s a second upload of "
      "a month's summaries, leaving %s; the renumbered routes' rows under both numbers merged by stop through "
      "`route_register.csv` leave %s in %s trip groups (route, direction, band, sensor type, month), with doors per "
      "vehicle from `fleet_sensor_register.csv`." % (k(S["counter_rows"]), k(S["out_of_service_rows"]),
                                                      k(S["reposted_rows"]), k(S["stop_rows_two_removals"]),
                                                      k(S["stop_rows_kept"]), k(cr["trip_groups"])))
    w("2. Read as recorded, passages in give %s %s thousand boardings, but passages out fall below passages in on %s "
      "per cent of trip groups and by %s, %s, %s and %s per cent on sensor types A to D: the counters miss passages, "
      "and miss more at busy doors and on the way out. The closing gap as recorded is %s per 100 passages." % (
          m1, k(S["s1_recorded"][m1]), one(cr["out_below_in_pct"]),
          *[one(cr["out_under_in_by_type_pct"][t]) for t in "ABCD"], two(cc["raw"]["closing_gap"])))
    w("3. Fitted the miss as a curve of passages per door at the stop (piecewise-linear on knots %s, one curve per "
      "sensor type and side, zero below the first knot), so corrected passages in equal corrected passages out in "
      "every year group, rows scaled by one over the root of recorded passages; each trip group then closed on the "
      "mean of its two corrected sides. The closing gap falls to %s and the older types sit %s per 100 off type D "
      "(sheet 6 gives the definition)." % (", ".join("%g" % x for x in S["curve"]["knots"]),
                                           two(cc["golden"]["closing_gap"]), one(cc["golden"]["type_disagreement"])))
    w("4. Ran %d rebuilds of the fit and admitted %d by one test (closing gap within %.2f times the base fit's, type "
      "disagreement at most %.1f per 100, no curve more than %.1f per cent off zero at one passage per door, the "
      "counting standard's annex A); %s's boardings span %s to %s thousand across them. Each band is that span plus a "
      "quarter of its width each side, widened to 3 per cent of the figure where narrower." % (
          cb["tried"], cb["admitted"], cb["gap_max"], cb["dev_max"], cb["quiet_max"], m1,
          k(cb["m1_admitted"][0]), k(cb["m1_admitted"][1])))
    w("5. Result: boardings carried in 2026, thousand: %s." % "; ".join(
        "%s %s (band %s to %s)" % (n, k(b1[n]), k(B1[n][0]), k(B1[n][1])) for n in NAMES))
    w("")
    w("### Independent step 2: The share of riders without a valid fare when they see no inspector about")
    w("")
    w("1. Conformed `inspection_checks_2024_2026.csv`: %s check rows over three years, %s riders checked and %s "
      "without a valid fare; %s rows in %d sweeps were keyed from paper with whole minutes. As recorded, %s's share "
      "is %s per cent, by corridor and band weighted by the passages in its counters recorded." % (
          k(S["check_rows"]), k(S["riders_checked"]), k(S["no_valid_fare"]), k(S["paper_rows"]), S["paper_sweeps"], m2,
          two(S["s2_recorded"][m2])))
    p = S["pins"]
    w("2. RP-1 section 2.3 defines the share where no inspection is under way on the vehicle and none has been seen on "
      "the corridor that day. No row is taken there: plain-clothes pairs start no earlier than %d minutes into a "
      "sweep, and at the boarding stop one to two hours in they record %s per cent without a fare against %s for "
      "uniformed teams; later stops and later hours record less." % (S["plain_earliest_min"], two(p["plain_pct"]),
                                                                     two(p["uniformed_pct"])))
    rd = S["readings"]
    w("3. Fitted riders without a valid fare as a Poisson count on riders checked (log link) with a level per corridor "
      "and band and four network effects (team dress, stops ridden, dress by stops ridden, hours into the sweep), and "
      "read it at plain clothes, the boarding stop, hour zero. It leaves a condition profile of %s per 100 against %s "
      "for the recorded share; read at a uniformed team (%s per cent on %s) or at hour one (%s) it is not the "
      "policy's condition." % (two(pc["golden"]), two(pc["recorded"]), two(rd["read_uniformed"]["m2_pct"]), m2,
                               two(rd["read_hour_one"]["m2_pct"])))
    w("4. Ran %d rebuilds of the fit, sorted by the likelihood ratio on the check rows at 5 per cent (deviance scaled "
      "by %s): %d admitted, %d banded, %d refused (sheet 6). The four time bands are weighted by the passages in the "
      "counters recorded; each band is the kept rebuilds' span plus a quarter of its width each side, widened to 3 "
      "per cent of the figure where narrower." % (
          eb["tried"], three(eb["scale"]), eb["admitted"], eb["banded"], eb["refused"]))
    w("5. Result: the share without a valid fare when they see no inspector about, per cent: %s." % "; ".join(
        "%s %s (band %s to %s)" % (n, two(b2[n]), two(B2[n][0]), two(B2[n][1])) for n in NAMES))
    w("")
    w("### Independent step 3: The 2027 boardings factor")
    w("")
    w("1. Read the Timetable changes sheet of `service_plan_2027.xlsx`: one change in weekday service hours on each of "
      "the %d corridor routes, each taking effect on 1 January, 1 May or 1 September 2027, with the route's 2026 "
      "weekday service hours beside it." % len(F["plan"]))
    w("2. Applied the Planning basis sheet: each route's change weighted by its 2026 hours and counted for the months "
      "it runs (12, 8 or 4), giving each corridor's change in weekday service hours: %s per cent." % "; ".join(
          "%s %+.2f" % (n, F["service_change_pct"][n]) for n in NAMES))
    w("3. The factor is (1 + 1.2 per cent) x (1 + 0.40 x that change), stated to three decimals as the plan states "
      "its factors. Counting every change for the whole year would put Brook at %s." % three(
          F["factor_readings"]["full_year"]["Brook"]))
    w("4. Result: the 2027 boardings factor: %s." % "; ".join("%s %s" % (n, three(f3[n])) for n in NAMES))
    w("")
    w("### Combine")
    w("")
    w("1. Lost fare revenue in 2027 (RP-1 section 2.4): band by band, step 1's boardings times step 2's band share, "
      "times step 3's factor and the corridor's 2026 average fare per paid boarding from `cost_schedule_2027.xlsx`. "
      "The line is the program's cost (CAD 45.0 thousand plus 1.9 thousand per stop) over 0.60 (RP-1 section 3).")
    w("2. Lost revenue against the line, CAD thousand: %s." % "; ".join(
        "%s %s against %s" % (n, one(c[n]["lost_2027"]), one(c[n]["line"])) for n in NAMES))
    sl = {x["left_out"]: x for x in S["steps_left"]}

    def left(lab):
        x = sl[lab]
        return "%s (%s)" % (listing(x["funds"]), "the call" if x["call"] == "right" else "wrong")
    w("3. Each step left out: step 1 (boardings as recorded) funds %s; step 2 (the share as recorded) %s; step 3 "
      "(every change counted for the whole year) %s; steps 1 and 2 %s; steps 1 and 3 %s; steps 2 and 3 %s; all "
      "three %s." % (left("step 1"), left("step 2"), left("step 3"), left("steps 1 and 2"), left("steps 1 and 3"),
                     left("steps 2 and 3"), left("all three")))
    near = min(NAMES, key=lambda n: abs(c[n]["over_line_pct"]))
    w("4. Every one of the %s pairs of admitted counter and share rebuilds funds %s; the nearest corridor to its line "
      "is %s, %s per cent %s it. Read as recorded, only %s clear, so no other set survives the records' own "
      "checks." % (k(S["variants"]), listing(call), near, one(abs(c[near]["over_line_pct"])),
                   "over" if c[near]["over_line_pct"] > 0 else "under", listing(rec)))
    w("")

    # --------------------------------------------------------------------------------- Alternative Answers / Paths
    w("## Alternative Answers / Paths")
    w("")
    w("Valid routes:")
    v = []
    for nm, lab in (("miss as a share of true passages", "Step 1 with the miss written as a share of true passages"),
                    ("miss as a share, load by month", "Step 1 with the miss as a share and the load taken in each month's own trips"),
                    ("closed on the larger corrected side", "Step 1 with each trip group closed on its larger corrected side")):
        x = row(S, "counter_rebuilds", nm)
        assert x["admitted"]
        v.append("%s: %s %s thousand, %d of 8 inside step 1's bands, same call." % (
            lab, m1, k(x["m1_boardings"]), inside(x["boardings"], B1)))
    for nm, lab in (("condition effects leaned to 1.02", "Step 2 with the four condition effects scaled together by 1.02"),
                    ("fitted on the first five hours", "Step 2 fitted on the first five hours of each sweep")):
        x = row(S, "condition_rebuilds", nm)
        assert x["admitted"]
        v.append("%s: %s %s per cent, %d of 8 inside step 2's bands, same call." % (
            lab, m2, two(x["rate_m2_recorded_weights"]), inside(x["rates"], B2)))
    cw = S["corrected_weights"]
    v.append("Step 2 with the time bands weighted by step 1's corrected boardings: %s %s per cent, %d of 8 inside, "
             "same call." % (m2, two(cw["rate"][m2]), cw["inside"]))
    for i, t in enumerate(v, 1):
        w("%d. %s" % (i, t))
    w("")
    w("Step 3 is forced by the plan's Planning basis sheet (one factor per corridor to three decimals).")
    w("")
    w("Tempting wrong approaches:")
    rig1, rig2 = S["s1_routes"]["rigorous"], S["s2_routes"]["rigorous"]
    rg = S["rigorous"]
    rfund = [n for n in NAMES if rg[n] >= S["lines"][n]]
    w("1. The textbook route, each trip balanced to the mean of its passages in and out and a log-linear regression "
      "of the no-fare count read at each corridor's own conditions: %s %s thousand and %s %s per cent, funding %s "
      "only. Ruled out by the records: the balance leaves a closing gap of %s against %s and the older types %s off "
      "type D against %s, and a share left at observed conditions misses the condition profile by %s against %s." % (
          m1, k(rig1[m1]), m2, two(rig2[m2]), listing(rfund), two(cc["to_mean"]["closing_gap"]),
          two(cc["golden"]["closing_gap"]), one(cc["to_mean"]["type_disagreement"]),
          one(cc["golden"]["type_disagreement"]), two(pc["recorded"]), two(pc["golden"])))
    rg_ = S["rate_gap_by_corridor_pct"]
    hi_, lo_ = max(NAMES, key=lambda n: rg_[n]), min(NAMES, key=lambda n: rg_[n])
    w("2. One network factor (%s, the fit's own size) laid on every corridor's recorded share, with step 1 right: "
      "%s %s per cent, but %d of 8 shares inside their bands, and it funds %s (%s %s against %s). Ruled out by the "
      "check rows: the conditions lower the record by different amounts by corridor (%s %s per cent under its fitted "
      "share, %s %s), and one factor misses the condition profile by %s against %s." % (
          three(S["network_factor"]), m2, two(S["m2_network_factor_pct"]), S["network_factor_inside"],
          listing(S["network_factor_files"]), m1, one(S["network_factor_lost"][m1]), one(S["lines"][m1]),
          lo_, one(rg_[lo_]), hi_, one(rg_[hi_]), two(pc["network_factor"]), two(pc["golden"])))
    w("")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
