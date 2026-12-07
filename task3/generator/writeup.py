"""submission.md: the Tags and the four answer blocks, every figure from figures.json (F), nothing typed."""
import re
import os

import core

NAMES = core.NAMES


def k(x):
    return "{:,}".format(int(round(x)))


def one(x):
    return "%.1f" % x


def two(x):
    return "%.2f" % x


def listing(names, conj="and"):
    return ", ".join(names[:-1]) + " %s " % conj + names[-1] if len(names) > 1 else names[0]


def band_text(b, line, g):
    """A lost-revenue band as the blocks state it: a band that stops at the corridor's line says so."""
    if g < line and abs(b[1] - line) < 0.05:
        return "%s to under %s" % (one(b[0]), one(b[1]))
    assert abs(b[0] - line) >= 0.05 or g < line, (b, line)
    return "%s to %s" % (one(b[0]), one(b[1]))


def num_word(n):
    return {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine",
            10: "ten"}.get(n, "%d" % n)


def fam_order(tb):
    """A table's families in the order their first row appears, each with core.py's definition."""
    seen = []
    for x in tb["rows"]:
        if x["family"] and x["family"] not in seen:
            seen.append(x["family"])
    return [(f, tb["families"][f]) for f in seen]


class _Labels(dict):
    def __init__(self, prefix):
        super().__init__()
        self.prefix = prefix

    def __missing__(self, f):
        self[f] = "%s%d" % (self.prefix, len(self) + 1)
        return self[f]


FAM_K = _Labels("K")
FAM_E = _Labels("E")


def row_defn(x, labels):
    """A rebuild's definition cell: its family's label and parameter, or the base's or its own one-line definition."""
    if x["family"]:
        return "%s, %s" % (labels[x["family"]], x["param"])
    if x["name"] == "base":
        return "as stated above"
    return x["defn"]


def refused_sets(cb, call):
    """The set the refused counter rebuilds file (each rebuild's boardings, the golden rate), and any exception."""
    ex = [x for x in cb["rows"] if not x["admitted"] and x["files"] != call]
    assert all(x["files"] == call for x in cb["rows"] if not x["admitted"] and x not in ex)
    return "the golden's set" + ("" if not ex else ", but for " + "; ".join("%s, which files %s" % (x["name"], listing(x["files"])) for x in ex))


def test_short(x):
    """A share rebuild's deciding figures in short."""
    if x["whole"] and x["own"]:
        return "its own %d terms %s, p %s; %s" % (x["own"][0], one(x["own"][1]), "%.2g" % x["own"][2], x["tests"])
    return x["tests"]


# a p printed by '%.2g' below 0.0001 comes out in scientific notation; it is printed 'under 0.0001' (display only)
SCI = re.compile(r"(?<![\w.])\d(?:\.\d+)?e-\d+")
BUSY = 5            # core.sides 'crowd_flat': c["x"] > 5.0, the base fit's load (core.loads, per="rdbt")
ALL4 = "the dress, stop order, dress by stop order and hours effects"
Q8_ROWS = ("knots 0.5,1,2,4,7,11,16,24", "quartic above 0")
SCALINGS = ("rows unscaled", "rows scaled by one over passages", "rows scaled by one over trips", "rows scaled by one over root trips")
NAMED_K = ("load twice each side's own", "log above 3", "log above 5", "log of one plus the load above 3",
           "log of one plus the load above 5", "knots 0.5,1,2,4,7,11,16,24", "quartic above 0")
NEAR_OWN = ("dress effect by corridor, hours effect by corridor in the peak", "hours effect by corridor in the peak")


def strip(d):
    """A rebuild's or a family's one-line definition without its lead-in."""
    return d[len("the base fit with: "):] if d.startswith("the base fit with: ") else d


def x_defn(x):
    return strip(x["defn"])


def cap(t):
    return t[:1].upper() + t[1:]


def grouped(ones, defn):
    """One-off rebuilds as clauses; one that extends another's definition reads as 'with' the extra."""
    out, done = [], set()
    for x in ones:
        if x["name"] in done:
            continue
        d = defn(x)
        kids = [y for y in ones if y is not x and y["name"] not in done and defn(y)[:len(d) + 2] in (d + ", ", d + "; ")]
        m = re.match(r"(.* at )\S+$", d)
        sibs = [y for y in ones if m and y is not x and y["name"] not in done and y not in kids
                and re.match(r"(.* at )\S+$", defn(y)) and defn(y).startswith(m.group(1))]
        done.add(x["name"])
        done.update(y["name"] for y in kids + sibs)
        out.append((x, d, [(y, defn(y)[len(d) + 2:]) for y in kids]))
        out[-1][2].extend((y, "at " + defn(y)[len(m.group(1)):]) for y in sibs)
    return out


NEAR4 = {"dress effect by corridor, hours effect by corridor, peak and off-peak": None,
         "hours effect by corridor, peak and off-peak": None,
         "dress effect by corridor, hours effect by corridor and time band": None,
         "hours effect by corridor and time band": None}


def near4_text(rows):
    """The four next-nearest refused share rebuilds, named in one phrase."""
    if {x["name"] for x in rows} == set(NEAR4):
        return ("the hours effect by corridor and by peak or off-peak, or by corridor and time band, each alone and "
                "with the dress effect by corridor")
    return "; ".join(x["name"] for x in rows)


def rng(v, f):
    lo, hi = min(v), max(v)
    return f(lo) if f(lo) == f(hi) else "%s to %s" % (f(lo), f(hi))


