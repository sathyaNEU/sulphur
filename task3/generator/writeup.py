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


def pair_in(a, b):
    return "%d each" % a if a == b else "%d and %d" % (a, b)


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
      "recorded and with no inspector about by corridor and time band; each route's 2026 weekday hours from the "
      "timetable, each change in hours with its months, and the corridor's change and factor), lost revenue against the line by corridor with a chart, every "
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
    so = row(S, "counter_rebuilds", "load each side's own")
    assert not so["admitted"]
    so_under = sum(1 for n, v in zip(NAMES, so["boardings"]) if v < B1[n][0])
    w("3. Fitted the miss as a curve of the load on a door: passages in and out per door per trip at the stop (passages "
      "in plus out at the stop over the year, over the year's trips, over the doors of the sensor type, by route, "
      "direction, band and sensor type), piecewise-linear on knots %s, one curve per sensor type and side, zero below "
      "the first knot, so corrected passages in equal corrected passages out in every year group, rows scaled by one "
      "over the root of recorded passages; each trip group then closed on the mean of its two corrected sides. Two "
      "statistics check it. The closing gap: over the trip groups, the corrected passages in less the corrected "
      "passages out, in absolute value, summed, per 100 corrected passages in plus out, before the two sides are set "
      "equal; it falls to %s. The type disagreement: for each older sensor type and band, over the route, direction "
      "and month groups in which it and type D both ran, its corrected boardings per trip summed over type D's, the "
      "largest of the twelve ratios' distances from 1, per 100; it is %s." % (
          ", ".join("%g" % x for x in S["curve"]["knots"]), two(cc["golden"]["closing_gap"]),
          one(cc["golden"]["type_disagreement"])))
    w("4. Ran %d rebuilds of the fit (its weights and groups, the load's grain, the knots and the curve's family, the "
      "closing step and a leaning) and admitted %d by one test (closing gap within %.2f times the base fit's, type "
      "disagreement at most %.1f per 100, no curve more than %.1f per cent off zero at one passage per door, the "
      "counting standard's annex A); %s's boardings span %s to %s thousand across them. Each band is that span plus a "
      "quarter of its width each side, widened to 3 per cent of the figure where narrower. The load read as each "
      "side's own passages per door is refused: the older types' corrected boardings per trip sit %s per 100 off "
      "type D's against %s on passages in and out, and it would put %d of 8 corridors under their bands (%s %s "
      "thousand) with the same call." % (
          cb["tried"], cb["admitted"], cb["gap_max"], cb["dev_max"], cb["quiet_max"], m1,
          k(cb["m1_admitted"][0]), k(cb["m1_admitted"][1]), one(so["type_disagreement"]),
          one(cc["golden"]["type_disagreement"]), so_under, m1, k(so["m1_boardings"])))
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
    hf = {x["name"]: x for x in S["hours_forms"]}
    w("2. RP-1 section 2.3 reads the share when \"no inspection is under way on the vehicle and none has been seen on "
      "the corridor that day\", and section 2.2 starts a sweep \"when the first officers board a vehicle on the "
      "corridor that day\", so the condition is the sweep's first minute. No row is taken there: the earliest "
      "plain-clothes check sits %d minutes into its sweep, and at the boarding stop one to two hours in plain clothes "
      "record %s per cent without a fare against %s for uniformed teams; later stops and later hours record less." % (
          S["plain_earliest_min"], two(p["plain_pct"]), two(p["uniformed_pct"])))
    rd = S["readings"]
    kept = [x for x in S["hours_forms"] if x["verdict"] != "refused"]
    assert all(x["inside"] == 8 for x in kept)
    dh, dq = hf["dress by hours"], hf["a quadratic in the hours for each dress"]
    wh, m0 = hf["whole-hour categories"], hf["hour categories, the start of a sweep its own"]
    w("3. Fitted riders without a valid fare as a Poisson count on riders checked (log link) with a level per corridor "
      "and band and four network effects (team dress, stops ridden, dress by stops ridden, hours into the sweep as a "
      "straight line), and read it at plain clothes, the boarding stop, the sweep's first minute. The condition "
      "profile checks it: recorded less fitted riders without a valid fare, in absolute value, summed over the 32 "
      "cells of team dress by stops ridden (0, 1, 2, 3 or more) by hours into the sweep (under 1, 1 to under 2, 2 to "
      "under 4, 4 or more), per 100 recorded: %s for the fit against %s for the recorded share. Read at a uniformed "
      "team (%s per cent on %s), at hour one (%s), or taken from the earliest plain-clothes checks themselves (%s, "
      "officers already on the corridor), it is not the policy's condition. The hours curve is the same in either "
      "dress on the rows: dress by hours takes %s off the scaled deviance (p %s), a quadratic for each dress %s off on %d "
      "terms (p %s), and the %d forms of curve and dress the rows keep put %s at %s to %s with every corridor inside "
      "its band. Whole-hour categories read the first hour's average, while officers are on the corridor (%s %s, %s "
      "%s, %d of 8 below their bands); with minute 0 its own category the family lands every corridor inside its band "
      "(%s %s, %s %s). The rows refuse both (scaled deviance up %s and %s), reported beside the reading, not as the "
      "reason." % (
          two(pc["golden"]), two(pc["recorded"]), two(rd["read_uniformed"]["m2_pct"]), m2,
          two(rd["read_hour_one"]["m2_pct"]), two(rd["cut_plain_earliest"]["m2_pct"]),
          one(abs(dh["scaled_deviance"])), dh["p"], one(abs(dq["scaled_deviance"])), dq["terms"], dq["p"], len(kept), m1,
          two(min(x["Ashby"] for x in kept)), two(max(x["Ashby"] for x in kept)), m1, two(wh["Ashby"]), m2,
          two(wh["Garrow"]), wh["below"], m1, two(m0["Ashby"]), m2,
          two(m0["Garrow"]), one(wh["scaled_deviance"]), one(m0["scaled_deviance"])))
    ckw = S["checked_weights"]
    w("4. Ran %d rebuilds of the fit (the condition terms, their splits by corridor, band and dress, the hours' form, "
      "the link and the rows fitted), sorted by the likelihood ratio on the check rows at 5 per cent (deviance scaled "
      "by %s): %d admitted, %d banded, %d refused (sheet 6). A corridor's share is the share of its riders, and RP-1 "
      "section 2.4 sums each band's boardings times its rate, so the four bands are weighted by riders, the passages "
      "the counters recorded, never by the riders the officers checked (that would give %s %s and %s %s, %d of 8 out "
      "of band, the same call). Each band is the kept rebuilds' span plus a quarter of its width each side, widened "
      "to 3 per cent of the figure where narrower." % (
          eb["tried"], three(eb["scale"]), eb["admitted"], eb["banded"], eb["refused"], m1, two(ckw["rate"][m1]), m2,
          two(ckw["rate"][m2]), ckw["outside"]))
    w("5. Result: the share without a valid fare when they see no inspector about, per cent: %s." % "; ".join(
        "%s %s (band %s to %s)" % (n, two(b2[n]), two(B2[n][0]), two(B2[n][1])) for n in NAMES))
    w("")
    w("### Independent step 3: The 2027 boardings factor")
    w("")
    ch = F["corridor_hours"]
    w("1. Summed the scheduled running time, departs to arrives, of the %s weekday trips in "
      "`weekday_timetable_2026.csv` by route and direction: each corridor route runs %s to %s weekday service hours "
      "(sheet 3); by corridor, %s." % (k(F["timetable_trips"]), one(F["route_hours_range"][0]),
                                       one(F["route_hours_range"][1]),
                                       "; ".join("%s %s" % (n, two(ch[n]["hours_2026"])) for n in NAMES)))
    w("2. Turned each of the %d changes on the plan's Timetable changes sheet into weekday service hours, as its "
      "Planning basis sheet defines them: a trip added or withdrawn each way at its band's running time on its route "
      "in each direction, minutes on every trip times the route's weekday trips: %s." % (
          len(F["plan"]), "; ".join("route %d %+.2f" % (x["route"], x["change_hours"]) for x in F["plan"])))
    w("3. Counted each change for the twelfths of 2027 from the first of the month it takes effect (12, 9, 8, 7 or "
      "4) and took a corridor's two routes together, its change over its 2026 hours: %s per cent." % "; ".join(
          "%s %+.2f" % (n, ch[n]["change_pct"]) for n in NAMES))
    w("4. The factor is (1 + 1.2 per cent) x (1 + 0.40 x that change), stated to three decimals as the plan states "
      "its factors.")
    w("5. Result: the 2027 boardings factor: %s." % "; ".join("%s %s" % (n, three(f3[n])) for n in NAMES))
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
    fmin, fmax, ln_ = S["family_min"], S["family_max"], S["lines"]
    lo_f = min(call, key=lambda n: fmin[n] / ln_[n])
    hi_r = max(rej, key=lambda n: fmax[n] / ln_[n])
    w("4. The battery crosses the %d admitted counter fits with the %d kept share fits (admitted and banded): %s "
      "pairs, the base pair one of them, so %s variants beside it, and every one funds %s. Neither family draws anything "
      "at random, so every rebuild reruns to the same figures. The nearest corridor to its line is %s, %s per cent "
      "%s it; across the battery the least room is %s at %s against %s (%s per cent over) and %s at %s against %s "
      "(%s per cent under). Read as recorded, only %s clear, so no other set survives the records' own checks." % (
          cb["admitted"], eb["admitted"] + eb["banded"], k(S["battery_pairs"]), k(S["variants"]), listing(call), near,
          one(abs(c[near]["over_line_pct"])), "over" if c[near]["over_line_pct"] > 0 else "under",
          lo_f, one(fmin[lo_f]), one(ln_[lo_f]), one(100 * (fmin[lo_f] / ln_[lo_f] - 1)),
          hi_r, one(fmax[hi_r]), one(ln_[hi_r]), one(100 * (1 - fmax[hi_r] / ln_[hi_r])), listing(rec)))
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
    xa, xb = row(S, "condition_rebuilds", "condition effects leaned to 1.01"), row(S, "condition_rebuilds", "fitted on the first five hours")
    assert xa["admitted"] and xb["admitted"]
    v.append("Step 2 with the four condition effects scaled together by 1.01, or fitted on the first five hours of each "
             "sweep: %s %s or %s per cent, %s of 8 inside step 2's bands, same call." % (
                 m2, two(xa["rate_m2_recorded_weights"]), two(xb["rate_m2_recorded_weights"]),
                 pair_in(inside(xa["rates"], B2), inside(xb["rates"], B2))))
    xq = row(S, "condition_rebuilds", "a quadratic in the hours for each dress")
    xs = row(S, "condition_rebuilds", "hours bending at 1, 2 and 4, the bends free by dress")
    assert xq["banded"] and xs["banded"]
    v.append("Step 2 with the hours curve free by dress, a quadratic in the hours for each dress or a line bending at 1, "
             "2 and 4 hours with its bends free by dress, each read at the sweep's first minute: %s %s or %s per cent, "
             "%s of 8 inside step 2's bands, same call." % (
                 m1, two(xq["rates"][NAMES.index(m1)]), two(xs["rates"][NAMES.index(m1)]),
                 pair_in(inside(xq["rates"], B2), inside(xs["rates"], B2))))
    cw = S["corrected_weights"]
    v.append("Step 2 with the time bands weighted by step 1's corrected boardings: %s %s per cent, %d of 8 inside, "
             "same call." % (m2, two(cw["rate"][m2]), cw["inside"]))
    for i, t in enumerate(v, 1):
        w("%d. %s" % (i, t))
    w("")
    xl = row(S, "condition_rebuilds", "hours as log(1 + h)")
    xr = row(S, "condition_rebuilds", "hours as their square root")
    hc_ = [x for x in S["condition_rebuilds"]["rows"] if "categories" in x["name"]]
    assert xl["verdict"] == xr["verdict"] == "refused" and all(x["verdict"] == "refused" for x in hc_)
    w("Step 2's hours taken as log(1 + h) gives %s %s and %s %s per cent, but on the same check rows its scaled "
      "deviance is up %s on the straight line's and it misses the condition profile by %s against %s, so the rows "
      "refuse it; hours as their square root (up %s) and hour categories (up %s to %s) are refused the same way." % (
          m1, two(xl["rates"][NAMES.index(m1)]), m2, two(xl["rates"][NAMES.index(m2)]), one(xl["scaled_deviance"]),
          two(S["hours_profiles"]["hours as log(1 + h)"]), two(pc["golden"]), one(xr["scaled_deviance"]),
          one(min(x["scaled_deviance"] for x in hc_)), one(max(x["scaled_deviance"] for x in hc_))))
    w("")
    fr = F["factor_readings"]
    w("Step 3 is forced by the Planning basis sheet's definitions. Weighting each month of 2027 by its weekdays "
      "gives the same eight factors (%s %s, %s %s). Counting every change for the whole year (%s %s, %s %s, %d of 8 "
      "off) or weekday trips in place of weekday service hours (%s %s, %s %s, %d of 8 off) breaks those definitions "
      "(a change holds from the first of its month; service hours are running time); both still fund %s." % (
          m1, three(fr["weekdays"][m1]), m2, three(fr["weekdays"][m2]), m1, three(fr["full_year"][m1]), m2,
          three(fr["full_year"][m2]), sum(1 for n in NAMES if fr["full_year"][n] != f3[n]), m1,
          three(fr["trips_only"][m1]), m2, three(fr["trips_only"][m2]),
          sum(1 for n in NAMES if fr["trips_only"][n] != f3[n]), listing(call)))
    dv = F["factor_near_readings_off"]
    w("Step 3's factors are exact at three decimals under the Planning basis. Growth added to the service change "
      "rather than compounded with it, or an added or withdrawn trip at its route's average running time in place of "
      "its band's, moves factors by %s to %s; that lies outside it, though both still fund %s." % (
          three(min(dv)), three(max(dv)), listing(call)))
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
    nfx = [n for n in S["network_factor_files"] if n not in call] or [m1]
    nck = S["network_factor_checked"]
    extra = [n for n in nck["files"] if n not in call]
    w("2. One network factor laid on every corridor's recorded share, with step 1 right: over every corridor and time "
      "band, the corrected boardings times the fit's share with no inspector about, summed, over the corrected "
      "boardings times the recorded share, summed (%s). It puts %s at %s per cent but %d of 8 shares inside their "
      "bands, and funds %s (%s %s against %s). The call moves with the factor's size: sized on the riders checked "
      "(%s) it funds %s (%s %s against %s); from %s to %s it funds %s. Ruled out by the check rows: the conditions "
      "lower the record by %s (%s) to %s (%s) per cent by corridor, so no single factor holds, and one factor misses "
      "the condition profile by %s against %s." % (
          three(S["network_factor"]), m2, two(S["m2_network_factor_pct"]), S["network_factor_inside"],
          listing(S["network_factor_files"]), nfx[0], one(S["network_factor_lost"][nfx[0]]), one(S["lines"][nfx[0]]),
          three(nck["factor"]), listing(nck["files"]), extra[0], one(nck["lost"][extra[0]]), one(S["lines"][extra[0]]),
          three(nck["golden_set_from"]), three(nck["golden_set_to"]), listing(call), one(rg_[lo_]), lo_, one(rg_[hi_]),
          hi_, two(pc["network_factor"]), two(pc["golden"])))
    w("")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
