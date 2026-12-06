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
      "revenue) and a sheet of every other reading with the set it funds and the records' own checks.")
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
      "`fleet_sensor_register.csv`. `inspection_checks_2024_2026.csv` holds %s checks in %s sweeps, %s of them keyed "
      "from paper (stop order as B or B+n, whole minutes); %s riders checked, %s without a valid fare (%s per cent "
      "across the network as recorded)." % (
          k(S["counter_rows"]), k(S["out_of_service_rows"]), k(S["reposted_rows"]), k(S["stop_rows_kept"]),
          k(S["cells"]), S["renumbered_routes"], k(S["check_rows"]), k(S["sweeps"]), k(S["paper_rows"]),
          k(S["riders_checked"]), k(S["no_valid_fare"]), two(S["recorded_rate_network_pct"])))
    w("2. The records read as they stand: Holt's counters record %s thousand boardings in 2026 and Garrow's checks "
      "record %s per cent of riders without a valid fare. Recorded boardings times the share recorded by corridor and "
      "band, carried to 2027, give Ashby %s, Brook %s, Garrow %s and Holt %s CAD thousand, so only Ashby and Brook "
      "clear their lines. That is the reading this analysis rejects." % (
          k(S["holt_recorded"]), two(S["garrow_recorded_pct"]), one(S["reflex"]["Ashby"]), one(S["reflex"]["Brook"]),
          one(S["reflex"]["Garrow"]), one(S["reflex"]["Holt"])))
    cc = S["counter_check"]
    w("3. Boardings carried in 2026. In every trip group the counters record fewer passages out than in, and more so "
      "where many riders use each door. Scaling each trip group to the mean of its two sides closes it but files Holt "
      "at %s thousand, and taking the larger side files %s; neither passes the record's own test at stop grain (at "
      "each stop over a month, boardings and alightings in both directions match, and sensor types serving the same "
      "stops agree): the gap is %s and %s per 100 passages. Fitting the miss as a curve in passages per door for each "
      "side and sensor type, zero at single-file loads (PCS-2 annex A), with every trip group closed, brings the gap "
      "to %s and restores %s to %s per cent of each corridor's boardings: Holt carried **%s thousand** (recorded %s)." % (
          k(S["holt_to_mean"]), k(S["holt_larger_side"]), two(cc["to_mean"]), two(cc["larger_side"]),
          two(cc["golden"]), one(S["miss_range_pct"][0]), one(S["miss_range_pct"][1]), k(F["holt_boardings_2026"]),
          k(S["holt_recorded"])))
    pc = S["condition_check"]
    w("4. The share without a valid fare when no inspector is about (RP-1 section 2.3). Fewer riders are recorded "
      "without a fare under a uniformed team, at each further stop the officers ride on a vehicle and as a sweep goes "
      "on, and the three travel together and with the corridor: of %s checks, the %s by plain-clothes pairs start no "
      "earlier than %s minutes into a sweep, so no check sits at the condition the policy defines. A log-link fit of "
      "riders without a valid fare on a level per corridor and time band plus team dress, stops ridden, dress by stops "
      "ridden and hours since the sweep began, read at plain clothes, the boarding stop and the start of the sweep and "
      "weighted across bands by 2026 boardings, gives Garrow **%s per cent** (recorded %s); shares run %s to %s per "
      "cent above the recorded by corridor. The shortcuts miss: the cleanest checks in the log (plain clothes, "
      "boarding stop, under two hours) give %s, a regression left at each corridor's own conditions %s, first-stop "
      "checks only %s, and the fit's network-wide factor laid on every corridor %s, which also lifts Calder to %s "
      "over its line of %s. Recorded against fitted no-fare counts across dress, stops ridden and hours differ by %s "
      "per 100 for the joint fit, against %s for the recorded share, %s for the cleanest checks' factor and %s for "
      "the network factor." % (
          k(S["check_rows"]), k(S["plain_rows"]), k(S["plain_earliest_min"]), two(F["garrow_no_fare_pct"]),
          two(S["garrow_recorded_pct"]), one(S["rate_gap_range_pct"][0]), one(S["rate_gap_range_pct"][1]),
          two(S["garrow_cleanest_cell_pct"]), two(S["garrow_observed_mix_pct"]), two(S["garrow_first_stop_pct"]),
          two(S["garrow_network_factor_pct"]), one(S["calder_network_factor"]), one(L["Calder"]), two(pc["golden"]),
          two(pc["recorded"]), two(pc["cleanest_cell"]), two(pc["network_factor"])))
    w("5. Lost revenue in 2027 and the lines (RP-1 sections 2.4 and 3). Each corridor's 2026 boardings by band on the "
      "service plan's factor (%s to %s), times the share by band, times Finance's 2026 average fare per paid boarding "
      "(CAD %s to %s), summed over bands: %s. Each line is the corridor's cost, CAD %s thousand for the team and %s a "
      "stop for %s to %s stops, over %s: %s." % (
          "%.3f" % S["growth_range"][0], "%.3f" % S["growth_range"][1], two(S["fare_range"][0]),
          two(S["fare_range"][1]), "; ".join("%s %s" % (n, one(lost[n])) for n in NAMES), one(S["team_cost"]),
          one(S["stop_cost"]), S["stops_range"][0], S["stops_range"][1], "0.60",
          "; ".join("%s %s" % (n, one(L[n])) for n in NAMES)))
    pm = S["perturb_min"]
    w("6. Rebuilt both estimates %s ways (the miss with sensor types pooled, by month, on other weights, knots, half "
      "years and loads, or a light ridge; the condition fit with corridor and band apart, a logit link, stop order as "
      "categories, dress by hours, capped or curved hours, short sweeps only, or each condition free by corridor). "
      "Every rebuild funds %s; the nearest are Holt at %s against %s and Calder at %s against %s. Moving each "
      "condition effect by two standard errors clustered by sweep, and the miss by two route-jackknife standard "
      "errors, alone and together, holds the set (Holt no lower than %s)." % (
          S["variants"], listing(call), one(S["family_min"]["Holt"]), one(L["Holt"]), one(S["family_max"]["Calder"]),
          one(L["Calder"]), one(pm["Holt"])))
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
    w("Readings that take each step another way land on other sets: the larger side of each trip with the network "
      "factor funds Calder (%s) and drops Holt (%s); the cleanest checks' factor with sensor types scaled to the "
      "newest leaves Garrow at %s and Holt at %s; first-stop checks with busy doors raised a tenth leave them at %s "
      "and %s; trips balanced to the mean with a regression at observed conditions leaves them at %s and %s." % (
          one(rr["generous"]["Calder"]), one(rr["generous"]["Holt"]), one(rr["calibrated"]["Garrow"]),
          one(rr["calibrated"]["Holt"]), one(rr["cutoff"]["Garrow"]), one(rr["cutoff"]["Holt"]),
          one(S["rigorous"]["Garrow"]), one(S["rigorous"]["Holt"])))
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
