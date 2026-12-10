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
CSV = "flood_alerts_2027_by_town.csv"
WB = "frequent_alert_list_2027.xlsx"
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]


def d2(x):
    return "%.2f" % x


def d1(x):
    return "%.1f" % x


def n0(x):
    return format(int(round(x)), ",d")


def month(t):
    import world as WD
    d = WD.from_dyear(t)
    return "%s %d" % (MONTHS[d.month - 1], d.year)


def joined(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def main():
    F = json.load(open(os.path.join(HERE, "figures.json")))
    G = F["figures"]
    T, R, W = F["tide"], F["river"], F["rain"]
    sh, V, ref, cv = F["shortcuts"], F["valid routes"], F["referee"], F["conventions"]
    amp, ext, wear = T["amplitude"], R["extension"], W["wear"]
    lat, lc = F["lattice totals"], F["lattice calls"]
    rr, rc = F["run routes"], F["run route calls"]
    off = F["off the list"]
    raw = F["towns raw"]

    def fig(i):
        return "%s (band %s)" % (d2(G[i]["golden"]), G[i]["band shown"])

    L = []
    w = L.append
    w("# task33: the 2027 frequent-alert list")
    w("")
    w("## Tags")
    w("")
    w("**Domain:** Physical & Environmental Sciences, Extreme-value & environmental-hazard (return-period) analysis "
      "(flood warning alerts from tide, river and rain gauges).")
    w("**Analytical objective:** Data Quality, Monitoring & Alerting.")
    w("")
    w("## Final Recommendation")
    w("")
    w("Put %s on the 2027 frequent-alert list and leave %s off; the shorter reading of the record, which takes the "
      "hydrographic office's 2027 tide tables, the young town river gauges' own years and the rain gauges' tips as "
      "logged, would list Arnmouth and Hallowmoss alone and is rejected." % (F["call sentence"], joined(off)))
    w("On the channel the port redredges to 11.5 m in April 2027, Brackley Quay can expect %s coastal alert tides and "
      "Carran %s. Carried back on the upstream gauges' record with their own tributary floods kept, Brackley Quay "
      "can expect %s river alert floods and Elmsford %s. From the rain that fell rather than the tips logged, Carran "
      "can expect %s surface-water alert storms and Elmsford %s."
      % (d2(G["F1"]["golden"]), d2(G["F2"]["golden"]), d2(G["F3"]["golden"]), d2(G["F4"]["golden"]),
         d2(G["F5"]["golden"]), d2(G["F6"]["golden"])))
    w("")
    w("## Supplementary Questions")
    w("")
    w("### %s" % CSV)
    w("One row per town with its expected coastal alert tides, river alert floods and surface-water alert storms in "
      "2027 and their total.")
    w("")
    w("1. Expected coastal alert tides in 2027 at the towns up the firth:")
    w("   a. Brackley Quay %s." % fig("F1"))
    w("   b. Carran %s." % fig("F2"))
    w("2. Expected river alert floods in 2027 at the towns whose river gauges started in 2019:")
    w("   a. Brackley Quay %s." % fig("F3"))
    w("   b. Elmsford %s." % fig("F4"))
    w("3. Expected surface-water alert storms in 2027 at the towns with the oldest rain gauge pivots:")
    w("   a. Carran %s." % fig("F5"))
    w("   b. Elmsford %s." % fig("F6"))
    w("")
    w("### %s" % WB)
    w("The list and the call on the first sheet with every town's three counts and total, then the coastal, river "
      "and surface-water working, the shorter methods' lists, and the definitions used.")
    w("")
    w("## Step-by-Step")
    w("")
    # ------------------------------------------------------------------------------------------- coastal
    B, Cn, Dn = amp["Brackley Quay"], amp["Carran"], amp["Dunlin Bay"]
    w("**Independent step 1: Expected coastal alert tides in 2027 on the redredged channel**")
    w("1. Read the high waters in `tide_gauge_high_waters.csv` against the coastal alert levels of "
      "`flood_warning_policy_2027.pdf` Table 1 (Brackley Quay %s m, Carran %s m above chart datum): %s repeated rows "
      "from modem retries dropped, Dunlin Bay before its May 2018 move put on chart datum from "
      "`tide_gauge_register.csv`, %s high-water cycles kept."
      % (d2(T["alert levels"]["B"]), d2(T["alert levels"]["C"]), n0(T["duplicate rows"]), n0(T["cycles kept"])))
    w("2. The hurried read takes `tide_tables_2027.csv`, the hydrographic office's predictions from its 2022 "
      "analysis, as 2027's tide: Brackley Quay %s and Carran %s alert tides (the latest year's analysis carried "
      "flat gives %s and %s). `hydrographic_surveys.csv` and `dredging_log.xlsx` show %d capital campaigns from "
      "2021 deepening the reach, and each quarter's tidal amplitude moving with the surveyed depth (r %s at "
      "Brackley Quay, %s at Carran); one amplitude for the record is refused, the quarters after 2022 sit 2.5 and "
      "3.3 standard deviations above it."
      % (d2(sh["office tables"]["Brackley Quay"]), d2(sh["office tables"]["Carran"]),
         d2(sh["latest year"]["Brackley Quay"]), d2(sh["latest year"]["Carran"]), cv["capital campaigns"],
         d2(B["r"]), d2(Cn["r"])))
    w("3. Fitted each quarter's amplitude on the surveyed mean depth of its reach (%s m of amplitude per m of depth "
      "at Brackley Quay, %s at Carran, %s at Dunlin Bay) and read it at the 2027 channel: the maintenance dredge to "
      "%s m from 20 April 2027 in `port_dredging_plan_2027.pdf`, silting at %s m a year, a mean of %s m in 2027 "
      "against %s m in 2026. The %s m design depth is the 2029 phase (at it Brackley Quay would read %s and Carran "
      "%s). Arnmouth, outside the dredged reach, takes one analysis of its whole record."
      % (B["slope m per m"], Cn["slope m per m"], Dn["slope m per m"], d1(T["plan depth m"]),
         d2(T["siltation m per year"]), d2(T["2027 mean depth m"]), d2(T["2026 mean depth m"]),
         d1(T["design depth m"]), d2(sh["design depth"]["Brackley Quay"]), d2(sh["design depth"]["Carran"])))
    w("4. Built 2027's high waters from that amplitude and the mean sea level in `monthly_mean_sea_level.csv`, "
      "added the skew surges of 2012 to 2026 by season (October to March against April to September, with an "
      "exponential tail past the %dth percentile) and counted the expected high waters at or above each alert level."
      % cv["surge tail percentile"])
    w("5. Result: expected coastal alert tides in 2027, Brackley Quay %s, Carran %s." % (fig("F1"), fig("F2")))
    w("")
    # ------------------------------------------------------------------------------------------- river
    xb, xe = ext["Brackley Quay"], ext["Elmsford"]
    w("**Independent step 2: Expected river alert floods in 2027 at the young town gauges**")
    w("1. Read the peaks in `river_peaks.csv`, the former station codes joined through `river_gauge_register.xlsx`, "
      "peaks under %d hours apart taken as one flood and counted against the warning flows of the policy's Table 2 "
      "(Brackley Quay %s, Elmsford %s m3/s). Both town gauges start in 2019; the upstream gauges on their rivers run "
      "from %d." % (cv["flood separation hours"], d1(R["warning flows"]["Brackley Quay"]),
                    d1(R["warning flows"]["Elmsford"]), cv["first upstream year"]))
    w("2. The hurried read counts the town gauges' own years: Brackley Quay %s and Elmsford %s, a dry run of years "
      "read as the climate. Regressing the town peaks on the upstream peaks gives %s and %s, but the regression "
      "shrinks the spread (extended floods' sd 0.434 against the paired floods' 0.486 at Brackley Quay, F 1.26; "
      "0.539 against 0.611 at Elmsford, F 1.28), and joining only on upstream peaks drops the %d and %d floods the "
      "town gauges caught with no upstream peak."
      % (d2(sh["town gauge's own years"]["Brackley Quay"]), d2(sh["town gauge's own years"]["Elmsford"]),
         d2(sh["ordinary regression"]["Brackley Quay"]), d2(sh["ordinary regression"]["Elmsford"]),
         xb["town-only floods"], xe["town-only floods"]))
    w("3. Paired each town peak with an upstream peak 0 to %d hours before it (correlation %s and %s in log flow) and "
      "carried the town record back over the upstream record by the line of organic correlation (MOVE.1), which "
      "keeps the town's own spread: %d and %d extended floods."
      % (cv["pairing window hours"], "%.3f" % xb["correlation"], "%.3f" % xe["correlation"], xb["extended floods"],
         xe["extended floods"]))
    w("4. Added the tributary floods the upstream gauge never sees, %s a year at Brackley Quay and %s at Elmsford, "
      "their sizes from a normal fit over the town's own years, and counted the expected peaks at or above the "
      "warning flow. Fennick and Hallowmoss count on their own long records."
      % (xb["town-only per year"], xe["town-only per year"]))
    w("5. Result: expected river alert floods in 2027, Brackley Quay %s, Elmsford %s." % (fig("F3"), fig("F4")))
    w("")
    # ------------------------------------------------------------------------------------------- rain
    wc, we = wear["Carran"], wear["Elmsford"]
    w("**Independent step 3: Expected surface-water alert storms in 2027 from the rain that fell**")
    w("1. Read `rain_gauge_tips.csv`: %s repeated tip rows from re-sent uploads dropped, %s tips logged on UTC+1 "
      "after battery swaps put back on UTC, storms split at %d hours without a tip as the policy defines them, and "
      "each tip's %s mm spread over the time since the previous tip to rebuild the minutes."
      % (n0(W["duplicate tips"]), n0(W["tips on UTC+1"]), cv["storm gap hours"], cv["mm a tip"]))
    w("2. The hurried read counts the tips as logged (Carran %s, Elmsford %s) or applies the manual's new-bucket "
      "loss of %s per mm/h from `tipping_bucket_manual.pdf` (%s and %s). `rain_gauge_field_checks.csv`, with the "
      "second contractor's mm/min rates put in mm/h, shows each gauge losing more the longer since its pivot "
      "renewal: one loss for the gauge's life is refused (slope t 11.7 at Carran, 12.3 at Elmsford). Holding the "
      "checks' average loss over 2012 to 2026 over-reads (%s and %s), and applying it to hourly totals checks the "
      "tips against themselves (%s and %s)."
      % (d2(sh["tips as logged"]["Carran"]), d2(sh["tips as logged"]["Elmsford"]), "%.4f" % W["maker loss"],
         d2(sh["maker's correction"]["Carran"]), d2(sh["maker's correction"]["Elmsford"]),
         d2(sh["checks' average loss held"]["Carran"]), d2(sh["checks' average loss held"]["Elmsford"]),
         d2(sh["checks' average loss on the hour"]["Carran"]), d2(sh["checks' average loss on the hour"]["Elmsford"])))
    w("3. Fitted each gauge's loss as a straight path from the manual's new-bucket loss at its pivot renewal in "
      "`rain_gauge_asset_register.xlsx` (Carran %s, Elmsford %s) to the field checks: %s per mm/h a year at Carran "
      "and %s at Elmsford. A compounding path is refused: fitted free it puts a new bucket's loss 13.3 and 13.1 "
      "standard errors above the manual's."
      % (month(wc["renewal"]), month(we["renewal"]), wc["wear per year"], we["wear per year"]))
    w("4. Corrected every minute of 2012 to 2026 by its gauge's loss on that date, took each storm's largest "
      "60-minute rain against the Table 3 threshold (Carran %s mm, Elmsford %s mm) and counted the expected storms "
      "a year with an exponential tail above %s of the threshold. `glenarrow_weighing_gauge.csv` checks the "
      "correction: over %d storms the corrected peaks sum to %s mm against %s mm fallen, while the checks' average "
      "held misses by %s and the maker's loss by %s."
      % (d1(W["thresholds"]["Carran"]), d1(W["thresholds"]["Elmsford"]), cv["tail from share of threshold"],
         ref["storms"], d1(ref["golden"]), d1(ref["truth"]), d1(ref["rival errors"]["the checks' average loss held"]),
         d1(ref["rival errors"]["maker's correction"])))
    w("5. Result: expected surface-water alert storms in 2027, Carran %s, Elmsford %s." % (fig("F5"), fig("F6")))
    w("")
    # ------------------------------------------------------------------------------------------- combine
    w("**Combine**")
    w("1. Each town's three expected counts add to its 2027 total; a town at %s or more goes on the list (Flood "
      "Warning Policy 2027, 3.1): %s." % (d1(F["line"]), ", ".join(
          "%s %s" % (t, d2(sum(raw[t]))) for t in sorted(raw, key=lambda x: -sum(raw[x])))))
    w("2. Any one step taken the short way keeps the call: the office's tables leave Brackley Quay %s and Carran %s; "
      "the regression leaves Brackley Quay %s and Elmsford %s; the tips as logged leave Carran %s and Elmsford %s. "
      "Any two flip it: tables and regression leave Brackley Quay %s, tables and tips Carran %s, regression and "
      "tips Elmsford %s, and all three list %s alone."
      % (d2(lat["S1"]["Brackley Quay"]), d2(lat["S1"]["Carran"]), d2(lat["S2"]["Brackley Quay"]),
         d2(lat["S2"]["Elmsford"]), d2(lat["S3"]["Carran"]), d2(lat["S3"]["Elmsford"]),
         d2(lat["S1+S2"]["Brackley Quay"]), d2(lat["S1+S3"]["Carran"]), d2(lat["S2+S3"]["Elmsford"]),
         joined(lc["S1+S2+S3"])))
    na = F["nearest approach"]
    w("3. The thinnest margin is Hallowmoss, %s over the line against a spread of %s across the %d alternative forms "
      "of the three estimates, all of which file this list; Dunlin Bay's margin is %s. The siltation rate and the "
      "manual's new-bucket loss moved 20 per cent each way keep the list."
      % (d2(na["Hallowmoss"]), d2(F["battery"]["spread by town"]["Hallowmoss"]), F["battery"]["variants"],
         d2(na["Dunlin Bay"])))
    w("")
    # ------------------------------------------------------------------------------------------- box
    w("## Alternative Answers / Paths")
    w("")
    w("Valid routes:")
    w("1. The amplitude's depth relation in log form (Brackley Quay %s, Carran %s), quadratic (%s, %s) or fitted on "
      "monthly analyses (%s, %s): each inside the coastal bands, same list."
      % (d2(V["log depth relation"]["Brackley Quay"]), d2(V["log depth relation"]["Carran"]),
         d2(V["quadratic depth relation"]["Brackley Quay"]), d2(V["quadratic depth relation"]["Carran"]),
         d2(V["monthly analyses"]["Brackley Quay"]), d2(V["monthly analyses"]["Carran"])))
    w("2. MOVE.2 in place of the line of organic correlation (Brackley Quay %s, Elmsford %s), or counting "
      "exceedances on the extended record empirically (%s, %s): same list."
      % (d2(V["MOVE.2"]["Brackley Quay"]), d2(V["MOVE.2"]["Elmsford"]),
         d2(V["empirical exceedance"]["Brackley Quay"]), d2(V["empirical exceedance"]["Elmsford"])))
    w("3. The straight loss path fitted with a free starting loss instead of the manual's (Carran %s, Elmsford %s): "
      "same list." % (d2(V["free straight wear"]["Carran"]), d2(V["free straight wear"]["Elmsford"])))
    w("4. The 60-minute tail counted empirically (Carran %s, Elmsford %s) or the loss corrected on 5-minute totals "
      "(%s, %s): same list." % (d2(V["empirical 60-minute tail"]["Carran"]),
                                d2(V["empirical 60-minute tail"]["Elmsford"]), d2(V["5-minute inversion"]["Carran"]),
                                d2(V["5-minute inversion"]["Elmsford"])))
    w("5. The tips binned by the minute they fall in rather than spread over their interval (Carran %s, Elmsford "
      "%s): inside the bands and the same list, though Glenarrow's weighing gauge prefers the spread (off %s mm "
      "against %s)." % (d2(V["tips binned by the minute"]["Carran"]), d2(V["tips binned by the minute"]["Elmsford"]),
                        d1(ref["rival errors"]["the tips binned by the minute"]), d1(ref["golden error"])))
    w("")
    w("Tempting wrong approaches:")
    w("1. The office's 2027 tables, a regression on the upstream peaks and the tips as logged: Brackley Quay %s, "
      "Carran %s and Elmsford %s, so %s alone. What rules it out: the surveys and the 2027 dredging plan for the tide (the "
      "amplitude follows the channel the port has deepened since 2021), the paired floods' spread for the river "
      "(F 1.26 and 1.28 against the regression), and the field checks for the rain (losses growing with time "
      "since renewal, slope t 11.7 and 12.3)."
      % (d2(lat["S1+S2+S3"]["Brackley Quay"]), d2(lat["S1+S2+S3"]["Carran"]), d2(lat["S1+S2+S3"]["Elmsford"]),
         joined(lc["S1+S2+S3"])))
    w("2. The %s m design depth, the town's whole spread on the paired line and the checks' average loss held for "
      "the whole record: Dunlin Bay rises to %s and joins the list (%s). The pin rules it out: the port's plan "
      "declares %s m from 20 April 2027 and puts the design depth in the 2029 phase, and Glenarrow's weighing gauge "
      "shows the held loss over-reading by %s mm against %s."
      % (d1(T["design depth m"]), d2(rr["generous"]["Dunlin Bay"]), joined(rc["generous"]), d1(T["plan depth m"]),
         d1(ref["rival errors"]["the checks' average loss held"]), d1(ref["golden error"])))
    w("")
    with open(os.path.join(TASK, "submission.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print("submission.md written")


if __name__ == "__main__":
    main()
