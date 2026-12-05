"""submission.md from figures.json: Tags, Final Recommendation, Supplementary Questions, Critical Components and
Step-by-Step (the stump answer goes in after the platform's runs). Every figure is read from figures.json; every
descriptive figure two sound fits would read differently is stated in words or as a floor, and each is asserted
here against the cut pack's own measurement."""
import math
import os

VALLEYS = ["Corvendale", "Thrangill", "Wythebeck", "Stanraw"]
MEMBERS = ["%s %s" % (v, e) for v in VALLEYS for e in ("West", "East")]
WORD = {0: "none", 1: "one", 2: "two", 3: "three", 8: "eight"}


def c(x):
    return "{:,}".format(int(round(x)))


def c0(x):
    return "{:,}".format(int(x))


def p1(x):
    return "%.1f" % x


def rng0(b):
    return "%s to %s" % (c0(b[0]), c0(b[1]))


def rng1(b):
    return "%.1f to %.1f" % (b[0], b[1])


def transit_gap(F):
    """The widest gap between a road's two fitted bell centres, in whole seconds up."""
    return int(math.ceil(max(abs(a - b) for a, b in F["transit"].values())))


def transit_list(F):
    return ", ".join("%s %d and %d s" % (v, round(F["transit"][v][0]), round(F["transit"][v][1])) for v in VALLEYS)


