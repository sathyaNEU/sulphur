"""submission.md, the answer blocks, drafted from figures.json (every figure emitted, none typed). The "How is each
model stumped?" block is written after the platform's run, by /triage-runs.

    python3 task33/generator/writeup.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)


def c(x):
    return "{:,}".format(int(x))


def f4(x):
    return "%.4f" % x


def jn(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def text(F):
    G = F["figures"]
    s1, s2, s3 = F["step1"], F["step2"], F["step3"]
    S = F["sectors"]
    sets = F["call sets"]
    r2 = {v["key"]: v for v in F["step2 routes"].values()}
    r1 = F["step1 routes"]
    r3 = F["step3 routes"]
    fam = s2["family"]
    v2 = [v for k, v in fam.items() if k != "golden"]
    fa = F["falsification"]
    lat = F["lattice totals"]
    jf = F["judge forks"]
    ar = jf["admitted range"]
    b = lambda fid: "band %s to %s" % ((f4(G[fid]["band"][0]), f4(G[fid]["band"][1])) if fid in ("F1", "F2", "F3", "F4")
                                       else (c(G[fid]["band shown"][0]), c(G[fid]["band shown"][1])))
    g = lambda fid: f4(G[fid]["golden"]) if fid in ("F1", "F2", "F3", "F4") else c(G[fid]["shown"])
    tk = s2["tasking by named status"]
    tn = [v[0] for v in tk.values()]
    tu = [v[1] for v in tk.values()]
    lq = "the offshore share in the record's last quarter carried through 2027"
    lm = "the offshore share in the record's last month carried through 2027"
    sn = "the last twelve months of each sector's own lanes as 2027 (seasonal naive)"
    out = []
    w = out.append
    w("# task33: the 2027 aerial patrol tiers\n")
    w("## Tags\n")
    w("- Domain: Physical & Environmental Sciences; subdomain: geophysical retrieval and remote sensing")
    w("- Task type: setting each surveillance sector's patrol tier from the oil discharges it is expected to see")
    w("- Analysis type: Data Quality, Monitoring & Alerting\n")

    w("## Final Recommendation\n")
    w("Fly daily patrols over %s, weekly patrols over %s, and keep %s on radar only with aircraft on alert, rather "
      "than the plan the record gives at face value, which keeps only Ellery Bank on patrol and leaves every other "
      "sector to the radar.\n" % (jn(sets["daily"]), jn(sets["weekly"]), jn(sets["radar only"])))
    w("The radar reported only %s of Brannock Deep's genuine discharges from 2021 to 2026 and %s of Glasson Outer's, "
      "because most ships discharge in the evening after the dusk pass. %s of Avon Lane's alerts and %s of Dunmore "
      "Lane's were genuine discharges. Carrick Inshore will see %s transits in 2027 and Dunmore Lane %s, as the "
      "northbound traffic is still moving to the new offshore lane.\n" % (
          g("F1"), g("F2"), g("F3"), g("F4"), g("F5"), g("F6")))

    w("## Supplementary Questions\n")
    w("### patrol_tiers_2027_by_sector.csv\n")
    w("One row per sector: the expected genuine discharges in 2027, the tier, the share of its 2021 to 2026 genuine "
      "discharges the radar reported, the share of its 2021 to 2026 alerts that were genuine discharges and its 2027 "
      "transits.\n")
    def ask(no, title, vals, fmt, fids):
        w("%d. %s" % (no, title))
        for i, n in enumerate(sorted(vals)):
            fid = [x for x in fids if G[x]["sector"] == n]
            w("   %s. %s: %s%s" % ("abcdefg"[i], n, fmt(vals[n]), (" (%s)" % b(fid[0])) if fid else ""))
    ask(1, "The share of each sector's 2021 to 2026 genuine discharges that the radar reported.", s1["catch"], f4,
        ("F1", "F2"))
    ask(2, "The share of each sector's 2021 to 2026 radar alerts that were genuine discharges.", s2["share"], f4,
        ("F3", "F4"))
    ask(3, "The vessel transits each sector will see in 2027.", s3["transits"], c, ("F5", "F6"))
    w("")
    w("### patrol_tiers_2027.xlsx\n")
    w("The tiers and every sector's figures on the first sheet, then the working for each figure: the slick "
      "lifetime fit, the radar's catch by hour, the discharge clock and its check, the age and survival tables, the "
      "genuine-share likelihood and the estimates it was preferred to, the lane fits, and the rebuilds.\n")

    w("## Step-by-Step\n")
    w("**Independent step 1: the share of each sector's 2021 to 2026 genuine discharges the radar reported**\n")
    w("1. Fitted the slick lifetime to `slick_tracking_log.csv` (%s finds, %s looks on station and on later sorties "
      "within %d hours). A find is a slick alive at a random sortie time, so each find's looks follow its remaining "
      "life, seen %s of the time per the operations manual. The log-logistic law is best by AIC, the lognormal "
      "%s behind; Weibull, gamma and exponential fit far worse (%s to %s behind) but give the same tiers. Mean "
      "life %s h, %s of slicks under an hour." % (
          c(s1["finds"]), c(s1["looks"]), int(F["conventions"]["tracking hours"]), "%.2f" % s1["sighting rate"],
          s1["aic over best"]["lognormal"], min(s1["aic over best"][f] for f in ("weibull", "gamma", "exp")),
          max(s1["aic over best"][f] for f in ("weibull", "gamma", "exp")), s1["mean life h"],
          "%.4f" % s1["under an hour"]))
    w("2. From `radar_scenes_2021_2026.csv` (usable at %s to %s m/s, a live slick reported %s of the time per the "
      "handbook), worked out each sector's chance of reporting a counted discharge made at each hour of the day. "
      "A discharge just before the dawn or dusk pass is usually caught; one made after the dusk pass waits about "
      "ten hours and is caught far less often." % ("%g" % s1["wind window"][0], "%g" % s1["wind window"][1], s1["report chance"]))
    w("3. Took the named ships' passage hours on the scene date from `ais_matching_runs.csv` in 1-hour bins and "
      "netted the chance names: with a sector's shifted-date rate c, its truly named alerts are (named - c x "
      "alerts) / (1 - c), and c times the alerts not truly named come off, spread over the shifted runs' passage "
      "hours. Each sector's netted hours over its catch at that hour, summed, give the clock: %s of discharges at 18 "
      "to 21 h. Read as they come, the caught hours put %s at 15 to 18 h and give Brannock Deep %s and Glasson "
      "Outer %s; discharges at any hour give %s and %s." % (
          s1["clock 18 to 21"], s1["caught 15 to 18"], f4(s1["catch caught hours"]["Brannock Deep"]),
          f4(s1["catch caught hours"]["Glasson Outer"]), f4(s1["catch any hour"]["Brannock Deep"]),
          f4(s1["catch any hour"]["Glasson Outer"])))
    w("4. Checked the clocks against the named alerts' mean age at first report, netted the same way (their ages "
      "less c times the alerts not truly named times the shifted runs' mean age, over the truly named alerts): "
      "observed %s h, the inverse-catch clock predicts %s h, the caught hours %s h and any hour %s h." % (
          "%.2f" % fa["observed"], "%.2f" % fa["golden"], "%.2f" % fa["rivals"]["the caught hours read as the clock"],
          "%.2f" % fa["rivals"]["discharges at any hour"]))
    w("5. Result: the share of genuine discharges the radar reported, Brannock Deep %s (%s), Glasson Outer %s (%s).\n"
      % (g("F1"), b("F1"), g("F2"), b("F2")))

    w("**Independent step 2: the share of each sector's 2021 to 2026 radar alerts that were genuine discharges**\n")
    w("1. Dropped the %d re-processed deliveries in `radar_alerts_2021_2026.csv` by alert id and read each alert's "
      "named status from the scene-date run in `ais_matching_runs.csv`. The twenty shifted-date runs give each "
      "sector's chance of naming a ship by accident (Avon Lane %s, Dunmore Lane %s)." % (
          F["dedup"], f4(s2["chance rate"]["Avon Lane"]), f4(s2["chance rate"]["Dunmore Lane"])))
    w("2. Built the age of a genuine slick at its first report from the named alerts' report time less the passage "
      "time, the chance names' ages netted with the shifted-date offsets: mean %s h. With the tracking log's "
      "lifetime law, averaged over the age law, a genuine slick at its first report is still there after 1 to 4 "
      "hours with chance %s to %s (%s to %s at the mean age of %s h)." % (
          "%.2f" % s2["age mean h"], "%.3f" % s2["survival given age 1 to 4 h"][0],
          "%.3f" % s2["survival given age 1 to 4 h"][3], "%.3f" % jf["survival at the mean age 1 to 4 h"][0],
          "%.3f" % jf["survival at the mean age 1 to 4 h"][3], "%.2f" % s2["age mean h"]))
    w("3. Joined `verification_flights.csv`: flights went to %s to %s of named alerts against %s to %s of unnamed "
      "ones, so the slicks found are mostly named ones. Taken as they come they give a naming rate of %s and genuine "
      "shares of %s (Avon Lane) and %s (Dunmore Lane)." % (
          min(tn), max(tn), min(tu), max(tu), "%.3f" % s2["naming rate as they come"], f4(r2["rigorous"]["F3"]),
          f4(r2["rigorous"]["F4"])))
    w("4. Fitted one likelihood over every alert's named status, each sector's shifted-date runs and every flight's "
      "outcome: an alert is genuine with its sector's share, a genuine alert names a ship at the naming rate plus "
      "chance and a look-alike by chance only, and a flown genuine slick is found at the find chance times its "
      "survival over the delay given its age. Flights enter given the named status, so the tasking drops out. "
      "Naming rate %s, find chance %s. The tasking-weighted naming rate alone (%s) gives %s and %s but leaves the "
      "flights' NIL outcomes and delays unused." % (
          "%.3f" % s2["naming rate"], "%.3f" % s2["find chance"], "%.3f" % s2["naming rate tasking-weighted"],
          f4(r2["tasking"]["F3"]), f4(r2["tasking"]["F4"])))
    w("5. Result: the share of alerts that were genuine discharges, Avon Lane %s (%s), Dunmore Lane %s (%s).\n" % (
        g("F3"), b("F3"), g("F4"), b("F4")))

    w("**Independent step 3: each sector's 2027 vessel transits**\n")
    w("1. Summed `ais_monthly_transits.csv` by sector and lane code, keeping the %d receiver-outage months as "
      "filled from the neighbouring station." % s3["filled lane rows"])
    w("2. Treated CRK-N and DML-NI as one northbound stream, per the July 2025 notice to mariners. DML-NI's share of "
      "it rose from %s in July 2025 to %s in December 2026 and is still rising." % (
          "%.3f" % s3["offshore share by month"][0][1], "%.3f" % s3["offshore share last month"]))
    w("3. Fitted the log monthly counts of CRK-S, DML and the northbound stream each on an intercept, 12 and "
      "6-month harmonics and a linear trend by least squares over 2021 to 2026, back-transformed with the mean of "
      "the exponentiated residuals: the stream carries %s in 2027. DML-NI's share is a least-squares line of its "
      "logit on months since July 2025, read for each 2027 month and applied to that month's fitted stream; it "
      "averages %s over 2027." % (
          c(s3["northbound flow 2027"]), "%.3f" % s3["offshore share 2027 mean"]))
    w("4. The usual model, each sector's total as log monthly counts on twelve monthly dummies, a linear trend and "
      "a step from July 2025, least squares, back-transformed the same way, averages the first eighteen months of "
      "the move: Carrick Inshore %s, Dunmore Lane %s." % (
          c(s3["level step"]["Carrick Inshore"]), c(s3["level step"]["Dunmore Lane"])))
    w("5. Result: transits in 2027, Carrick Inshore %s (%s), Dunmore Lane %s (%s).\n" % (
        g("F5"), b("F5"), g("F6"), b("F6")))

    w("**Combine**\n")
    w("Each sector's expected genuine discharges in 2027 are its 2021 to 2026 alerts times its genuine share, times "
      "the share of slicks lasting an hour or more over the radar's share of all slicks, per 2021 to 2026 transit, "
      "times its 2027 transits (policy 3.5), against 75 and 150: %s. Each step left out alone moves the call: the "
      "any-hour clock files Avon Lane %s and Glasson Outer %s weekly and Brannock Deep %s and Dunmore Lane %s radar "
      "only; every genuine slick named files the same four lower (%s, %s, %s, %s); the level step files Dunmore "
      "Lane %s radar only and Carrick Inshore %s weekly. Every admitted form of each step crossed with the "
      "others' (%d combinations: the lifetime laws and clock bins, the likelihood's variants, the share paths and "
      "season forms) keeps the call, but the margin is thin: Dunmore Lane sits %s over the line at 75 and runs "
      "from %s to %s across them (%s to %s with half the shifted-date runs), its lowest %s above the line." % (
          "; ".join("%s %s, %s" % (n, "%.1f" % S[n]["discharges 2027"], S[n]["tier"]) for n in S),
          lat["S1"]["Avon Lane"], lat["S1"]["Glasson Outer"], lat["S1"]["Brannock Deep"], lat["S1"]["Dunmore Lane"],
          lat["S2"]["Avon Lane"], lat["S2"]["Glasson Outer"], lat["S2"]["Brannock Deep"], lat["S2"]["Dunmore Lane"],
          lat["S3"]["Dunmore Lane"], lat["S3"]["Carrick Inshore"], ar["combinations"], S["Dunmore Lane"]["margin"],
          "%.1f" % ar["by sector"]["Dunmore Lane"][0], "%.1f" % ar["by sector"]["Dunmore Lane"][1],
          "%.1f" % ar["Dunmore Lane half runs"][0], "%.1f" % ar["Dunmore Lane half runs"][1],
          "%.1f" % ar["Dunmore Lane gap to 75"][0]))
    w("")

    w("## Alternative Answers / Paths\n")
    f1r, f2r = G["F1"]["family range"], G["F2"]["family range"]
    w("Valid routes:")
    w("1. The lognormal lifetime law (admitted at %s behind) and the clock on 2 or 3-hour bins or on half the "
      "shifted-date runs: Brannock Deep %s to %s, Glasson Outer %s to %s, the same tiers." % (
          s1["aic over best"]["lognormal"], f4(f1r[0]), f4(f1r[1]), f4(f2r[0]), f4(f2r[1])))
    w("2. The likelihood with the lognormal law, the find chance held at the manual's %s, the age law on 2 or "
      "3-hour bins, or half the shifted-date runs: Avon Lane %s to %s, Dunmore Lane %s to %s, the same tiers." % (
          "%.2f" % s1["sighting rate"], f4(min(v["F3"] for v in v2)), f4(max(v["F3"] for v in v2)),
          f4(min(v["F4"] for v in v2)), f4(max(v["F4"] for v in v2))))
    w("3. The likelihood with a flown slick's survival taken from a random find's remaining life instead of its "
      "age at the report: Avon Lane %s and Dunmore Lane %s with the find chance fitted, %s and %s at %s, the same "
      "tiers." % (f4(r2["eq_fit"]["F3"]), f4(r2["eq_fit"]["F4"]), f4(r2["eq_090"]["F3"]), f4(r2["eq_090"]["F4"]),
                  "%.2f" % s1["sighting rate"]))
    bt = s3["battery"]
    w("4. The offshore share on a Gompertz or complementary log-log path (each a least-squares line of the "
      "transformed share, as the logit is), or twelve monthly dummies for the season: "
      "Carrick Inshore %s to %s, Dunmore Lane %s to %s, the same tiers." % (
          c(min(v["Carrick Inshore"] for v in bt.values())), c(max(v["Carrick Inshore"] for v in bt.values())),
          c(min(v["Dunmore Lane"] for v in bt.values())), c(max(v["Dunmore Lane"] for v in bt.values()))))
    w("5. The naming rates alone, the found slicks weighted by the inverse of their alert's flight rate: Avon Lane "
      "%s and Dunmore Lane %s, the same tiers, outside both bands; the prompt asks for the estimate that uses every "
      "part of the record that bears on the figure, and this one leaves the flights' NIL outcomes, their delays and "
      "the ages unused." % (f4(r2["tasking"]["F3"]), f4(r2["tasking"]["F4"])))
    lw = jf["lifetime laws"]
    bad = ("weibull", "gamma", "exp")
    w("6. The Weibull, gamma or exponential lifetime law, which fit the tracking log far worse: Brannock Deep %s to "
      "%s, Glasson Outer %s to %s, the same tiers.\n" % (
          f4(min(lw[x]["F1"] for x in bad)), f4(max(lw[x]["F1"] for x in bad)), f4(min(lw[x]["F2"] for x in bad)),
          f4(max(lw[x]["F2"] for x in bad))))

    def mv(d):
        return jn(["%s %s" % (a, t) for a, t in sorted(d.items())]) if d else "the same tiers"
    ps = jf["naming rate per sector"]
    w("Tempting wrong approaches:")
    w("1. The found slicks taken as they come for the naming rate (%s): Avon Lane %s and Dunmore Lane %s, Avon Lane "
      "and Glasson Outer weekly, Brannock Deep and Dunmore Lane radar only. Ruled out by a data check: "
      "`verification_flights.csv` joined to the scene-date runs shows flights went to %s to %s of named alerts and "
      "%s to %s of unnamed ones, so the found slicks are selected on being named. One naming rate per sector in the "
      "same likelihood (Avon Lane %s, Dunmore Lane %s; Dunmore Lane %s discharges, radar only) is ruled out by the "
      "prompt's rule to take the estimate that uses every part of the record that bears on the figure: one rate "
      "uses every sector's flights, while Dunmore Lane's own rests on its %d flights and stops at %s, and the record "
      "does not tell the rates apart (seven rates against one: likelihood ratio %s on %d degrees of freedom, p %s); "
      "the operations manual runs the same matching tool on every alert." % (
          "%.3f" % s2["naming rate as they come"], f4(r2["rigorous"]["F3"]), f4(r2["rigorous"]["F4"]),
          min(tn), max(tn), min(tu), max(tu), f4(ps["F3"]), f4(ps["F4"]), "%.1f" % ps["totals"]["Dunmore Lane"],
          ps["Dunmore Lane flights"], "%.3f" % ps["rates"]["Dunmore Lane"], "%.2f" % ps["likelihood ratio"], ps["df"],
          "%.2f" % ps["p"]))
    cb = jf["clock bins"]
    pc = jf["clock per sector"]
    w("2. The named passage hours read as the hours ships discharge: Brannock Deep %s and Glasson Outer %s, the "
      "same four sectors a tier low. Ruled out by a data check: that clock predicts a mean age at first report of "
      "%s h for the named alerts against %s h observed; the inverse-catch clock predicts %s h. The same check rules "
      "out the clock on 4-hour bins (%s and %s; %s), which predicts %s h; 6-hour bins (%s and %s, %s) pool hours "
      "whose catch differs (Brannock Deep's runs from %s to %s within 12 to 18 h), and the clock on its "
      "quarter-hour points with no bins gives %s and %s. One clock per sector (Brannock Deep %s, Glasson Outer %s; "
      "Dunmore Lane %s and %s discharges, radar only) is ruled out by the prompt's same rule: the pooled clock uses "
      "every sector's names, while Dunmore Lane's own rests on %s truly named alerts. A level step in the transits "
      "at July 2025 (Carrick Inshore %s, Dunmore Lane %s; %s), or DML-NI's share held at its December 2026 level "
      "of %s (Carrick Inshore %s, Dunmore Lane %s, %s), is ruled out by the record itself: DML-NI's share of the "
      "northbound stream is still rising in its last month.\n" % (
          f4(r1["the caught hours read as the clock"]["F1"]), f4(r1["the caught hours read as the clock"]["F2"]),
          "%.2f" % fa["rivals"]["the caught hours read as the clock"], "%.2f" % fa["observed"], "%.2f" % fa["golden"],
          f4(cb["4 h"]["F1"]), f4(cb["4 h"]["F2"]), mv(cb["4 h"]["moved"]), "%.2f" % cb["4 h"]["predicted age h"],
          f4(cb["6 h"]["F1"]), f4(cb["6 h"]["F2"]), mv(cb["6 h"]["moved"]),
          "%.3f" % cb["Brannock Deep catch 12 to 18 h"][0], "%.3f" % cb["Brannock Deep catch 12 to 18 h"][1],
          f4(cb["no bins"]["F1"]), f4(cb["no bins"]["F2"]), f4(pc["F1"]), f4(pc["F2"]),
          f4(pc["sectors"]["Dunmore Lane"]["catch"]), "%.1f" % pc["totals"]["Dunmore Lane"],
          "%.1f" % pc["sectors"]["Dunmore Lane"]["own names"],
          c(s3["level step"]["Carrick Inshore"]), c(s3["level step"]["Dunmore Lane"]), mv(F["lattice moved"]["S3"]),
          "%.3f" % s3["offshore share last month"], c(r3[lm]["F5"]), c(r3[lm]["F6"]), mv({a: t for a, t in r3[lm]["call"].items()
                                                                  if t != F["call"][a]})))
    return "\n".join(out)


def write():
    F = json.load(open(os.path.join(HERE, "figures.json")))
    with open(os.path.join(TASK, "submission.md"), "w", encoding="utf-8") as f:
        f.write(text(F))
    return F


if __name__ == "__main__":
    write()
    print("submission.md written")
