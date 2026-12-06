"""submission.md: the Tags and the four answer blocks, every figure from figures.json (F), nothing typed."""
import os

import core

NAMES = core.NAMES


def k(x):
    return "{:,}".format(int(round(x)))


def one(x):
    return "%.1f" % x


def two(x):
    return "%.2f" % x


def listing(names):
    return ", ".join(names[:-1]) + " and " + names[-1] if len(names) > 1 else names[0]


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
      "riders without a valid fare when no inspector is about (per cent), the fare revenue (CAD thousand) it will lose in "
      "2027, its line under the funding rule (CAD thousand) and whether it clears it.")
    w("")
    w("1. The fare revenue each corridor will lose in 2027 to riders without a valid fare, in CAD thousand, and whether "
      "it clears the corridor's line:")
    for i, n in enumerate(sorted(NAMES, key=lambda n: -lost[n])):
        b = F["lost_2027_bands"][n]
        w("   %s. %s: %s (band %s to %s), %s." % ("abcdefgh"[i], n, one(lost[n]), one(b[0]), one(b[1]),
                                                "clears its line" if c[n]["clears"] == "yes" else "short of its line"))
    w("")
    w("### inspection_program_2027.xlsx")
    w("")
    w("First sheet: the call, then each corridor's boardings, share without a valid fare, lost revenue with its band, "
      "recoverable revenue, cost and line, with a chart of lost revenue against the line; then one sheet per stage by "
      "corridor and time band (boardings recorded and restored with the fitted miss by sensor type; the share recorded "
      "and with no inspector about with the fitted recording conditions; 2027 boardings, unpaid boardings and lost "
      "revenue), a sheet of every other reading with the set it funds and the records' own checks, and a sheet of "
      "every rebuild of the two fits with its test.")
    w("")
    w("## Critical Components")
    w("")
    hb = F["holt_boardings_2026_band"]
    gb = F["garrow_no_fare_pct_band"]
    w("1. Holt carried **%s thousand boardings** in 2026 (band **%s to %s thousand**)." % (
        k(F["holt_boardings_2026"]), k(hb[0]), k(hb[1])))
    w("2. **%s per cent** of Garrow's riders travel without a valid fare when no inspector is about (band **%s to %s "
      "per cent**)." % (two(F["garrow_no_fare_pct"]), two(gb[0]), two(gb[1])))
    w("")
    w("## Step-by-Step")
    w("")
    w("1. Conformed the records. `apc_stop_counts_2026.csv` holds %s stop rows; %s are runs out of service "
      "(`in_service` N, zero passages, not revenue service under PCS-2 section 1.2) and %s are a second upload of a "
      "month's summaries for one route and band (a second `load_id` on the same key), which leaves %s stop rows in %s "
      "trip groups by route, direction, time band, sensor type and month. Routes were mapped through "
      "`route_register.csv` (%s routes renumbered at the 3 May 2026 service change, both numbers posted in May), stops "
      "through `stop_register.csv`, sensor types read in either case and doors per type from "
      "`fleet_sensor_register.csv`. `inspection_checks_2024_2026.csv` holds %s checks in %s sweeps; %s check rows in %s "
      "sweeps were keyed from paper (stop order as B or B+n, whole minutes); %s riders checked, %s without a valid fare "
      "(%s per cent across the network as recorded)." % (
          k(S["counter_rows"]), k(S["out_of_service_rows"]), k(S["reposted_rows"]), k(S["stop_rows_kept"]),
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
    cr, cv, cb = S["counter_record"], S["curve"], S["counter_rebuilds"]
    ty = cr["out_under_in_by_type_pct"]
    ad = lambda h: ", ".join("%.3f" % x for x in cc[h]["a_over_d"])
    miss = lambda key: "; ".join("type %s %s" % (t, ", ".join(one(x) for x in cv[key][t])) for t in "ABCD")
    fam = cb["families"]
    rng = lambda v, f: f(v[0]) if v[0] == v[1] else "%s to %s" % (f(v[0]), f(v[1]))
    w("3. Boardings carried in 2026. Passages out fall below passages in on %s per cent of the %s trip groups, and for "
      "every sensor type only in aggregate, by %s per cent of passages in on type A, %s on B, %s on C and %s on D. Two "
      "checks the counter rows make of themselves read any way of restoring them. The closing gap: over the trip groups, "
      "the sum of the absolute difference between passages in and passages out after the corrections and before the "
      "two sides are set equal, per 100 corrected passages (in plus out). The type disagreement: for each older sensor "
      "type (A, B, C) and each time band, over the route, direction and month groups in which both that type and type "
      "D ran, the type's restored boardings per trip summed over type D's; the largest distance of the twelve ratios "
      "from 1, per 100. As recorded they read %s and %s, type A at %s of type D by band (AM peak, midday, PM peak, "
      "evening). Scaling each trip group to the mean of its two sides closes every trip but files Holt at %s thousand "
      "(%s and %s; type A %s of D); the larger side files %s (%s and %s; %s); the specification's flat 2 per cent "
      "reads %s and %s, a flat tenth on busy doors %s and %s, sensor types scaled to type D %s and %s." % (
          one(cr["out_below_in_pct"]), k(cr["trip_groups"]), one(ty["A"]), one(ty["B"]), one(ty["C"]), one(ty["D"]),
          two(cc["raw"]["closing_gap"]), one(cc["raw"]["type_disagreement"]), ad("raw"), k(S["holt_to_mean"]),
          two(cc["to_mean"]["closing_gap"]), one(cc["to_mean"]["type_disagreement"]), ad("to_mean"),
          k(S["holt_larger_side"]), two(cc["to_max"]["closing_gap"]), one(cc["to_max"]["type_disagreement"]), ad("to_max"),
          two(cc["vendor"]["closing_gap"]), one(cc["vendor"]["type_disagreement"]), two(cc["crowd_flat"]["closing_gap"]),
          one(cc["crowd_flat"]["type_disagreement"]), two(cc["xtype_bal"]["closing_gap"]),
          one(cc["xtype_bal"]["type_disagreement"])))
    w("   The load on a door: for each route, direction, time band and sensor type, a stop's passages in plus passages "
      "out over the year, over the year's trips and over the doors of that sensor type in the fleet register (%s such "
      "groups). The miss: a piecewise-linear curve of that load with knots at %s passages per door, zero below %s and "
      "flat above %s, one curve for the way in and one for the way out for each of the four sensor types (%s "
      "coefficients); true passages are recorded passages times one plus the curve. The fit: for each sensor type, "
      "weighted least squares over its groups on the condition that corrected passages in equal corrected passages out "
      "over the group's stops, weights one over the root of the group's recorded passages. The closing: each of the %s "
      "trip groups (route, direction, band, sensor type, month) is closed on the mean of its two corrected sides, and "
      "boardings are the closed way in, summed by corridor and band. The fitted miss, per cent of true passages at "
      "loads of %s per door, way in: %s; way out: %s. The closing gap falls to %s and the type disagreement to %s "
      "(type A %s of D); %s to %s per cent of each corridor's boardings are restored, and Holt carried **%s thousand** "
      "(recorded %s)." % (
          k(cr["load_groups"]), listing(["%g" % x for x in cv["knots"]]), "%g" % cv["knots"][0], "%g" % cv["knots"][-1],
          cv["coefficients"], k(cr["trip_groups"]), listing(["%g" % x for x in cv["loads"]]), miss("miss_in_pct"),
          miss("miss_out_pct"), two(cc["golden"]["closing_gap"]), one(cc["golden"]["type_disagreement"]), ad("golden"),
          one(S["miss_range_pct"][0]), one(S["miss_range_pct"][1]), k(F["holt_boardings_2026"]), k(S["holt_recorded"])))
    w("   Every rebuild of the curve meets one test: a closing gap within %s times the fitted curve's, a type "
      "disagreement of %s at most, and no more than %s per cent missed at one passage per door (PCS-2 annex A's "
      "single-file test). %s of %s rebuilds pass (other knot sets with a first knot from 1 to 3, other weights, the "
      "month's load, the load over all sensor types, month groups, each half year, a light ridge, the miss as a share, "
      "no closing or the larger corrected side, curves leaned together by up to 7 per cent), and across the %s besides "
      "the fitted curve Holt runs %s to %s thousand. A curve allowed to start at 0 or 0.5 leaves %s to %s per cent "
      "missed at one passage per door. Against the rival forms, closing gap then type disagreement: a straight line "
      "above 0 to 3 leaves %s and %s; powers of the load (0.8, 0.65, a square root, 0.25) %s and %s; a log above 1 to "
      "5 %s and %s; one curve for all sensor types %s and %s; one curve for both sides %s and %s. Every refusal:" % (
          two(cb["gap_max"]), one(cb["dev_max"]), one(cb["quiet_max"]), cb["admitted"], cb["tried"],
          cb["admitted_besides_base"], k(cb["holt_admitted"][0]), k(cb["holt_admitted"][1]),
          two(cb["start_at_zero_missed_pct"][0]), two(cb["start_at_zero_missed_pct"][1]),
          rng(fam["straight line above 0 to 3"]["closing_gap"], two), rng(fam["straight line above 0 to 3"]["type_disagreement"], one),
          rng(fam["powers of the load (0.8, 0.65, a square root, 0.25)"]["closing_gap"], two),
          rng(fam["powers of the load (0.8, 0.65, a square root, 0.25)"]["type_disagreement"], one),
          rng(fam["a log above 1 to 5"]["closing_gap"], two), rng(fam["a log above 1 to 5"]["type_disagreement"], one),
          rng(fam["one curve for all sensor types"]["closing_gap"], two),
          rng(fam["one curve for all sensor types"]["type_disagreement"], one),
          rng(fam["one curve for both sides"]["closing_gap"], two), rng(fam["one curve for both sides"]["type_disagreement"], one)))
    w("")
    w("   | Refused rebuild of the curve | Closing gap | Ratio to the fitted curve's | Type disagreement | Missed at one "
      "passage per door (%) | Refused on |")
    w("   |---|---|---|---|---|---|")
    for x in cb["rows"]:
        if not x["admitted"]:
            w("   | %s | %s | %s | %s | %s | %s |" % (x["name"], two(x["closing_gap"]), two(x["gap_ratio"]),
                                                    one(x["type_disagreement"]), two(x["missed_at_one_pct"]),
                                                    ", ".join(x["refused_on"])))
    w("")
    pc, eb = S["condition_check"], S["condition_rebuilds"]
    w("4. The share without a valid fare when no inspector is about (RP-1 section 2.3). Fewer riders are recorded "
      "without a fare under a uniformed team, at each further stop the officers ride on a vehicle and as a sweep goes "
      "on, and the three travel together and with the corridor: of %s checks, the %s by plain-clothes pairs start no "
      "earlier than %s minutes into a sweep, so no check sits at the condition the policy defines. The recorded share is "
      "riders without a valid fare over riders checked on all checks of the corridor and band (the smallest such cell "
      "holds %s riders checked, so no cell is pooled); weighted across bands by the restored 2026 boardings, Garrow's "
      "is %s per cent. The fit: riders without a valid fare as a Poisson count with riders checked as exposure and a "
      "log link, on a level for each corridor and time band (32), team dress, stop order after the team boards (a "
      "straight line), dress by stop order, and hours into the sweep (a straight line): %s terms on the %s check rows "
      "of 2024 to 2026. Read at the conditions observed, its fitted counts equal the recorded counts in every corridor "
      "and band, so it returns the recorded %s; read at plain clothes, the first stop and hour zero for each corridor "
      "and band and weighted across bands by the restored 2026 boardings, it gives Garrow **%s per cent**. The "
      "recorded shares sit %s to %s per cent below the fitted by corridor (the fitted %s to %s per cent above the "
      "recorded)." % (
          k(S["check_rows"]), k(S["plain_rows"]), k(S["plain_earliest_min"]), k(S["smallest_cell_riders"]),
          two(S["garrow_recorded_pct"]), eb["base_terms"], k(S["model_rows"]), two(S["garrow_recorded_pct"]),
          two(F["garrow_no_fare_pct"]), one(S["recorded_below_fitted_pct"][0]), one(S["recorded_below_fitted_pct"][1]),
          one(S["fitted_above_recorded_pct"][0]), one(S["fitted_above_recorded_pct"][1])))
    w("   Every rebuild of the fit meets one test: a rebuild that fits worse is refused when chi-square rejects its "
      "scaled deviance at %s per cent, the scale being the fit's Pearson statistic over its residual degrees of freedom "
      "(%s); one that fits no worse is kept. %s of %s rebuilds pass (stop order by step, dress by hours, hours squared "
      "or bending at 1, 2 and 4, each effect free by corridor or by band, the four effects leaned together by up to 2 "
      "per cent, the first five hours only): Garrow runs %s to %s, and the freest moves Calder up %s per cent at the "
      "most, to %s against its line of %s. Every refusal (terms against the fit, scaled deviance against the fit):" % (
          "%d" % round(100 * eb["p_min"]), "%.3f" % eb["scale"], eb["admitted"], eb["tried"],
          two(eb["garrow_admitted_min"]), two(eb["garrow_admitted_max"]), one(eb["calder_admitted_move_pct"]),
          one(eb["calder_admitted_max"]), one(L["Calder"])))
    w("")
    w("   | Refused rebuild of the fit | Terms | Scaled deviance | p | Garrow share (%) |")
    w("   |---|---|---|---|---|")
    for x in eb["rows"]:
        if not x["admitted"]:
            w("   | %s | %+d | %+.1f | %s | %s |" % (x["name"], x["terms"], x["scaled_deviance"], "%.2g" % x["p"],
                                                 two(x["garrow_pct"])))
    w("")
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
    w("6. Crossed every passing rebuild of the curve (%s) with every passing rebuild of the condition fit (%s): %s "
      "pairs beside the fits above. Every pair funds %s; the nearest are Holt at %s against %s and Calder at %s against "
      "%s. Moving each condition effect by two standard errors clustered by sweep, and the miss by two route-jackknife "
      "standard errors, alone and together, holds the set (Holt no lower than %s)." % (
          S["counter_rebuilds"]["admitted"], S["condition_rebuilds"]["admitted"], S["variants"], listing(call),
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
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