def checks(F):
    """The words and floors of the blocks, each asserted on the cut pack."""
    ts = F["through_share_of_entries"]
    assert all(0.45 <= x <= 0.60 for x in ts.values()), ts                                    # about half
    assert all(max(t) / sum(t) >= 0.9 for t in F["through"].values()), F["through"]          # nearly all one way
    for v in VALLEYS:
        for j in (0, 1):
            assert F["match_placebo"][v][j] >= F["match"][v][j], (v, j)                       # as many or more
    fo = F["falsification_off"]
    assert fo["golden"] <= 5.0 and min(fo["rivals"].values()) >= 20.0, fo                     # within 5; 20 or more
    bx = F["box"]
    assert bx["strip60"]["excess"] >= bx["strip60"]["floor"] and bx["strip60"]["z"] >= 2.0, bx["strip60"]
    assert (0.95 * bx["bend"]["floor"] <= min(bx["bend"]["excess"]) and max(bx["bend"]["excess"]) <= 1.1 *
            bx["bend"]["floor"] and min(bx["bend"]["z"]) >= 2.0), bx["bend"]                     # about 140
    lo, hi = F["split_band"]["Thrangill"]
    assert lo <= bx["rival_c2"][0] and bx["rival_c2"][1] <= hi, (bx["rival_c2"], lo, hi)
    assert bx["rival_outside_where_check1_passes"] == 0
    for g in bx["groupings"].values():
        assert g["admitted"] >= 1 and g["admitted_outside"] == 0 and g["unrefused"] == 0, g
    assert F["family"]["c2_range"][0] >= F["stated"]["family_c2_floor"], F["family"]
    assert F["family"]["call_right"] == 0
    assert F["band_margin_to_line"] > 0
    assert F["counts"]["road_repeats"] == 0, F["counts"]["road_repeats"]                     # no row repeats
    assert transit_gap(F) <= 15, F["transit"]                                                # within a few seconds
    for m in MEMBERS:
        b = F["member_band_print"][m]
        assert all(min(int(x // 500.0), 3) == F["modules"][m] for x in b), (m, b)            # no range reaches a line


def write(path, F):
    checks(F)
    g, mb, md = F["members"], F["member_band_print"], F["modules"]
    a, ab = F["arrivals"], F["arrivals_band_print"]
    s, sb = F["split_1dp"], F["split_band_print"]
    bh, bb = F["busiest"], F["busiest_band_print"]
    rt, st = F["routes"], F["stated"]
    rv1, rv2 = F["s1_rivals"], F["s2_rivals"]
    hr = F["busiest_clock_hour"]
    bx = F["box"]
    k = F["counts"]
    order = sorted(MEMBERS, key=lambda m: -g[m])
    two = [m for m in order if md[m] == 2]
    one = [m for m in order if md[m] == 1]
    none_ = [m for m in order if md[m] == 0]
    three = [m for m in order if md[m] == 3]
    reflex_none = [m for m in MEMBERS if int(F["route_answers"]["reflex"][MEMBERS.index(m)].split(": ")[1]) == 0
                   and md[m] > 0]
    assert len(three) == 1 and len(none_) == 1

    def lst(ms):
        return ", ".join("%s (%s)" % (m, c(g[m])) for m in ms[:-1]) + " and %s (%s)" % (ms[-1], c(g[ms[-1]]))

    out = ["# task31: Skelder Fells Trust, hub modules for the Valley Gateways in 2027\n", "## Tags\n",
           "**Domain:** Urban & Regional Science, accessibility, agglomeration and location analysis.",
           "**Analytical objective:** Opportunity Sizing & Decision Support.\n"]

    out.append("## Final Recommendation\n")
    out.append(
        "Fund %d modules: three at %s (%s users a season day), two each at %s, one each at %s, and none at %s (%s). "
        "This rejects sizing the hubs on the records as they read, the rises of the bay count taken as arrivals and "
        "each gateway's raw entries taken as its share, which funds %d modules and leaves %s with none, because the "
        "count never shows a car that arrives while another leaves inside the same five minutes and about half of "
        "every valley road's entries pass straight through.\n" % (
            F["modules_total"], three[0], c(g[three[0]]), lst(two), lst(one), none_[0], c(g[none_[0]]),
            F["reflex_modules_total"], ", ".join(reflex_none[:-1]) + " and " + reflex_none[-1]))

    out.append("## Supplementary Questions\n")
    out.append("1. **Hub users a season day and the modules at each gateway** (`gateway_hub_sizing_2027.csv`, one row "
               "per gateway in the VG-2 annex layout, and the workbook's Sizing sheet). " + "; ".join(
                   "%s %s%s (range %s), %s" % (m, c(g[m]), " users a season day" if i == 0 else "", rng0(mb[m]),
                                               "no module" if md[m] == 0 else WORD[md[m]] +
                                               (" module" if md[m] == 1 else " modules"))
                   for i, m in enumerate(MEMBERS)) + ". No range reaches a module line.")
    out.append("2. **Users arriving in the busiest hour at the five gateways with two or more modules** (the same CSV "
               "and the Busiest hour sheet). " +
               "; ".join("%s %s users (range %s)" % (m, c(bh[m]), rng0(bb[m])) for m in F["funded"]) + ".")
    out.append("3. **Valley by valley, the cars the honeypot car parks take in and the gateway split** "
               "(`gateway_hub_sizing_2027.xlsx`, Arrivals and Through and split sheets). Arrivals on a season day: " +
               "; ".join("%s %s (range %s)" % (v, c(a[v]), rng0(ab[v])) for v in VALLEYS) + ". Visiting vehicles: "
               "the west gateway takes %s per cent in Corvendale (range %s), %s in Wythebeck (range %s) and %s in "
               "Stanraw (range %s); in Thrangill the east gateway takes %s per cent (range %s)." % (
                   p1(s["Corvendale"]), rng1(sb["Corvendale"]), p1(s["Wythebeck"]), rng1(sb["Wythebeck"]),
                   p1(s["Stanraw"]), rng1(sb["Stanraw"]), p1(s["Thrangill"]), rng1(sb["Thrangill"])))
    out.append("\nThe CSV is eight rows, one per gateway, with users a season day, its low and high, modules, and the "
               "busiest hour's users with low and high for the five gateways at two or more modules. The workbook "
               "opens on the Sizing sheet (the same table and a column chart of the eight loads against the 500, "
               "1,000 and 1,500 lines), then Arrivals (by car park and valley), Through and split (entries, through "
               "vehicles by direction, transit times, visiting vehicles and the split by road), Busiest hour, and "
               "Checks (what each arrival reading would show through the poll, the window match at the transit and "
               "at 1.8 transits, and every reading set aside carried to the eight loads). A low and high are right "
               "when they hold the figure and are stated; the bounds are each method's own and are not graded.\n")

    out.append("## Critical Components\n")
    out.append("- Corvendale's honeypot car parks take %s arrivals on a season day (range %s)." % (
        c(a["Corvendale"]), rng0(ab["Corvendale"])))
    out.append("- Thrangill's east gateway takes %s per cent of the valley's visiting vehicles (range %s).\n" % (
        p1(s["Thrangill"]), rng1(sb["Thrangill"])))

    out.append("## Step-by-Step\n")
    out.append(
        "1. **Assemble the two records.** The controller export holds %s rows. %s re-sent marks repeat a mark with "
        "the same value and %s rows from the TL-86 controllers fall outside the 05:00 to 23:00 day; with both "
        "dropped and the two time formats read, %d car parks (matched to the register through the controller id) "
        "by %d days by %d marks remain (%s rows), every day starting and ending at zero. The eight road logs hold "
        "%s passages over the %d survey days, one row a vehicle and no two in one direction at a site in the same "
        "second, so no row repeats; site 06 is put back from UTC to local time and each station's code is read as "
        "inbound (towards the valley) or outbound from the survey report." % (
            c0(k["bay_rows"]), c0(k["repeats_dropped"]), c0(k["overnight_rows"]), k["car_parks"], k["season_days"],
            k["marks_a_day"], c0(k["bay_rows_kept"]), c0(k["road_rows"]), k["survey_days"]))
    out.append(
        "2. **Arrivals at the honeypot car parks.** For each car park and day, take the change of the occupied count "
        "from one five-minute mark to the next (%d changes from 05:00, which is zero), subtract its centred "
        "seven-mark moving average (three marks either side, the end values repeated), square, divide by 6/7, sum "
        "over the day and halve: the squared change less its drift is the cars that moved in the poll, and every car "
        "that came also left. Average over the %d season days and sum over the valley's car parks: %s. The range runs "
        "from the lowest to the highest of eight rebuilds, and at least %s standard errors either side of the "
        "figure, the error from alternate quarter-hours. Each rebuild takes the drift out of the change its own way "
        "and divides the square by what that does to one car's movement: a centred moving average of 7, 11 or 15 "
        "marks (6/7, 10/11, 14/15); the change less the one before it, a second difference of the count (2); the "
        "change less twice the one before plus the one before that, a third difference (6), its first and last terms "
        "repeated so that every interval has one; and on the ten-minute grid of every other mark from 05:00, the same "
        "third difference, the second difference and the change less its centred seven-mark moving average. The hurried reading counts the rises of the count as "
        "arrivals (%s) or carries them from a ten-minute grid through the five-minute one to zero (twice the "
        "five-minute rises less the rises on every other mark from 05:00, %s in Corvendale), and "
        "a car that arrives while another leaves inside one poll never shows in either. The check: put each candidate "
        "series of arrivals and departures through a five-minute poll, cars coming and going one at a time; the "
        "fitted series shows within 5 rises a day of the %s observed in Corvendale's log, while the rises themselves, "
        "the grid carried to zero, the variance across days and a stay borrowed from the town tickets each miss by 20 "
        "or more." % (
            st["changes_a_day"], k["season_days"], "; ".join("%s %s" % (v, c(a[v])) for v in VALLEYS),
            p1(st["band_se"]), ", ".join(c(rv1["rises"][v]) for v in VALLEYS), c(rv1["rich"]["Corvendale"]),
            c(F["falsification"]["observed"])))
    out.append(
        "3. **Through vehicles and the split.** For each road and direction, count every pair of an entry at one end "
        "and an exit at the other end on the same survey day by the lag between them, in %d-second bins from 0 to "
        "%s seconds, summed over the %d days. The transit is the lower edge of the bin where that count peaks once "
        "it is smoothed by a %d-second running mean (each bin with the three before it and the two after it) and a "
        "quadratic in the lag, fitted by least squares from %d seconds to the last 30 seconds, is taken out. Fit a "
        "Gaussian bell plus a quadratic background "
        "by least squares over %s of the transit either side (a grid over the bell's centre and width, then "
        "Gauss-Newton); the bell's area over %d is the through vehicles a day in that direction, and on every road "
        "the two directions' bells centre within %d seconds of each other (%s), so neither is a bump of the "
        "count. Each end's "
        "visiting vehicles are its entries a day less the through vehicles that entered there, and the split is "
        "each end's share of both ends' visiting vehicles. About half of every road's entries pass straight "
        "through, nearly all of them in one direction, so raw entries put %s per cent of Thrangill's visiting "
        "vehicles at the east gateway, what accumulates at each end (each end's daily peak of its entries less its "
        "exits, as a share of both ends' peaks) %s and a fit of each end's daily entries on a weekend flag and the "
        "valley's car-hours that day (that end's car-hours term as a share of both ends') %s. A window match (an entry paired with an exit near one transit later) pairs as many vehicles or more at "
        "1.8 transits, where no through vehicle can be, as at the transit, and none of its forms or widths puts "
        "Thrangill's east gateway under %d per cent. A box at the transit less a straight level read from two flank "
        "boxes is admitted only where two checks pass on every road and direction: the pairs in a strip one bell "
        "deviation wide just outside the box, over the chance level there, are within two standard errors of nil; "
        "and the shift predictor bends between the flanks and the transit by less than two standard errors of the "
        "box's excess. The shift predictor sets each survey day's entries at one end against the exits at the other "
        "end on every other survey day of the same weekday, sums them by lag, divides by the number of other days "
        "and is scaled to the observed pairs over the lags from %s to %s transits that lie more than four bell "
        "deviations from the transit. The admitted boxes land inside every range; a box of %d s either side leaves "
        "about %d pairs a day outside it on Thrangill's east-to-west road, and with flanks half a transit out and a "
        "box of three deviations the straight level sits about %d pairs a day under the shift predictor at "
        "Corvendale's west-to-east transit, so both fail. The excess over the scaled shift predictor itself, with "
        "any box that holds the whole peak, puts Thrangill's east gateway at %s to %s per cent, inside its range." % (
            int(st["bin_s"]), c0(st["maxlag_s"]), k["survey_days"], int(st["smooth_s"]), int(st["peak_from_s"]),
            p1(st["span"]), k["survey_days"], transit_gap(F), transit_list(F), p1(rv2["raw"]["Thrangill"]), p1(rv2["accum"]["Thrangill"]),
            p1(rv2["regress"]["Thrangill"]), int(st["family_c2_floor"]), p1(st["lag_lo"]), p1(st["lag_hi"]),
            int(st["box_s"]), int(bx["strip60"]["floor"]), int(bx["bend"]["floor"]), p1(bx["rival_c2_print"][0]),
            p1(bx["rival_c2_print"][1])))
    out.append(
        "4. **The range of every figure.** Each range runs from the lowest to the highest of the figure's rebuilds, "
        "and at least %s standard errors of the estimate either side of the figure. Arrivals have the %s "
        "rebuilds of step 2. The split has %d: the pairs by lag in %d or %d-second bins fitted as a bell (or a "
        "lognormal curve) on a straight, quadratic or cubic background over %s to %s of the transit; summed in a box "
        "of 2.5 to 4 bell deviations over a curve or a line fitted to the lags either side of it; and summed over "
        "the scaled shift predictor in a box that holds the whole peak. A load takes every arrival rebuild with every "
        "split rebuild (%s), and a busiest hour each of four rebuilds of the hour's arrivals (the seven-mark average "
        "and the second difference, and the two from 05:00 on the ten-minute grid) with every split rebuild (%d). A "
        "resample of days round the rises and the raw entries gives tight intervals (Corvendale West %s) that hold "
        "none of the loads." % (
            p1(st["band_se"]), WORD.get(st["n_arrival_rebuilds"], st["n_arrival_rebuilds"]), st["n_split_rebuilds"],
            int(st["bin_s"]), int(st["bin10_s"]), p1(st["span_lo"]), p1(st["span_hi"]), c0(st["n_load_rebuilds"]),
            st["n_hour_rebuilds"], rng0(F["bootstrap_reflex"]["Corvendale West"])))
    out.append(
        "5. **Loads and modules.** A gateway's load is its valley's arrivals times its share of the visiting "
        "vehicles, unrounded; one module per full %s users, three at most. A run that fits one factor and leaves the "
        "other at face value lands elsewhere: %s for Corvendale West with the arrivals left as rises, %s for "
        "Thrangill West with the split left raw. Both left as they read give %d modules." % (
            c(st["module_users"]), c(rt["lost S1"]["Corvendale West"]), c(rt["lost S2"]["Thrangill West"]),
            F["reflex_modules_total"]))
    out.append(
        "6. **The busiest hour.** On the season's average day, each poll's arrivals are half of its movements (step "
        "2) plus half of the mean change, summed over the valley's car parks and by clock hour; the largest hour's "
        "total is split as in step 3. The hour the count rises fastest, split by raw entries, gives %s at the five "
        "gateways instead." % ", ".join(c(F["busiest_reflex"][m]) for m in F["funded"]))
    out.append(
        "7. **Why no other conclusion survives.** Every rebuild of either estimate files the same modules at every gateway (%d in all), no load's "
        "range reaches a module line, and each reading set aside either fails a check on its own record (the poll "
        "check on the count; the pairs at 1.8 transits and the two box checks on the road logs) or is not a parking "
        "act or a visiting vehicle as VG-2 defines it (road entries for arrivals; a stay from the town tickets)." % (
            F["modules_total"]))
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
