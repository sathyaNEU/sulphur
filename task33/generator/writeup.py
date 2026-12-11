"""submission.md from figures.json: the tags and the four answer blocks of the form of 2026-12-07, every figure
emitted from the generator's own results on the cut pack.

    python3 task33/generator/writeup.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
TASK = os.path.dirname(HERE)
CSV = "patrol_tiers_2027_by_sector.csv"
WB = "patrol_tiers_2027.xlsx"
SECTORS = ["Avon Lane", "Brannock Deep", "Carrick Inshore", "Dunmore Lane", "Ellery Bank", "Fenwick Shoal",
           "Glasson Outer"]


def d3(x):
    return "%.3f" % x


def d1(x):
    return "%.1f" % x


def n0(x):
    return format(int(round(x)), ",d")


def n10(x):
    return format(int(round(x, -1)), ",d")


def joined(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def main():
    F = json.load(open(os.path.join(HERE, "figures.json")))
    G, S, s1, s2, s3 = F["figures"], F["sectors"], F["step1"], F["step2"], F["step3"]
    lat, lc, rr, rc = F["lattice totals"], F["lattice calls"], F["run routes"], F["run route calls"]
    cs, fa, bat, near = F["call sets"], F["falsification"], F["battery"], F["nearest"]
    cv = F["conventions"]
    moved = F["lattice moved"]

    def band(fid):
        b = G[fid]["band shown"]
        if fid in ("F5", "F6"):
            return "%s to %s" % (n0(b[0]), n0(b[1]))
        return "%s to %s" % (d3(b[0]), d3(b[1]))

    def fig(fid):
        g = G[fid]["shown"]
        return (n0(g) if fid in ("F5", "F6") else d3(g)) + " (band %s)" % band(fid)

    def moved_text(key):
        m = moved[key]
        down = [n for n in SECTORS if n in m]
        return joined(["%s %s" % (n, m[n]) for n in down])

    L = []
    w = L.append
    w("# task33: the 2027 aerial patrol tiers")
    w("")
    w("## Tags")
    w("")
    w("- Domain: Physical & Environmental Sciences; subdomain: geophysical retrieval and remote sensing")
    w("- Task type: setting each surveillance sector's patrol tier from the oil discharges it is expected to see")
    w("- Analysis type: Data Quality, Monitoring & Alerting")
    w("")
    w("## Final Recommendation")
    w("")
    w("Fly daily patrols over %s, weekly patrols over %s, and keep %s on radar only with aircraft on alert, rather "
      "than the plan the raw re-sightings and the probable-polluter matches give, which drops %s to radar only and "
      "%s to weekly." % (joined(cs["daily"]), joined(cs["weekly"]), joined(cs["radar only"]),
                         joined([n for n in SECTORS if moved["S1+S2"].get(n) == "radar only"]),
                         joined([n for n in SECTORS if moved["S1+S2"].get(n) == "weekly"])))
    w("")
    w("Only %s of counted slicks are still visible after 12 hours, so the radar picked up %s of Glasson Outer's "
      "discharges. %s of Avon Lane's radar alerts and %s of Brannock Deep's were genuine oil. Dunmore Lane carries "
      "%s transits in 2027 against Carrick Inshore's %s now that the July 2025 scheme moved the northbound "
      "traffic." % (d3(G["F1"]["shown"]), d3(G["F2"]["shown"]), d3(G["F3"]["shown"]), d3(G["F4"]["shown"]),
                    n0(G["F6"]["shown"]), n0(G["F5"]["shown"])))
    w("")
    w("## Supplementary Questions")
    w("")
    w("### %s" % CSV)
    w("")
    w("One row per sector: the expected genuine discharges in 2027, the tier, the share of its discharges the radar "
      "reported, the genuine share of its alerts and its 2027 transits.")
    w("")
    w("1. How long slicks last: the share of counted slicks still visible after 12 hours.")
    w("   a. All sectors: %s" % fig("F1"))
    w("2. The share of each sector's discharges the satellite radar picked up.")
    w("   a. Glasson Outer: %s" % fig("F2"))
    w("3. The share of each sector's radar alerts that were really oil.")
    w("   a. Avon Lane: %s" % fig("F3"))
    w("   b. Brannock Deep: %s" % fig("F4"))
    w("4. Each sector's expected ship transits in 2027.")
    w("   a. Carrick Inshore: %s" % fig("F5"))
    w("   b. Dunmore Lane: %s" % fig("F6"))
    w("")
    w("### %s" % WB)
    w("")
    w("The tiers on the first sheet, then the lifetime fit, the genuine shares, the transits, the checks and the "
      "routes not taken.")
    w("")
    w("## Step-by-Step")
    w("")
    w("Independent step 1: how long a slick lasts, and the share of each sector's discharges the radar picked up")
    w("")
    w("1. Read `slick_tracking_log.csv`: %s finds and %s checks, each a usable radar scene within %d hours of the find "
      "or the aircraft's return leg, with the hours after the find and whether the slick was seen again. A scene "
      "reports a live slick %s of the time (`radar_service_handbook.pdf`) and the return leg sights it %s of the "
      "time (`aircraft_operations_manual.pdf`)." % (n0(s1["finds"]), n0(s1["checks"]), s1["tracking hours"],
                                                         "%.2f" % s1["report chance"], "%.2f" % s1["sighting rate"]))
    w("2. A patrol finds the slicks alive at its pass (the times on task in `patrol_flights.csv`; no record holds a "
      "discharge time), so a found slick is a length-biased draw and its checks time only what is left of its life. "
      "Read as lifetimes, the re-sightings give a lognormal of (%s, %s) and %s of counted slicks lasting 12 hours or "
      "more; that is the hurried figure." % (d3(s1["read as lifetime"][0]), d3(s1["read as lifetime"][1]),
                                             d3(s1["laws"]["hurried"]["12 h share"])))
    w("3. Fitted the residual life of a slick found alive, the lifetime's survivor integrated from the gap and divided "
      "by the mean life, by likelihood over every check with the two sighting rates: lognormal lifetime (%s, %s), "
      "log-likelihood %s against Weibull %s and Erlang-2 %s (refused, %s below)." % (
          d3(s1["lognormal"][0]), d3(s1["lognormal"][1]), d1(s1["loglik"]["lognormal"]), d1(s1["loglik"]["Weibull"]),
          d1(s1["loglik"]["Erlang-2"]), d1(s1["Erlang-2 below"])))
    w("4. Kept slicks visible an hour or more (`patrol_policy_2027.docx`) and took the share lasting 12 hours or "
      "more. For each sector, spread discharges over 2021 to 2026 at any hour, evenly within each month in "
      "proportion to its transits (`aircraft_operations_manual.pdf`: discharges are made at any hour of the day or "
      "night), and counted the usable scenes each slick's life covers in `radar_scenes_2021_2026.csv`; the share "
      "reported is the mean of one less %s to the power of that count, integrated exactly over discharge times "
      "between the scenes' breakpoints and over the lifetime law." % ("%.2f" % cv["miss per usable scene"]))
    w("5. Result: %s of counted slicks last 12 hours or more (band %s); the radar reported %s of Glasson Outer's "
      "discharges (band %s)." % (d3(G["F1"]["shown"]), band("F1"), d3(G["F2"]["shown"]), band("F2")))
    w("")
    w("Independent step 2: the share of each sector's radar alerts that were genuine oil")
    w("")
    w("1. Dropped the %d re-processed rows of `radar_alerts_2021_2026.csv` by alert id and joined `ais_matching_runs.csv`: "
      "a vessel is named for %s of Avon Lane's alerts and %s of Brannock Deep's at the scene date, and for %s and %s at "
      "the %d shifted dates, where no discharge can be the named vessel's." % (
          F["dedup"], d3(S["Avon Lane"]["named share"]), d3(S["Brannock Deep"]["named share"]),
          d3(S["Avon Lane"]["chance rate"]), d3(S["Brannock Deep"]["chance rate"]), s2["shifted runs"]))
    w("2. `verification_flights.csv` found oil at %d alerts and a vessel was named for %d of them; net of each "
      "sector's shifted-date share, the run names the vessel of %s of genuine slicks (the rest dark or out of the "
      "back-track)." % (s2["confirmed"], s2["confirmed named"], d3(s2["attribution"])))
    w("3. The hurried figure counts an alert as oil when a vessel is named or a flight found oil: %s for Avon Lane and "
      "%s for Brannock Deep. It counts chance vessels in the busy lanes and drops the confirmed oil with no named "
      "vessel (%s of the confirmed slicks)." % (d3(S["Avon Lane"]["flag share"]), d3(S["Brannock Deep"]["flag share"]),
                                                "%.2f" % s2["confirmed unnamed share"]))
    w("4. Genuine share = (named share less the shifted-date share) over (%s times one less the shifted-date share), "
      "per `patrol_policy_2027.docx` (oil from a ship, confirmed or not)." % d3(s2["attribution"]))
    w("5. Result: %s of Avon Lane's alerts were genuine oil (band %s) and %s of Brannock Deep's (band %s)." % (
        d3(G["F3"]["shown"]), band("F3"), d3(G["F4"]["shown"]), band("F4")))
    w("")
    w("Independent step 3: each sector's ship transits in 2027 after the July 2025 scheme")
    w("")
    w("1. Summed `ais_monthly_transits.csv` over lanes by sector code (`sector_register.xlsx`), the lane codes renamed "
      "at the scheme and the %d filled lane rows kept as filled." % s3["filled lane rows"])
    w("2. The scheme (`notice_to_mariners_2025_14.pdf`) moved northbound traffic from Carrick Inshore to Dunmore Lane "
      "from 1 July 2025; the 2021 to 2026 average carries the old split (Carrick Inshore %s, Dunmore Lane %s), the "
      "hurried figure." % (n0(s3["mean"]["Carrick Inshore"]), n0(s3["mean"]["Dunmore Lane"])))
    w("3. Fitted log monthly transits on a level, a yearly trend, a harmonic season and a step from July 2025, and "
      "summed the fit over 2027 with the residuals' mean factor.")
    w("4. Result: Carrick Inshore %s transits in 2027 (band %s), Dunmore Lane %s (band %s)." % (
        n0(G["F5"]["shown"]), band("F5"), n0(G["F6"]["shown"]), band("F6")))
    w("")
    w("Combine")
    w("")
    w("Each sector's expected genuine discharges in 2027 are its alerts times its genuine share over the share "
      "reported, per 2021 to 2026 transit, times its 2027 transits: " + "; ".join(
          "%s %s (%s)" % (n, d1(S[n]["discharges 2027"]), S[n]["tier"]) for n in SECTORS) +
      ". Against the tasking rules' lines of 75 and 150 that is the call.")
    w("Each hard step alone moves it: the re-sightings read as lifetimes leave %s; the probable-polluter share leaves "
      "%s; both together leave %s. The transits move no tier by themselves. Across %d rebuilds (lifetime law and "
      "tracking cut, halves of the shifted dates, transit models, crossed) %d file the same tiers. The thinnest margin is "
      "Glasson Outer, %s over the 75 line against a largest rebuild move of %s. The falsification check, the mean "
      "hours from a named vessel's passage to first report over %d confirmed alerts, is %s observed against %s under "
      "the lifetime used and %s with the re-sightings read as lifetimes." % (
          moved_text("S1"), moved_text("S2"), moved_text("S1+S2"), bat["variants"], bat["calls agreeing"],
          d1(near["Glasson Outer"]["distance"]), d1(bat["spread"]["Glasson Outer"]), fa["alerts"],
          "%.2f" % fa["observed"], "%.2f" % fa["golden"], "%.2f" % fa["rivals"]["the re-sightings read as lifetimes"]))
    w("")
    w("## Alternative Answers / Paths")
    w("")
    w("Valid routes:")
    w("")
    w("1. A Weibull lifetime in the residual-life law: %s of counted slicks last 12 hours or more and Glasson Outer's "
      "share reported is %s; same tiers." % (d3(s1["laws"]["v_weibull"]["12 h share"]),
                                             d3(s1["laws"]["v_weibull"]["Glasson Outer catch"])))
    w("2. The tracking log cut at 36 or 24 hours, either law: %s to %s lasting 12 hours or more; same tiers." % (
        d3(min(s1["laws"][k]["12 h share"] for k in ("v_24", "v_36", "v_w24", "v_w36"))),
        d3(max(s1["laws"][k]["12 h share"] for k in ("v_24", "v_36", "v_w24", "v_w36")))))
    w("3. Any half of the %d shifted dates for each sector's chance share: Brannock Deep %s to %s, Avon Lane %s to "
      "%s; same tiers." % (s2["shifted runs"], d3(s2["half-run range"]["Brannock Deep"][0]),
                           d3(s2["half-run range"]["Brannock Deep"][1]), d3(s2["half-run range"]["Avon Lane"][0]),
                           d3(s2["half-run range"]["Avon Lane"][1])))
    w("4. Monthly dummies in place of the harmonic season: Carrick Inshore %s, Dunmore Lane %s transits." % (
        n10(s3["dummies"]["Carrick Inshore"]), n10(s3["dummies"]["Dunmore Lane"])))
    w("5. The months since the scheme alone, season and trend from before: Carrick Inshore %s, Dunmore Lane %s." % (
        n10(s3["post_only"]["Carrick Inshore"]), n10(s3["post_only"]["Dunmore Lane"])))
    w("6. The last twelve months with a year's growth: Carrick Inshore %s, Dunmore Lane %s." % (
        n10(s3["last12"]["Carrick Inshore"]), n10(s3["last12"]["Dunmore Lane"])))
    w("")
    w("Tempting wrong approaches:")
    w("")
    w("1. The re-sightings read as lifetimes (an interval-censored lognormal lifetime): %s of counted slicks last "
      "12 hours or more and Glasson Outer's share reported is %s, filing %s. The patrol flight log rules it out: each "
      "find is a slick alive at the patrol's pass, so its checks time only the rest of its life; the falsification "
      "check predicts %s hours for the %s observed." % (
          d3(s1["laws"]["hurried"]["12 h share"]), d3(s1["laws"]["hurried"]["Glasson Outer catch"]), moved_text("S1"),
          "%.2f" % fa["rivals"]["the re-sightings read as lifetimes"], "%.2f" % fa["observed"]))
    w("2. A named vessel or a flight's oil taken as proof of oil: Brannock Deep %s and Avon Lane %s genuine, filing "
      "%s. The data check rules it out: the shifted-date runs name vessels at %s of Avon Lane's alerts where none can "
      "be the polluter, and %s of the confirmed slicks have no named vessel." % (
          d3(S["Brannock Deep"]["flag share"]), d3(S["Avon Lane"]["flag share"]), moved_text("S2"),
          d3(S["Avon Lane"]["chance rate"]), "%.2f" % s2["confirmed unnamed share"]))
    w("")
    with open(os.path.join(TASK, "submission.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))


if __name__ == "__main__":
    main()
    print("submission.md written")
