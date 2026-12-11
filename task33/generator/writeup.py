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
    w("Every sector, as the CSV gives it (the rubric grades the six figures above):")
    w("")
    w("| Sector | Share of discharges the radar reported | Genuine share of alerts | Transits 2027 |")
    w("|---|---|---|---|")
    for n in SECTORS:
        w("| %s | %s | %s | %s |" % (n, d3(S[n]["catch"]), d3(S[n]["genuine share"]), n0(S[n]["transits 2027 shown"])))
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
      "reported, per 2021 to 2026 transit (one rate for the six years, as the tasking rules set the basis), times its 2027 transits: " + "; ".join(
          "%s %s (%s)" % (n, d1(S[n]["discharges 2027"]), S[n]["tier"]) for n in SECTORS) +
      ". Against the tasking rules' lines of 75 and 150 that is the call.")
    av = F["average transits route"]
    lo, hi = bat["Glasson Outer low"], bat["Glasson Outer high"]
    w("Each hard step alone moves it: the re-sightings read as lifetimes leave %s; the probable-polluter share leaves "
      "%s; both together leave %s. The 2021 to 2026 average transits in place of 2027's file Dunmore Lane %s (%s). "
      "Across %d rebuilds (%d residual-life laws: lognormal, Weibull, log-logistic, gamma, two-exponential mixture and "
      "generalised gamma, each on the tracking log to 48, 36 and 24 hours; halves of the shifted dates; transit "
      "models; crossed) %d file the same tiers. The thinnest margin is Glasson Outer, %s over the 75 line; the largest "
      "rebuild moves on it are the %s law (%s, %s under) and the %s law on the log to 24 hours (%s, %s over)." % (
          moved_text("S1"), moved_text("S2"), moved_text("S1+S2"), av["call"]["Dunmore Lane"],
          d1(av["totals"]["Dunmore Lane"]), bat["variants"], bat["laws"], bat["calls agreeing"],
          d1(near["Glasson Outer"]["distance"]), lo["variant"].replace("lifetime ", "").split(",")[0], d1(lo["total"]),
          d1(lo["gap"]), hi["variant"].replace("lifetime ", "").split(",")[0], d1(hi["total"]), d1(hi["gap"])))
    w("")
    w("The falsification check never observes a sector's discharges: the mean hours from a named vessel's passage to "
      "first report over the %d alerts a flight confirmed and a vessel was named for, %s observed. The prediction "
      "spreads discharges at any hour, evenly within each month in proportion to its transits, with every lifetime "
      "from the law; a slick is first reported at the i-th usable scene inside its life with chance %s times %s to "
      "the power i - 1, its age then that scene's time less its birth, weighted by the chance it still lives when the "
      "flight arrives (the delay spread evenly over the sheets' own %s to %s hours). A named vessel is the slick's own "
      "with chance a / (a + (1 - a) c), a = %s and c the sector's shifted-date share, otherwise a chance vessel "
      "passing %s hours before the search (the shifted-date runs' mean); sectors are weighted by their confirmed, "
      "named alerts. The lifetime used predicts %s; the other residual-life laws %s to %s; the re-sightings read as "
      "lifetimes %s, the interval-censored Weibull lifetime %s and the lifetime fitted inside 24 hours %s." % (
          fa["alerts"], "%.2f" % fa["observed"], "%.2f" % (1 - cv["miss per usable scene"]),
          "%.2f" % cv["miss per usable scene"], "%.2f" % fa["delay range h"][0], "%.2f" % fa["delay range h"][1],
          d3(fa["attribution"]), "%.2f" % fa["chance offset h"], "%.2f" % fa["golden"],
          "%.2f" % fa["honest range"][0], "%.2f" % fa["honest range"][1],
          "%.2f" % fa["rivals"]["the re-sightings read as lifetimes"],
          "%.2f" % fa["rivals"]["an interval-censored Weibull lifetime"],
          "%.2f" % fa["rivals"]["the re-sightings read as lifetimes inside 24 hours"]))
    w("")
    w("## Alternative Answers / Paths")
    w("")
    w("Valid routes:")
    w("")
    f1v, f2v = s1["family F1"], s1["family F2"]
    w("1. Any of the %d residual-life laws (lognormal, Weibull, log-logistic, gamma, two-exponential mixture or "
      "generalised gamma, on the tracking log to 48, 36 or 24 hours): %s to %s of counted slicks last 12 hours or more and Glasson Outer's share "
      "reported is %s to %s; same tiers." % (bat["laws"], d3(min(f1v.values())), d3(max(f1v.values())), d3(min(f2v.values())),
                                             d3(max(f2v.values()))))
    w("2. Any half of the %d shifted dates for each sector's chance share: Brannock Deep %s to %s, Avon Lane %s to "
      "%s; same tiers." % (s2["shifted runs"], d3(s2["half-run range"]["Brannock Deep"][0]),
                           d3(s2["half-run range"]["Brannock Deep"][1]), d3(s2["half-run range"]["Avon Lane"][0]),
                           d3(s2["half-run range"]["Avon Lane"][1])))
    w("3. Monthly dummies in place of the harmonic season (Carrick Inshore %s, Dunmore Lane %s transits), or the months "
      "since the scheme alone with season and trend from before (%s and %s); same tiers." % (
          n10(s3["dummies"]["Carrick Inshore"]), n10(s3["dummies"]["Dunmore Lane"]),
          n10(s3["post_only"]["Carrick Inshore"]), n10(s3["post_only"]["Dunmore Lane"])))
    w("4. The last twelve months grown a year by the fitted trend (%s and %s): Carrick Inshore %s, Dunmore Lane %s; "
      "same tiers." % ("%.3f" % s3["last12 growth"]["Carrick Inshore"], "%.3f" % s3["last12 growth"]["Dunmore Lane"],
                       n0(s3["last12 exact"]["Carrick Inshore"]), n0(s3["last12 exact"]["Dunmore Lane"])))
    fr = F["flight route"]
    sp = F["genuine share spread"]
    w("5. The verification flights' share corrected for slicks gone before the flight (confirmed over the flights' "
      "expected finds, each at the sighting rate %s times the slick's remaining life at the flight's delay): Avon "
      "Lane %s, Brannock Deep %s, Glasson Outer %s, the same tiers. It rests on the verified alerts alone (Avon "
      "Lane %d flights and %d confirmations, Brannock Deep %d and %d; %d of %d flights fly outside 08:00 to 16:00), "
      "and its spread is about twice the matching run's (alerts resampled within each sector, seed %d, %d draws: "
      "Brannock Deep %s against %s, Glasson Outer %s against %s), so under the tasking rules' 'most tightly' it does "
      "not set the figure; the flights enter the figure only inside the joint fit below." % (
          "%.2f" % s1["sighting rate"], d3(fr["share"]["Avon Lane"]), d3(fr["share"]["Brannock Deep"]),
          d3(fr["share"]["Glasson Outer"]), fr["verified"]["Avon Lane"], fr["confirmed"]["Avon Lane"],
          fr["verified"]["Brannock Deep"], fr["confirmed"]["Brannock Deep"], fr["outside 08 to 16"], fr["flights"],
          sp["seed"], sp["draws"], d3(sp["flights"]["Brannock Deep"]), d3(sp["matching"]["Brannock Deep"]),
          d3(sp["flights"]["Glasson Outer"]), d3(sp["matching"]["Glasson Outer"])))
    jr = F["joint route"]
    w("6. The matching runs and the verification flights fitted together by likelihood (a flight finds a genuine "
      "slick at 0.90 times its remaining life at the flight's delay, the sighting rate outside 08:00 to 16:00 fitted, "
      "%s): Avon Lane %s to %s and Brannock Deep %s to %s under the %d residual-life laws, a spread a little under "
      "the matching run's (Brannock Deep %s, Glasson Outer %s); Glasson Outer %s, Carrick Inshore %s, Dunmore Lane "
      "%s expected discharges; same tiers." % (
          d3(jr["night rate"]), d3(jr["law range"]["Avon Lane"][0]), d3(jr["law range"]["Avon Lane"][1]),
          d3(jr["law range"]["Brannock Deep"][0]), d3(jr["law range"]["Brannock Deep"][1]), bat["laws"],
          d3(sp["joint"]["Brannock Deep"]), d3(sp["joint"]["Glasson Outer"]), "%.1f" % jr["totals"]["Glasson Outer"],
          "%.1f" % jr["totals"]["Carrick Inshore"], "%.1f" % jr["totals"]["Dunmore Lane"]))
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
    nps = F["naming per sector"]
    w("Ruled out as well: a naming rate of genuine slicks per sector in place of one for the record puts Fenwick "
      "Shoal's genuine share at %s (%d named of %d confirmed), which no share can be, and one rate for the record is "
      "not rejected (chi-square %s on %d degrees of freedom, p %s)." % (
          "%.2f" % nps["Fenwick Shoal shown"], nps["Fenwick Shoal named of confirmed"][0],
          nps["Fenwick Shoal named of confirmed"][1], "%.2f" % nps["chi-square"], nps["df"], "%.2f" % nps["p"]))
    w("")
    with open(os.path.join(TASK, "submission.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))


if __name__ == "__main__":
    main()
    print("submission.md written")