def write(path, F):
    S = F["steps"]
    c = F["corridors"]
    call, rej = F["call"], F["rejected"]
    L = S["lines"]
    lost = F["lost_2027"]
    out = []
    w = out.append
    w("# task3: Harrowmere Regional Transit Commission, where fare inspection pays for itself in 2027")
    w("")
    w("## Tags")
    w("")
    w("**Domain:** Other, Urban & Regional Science (Municipal service-demand & resource allocation).")
    w("**Analytical objective:** Opportunity Sizing & Decision Support.")
    w("")
    w("## Final Recommendation")
    w("")
    w("Fund the fare inspection program in 2027 on %s, where 60 per cent of the fare revenue lost to riders without a "
      "valid fare covers the corridor's cost (%s CAD thousand lost); do not fund %s. This rejects funding Ashby and "
      "Brook alone, which is what the counter record and the check log give when read as they stand (Garrow %s and "
      "Holt %s against lines of %s and %s), because the counters miss boardings at busy doors and the check log "
      "records fewer riders without a fare while officers are visibly at work." % (
          listing(call), ", ".join(one(lost[n]) for n in call), listing(rej), one(S["reflex"]["Garrow"]),
          one(S["reflex"]["Holt"]), one(L["Garrow"]), one(L["Holt"])))
    w("")
    w("## Supplementary Questions")
    w("")
    w("### corridor_lost_fares_2027.csv")
    w("")
    w("One row per corridor in alphabetical order: its routes, boardings carried in 2026 (thousand), the share of its "
      "riders who travel without a valid fare when they see no inspector about (per cent), the fare revenue (CAD "
      "thousand) it will lose in 2027, its line under the funding rule (CAD thousand) and whether it clears it.")
    w("")
    w("1. The fare revenue each corridor will lose in 2027 to riders who travel without a valid fare when they see no "
      "inspector about, in CAD thousand, and whether it clears the corridor's line:")
    for i, n in enumerate(sorted(NAMES, key=lambda n: -lost[n])):
        w("   %s. %s: %s (band %s), %s." % ("abcdefgh"[i], n, one(lost[n]), band_text(F["lost_2027_bands"][n], L[n], lost[n]),
                                         "clears its line" if c[n]["clears"] == "yes" else "short of its line"))
    w("")
    w("### inspection_program_2027.xlsx")
    w("")
    w("First sheet: the call, then each corridor's boardings, share without a valid fare, lost revenue with its band, "
      "recoverable revenue, cost and line, with a chart of lost revenue against the line; then one sheet per stage by "
      "corridor and time band (boardings recorded and restored with the fitted miss by sensor type; the share recorded "
      "and with no inspector seen with the fitted recording conditions; 2027 boardings, unpaid boardings and lost "
      "revenue), a sheet of every other reading with the set it funds and the records' own checks, and a sheet of "
      "every rebuild of the two fits with its definition, test, verdict and why.")
    w("")
    w("## Critical Components")
    w("")
    hb = F["holt_boardings_2026_band"]
    gb = F["garrow_no_fare_pct_band"]
    w("1. Holt carried **%s thousand boardings** in 2026 (band **%s to %s thousand**)." % (
        k(F["holt_boardings_2026"]), k(hb[0]), k(hb[1])))
    w("2. **%s per cent** of Garrow's riders travel without a valid fare when they see no inspector about (band **%s "
      "to %s per cent**)." % (two(F["garrow_no_fare_pct"]), two(gb[0]), two(gb[1])))
    w("")
    w("## Step-by-Step")
    w("")
    w("1. Conformed the records. `apc_stop_counts_2026.csv` holds %s stop rows; %s are runs out of service "
      "(`in_service` N, zero passages, not revenue service under PCS-2 section 1.2) and %s are a second upload of a "
      "month's summaries for one route and band (a second `load_id` on the same key), which leaves %s stop rows; with "
      "the renumbered routes' May rows (old and new numbers) merged by stop, %s stop rows remain in %s trip groups by "
      "route, direction, time band, sensor type and month. Routes were mapped through "
      "`route_register.csv` (%s routes renumbered at the 3 May 2026 service change, both numbers posted in May), stops "
      "through `stop_register.csv`, sensor types read in either case and doors per type from "
      "`fleet_sensor_register.csv`. `inspection_checks_2024_2026.csv` holds %s checks in %s sweeps; %s check rows in %s "
      "sweeps were keyed from paper (stop order as B or B+n, whole minutes); %s riders checked, %s without a valid fare "
      "(%s per cent across the network as recorded)." % (
          k(S["counter_rows"]), k(S["out_of_service_rows"]), k(S["reposted_rows"]), k(S["stop_rows_two_removals"]), k(S["stop_rows_kept"]),
          k(S["cells"]), S["renumbered_routes"], k(S["check_rows"]), k(S["sweeps"]), k(S["paper_rows"]),
          k(S["paper_sweeps"]),
          k(S["riders_checked"]), k(S["no_valid_fare"]), two(S["recorded_rate_network_pct"])))
    w("2. The records read as they stand: Holt's counters record %s thousand boardings in 2026 and Garrow's checks "
      "record %s per cent of riders without a valid fare. Recorded boardings times the share recorded by corridor and "
      "band, carried to 2027, give Ashby %s, Brook %s, Garrow %s and Holt %s CAD thousand, so only Ashby and Brook "
      "clear their lines. That is the reading this analysis rejects." % (
          k(S["holt_recorded"]), two(S["garrow_recorded_pct"]), one(S["reflex"]["Ashby"]), one(S["reflex"]["Brook"]),
          one(S["reflex"]["Garrow"]), one(S["reflex"]["Holt"])))
    cc = S["counter_check"]
    xr = S["xtype_ref"]
    assert xr["holt_with_ref"] == 0 and S["holt_types_to_newest"] == S["holt_to_mean"]
    cr, cv, cb = S["counter_record"], S["curve"], S["counter_rebuilds"]
    ty = cr["out_under_in_by_type_pct"]
    ad = lambda h: ", ".join("%.3f" % x for x in cc[h]["a_over_d"])
    miss = lambda key: "; ".join("type %s %s" % (t, ", ".join(one(x) for x in cv[key][t])) for t in "ABCD")
    w("3. Boardings carried in 2026. Passages out fall below passages in on %s per cent of the %s trip groups, and for "
      "every sensor type only in aggregate, by %s per cent of passages in on type A, %s on B, %s on C and %s on D. Two "
      "checks the counter rows make of themselves read any way of restoring them. The closing gap: over the trip groups, "
      "the sum of the absolute difference between passages in and passages out after the corrections and before the "
      "two sides are set equal, per 100 corrected passages (in plus out). The type disagreement: for each older sensor "
      "type (A, B, C) and each time band, over the route, direction and month groups in which both that type and type "
      "D ran, the type's restored boardings per trip summed over type D's; the largest distance of the twelve ratios "
      "from 1, per 100. As recorded they read %s and %s, type A at %s of type D by band (AM peak, midday, PM peak, "
      "evening). Scaling each trip group to the mean of its two sides closes every trip but files Holt at %s thousand "
      "(%s and %s; type A %s of D); the larger side files %s (%s and %s; %s); %s files %s (%s and %s; type A %s of D, "
      "since a flat factor leaves the recorded ratios as they are); a flat tenth on busy doors (both sides raised a "
      "tenth at stops whose load (the counter fit's, below) is above %s passages per door, then each "
      "trip group set to the mean of its sides) %s (%s and %s); sensor types scaled to type D (each type's passages per "
      "trip scaled stop by stop to type D's on the same route, direction and band where type D ran %s trips or more "
      "there, then the mean) %s (%s and %s), the mean-of-sides figure, since none of Holt's %s route, direction and "
      "band groups has such a reference (type D ran %s trips at most in any)." % (
          one(cr["out_below_in_pct"]), k(cr["trip_groups"]), one(ty["A"]), one(ty["B"]), one(ty["C"]), one(ty["D"]),
          two(cc["raw"]["closing_gap"]), one(cc["raw"]["type_disagreement"]), ad("raw"), k(S["holt_to_mean"]),
          two(cc["to_mean"]["closing_gap"]), one(cc["to_mean"]["type_disagreement"]), ad("to_mean"),
          k(S["holt_larger_side"]), two(cc["to_max"]["closing_gap"]), one(cc["to_max"]["type_disagreement"]), ad("to_max"),
          cc["vendor"]["label"], k(S["holt_vendor"]),
          two(cc["vendor"]["closing_gap"]), one(cc["vendor"]["type_disagreement"]), ad("vendor"),
          BUSY, k(S["holt_busy_tenth"]), two(cc["crowd_flat"]["closing_gap"]), one(cc["crowd_flat"]["type_disagreement"]),
          xr["min_trips"], k(S["holt_types_to_newest"]), two(cc["xtype_bal"]["closing_gap"]),
          one(cc["xtype_bal"]["type_disagreement"]), num_word(xr["holt_groups"]) if xr["holt_groups"] <= 10 else xr["holt_groups"],
          xr["holt_d_trips_max"]))
    w("   The counter fit: %s. That is %s year groups and %s coefficients; boardings are the closed way in, summed by "
      "corridor and band. The fitted miss, per cent of true passages at loads of %s per door, way in: %s; way out: %s. "
      "The closing gap falls to %s and the type disagreement to %s (type A %s of D); %s to %s per cent of each "
      "corridor's boardings are restored, and Holt carried **%s thousand** (recorded %s)." % (
          cb["base_defn"], k(cr["load_groups"]), cv["coefficients"], listing(["%g" % x for x in cv["loads"]]),
          miss("miss_in_pct"), miss("miss_out_pct"), two(cc["golden"]["closing_gap"]),
          one(cc["golden"]["type_disagreement"]), ad("golden"), one(S["miss_range_pct"][0]), one(S["miss_range_pct"][1]),
          k(F["holt_boardings_2026"]), k(S["holt_recorded"])))
    qrows = [x for x in cb["rows"] if x["missed_at_one_pct"] > cb["quiet_max"]]
    q8 = [x for x in qrows if x["name"] in Q8_ROWS]
    w("   Every rebuild of the fit meets one test, the same three limits for all: a closing gap within %s times the "
      "base fit's, a type disagreement of %s at most, and no fitted curve more than %s per cent of true passages off "
      "zero at one passage per door (PCS-2 annex A's single-file test). That last statistic: for each of the fitted "
      "curves (sensor type A to D, way in then way out), c / (1 + c) at a load of 1, per cent of true passages, the sign "
      "kept (negative is an over-count; with the miss as a share of true passages it is c itself), then the largest "
      "absolute value. %s; %s." % (
          two(cb["gap_max"]), one(cb["dev_max"]), one(cb["quiet_max"]),
          cap("; ".join("%s reads %s, so %s (%s with the absolute value of c taken %s)" % (
              x["name"], ", ".join(two(v) for v in x["quiet8"]), two(x["missed_at_one_pct"]), two(x["quiet_abs_first"]),
              "before the ratio" if i == 0 else "first") for i, x in enumerate(q8))),
          ", ".join("%s %s" % (x["name"], two(x["missed_at_one_pct"])) for x in qrows if x not in q8)))
    adm = [x for x in cb["rows"][1:] if x["admitted"]]
    rw3 = {x["name"]: x for x in cb["rows"]}
    sc = [rw3[n] for n in SCALINGS]
    own = rw3["load each side's own"]
    lean_a = [x for x in adm if x["family"] == "lean"]
    w("   %s of %s rebuilds pass (the largest closing gap ratio among them %s, the largest type disagreement %s): the base "
      "and %s others, namely %s other knot sets, the curves leaned together from %s to %s, "
      "month groups, the month's load, the load over all sensor types, each half year, a light ridge (%s on every "
      "coefficient: %s times the identity appended to the scaled rows, with zero targets), the miss as a "
      "share, no closing and the larger corrected side; across them Holt runs %s to %s thousand. Among them the load "
      "each side's own (%s; %s; Holt %s) and the four other row scalings (%s; Holt %s to %s thousand)." % (
          cb["admitted"], cb["tried"], two(cb["max_admitted_ratio"]), one(cb["max_admitted_dev"]),
          cb["admitted_besides_base"], num_word(sum(1 for x in adm if x["family"] == "knots")),
          lean_a[0]["param"].split(" = ")[1], lean_a[-1]["param"].split(" = ")[1], S["ridge"], S["ridge"],
          k(cb["holt_admitted"][0]),
          k(cb["holt_admitted"][1]), two(own["gap_ratio"]), one(own["type_disagreement"]), k(own["holt_boardings"]),
          "rows unscaled or scaled by one over " + listing([x["name"].split(" over ")[1] for x in sc[1:]], "or"), k(min(x["holt_boardings"] for x in sc)), k(max(x["holt_boardings"] for x in sc))))
    ref = [x for x in cb["rows"] if not x["admitted"]]
    hb_ = F["holt_boardings_2026_band"]
    c1out = lambda x: not hb_[0] <= x["holt_boardings"] <= hb_[1]

    def cfig(x):
        out = "%s, %s" % (two(x["gap_ratio"]), one(x["type_disagreement"]))
        if x["missed_at_one_pct"] > cb["quiet_max"]:
            out += ", %s off zero" % two(x["missed_at_one_pct"])
        if c1out(x) or x["name"] in NAMED_K:
            out += "; Holt %s" % k(x["holt_boardings"])
        return out
    fams, ones = [], []
    for x in ref:
        if x["family"]:
            if x["family"] not in [f for f, _ in fams]:
                fams.append((x["family"], [y for y in ref if y["family"] == x["family"]]))
        else:
            ones.append(x)
    cls = []
    for f, rows in fams:
        d = strip(cb["families"][f])
        if len(rows) <= 5:
            cls.append("%s, at %s: %s" % (d, "; ".join(x["param"] for x in rows), "; ".join(cfig(x) for x in rows)))
        else:
            out_ = [x for x in rows if c1out(x)]
            cls.append("%s, at %s: closing gap %s to %s times, type %s to %s%s" % (
                d, "; ".join(x["param"] for x in rows), two(min(x["gap_ratio"] for x in rows)),
                two(max(x["gap_ratio"] for x in rows)), one(min(x["type_disagreement"] for x in rows)),
                one(max(x["type_disagreement"] for x in rows)),
                "" if not out_ else "; Holt outside its band at %s" % "; ".join("%s (%s)" % (x["param"], k(x["holt_boardings"])) for x in out_)))
    sk = S["side1_knots"]
    for x in ones:
        if x["name"] == "load twice each side's own":
            cls.append("load each side's own with the base's knots scaled to %s of them, three further rebuilds between "
                       "it and twice it (the knots at 0.5): %s, each on the type disagreement alone, each filing the "
                       "golden's set" % (listing(["%s" % y["scale"] for y in sk]),
                                         "; ".join("%s, %s; Holt %s" % (two(y["gap_ratio"]), one(y["type_disagreement"]),
                                                                        k(y["holt_boardings"])) for y in sk)))
        cls.append("%s: %s" % (strip(x["defn"]), cfig(x)))
    w("   The %s refused, by family, each a change to the base fit (closing gap ratio, type disagreement, then "
      "the statistic at one passage per door where it refuses, and Holt's boardings where it leaves the band or its "
      "label could be read two ways). %s. Every one files %s." % (cb["refused"], ". ".join(cap(c) for c in cls), refused_sets(cb, call)))
    pc, eb = S["condition_check"], S["condition_rebuilds"]
    rw = {x["name"]: x for x in eb["rows"]}
    w("4. The share of riders who travel without a valid fare when they see no inspector about (RP-1 section 2.3). "
      "Fewer riders are recorded without a fare under a uniformed team, at each further stop the officers ride on a "
      "vehicle and as a sweep goes on, and the three travel together and with the corridor: of %s checks, the %s by "
      "plain-clothes pairs start no earlier than %s minutes into a sweep, so no check sits at the condition the policy "
      "defines. The recorded share is riders without a valid fare over riders checked on all checks of the corridor and "
      "band (the smallest such cell holds %s riders checked, so no cell is pooled); weighted across bands by the "
      "restored 2026 boardings, Garrow's is %s per cent. The share fit: %s; %s terms on the %s check rows of 2024 to "
      "2026. Read at the conditions observed, its fitted counts equal the recorded counts in every corridor and band, "
      "so it returns the recorded %s; read at plain clothes, the first stop and hour zero for each corridor and band "
      "and weighted across bands by the restored 2026 boardings, it gives Garrow **%s per cent**. The recorded shares "
      "sit %s to %s per cent below the fitted by corridor (the fitted %s to %s per cent above the recorded)." % (
          k(S["check_rows"]), k(S["plain_rows"]), k(S["plain_earliest_min"]), k(S["smallest_cell_riders"]),
          two(S["garrow_recorded_pct"]), eb["base_defn"], eb["base_terms"], k(S["model_rows"]),
          two(S["garrow_recorded_pct"]), two(F["garrow_no_fare_pct"]), one(S["recorded_below_fitted_pct"][0]),
          one(S["recorded_below_fitted_pct"][1]), one(S["fitted_above_recorded_pct"][0]),
          one(S["fitted_above_recorded_pct"][1])))
    rd = S["readings"]
    pn = S["pins"]
    rlost = lambda key: ", ".join(one(rd[key]["lost"][n]) for n in NAMES)
    w("   The fit is read where riders see no inspector about, and two other readings of the same fit move the call: "
      "read at %s, Garrow %s per cent and lost fares Ashby to Holt %s, which funds %s only; read at %s (the earliest "
      "plain-clothes check), %s per cent and %s, which funds %s. Neither is the rate. RP-1 section 2.3 defines it where "
      "no inspection is under way on the vehicle and none has been seen on the corridor that day, section 2.2 starts a "
      "sweep when its first officers board, and the question asks for riders who see no inspector about. The rows say "
      "the same: at the boarding stop, one to under two hours into a sweep, plain-clothes checks record %s per cent "
      "with no valid fare (%s checks, %s riders a check) against %s for uniformed teams (%s checks, %s), on every "
      "corridor (%s to %s times: Ashby to Holt %s) and more at each stop ridden (stop order 0 to 4: %s), so a uniformed "
      "team is seen where it checks; the earliest plain-clothes check sits %s hours into its sweep while %s uniformed "
      "first-stop checks sit inside a sweep's first quarter hour, and the hours effect is the same in either dress "
      "(dress by hours %s off the scaled deviance on 1 term, p %s), so hour one is a limit of who was sent out when, "
      "not the start of the rate's fall." % (
          rd["read_uniformed"]["label"], two(rd["read_uniformed"]["garrow_pct"]), rlost("read_uniformed"),
          listing(rd["read_uniformed"]["files"]), rd["read_hour_one"]["label"], two(rd["read_hour_one"]["garrow_pct"]),
          rlost("read_hour_one"), listing(rd["read_hour_one"]["files"]), two(pn["plain_pct"]), k(pn["checks"][0]),
          one(pn["riders"][0]), two(pn["uniformed_pct"]), k(pn["checks"][1]), one(pn["riders"][1]),
          two(min(pn["by_corridor"])), two(max(pn["by_corridor"])), ", ".join(two(x) for x in pn["by_corridor"]),
          ", ".join(two(x) for x in pn["by_stop"]), two(pn["first_plain_h"]), k(pn["early_uniformed"]),
          one(pn["dress_by_hours_d"]), "%.2g" % pn["dress_by_hours_p"]))
    rw_v = {x["name"]: x["v"] for x in eb["rows"]}
    c2b = F["garrow_no_fare_pct_band"]
    r26, r27, r28 = rw["all four effects by corridor"], rw["all four effects by band"], rw["all four effects by corridor and time band"]
    tc = r28["thin_cell"]
    movers = [rw[n] for n in eb["movers"]]
    ov = S["refused_calder_over"]
    lg = S["logit"]
    lg0 = lg[0]
    w("   One test sorts every rebuild of the share fit: the likelihood ratio on the %s check rows at %s per cent, on "
      "the Poisson deviance scaled by the base fit's Pearson statistic over its residual degrees of freedom (%s; base "
      "deviance %s on %s terms). (i) A rebuild that gives terms up, holds the condition effects at a lean, caps hours "
      "or shortens the window is refused when the rows reject it (the rise in scaled deviance against chi-square on the "
      "terms it gives up, one at least) and admitted when they do not. (ii) A rebuild on another link is refused when "
      "the rows reject the link: the square of the fit's own linear predictor is added to it and tested on that fit's "
      "own scaled deviance (on the log link it takes %s off, p %s). (iii) A rebuild that adds terms is admitted when "
      "the rows support what it adds: all the added terms against the base and, where it frees more than one effect, "
      "each freed effect's terms given the rest; an effect is tested over the whole classification it is freed on (all "
      "corridors, all time bands, every corridor by peak and off-peak), never over one corridor or one part of the day "
      "picked out after the rows were seen. (iv) A rebuild the rows do not support is not the basis of a figure: it is "
      "banded (kept in the battery, and the bands take it) when it frees effects one way, across the network, by "
      "corridor or by time band, and refused when it splits an effect inside a corridor by part of the day. Of %s "
      "rebuilds, %s are admitted, %s banded and %s refused." % (
          k(S["model_rows"]), "%d" % round(100 * eb["p_min"]), "%.3f" % eb["scale"], "{:,.1f}".format(eb["base_deviance"]),
          eb["base_terms"], two(eb["base_link_test"][0]), "%.2g" % eb["base_link_test"][1], eb["tried"], eb["admitted"],
          eb["banded"], eb["refused"]))
    ea = [x for x in eb["rows"][1:] if x["admitted"]]
    dc = rw["dress effect by corridor"]
    rest_a = [x for x in ea if x["family"] == "lean"]
    f5 = rw["fitted on the first five hours"]
    assert [x for x in ea if x is not dc and x not in rest_a] == [f5]
    w("   Admitted (%s): the base; the dress effect by corridor (%s terms, %s off the scaled deviance, p %s; Calder %s, "
      "Garrow %s); the condition effects leaned to %s (p %s to %s; Garrow %s to %s); and the fit on the first five "
      "hours (%s; %s; Garrow %s)." % (
          eb["admitted"], dc["own"][0], one(dc["own"][1]), "%.2g" % dc["p"], one(dc["calder"]), two(dc["garrow_pct"]),
          listing([x["param"].split(" = ")[1] for x in rest_a]),
          "%.2g" % min(x["p"] for x in rest_a), "%.2g" % max(x["p"] for x in rest_a),
          two(min(x["garrow_pct"] for x in rest_a)), two(max(x["garrow_pct"] for x in rest_a)),
          x_defn(f5), f5["tests"].replace(": ", " ", 1), two(f5["garrow_pct"])))
    bd = [x for x in eb["rows"] if x["banded"]]
    groups, seen = [], set()
    for x in bd:
        key = x["family"] or ("net" if not core.FREE.search(rw_v[x["name"]]) else x["name"])
        if key not in seen:
            seen.add(key)
            groups.append((key, [y for y in bd if (y["family"] or ("net" if not core.FREE.search(rw_v[y["name"]]) else y["name"])) == key]))
    bcl = []
    for key, rows in groups:
        if key == "net":
            head = "%s that add terms across the network (%s)" % (num_word(len(rows)), "; ".join(x["name"] for x in rows))
        elif key in eb["families"]:
            ne = [len(re.split(r", | and ", x["param"])) for x in rows]
            head = "%s with %s" % (num_word(len(rows)), strip(eb["families"][key]).replace(
                "the effects named", "%s %s %s of the four effects" % (num_word(min(ne)), "or" if max(ne) - min(ne) == 1 else "to", num_word(max(ne)))))
        else:
            head = "one with %s" % x_defn(rows[0])
        whole_ = all(x["whole"] for x in rows)
        bcl.append("%s: %sp %s%s; Garrow %s, Calder %s" % (
            head, "own terms " if whole_ else "", rng([x["own"][2] for x in rows] if whole_ else [x["p"] for x in rows], lambda v: "%.2g" % v),
            "" if not whole_ else ", over all corridors p %.2g" % rows[0]["p"],
            rng([x["garrow_pct"] for x in rows], two), rng([x["calder"] for x in rows], one)))
    w4 = lambda t: w(t.replace(ALL4, "all four effects").replace(cap(ALL4), "All four effects").replace(
        "of the four effects", "of the four effects (dress, stop order, dress by stop order, hours)", 1))
    sb = rw["stop order by step"]
    w4("   Banded (%s): %s. Stop order by step is %s in the stop order effect only, the uniformed x stop order term "
       "staying on the slope (%s added terms, %s off the scaled deviance, p %s). Among them all four effects by corridor: %s (%s off the scaled deviance on %s terms, p %s, AIC "
      "worse by %s; Calder %s, Garrow %s); all four by band: %s (%s on %s, p %s; Garrow %s)." % (
          eb["banded"], "; ".join(bcl), x_defn(sb), sb["terms"], one(sb["own"][1]), "%.2g" % sb["own"][2], r26["verdict"], one(r26["own"][1]), r26["own"][0], "%.2g" % r26["own"][2],
          one(r26["aic"]), one(r26["calder"]), two(r26["garrow_pct"]), r27["verdict"], one(r27["own"][1]), r27["own"][0],
          "%.2g" % r27["own"][2], two(r27["garrow_pct"])))
    near2 = [rw[n] for n in NEAR_OWN]
    near4 = [x for x in sorted([x for x in eb["rows"] if x["verdict"] == "refused" and x["aic"] is not None],
                               key=lambda x: x["p"])[:6] if x["name"] not in NEAR_OWN]
    own_cl = {x["name"] for x in movers + near2 + near4 + [r28]}
    rf = [x for x in eb["rows"] if x["verdict"] == "refused" and "logit" not in rw_v[x["name"]] and x["name"] not in own_cl]
    rgroups, seen = [], set()
    for x in rf:
        key = x["family"] or x["name"]
        if key not in seen:
            seen.add(key)
            rgroups.append((key, [y for y in rf if (y["family"] or y["name"]) == key]))

    def efig(x):
        if x["terms"] <= 0 and x["aic"] is None:
            out = "up %s on %s term%s, p %s" % (one(x["scaled_deviance"]), max(1, -x["terms"]), "" if max(1, -x["terms"]) == 1 else "s", "%.2g" % x["p"])
        elif x["whole"]:
            out = "own %s terms p %s" % (x["own"][0], "%.2g" % x["own"][2])
        else:
            out = "%s terms, %s off, p %s" % (x["terms"], one(x["own"][1]), "%.2g" % x["p"])
        if not c2b[0] <= x["garrow_pct"] <= c2b[1]:
            out += "; Garrow %s" % two(x["garrow_pct"])
        if x["files"] != call:
            out += "; Calder %s" % one(x["calder"])
        return out
    rcl = []
    for key, rows in rgroups:
        if key in eb["families"]:
            d = strip(eb["families"][key])
            if len(rows) <= 5 and all(x["terms"] == -1 and x["aic"] is None and c2b[0] <= x["garrow_pct"] <= c2b[1]
                                      and x["files"] == call for x in rows):
                rcl.append("%s, at %s: up %s on 1 term each, p %s" % (
                    d, "; ".join(x["param"] for x in rows), ", ".join(one(x["scaled_deviance"]) for x in rows),
                    ", ".join("%.2g" % x["p"] for x in rows)))
            elif len(rows) <= 5:
                rcl.append("%s, %s %s: %s" % (d, "for" if "named" in d else "at", "; ".join(x["param"] for x in rows),
                                              "; ".join(efig(x) for x in rows)))
            else:
                rcl.append("%s, %s corridors: own %s terms p %s to %s, over every corridor by peak and off-peak p %s; "
                           "Garrow %s, Calder %s" % (
                               d, "all eight" if len(rows) == 8 else "%s other" % num_word(len(rows)), rows[0]["own"][0],
                               "%.2g" % min(x["own"][2] for x in rows), "%.2g" % max(x["own"][2] for x in rows),
                               "%.2g" % rows[0]["p"], rng([x["garrow_pct"] for x in rows], two), rng([x["calder"] for x in rows], one)))
        else:
            rcl.append(rows[0])
    ones_ = [x for x in rcl if isinstance(x, dict)]
    rcl = [x for x in rcl if not isinstance(x, dict)]
    for x, d, kids in grouped(ones_, x_defn):
        rcl.append("%s: %s%s" % (d, efig(x), "".join("; %s, %s" % (t if t.startswith("at ") else "with " + t, efig(y)) for y, t in kids)))
    w4("   Refused (%s), by family, each with its terms and test (Garrow where it leaves its band, Calder where the "
      "set moves; rows named later have their own clauses). %s. All four by corridor and time band, in "
      "effect %s separate fits: %s (%s on %s terms, since %s's %s %s plain-clothes checks all sit at stop order %s and "
      "%s of the %s terms is aliased; p %s; AIC worse by %s; its reading of Calder's four bands carries log standard "
      "errors of %s to %s against the base's %s to %s; Calder %s against %s, Garrow %s, funding %s). The %s rebuilds "
      "that file another set on the golden boardings are all refused, each an unsupported split inside a corridor's "
      "day: %s. Nearest to support among the refused: %s; the other four of the six nearest (%s) p %s to %s, Calder %s "
      "to %s. %s of the %s refused put Calder over %s on some admitted counter rebuild (%s at the most). The logit link "
      "is refused under (ii): the square of its own predictor takes %s off its scaled deviance (p %s; %s); it files "
      "Garrow at %s per cent and %s, every corridor inside its band on the golden boardings (Ashby %s and Brook %s per "
      "cent lower). Across the admitted and banded rebuilds on the golden boardings Garrow's rate runs %s to %s per "
      "cent and Calder's lost fares %s to %s (%s per cent up, %s), %s at the most across the battery." % (
          eb["refused"], ". ".join(cap(c) for c in rcl), core.R * core.B, r28["verdict"], one(r28["own"][1]), r28["own"][0], tc["corridor"],
          num_word(tc["plain_checks"]), tc["band"].lower(), tc["stop_orders"][0] if len(tc["stop_orders"]) == 1 else "?",
          num_word(tc["nominal_terms"] - r28["own"][0]), tc["nominal_terms"], "%.2g" % r28["own"][2], one(r28["aic"]),
          two(r28["calder_se"][0]), two(r28["calder_se"][1]), two(eb["base_calder_se"][0]), two(eb["base_calder_se"][1]),
          one(r28["calder"]), one(L["Calder"]), two(r28["garrow_pct"]), listing(r28["files"]), num_word(len(movers)),
          "; ".join("%s (above)" % x["name"] if x is r28 else "%s (%s; Calder %s)" % (x["name"], test_short(x), one(x["calder"])) for x in movers),
          "; ".join("%s (its own %s terms p %s; the hours terms over the whole classification p %s; Calder %s)" % (
              x["name"], x["own"][0], "%.2g" % x["own"][2], "%.2g" % x["p"], one(x["calder"])) for x in near2),
          near4_text(near4), "%.2g" % min(x["p"] for x in near4), "%.2g" % max(x["p"] for x in near4),
          one(min(x["calder"] for x in near4)), one(max(x["calder"] for x in near4)),
          ov["count"], ov["of"], one(L["Calder"]), one(ov["rows"][0]["calder"]), one(lg0["d"]), "%.2g" % lg0["p"],
          "; ".join("%s with %s, p %s" % (one(x["d"]), x["name"].split(", ", 1)[1], "%.2g" % x["p"]) for x in lg[1:]),
          two(lg0["garrow_pct"]), "the same set" if lg0["files"] == call else listing(lg0["files"]),
          one(-lg0["off_pct"]["Ashby"]), one(-lg0["off_pct"]["Brook"]), two(eb["garrow_ab_min"]), two(eb["garrow_ab_max"]),
          one(eb["calder_ab_min"]), one(eb["calder_ab_max"]), one(eb["calder_ab_move_pct"]), eb["calder_ab_max_name"],
          one(S["calder_battery_max"])))
    w("   The shortcuts fail the check log's own check, the condition profile: the sum of the absolute difference "
      "between recorded and fitted riders without a valid fare over the 32 cells of team dress by stop order (0, 1, "
      "2, 3 or more) by hours into the sweep (under 1, 1 to under 2, 2 to under 4, 4 or more), per 100 recorded. The "
      "joint fit leaves %s and the recorded share %s. Each corridor's own cleanest checks (plain clothes, the first "
      "stop, under two hours) give Garrow %s and leave %s; their network factor laid on every corridor leaves %s. "
      "First-stop checks only give %s and leave %s; plain clothes only %s and %s; one condition at a time leaves %s "
      "(stop order), %s (dress) and %s (hours). The fit's network-wide factor, restored boardings times the fitted "
      "share over restored boardings times the recorded share summed over corridors and bands (%s), laid flat on each "
      "corridor's recorded share reads Garrow at %s but files Calder at %s over its line of %s and Holt at %s under "
      "its %s, and leaves %s." % (
          two(pc["golden"]), two(pc["recorded"]), two(S["garrow_cleanest_cell_pct"]), two(pc["own_cleanest_cell"]),
          two(pc["cleanest_cell_factor"]), two(S["garrow_first_stop_pct"]), two(pc["first_stop"]),
          two(S["garrow_plain_only_pct"]), two(pc["plain_only"]), two(pc["stop_order_only"]), two(pc["dress_only"]),
          two(pc["hours_only"]), "%.3f" % S["network_factor"], two(S["garrow_network_factor_pct"]),
          one(S["network_factor_lost"]["Calder"]), one(L["Calder"]), one(S["network_factor_lost"]["Holt"]), one(L["Holt"]),
          two(pc["network_factor"])))
    w("5. Lost revenue in 2027 and the lines (RP-1 sections 2.4 and 3). Each corridor's 2026 boardings by band on the "
      "service plan's factor (%s to %s), times the share by band, times Finance's 2026 average fare per paid boarding "
      "(CAD %s to %s), summed over bands: %s. Each line is the corridor's cost, CAD %s thousand for the team and %s a "
      "stop for %s to %s stops, over %s: %s." % (
          "%.3f" % S["growth_range"][0], "%.3f" % S["growth_range"][1], two(S["fare_range"][0]),
          two(S["fare_range"][1]), "; ".join("%s %s" % (n, one(lost[n])) for n in NAMES), one(S["team_cost"]),
          one(S["stop_cost"]), S["stops_range"][0], S["stops_range"][1], "0.60",
          "; ".join("%s %s" % (n, one(L[n])) for n in NAMES)))
    pm = S["perturb_min"]
    eb = S["condition_rebuilds"]
    w("6. Crossed every admitted rebuild of the counter fit (%s) with every admitted and banded rebuild of the share fit "
      "(%s and %s): %s pairs beside the fits above. Every pair funds %s; the nearest are Holt at %s against %s and "
      "Calder at %s against %s. The bands are the range of the pairs, the golden with it, and a quarter of its width on "
      "each side, a corridor's band stopping at its line. Moving each condition effect by two standard errors "
      "clustered by sweep, and the miss by two route-jackknife standard errors, alone and together, holds the set "
      "(Holt no lower than %s)." % (
          S["counter_rebuilds"]["admitted"], eb["admitted"], eb["banded"], k(S["variants"]), listing(call),
          one(S["family_min"]["Holt"]), one(L["Holt"]), one(S["family_max"]["Calder"]), one(L["Calder"]), one(pm["Holt"])))
    w("")
    rr = S["run_routes"]
    w("No other conclusion survives. The two decisive steps stand apart, and each moves the set on its own:")
    w("")
    w("| Steps done | Holt boardings 2026 (thousand) | Garrow share (%) | Garrow lost 2027 | Holt lost 2027 | Corridors "
      "funded |")
    w("|---|---|---|---|---|---|")
    fund = lambda d: listing([n for n in NAMES if d[n] >= L[n]])
    w("| Both | %s | %s | %s | %s | %s |" % (k(F["holt_boardings_2026"]), two(F["garrow_no_fare_pct"]),
                                            one(lost["Garrow"]), one(lost["Holt"]), listing(call)))
    w("| Share only (boardings as recorded) | %s | %s | %s | %s | %s |" % (
        k(S["c1_sb_lost"]), two(S["c2_sb_lost_pct"]), one(S["sb_lost"]["Garrow"]), one(S["sb_lost"]["Holt"]),
        fund(S["sb_lost"])))
    w("| Boardings only (share as recorded) | %s | %s | %s | %s | %s |" % (
        k(S["c1_se_lost"]), two(S["c2_se_lost_pct"]), one(S["se_lost"]["Garrow"]), one(S["se_lost"]["Holt"]),
        fund(S["se_lost"])))
    w("| Neither | %s | %s | %s | %s | %s |" % (
        k(S["c1_both_lost"]), two(S["c2_both_lost_pct"]), one(S["reflex"]["Garrow"]), one(S["reflex"]["Holt"]),
        fund(S["reflex"])))
    w("")
    w("Readings that take each step another way land on other sets: the larger side of each trip with the fit's "
      "network-wide factor funds Ashby, Brook and Garrow (Garrow %s, Calder %s) and drops Holt (%s); the cleanest "
      "checks' factor with sensor types scaled to type D leaves Garrow at %s and Holt at %s; first-stop checks with busy "
      "doors raised a tenth leave them at %s and %s; trips balanced to the mean with the joint fit read at each "
      "corridor's average conditions leaves them at %s and %s." % (
          one(rr["generous"]["Garrow"]), one(rr["generous"]["Calder"]), one(rr["generous"]["Holt"]),
          one(rr["calibrated"]["Garrow"]),
          one(rr["calibrated"]["Holt"]), one(rr["cutoff"]["Garrow"]), one(rr["cutoff"]["Holt"]),
          one(S["rigorous"]["Garrow"]), one(S["rigorous"]["Holt"])))
    text = SCI.sub("under 0.0001", "\n".join(out) + "\n")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
