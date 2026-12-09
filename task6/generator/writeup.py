"""submission.md, the answer blocks, drafted from generator/figures.json so that every figure in them is one the
generator wrote (figures_check.py). The How is each model stumped? block is written by /triage-runs once both
responses are saved, and kept here when it exists.

    python3 task6/generator/writeup.py
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
FIG = json.load(open(os.path.join(HERE, "figures.json")))
A = ("Bryn Heulog", "Cwm Tawel", "Glan-y-Don", "Maes Derw", "Pen-y-Bryn", "Tan-y-Coed")
WORD = {1: "one", 2: "two", 3: "three", 4: "four", 13: "thirteen", 14: "fourteen", 15: "fifteen", 16: "sixteen",
        17: "seventeen", 18: "eighteen", 19: "nineteen", 21: "twenty-one"}


def n(x, k=1):
    s = ("{:,.%df}" % k).format(x)
    return s


def band(step, a):
    lo, hi = FIG["bands"][step][a]
    return "%s to %s" % (n(lo), n(hi))


def eng(d):
    return ", ".join("%s %s" % (a, WORD[d[a]]) for a in A)


def total(d):
    return WORD[sum(d[a] for a in A)]


def rng_vals(vals):
    return "%s to %s" % (n(min(vals)), n(max(vals)))


def rng_of(step, a, forms):
    return rng_vals([FIG["forms"][step][f][a] for f in forms])


ROUTE_NAME = {"each area's own cohorts and profile": "step 3 area by area",
              "a level for each area fitted jointly": "step 1 with a level for each area",
              "the returning boilers' makes only": "step 1 on the returning boilers' makes",
              "the 2026 checks only": "step 2 on the 2026 checks",
              "the 2024 to 2026 checks": "step 2 on the 2024 to 2026 checks",
              "the 2025 to 2026 checks": "step 2 on the 2025 and 2026 checks",
              "continuous time on one-year age bands": "step 1 in continuous time",
              "monthly cohorts, own level from six months": "step 3 by commissioning month",
              "monthly cohorts, own level from three months": "step 3 by commissioning month"}


def blocks():
    s1w, s2w, s3w = FIG["step1 working"], FIG["step2 working"], FIG["step3 working"]
    f1, f2, f3 = FIG["forms"]["step1"], FIG["forms"]["step2"], FIG["forms"]["step3"]
    lat, routes = FIG["lattice"], FIG["routes"]
    r1, r2, r3 = FIG["step1 replacements"], FIG["step2 repairs"], FIG["step3 call-outs"]
    fifth = s1w["removals by fifth chi-square"]
    out = []
    w = out.append
    w("## Tags\n")
    w("**Domain:** General Statistics & Data Science (missing data, censoring and measurement error).")
    w("**Analytical objective:** Descriptive & Distribution Analysis.")
    w("**Task type:** workforce establishment from three estimated job streams, each read at the 2027 condition.\n")
    w("## Final Recommendation\n")
    w("Staff the in-house heating service with fifteen engineers in 2027, three each in Glan-y-Don, Pen-y-Bryn and "
      "Tan-y-Coed and two each in Bryn Heulog, Cwm Tawel and Maes Derw, rather than the split that puts the third "
      "engineer in Maes Derw instead of Glan-y-Don. Glan-y-Don should expect to replace %s of its returning heat "
      "lease boilers in 2027. Pen-y-Bryn's and Tan-y-Coed's safety checks should raise %s and %s repairs, and Maes "
      "Derw's heat pumps should bring %s call-outs.\n" % (n(r1["Glan-y-Don"]), n(r2["Pen-y-Bryn"]),
                                                        n(r2["Tan-y-Coed"]), n(r3["Maes Derw"])))
    keep = existing_stump_block()
    if keep:
        w(keep.rstrip() + "\n")
    w("## Supplementary Questions\n")
    w("### area_jobs_2027.csv\n")
    w("One row per lettings area: the returning boilers it should expect to replace, the repairs its checks raise, "
      "its heat-pump call-outs and its engineers.\n")
    w("1. How many of the returning heat lease boilers should each area expect to replace in 2027?")
    for k, a in enumerate(A):
        w("   %s. %s: %s replacements (band %s)" % ("abcdef"[k], a, n(r1[a]), band("1", a)))
    w("")
    w("2. How many repairs will each area's 2027 safety checks raise?")
    for k, a in enumerate(A):
        w("   %s. %s: %s repairs (band %s)" % ("abcdef"[k], a, n(r2[a]), band("2", a)))
    w("")
    w("3. How many call-outs will each area's heat pumps already fitted bring in 2027?")
    for k, a in enumerate(A):
        w("   %s. %s: %s call-outs (band %s)" % ("abcdef"[k], a, n(r3[a]), band("3", a)))
    w("")
    w("### heating_engineers_2027.xlsx\n")
    w("The recommendation and the engineers by area on the first sheet, then a sheet of working for each kind of "
      "job and a sheet of what the quicker readings give.\n")
    w("## Step-by-Step\n")
    w("### Independent step 1: the returning heat lease boilers each area should expect to replace in 2027\n")
    ab = s1w["age bands"]
    ff = s1w["from the fitting year"]
    w("1. From `boiler_register_2016_2026.csv` built the boiler-years at risk: each boiler from the year after its "
      "fitting (no boiler on the register was removed in its fitting year), or from 2016 when the register went "
      "live if that is later, to its removal or the end of 2026 (%s boiler-years, %s removals). Leaving in the years "
      "before 2016, when the register could record no removal, gives Glan-y-Don %s on the same fit (%s on the age "
      "table alone)." % (n(FIG["boiler-years"], 0), n(s1w["removals in the fit"], 0),
                         n(ff["gas-use fit"]["Glan-y-Don"]), n(ff["age table"]["Glan-y-Don"])))
    w("2. Joined each home's annual gas use from `home_gas_use_2026.csv`, every read as supplied (estimated and "
      "part-year reads included), to the register's boilers and to the %s returning boilers in "
      "`heat_lease_handback_schedule.xlsx`. The returning homes burn %s times the gas of the homes on the Council's "
      "own boilers." % (
          n(s1w["returning boilers"], 0), n(s1w["returning homes' gas use over the owned boilers' homes"], 2)))
    oa = s1w["removals by fifth of gas use"]["observed over the age table"]
    yf = s1w["year factor"]
    w("3. Fitted the chance of failing in a year as a level for each year of age (one level for %s and over) times "
      "the home's gas use over %s kWh to a power, by Poisson likelihood on the boiler-years: the power is %s. "
      "Checked it against the register: its boilers in fifths by their home's gas use, and in each fifth the "
      "removals of 2016 to 2026 against the sum of the fit's chances over that fifth's boiler-years, give a "
      "chi-square of %s on the five fifths. The age table alone gives %s (the removals run at %s of its expected in "
      "the lowest fifth and %s in the highest), failures in proportion to use %s and an exponential in gas use "
      "%s. A level for each calendar year beside age and gas use is not supported by the record "
      "(likelihood ratio %s on %s degrees of freedom, p %s)." % (
          n(ab["top band from"], 0), n(ab["reference kWh"], 0), n(s1w["theta"], 3), n(fifth["golden"]),
          n(fifth["age_only"]), n(oa[0], 2), n(oa[-1], 2), n(fifth["proportional"]), n(fifth["exponential"]),
          n(yf["likelihood ratio"]), n(yf["degrees of freedom"], 0), n(yf["p"], 2)))
    w("4. Read each returning boiler at its 2027 age and its own home's gas use and summed by area. The age table "
      "read on the returning boilers as average homes gives Glan-y-Don %s (%s with a level for each area by "
      "indirect standardisation, each area's removals over the age table's expected), and failures in proportion "
      "to use %s: the returning homes sit at the top of the gas-use range, where the register's removals run far "
      "above both." % (
          n(f1["age_only"]["Glan-y-Don"]), n(f1["area_fx"]["Glan-y-Don"]), n(f1["proportional"]["Glan-y-Don"])))
    w("5. Result: expected replacements in 2027, %s.\n" % "; ".join(
        "%s %s (band %s)" % (a, n(r1[a]), band("1", a)) for a in A))
    w("### Independent step 2: the repairs each area's 2027 safety checks will raise\n")
    ll = s2w["list length in logs"]
    cc, cg = ll["calibration"]["count form"], ll["calibration"]["logs"]
    w("1. From `gas_safety_checks_2022_2026.csv` kept each visit id once and the completed checks, and rebuilt "
      "each day's list as the completed checks one engineer did on one date (%s engineer-days, %s checks, %s "
      "defects recorded)." % (n(FIG["engineer-days"], 0), n(s2w["completed checks"], 0),
                              n(s2w["defects recorded"], 0)))
    w("2. The contractor works the long lists and four areas alone, so the defects a check records were fitted "
      "jointly on the area, who did the check and the day's list length as a count of checks (Poisson, the checks "
      "as exposure): a contractor's check records %s of an in-house one, and each further check on the day's list "
      "moves the log of the rate by %s. Checked the fit against the days: by employer and list length the defects over the fit's expected give a chi-square of %s over the %s cells (p %s on %s "
      "degrees of freedom), and the in-house checks on lists of five or fewer and of eight or more come to %s and "
      "%s of expected. With the list length in logs the same check gives %s (p %s, past the %s per cent point of "
      "%s) and %s and %s, so the log form is rejected; it would give Pen-y-Bryn %s." % (
          n(s2w["contractor"], 3), n(s2w["per check on the day"], 4), n(cc["chi-square"]), n(ll["cells"], 0),
          n(cc["p"], 2), n(ll["degrees of freedom"], 0), n(cc["in-house, lists of five or fewer"], 3),
          n(cc["in-house, lists of eight or more"], 3), n(cg["chi-square"]), n(cg["p"], 2), n(ll["per cent"], 0),
          n(ll["5 per cent point"]), n(cg["in-house, lists of five or fewer"], 3),
          n(cg["in-house, lists of eight or more"], 3), n(ll["repairs"]["Pen-y-Bryn"])))
    w("3. Read each area's rate in-house on a list of nine, the 2027 standard, times one check in every home with "
      "a gas boiler. The recorded rate times the homes gives Pen-y-Bryn %s, and fitting who checked without the "
      "day's list gives %s, the in-house rate at the in-house team's own short lists." % (
          n(f2["face"]["Pen-y-Bryn"]), n(f2["type_only"]["Pen-y-Bryn"])))
    w("4. Checked the adjustment on the record: in Glan-y-Don and Maes Derw, where both kinds of check are done, "
      "the defects recorded over the fit's own expected on lists of twelve or more, divided by the same on lists of "
      "nine or fewer, come to %s (flat), against %s for the recorded rate and %s for who checked alone." % (
          n(s2w["flatness"]["golden"], 3), n(s2w["flatness"]["face"], 3), n(s2w["flatness"]["type_only"], 3)))
    w("5. Result: repairs raised by the 2027 checks, %s.\n" % "; ".join(
        "%s %s (band %s)" % (a, n(r2[a]), band("2", a)) for a in A))
    w("### Independent step 3: the call-outs each area's heat pumps already fitted will bring in 2027\n")
    fy = s3w["first-year call-outs per unit"]
    w("1. Joined each ticket in `heat_pump_callouts_2019_2026.csv` to its unit in "
      "`heat_pump_register_2019_2026.csv` (%s units, %s call-outs, a re-opened ticket once) and laid the call-outs "
      "out by commissioning quarter and quarters since commissioning." % (n(s3w["units"], 0),
                                                                          n(s3w["call-outs on file"], 0)))
    w("2. A unit's call-outs come in its first three years, and the call-outs per unit rose across the programme: "
      "call-outs in the commissioning quarter and the three after it, per unit, were %s to %s for the units "
      "commissioned from 2019 to 2021 and %s to %s for those commissioned from 2024 to 2026 (the units with four "
      "quarters on file). The grant round's last units were commissioned in December 2026, so no units join in "
      "2027." % (
          n(min(fy["2019"], fy["2020"], fy["2021"]), 3), n(max(fy["2019"], fy["2020"], fy["2021"]), 3),
          n(min(fy["2024"], fy["2025"], fy["2026"]), 3), n(max(fy["2024"], fy["2025"], fy["2026"]), 3)))
    w("3. Took the profile over quarters since commissioning from the 2021 to 2023 cohorts, completed each younger "
      "cohort at equal age from what it has shown (the youngest, with one quarter on file, at the level of the 2024 "
      "Q1 to 2026 Q2 cohorts), and summed each cohort's units times its own level times the profile over the "
      "quarters of 2027.")
    w("4. The call-out series carried forward follows the installs that have stopped: its eight-quarter line gives "
      "Maes Derw %s and last year's count %s; one profile pooled over every cohort gives %s, because it prices the "
      "young units at the old cohorts' level." % (n(f3["trend8"]["Maes Derw"]), n(f3["last_year"]["Maes Derw"], 0),
                                                 n(f3["pooled"]["Maes Derw"])))
    w("5. Result: call-outs in 2027, %s.\n" % "; ".join(
        "%s %s (band %s)" % (a, n(r3[a]), band("3", a)) for a in A))
    w("### Combine\n")
    w("Each area's engineer-hours are 14 for each replacement, 2 for each repair and 2.5 for each call-out (the "
      "standard times), and its engineers the hours over 1,480, rounded up: %s, fifteen in all (hours %s; %s in "
      "all)." % (eng(FIG["call"]), ", ".join("%s %s" % (a, n(FIG["hours"][a], 0)) for a in A),
                 n(FIG["hours in all"], 0)))
    w("The three results are independent: each comes from its own records and none uses another. With the "
      "replacements left on the age table alone the split is %s (%s); with the repairs at the recorded rate alone, "
      "%s (%s); with the call-outs on the series' line alone, %s (%s). Any two lost give %s (replacements and "
      "repairs), %s (replacements and call-outs) or %s engineers (repairs and call-outs), never the split above." % (
          eng(lat["S1"]["engineers"]), total(lat["S1"]["engineers"]),
          eng(lat["S2"]["engineers"]), total(lat["S2"]["engineers"]),
          eng(lat["S3"]["engineers"]), total(lat["S3"]["engineers"]),
          total(lat["S1+S2"]["engineers"]), total(lat["S1+S3"]["engineers"]), total(lat["S2+S3"]["engineers"])))
    nl = FIG["nearest line"]
    w("Why this answer and no other: the standard fixes the work (breakdown replacement of the returning boilers "
      "only, a condemned boiler included; one repair a defect; every 2027 check in-house on a list of nine), the "
      "times and the rounding, and the %s variants of the three fits and every valid route below give the same "
      "engineers. The nearest line is %s's, %s hours below a %s engineer at %s hours; the valid routes move its "
      "hours toward that line by %s at most one step at a time (%s) and by %s with each step's furthest route "
      "together, so the room is %s that movement and %s is the call's thinnest point.\n" % (
          FIG["battery"]["variants"], nl["area"], n(nl["room"], 0), {3: "third", 4: "fourth"}[nl["engineers at the line"]],
          n(nl["line"], 0), n(nl["furthest one step"], 0), ROUTE_NAME.get(nl["furthest one step's form"], "step %d" % nl["furthest one step's step"]),
          n(nl["each step's furthest together"], 0),
          "under twice" if nl["room"] < 2 * nl["each step's furthest together"] else "more than twice", nl["area"]))
    w("## Alternative Answers / Paths\n")
    w("Valid routes:")
    riv = FIG["rivals"]
    c1 = riv["1"]["continuous time on one-year age bands"]
    r1f = ("band2", "band3", "from2018", "from2018b2", "quadratic", "twentieths", "golden")
    w("1. Step 1 on two- or three-year age bands counted from age 1 (38 and over as one band), from 2018, with gas "
      "use as a quadratic in its log or in twentieths of the homes, or in continuous time (a piecewise-exponential "
      "fit with its own hazard for each year since a fitting dated 1 July, one for %s years and over, each boiler at "
      "risk from that date or 1 January 2016 if later to its removal date or the end of 2026, gas use to a power "
      "fitted with it, power %s, read as each returning boiler's chance of a removal over calendar 2027): Glan-y-Don "
      "%s, Maes Derw %s; the same engineers." % (
          n(riv["continuous top band from"], 0), n(riv["continuous theta"], 3),
          rng_vals([FIG["forms"]["step1"][f]["Glan-y-Don"] for f in r1f] + [c1["Glan-y-Don"]]),
          rng_vals([FIG["forms"]["step1"][f]["Maes Derw"] for f in r1f] + [c1["Maes Derw"]])))
    ra, rm = riv["1"]["a level for each area fitted jointly"], riv["1"]["the returning boilers' makes only"]
    w("2. Step 1 with a level for each area fitted jointly beside age and gas use (Glan-y-Don %s, Cwm Tawel %s), or "
      "fitted only on the register's VL and WB boilers, the returning boilers' makes (Glan-y-Don %s, Tan-y-Coed "
      "%s); the same engineers." % (n(ra["Glan-y-Don"]), n(ra["Cwm Tawel"]), n(rm["Glan-y-Don"]),
                                    n(rm["Tan-y-Coed"])))
    r3f = ("logit", "bands", "quadratic", "interaction", "bands_logit", "golden")
    y26, y24 = riv["2"]["the 2026 checks only"], riv["2"]["the 2024 to 2026 checks"]
    y25 = riv["2"]["the 2025 to 2026 checks"]
    w("3. Step 2's joint fit with a logit link, the list length in bands or as a quadratic, or each employer with "
      "its own slope: Pen-y-Bryn %s, Tan-y-Coed %s; on the 2026 checks only or the 2024 to 2026 checks, Cwm Tawel "
      "%s and %s; on the 2025 and 2026 checks, Bryn Heulog %s; the same engineers." % (
          rng_of("step2", "Pen-y-Bryn", r3f), rng_of("step2", "Tan-y-Coed", r3f), n(y26["Cwm Tawel"]),
          n(y24["Cwm Tawel"]), n(y25["Bryn Heulog"])))
    r4f = ("mature20", "mature22", "own3", "own1", "recent24", "bf", "by_area", "golden")
    w("4. Step 3's profile from the 2020 to 2023 or 2022 to 2023 cohorts, young cohorts completed from one or three "
      "quarters on file, the recent level from 2024 to 2025, a blend of own and recent level, or each area's own "
      "cohort levels on the pooled profile: Maes Derw %s, Pen-y-Bryn %s; the same engineers." % (
          rng_of("step3", "Maes Derw", r4f), rng_of("step3", "Pen-y-Bryn", r4f)))
    oc = riv["3"]["each area's own cohorts and profile"]
    w("5. Step 3 area by area: each area's profile from its own 2021 to 2023 cohorts, its own cohorts completed at "
      "equal age and its youngest at its own 2024 Q1 to 2026 Q2 level: Bryn Heulog %s, Maes Derw %s, Pen-y-Bryn "
      "%s; the same engineers." % (n(oc["Bryn Heulog"]), n(oc["Maes Derw"]), n(oc["Pen-y-Bryn"])))
    m6 = riv["3"]["monthly cohorts, own level from six months"]
    m3 = riv["3"]["monthly cohorts, own level from three months"]
    w("6. Step 3 by commissioning month: Glan-y-Don %s with each cohort's own level from six months on file, %s "
      "from three; the same engineers." % (n(m6["Glan-y-Don"]), n(m3["Glan-y-Don"])))
    w("")
    w("Tempting wrong approaches:")
    w("1. The register's failure rate by age read on the returning boilers, the recorded defects per check times "
      "the homes, and the call-out series' eight-quarter line: %s, Glan-y-Don at %s replacements and Maes Derw at "
      "%s call-outs. Ruled out by the gas-use file (the returning homes at %s times the owned homes' use, where "
      "the register's removals by fifth of gas use reject the age table at a chi-square of %s), by the checks' own "
      "record (the recorded rate's long lists at %s of its short lists, against its own expected) and by the grant "
      "round's closure letter (no units after December 2026)." % (
          eng(lat["S1+S2+S3"]["engineers"]), n(f1["age_only"]["Glan-y-Don"]), n(f3["trend8"]["Maes Derw"]),
          n(s1w["returning homes' gas use over the owned boilers' homes"], 2), n(fifth["age_only"]),
          n(s2w["flatness"]["face"], 3)))
    w("2. A level for each area on the age table by indirect standardisation, one fit of area and who checked, and "
      "the series' twelve-quarter line: %s, %s in all. It reads the in-house rate at the in-house team's own short "
      "lists (Pen-y-Bryn %s repairs); ruled out by the flatness check (%s) and the standard's list of nine." % (
          eng(routes["rigorous"]["engineers"]), total(routes["rigorous"]["engineers"]),
          n(f2["type_only"]["Pen-y-Bryn"]), n(s2w["flatness"]["type_only"], 3)))
    return "\n".join(out) + "\n"


def existing_stump_block():
    p = os.path.join(TASK, "submission.md")
    if not os.path.exists(p):
        return ""
    t = open(p, encoding="utf-8").read()
    m = re.search(r"^## How is each model stumped\?.*?(?=^## )", t, re.S | re.M)
    return m.group(0) if m and "Response 1" in m.group(0) else ""


def main():
    with open(os.path.join(TASK, "submission.md"), "w", encoding="utf-8") as f:
        f.write(blocks())
    print("submission.md written")


if __name__ == "__main__":
    main()
