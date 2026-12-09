"""submission.md, the answer blocks, drafted from generator/figures.json (every figure the generator's own).

    python3 task37/generator/writeup.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import core as C  # noqa: E402
import world as WD  # noqa: E402

TASK = os.path.dirname(HERE)
F = json.load(open(os.path.join(HERE, "figures.json")))
FL = WD.FILES
NAMES = C.NAMES
G = F["graded"]
CT = F["courts"]
A = F["assembly"]
Q = F["queue"]
R1, R2, R3 = F["step 1 routes"], F["step 2 routes"], F["step 3 routes"]
BC, REF, WC = F["back-check"], F["step 2 refuted"], F["worst combination"]
PDK = "pending over dispositions, closing pending"
PDS = [k for k in REF if k.startswith("pending over dispositions")]
RT = F["routes"]
FR = F["family ranges"]


def lst(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def f2(x):
    return "%.2f" % x


def n0(x):
    return "{:,}".format(int(x))


def gb(k, unit=""):
    g = G[k]
    if isinstance(g["golden"], int):
        return "%s%s (band %s to %s)" % (n0(g["golden"]), unit, n0(g["band"][0]), n0(g["band"][1]))
    return "%s%s (band %s to %s)" % (f2(g["golden"]), unit, f2(g["band"][0]), f2(g["band"][1]))


def others(key, unit, skip, fmt=f2):
    return ", ".join("%s %s" % (c, fmt(CT[c][key])) for c in NAMES if c not in skip) + unit


IN, OUT = F["call"], F["out"]
BAT = F["battery"]
PR = F["posting response"]
RC = F["rotation check"]
RF = F["rotation check, fall per log unit"]

TEXT = []
w = TEXT.append
w("# task37: which criminal courts open a pretrial release unit in 2027\n")
w("## Tags\n")
w("**Domain:** Criminology & Justice (sentencing and bail disparity analysis).")
w("**Task type:** which courts get a pretrial release unit under a filed siting rule. **Analysis type:** Comparative "
  "Explanation.\n")
w("## Final Recommendation\n")
w("Open pretrial release units at %s in 2027, and none at %s. Reading what the caps do from posting across "
  "defendants and carrying the days in jail of 2025 into 2027 would give Calloway and Dunmore a unit and leave Brennock "
  "out, but judges set higher amounts where they hear there is money behind a defendant, so the cross-section "
  "understates how many more post at the capped amounts, and a held defendant's days follow the court's backlog, "
  "which the 2026 judgeships drain at Calloway and Brennock's vacant seat grows. Under the caps %s per cent of "
  "Dunmore's money-bail defendants are still held at 72 hours, and a 2027 defendant held past 72 hours spends %s "
  "days in jail at Calloway and %s at Brennock.\n" % (lst(IN), lst(OUT), f2(G["held_dunmore"]["golden"]),
                                                       f2(G["days_calloway"]["golden"]),
                                                       f2(G["days_brennock"]["golden"])))
w("## Supplementary Questions\n")
w("### pretrial_unit_beds_2027.csv")
w("One row per court: the share still held at 72 hours under the 2027 schedule, the days in jail of a 2027 "
  "defendant held at 72 hours, 2027 money-bail arraignments, the held beds on an average day and the unit flag.\n")
w("1. Share of each court's July to December 2025 money-bail defendants who would still be held 72 hours after "
  "arraignment under the 2027 bail schedule, per cent:")
for k, c in zip("abcd", ["Ashby", "Dunmore", "Brennock", "Greyhaven"]):
    w("   %s. %s %s." % (k, c, gb("held_" + c.lower(), " per cent")))
w("2. Average days in jail, counted from arraignment, of a 2027 money-bail defendant still held at 72 hours:")
for k, c in zip("abcd", ["Calloway", "Dunmore", "Brennock", "Ashby"]):
    w("   %s. %s %s." % (k, c, gb("days_" + c.lower(), " days")))
w("3. Money-bail arraignments in 2027:")
for k, c in zip("abcd", ["Ashby", "Calloway", "Dunmore", "Brennock"]):
    w("   %s. %s %s." % (k, c, gb("arr_" + c.lower(), " arraignments")))
w("")
w("### pretrial_units_2027.xlsx")
w("Opens on the courts that get a unit and those that do not, with each court's held beds; then the held share, the "
  "days in jail, the 2027 arraignments, the rotation check, the routes set aside and the definitions.\n")

w("## Step-by-Step\n")
w("**Independent step 1: each court's share of its July to December 2025 money-bail defendants still held 72 hours "
  "after arraignment under the 2027 schedule**")
w("1. From `%s` (%s money-bail arraignments, 2021 to 2025), charges before 2022 classed through `%s`, the judge's two "
  "name forms matched to `%s`, both clock formats and the typed amounts read: the July to December 2025 pool is %s "
  "defendants (Ashby %s, Dunmore %s, Brennock %s, Greyhaven %s), of whom %s per cent have an amount above their "
  "class's 2027 cap (`%s` 2.2; class B uncapped, 2.3). As recorded, Ashby holds %s and Dunmore %s per cent of them at "
  "72 hours." % (FL["arr"], n0(A["rows"]), FL["xwalk"], FL["judges"], n0(A["pool total"]), n0(A["pool"]["Ashby"]),
                 n0(A["pool"]["Dunmore"]), n0(A["pool"]["Brennock"]), n0(A["pool"]["Greyhaven"]),
                 f2(A["pool above cap all pct"]), FL["sched"], f2(A["pool held recorded pct"]["Ashby"]),
                 f2(A["pool held recorded pct"]["Dunmore"])))
w("2. The quick read fits posting within 72 hours on the log amount, class, income, risk and court across "
  "defendants and reprices each defendant at the cap: Ashby %s, Dunmore %s, Brennock %s and Greyhaven %s per cent "
  "still held (a response of %s per log unit of the amount). The calendar refutes it: across the twenty judges of "
  "`%s`, who sit in each court a quarter-month at a time, a judge's posting share net of class and court falls %s per "
  "log unit of the judge's own amount level (the rows with a risk score), where the cross-section predicts %s (%s with the interview's ties "
  "score added). Within each judge's defendants posting rises with the amount (%s), so a fixed effect per judge "
  "reads the wrong sign." % (f2(R1["cross-section"]["Ashby"]), f2(R1["cross-section"]["Dunmore"]),
                              f2(R1["cross-section"]["Brennock"]), f2(R1["cross-section"]["Greyhaven"]),
                              "%.3f" % PR["cross-section"], FL["cal"], "%.3f" % RF["observed"],
                              "%.3f" % RF["naive"], "%.3f" % RF["proxy"], "%.3f" % PR["judge fixed effects"]))
w("3. Took the amount's effect from the judge each defendant drew: each judge's amount level from the judge's other "
  "defendants (log amount net of class, risk and court), a first stage of the log amount on it and the covariates, "
  "and a logit of posting on the log amount, the covariates and the first stage's residual, 2021 to 2025 (the %s "
  "weekend arraignments of 2021 with no risk score left out): %s per log unit. Each pool defendant's amount was set "
  "at the cap where above it and the predicted change in posting taken off the recorded outcome. Check: the model "
  "puts the judges' slope at %s against %s observed." % (n0(A["risk blank"]), "%.3f" % PR["golden"],
                                                          "%.3f" % RF["golden"], "%.3f" % RF["observed"]))
w("4. Result: share still held at 72 hours under the 2027 schedule, Ashby %s, Dunmore %s, Brennock %s and "
  "Greyhaven %s; at the other courts %s per cent." % (
      gb("held_ashby", " per cent"), gb("held_dunmore", " per cent"), gb("held_brennock", " per cent"),
      gb("held_greyhaven", " per cent"), others("held share pct", "", ["Ashby", "Dunmore", "Brennock", "Greyhaven"])))
w("")
w("**Independent step 2: the average days a 2027 defendant still held at 72 hours spends in jail, from "
  "arraignment**")
w("1. From `%s` (bookings with the case reference put in the clerk's form; the %s transfers between facilities read "
  "as one stay), each defendant held at 72 hours runs from the clerk's arraignment time to release on any ground or "
  "a sentence (`%s` 4.3); the %s stays still open on January 9, 2026 count to the extract. Mean days of each "
  "court-month's held defendants, January 2021 to June 2025: %s cohorts." % (
      FL["jail"], n0(A["transfers"]), FL["plan"], n0(A["open stays"]), n0(Q["cohorts"])))
w("2. The quick read carries 2025's level into 2027 (the Kaplan-Meier mean to 365 days of 2025's held stays, the "
  "open ones censored at the extract): Calloway %s, Dunmore %s, Brennock %s and Ashby %s days; scaled by the judges' "
  "ratio Calloway is %s. `%s` and `%s` refute it: Calloway ended 2025 with %s cases pending, %s months of its "
  "disposition capacity, and sits six judges from January 2026 (%s dispositions a month against %s filings); "
  "Brennock's vacant seat leaves four judges (%s a month against %s filings)." % (
      f2(R2["2025 level"]["Calloway"]), f2(R2["2025 level"]["Dunmore"]), f2(R2["2025 level"]["Brennock"]),
      f2(R2["2025 level"]["Ashby"]), f2(R2["2025 level scaled by the judges"]["Calloway"]), FL["case"], FL["order"],
      n0(Q["pending dec 2025"]["Calloway"]), f2(Q["backlog dec 2025 months"]["Calloway"]),
      "%.1f" % Q["capacity 2027 a month"]["Calloway"], "%.1f" % Q["filings 2025 a month"]["Calloway"],
      "%.1f" % Q["capacity 2027 a month"]["Brennock"], "%.1f" % Q["filings 2025 a month"]["Brennock"]))
w("3. Fitted each court's disposition capacity per judge-month and one working floor shared by the seven courts on "
  "the monthly dispositions of 2022 to 2025, by least squares over a grid of a quarter case and a hundredth of a "
  "month (dispositions the lesser of capacity times the judges sitting and the month's opening pending over the "
  "floor): %s to %s a judge-month and a floor of %s months (Easterby seldom reaches its capacity, which a finer grid "
  "puts at %s). A cohort's backlog is its month's opening pending (the prior month's closing count) over capacity "
  "times the judges sitting; with each cohort weighted by its held defendants, days rise %s plus %s a month of "
  "backlog." % (
      f2(min(Q["capacity per judge-month"].values())), f2(max(Q["capacity per judge-month"].values())),
      f2(Q["working floor months"]), f2(Q["finer grid"]["capacity per judge-month"]["Easterby"]),
      f2(Q["days on backlog"][0]), f2(Q["days on backlog"][1])))
w("4. Check on the last cohorts the line reads, January to June 2025, at Ashby and Dunmore, whose benches and backlog "
  "2027 repeats (%s and %s months then, %s and %s in 2027): the line gives %s and %s days against %s and %s recorded, "
  "and every fitted form among the valid routes stays within a day of both; a line on the log of the backlog gives "
  "%s and %s, and pending over the month's dispositions %s to %s and %s to %s, so neither measure is used. Ran each "
  "court's pending stock month by month from December 2025 with its 2025 filings and the judges `%s` assigns (`%s` "
  "5.2), and read the line at 2027's mean backlog: Calloway %s months, Brennock %s." % (
      f2(BC["backlog jan to jun 2025"]["Ashby"]), f2(BC["backlog jan to jun 2025"]["Dunmore"]),
      f2(Q["backlog 2027 months"]["Ashby"]), f2(Q["backlog 2027 months"]["Dunmore"]),
      f2(BC["golden"]["Ashby"]), f2(BC["golden"]["Dunmore"]), f2(BC["recorded"]["Ashby"]),
      f2(BC["recorded"]["Dunmore"]), f2(REF["days on the log of the backlog"]["2025 fit"]["Ashby"]),
      f2(REF["days on the log of the backlog"]["2025 fit"]["Dunmore"]),
      f2(min(REF[k]["2025 fit"]["Ashby"] for k in PDS)), f2(max(REF[k]["2025 fit"]["Ashby"] for k in PDS)),
      f2(min(REF[k]["2025 fit"]["Dunmore"] for k in PDS)), f2(max(REF[k]["2025 fit"]["Dunmore"] for k in PDS)),
      FL["order"], FL["plan"], f2(Q["backlog 2027 months"]["Calloway"]), f2(Q["backlog 2027 months"]["Brennock"])))
w("5. Result: average days in jail of a 2027 defendant held at 72 hours, Calloway %s, Dunmore %s, Brennock %s and "
  "Ashby %s; at the other courts %s days." % (
      gb("days_calloway", " days"), gb("days_dunmore", " days"), gb("days_brennock", " days"),
      gb("days_ashby", " days"), others("days held", "", ["Calloway", "Dunmore", "Brennock", "Ashby"])))
w("")
w("**Independent step 3: each court's 2027 money-bail arraignments**")
w("1. `%s` (one sheet a year) gives money-bail custodial arraignments by court and month from 2019; its 2021 to 2025 "
  "counts match the arraignment record. The cite-and-release act took effect on July 1, 2025 (`%s`), so only July "
  "to December 2025 shows the level the plan sets (`%s` 5.1): Ashby %s, Calloway %s, Dunmore %s, Brennock %s." % (
      FL["report"], FL["bulletin"], FL["plan"], n0(A["arraignments h2 2025"]["Ashby"]),
      n0(A["arraignments h2 2025"]["Calloway"]), n0(A["arraignments h2 2025"]["Dunmore"]),
      n0(A["arraignments h2 2025"]["Brennock"])))
w("2. The quick read takes the 2025 calendar year (Ashby %s, Calloway %s, Dunmore %s, Brennock %s), half of it "
  "before the act; doubling July to December gives %s, %s, %s and %s, but arrests run high in summer: at these four "
  "courts July to December carries more than half the year's arraignments in every year from 2019 to 2024 (the "
  "lowest, Brennock's 2022, %s per cent)." % (
      n0(R3["2025 calendar year"]["Ashby"]), n0(R3["2025 calendar year"]["Calloway"]),
      n0(R3["2025 calendar year"]["Dunmore"]), n0(R3["2025 calendar year"]["Brennock"]),
      n0(R3["July to December 2025 doubled"]["Ashby"]), n0(R3["July to December 2025 doubled"]["Calloway"]),
      n0(R3["July to December 2025 doubled"]["Dunmore"]), n0(R3["July to December 2025 doubled"]["Brennock"]),
      f2(F["h2 lowest at the graded courts"]["pct"])))
w("3. Each court's monthly pattern from 2021 to 2024 (each year's months over the year's mean, averaged); the July "
  "to December 2025 count over its months' share, carried to twelve months with no growth.")
w("4. Result: 2027 money-bail arraignments, Ashby %s, Calloway %s, Dunmore %s and Brennock %s; at the other courts "
  "%s." % (gb("arr_ashby"), gb("arr_calloway"), gb("arr_dunmore"), gb("arr_brennock"),
           others("arraignments", "", ["Ashby", "Calloway", "Dunmore", "Brennock"], fmt=n0)))
w("")
w("**Combine**")
w("1. A court's held beds on an average day of 2027 are its 2027 money-bail arraignments times the share still held "
  "at 72 hours times their days in jail, over 365 (`%s` 4.3 and 4.4): %s. A unit at 20 beds or more (3.1): %s." % (
      FL["plan"], ", ".join("%s %s" % (c, f2(CT[c]["beds"])) for c in NAMES), lst(IN)))
w("2. Each step left out: the cross-section's held shares put Dunmore at %s beds (a unit); the days in jail of 2025 put "
  "Calloway at %s (a unit) and Brennock at %s (none); the 2025 calendar year's arraignments move no court across the "
  "line (Dunmore %s, Brennock %s). Both hard steps left out give units to %s." % (
      f2(RT["step 1 cross-section"]["Dunmore"]), f2(RT["step 2 2025 level"]["Calloway"]),
      f2(RT["step 2 2025 level"]["Brennock"]), f2(RT["step 3 2025 calendar year"]["Dunmore"]),
      f2(RT["step 3 2025 calendar year"]["Brennock"]), lst(F["route calls"]["both hard steps hurried"])))
w("3. All %d variants run (the valid routes below) give the same units, and so does the worst combination of them "
  "across the three steps: Dunmore at most %s beds, Ashby at least %s. The thinnest margin is %s, %s beds from the "
  "line; the nearest a single variant comes is %s at %s beds above it and %s at %s below it. The one route found "
  "across it reads the backlog as closing pending over the month's dispositions, which puts Dunmore at %s beds; the "
  "back-check rules it out (wrong approach 2)." % (
      BAT["variants"], f2(WC["beds"]["Dunmore"]), f2(WC["beds"]["Ashby"]), BAT["golden thinnest"],
      f2(BAT["golden thinnest gap"]), BAT["nearest above"]["court"], f2(BAT["nearest above"]["beds"]),
      BAT["nearest below"]["court"], f2(BAT["nearest below"]["beds"]), f2(RT["step 2 " + PDK]["Dunmore"])))
w("")
fr1, fr2, fr3 = FR["step1 fits"], F["step 2 valid"], F["step 3 family"]
w("## Alternative Answers / Paths\n")
w("Valid routes:")
w("1. Step 1 by a probit or a straight-line two-stage fit in place of the logit, the judge's level with or without "
  "the defendant's own case, income in fifths or risk by level, or any of the three fits from 2022 or 2023: Dunmore %s to "
  "%s, Ashby %s to %s, Brennock %s to %s, Greyhaven %s to %s per cent; same units." % (
      f2(fr1["Dunmore"][0]), f2(fr1["Dunmore"][1]), f2(fr1["Ashby"][0]), f2(fr1["Ashby"][1]),
      f2(fr1["Brennock"][0]), f2(fr1["Brennock"][1]), f2(fr1["Greyhaven"][0]), f2(fr1["Greyhaven"][1])))
w("2. Step 1 with the rows that have no risk score kept at their class's mean score: Dunmore %s, Ashby %s per cent; "
  "same units." % (f2(F["step 1 imputed"]["Dunmore"]), f2(F["step 1 imputed"]["Ashby"])))
w("3. Step 1 read straight at the cap, each defendant's held probability predicted there in place of the change "
  "taken off the recorded outcome: Dunmore %s, Ashby %s, Brennock %s, Greyhaven %s per cent (the fit's own held "
  "share at the recorded amounts runs off the record, Dunmore %s against %s, Brennock %s against %s); same units." % (
      f2(F["step 1 direct"]["Dunmore"]), f2(F["step 1 direct"]["Ashby"]), f2(F["step 1 direct"]["Brennock"]),
      f2(F["step 1 direct"]["Greyhaven"]), f2(F["step 1 fit at recorded"]["Dunmore"]),
      f2(A["pool held recorded pct"]["Dunmore"]), f2(F["step 1 fit at recorded"]["Brennock"]),
      f2(A["pool held recorded pct"]["Brennock"])))
w("4. Step 2 with a power curve in place of the line (the log of days past three on the log of the backlog), court "
  "effects, cohorts from 2022 or 2023, capacity fitted from July 2021 or 2023, a working floor per court or a finer "
  "grid, filings at their 2024 to 2025 or late-2025 level, or the stays still open at the extract left out: Calloway "
  "%s to %s, Brennock %s to %s, Ashby %s to %s, Dunmore %s to %s days; same units." % (
      f2(fr2["Calloway"][0]), f2(fr2["Calloway"][1]), f2(fr2["Brennock"][0]), f2(fr2["Brennock"][1]),
      f2(fr2["Ashby"][0]), f2(fr2["Ashby"][1]), f2(fr2["Dunmore"][0]), f2(fr2["Dunmore"][1])))
w("5. Step 3 with month shares pooled across courts, ratios to a centred twelve-month average, other base years, "
  "2024 scaled by the second halves' ratio, or a Poisson fit on month and the act's step: Ashby %s to %s, Brennock "
  "%s to %s; same units." % (n0(fr3["Ashby"][0]), n0(fr3["Ashby"][1]), n0(fr3["Brennock"][0]),
                             n0(fr3["Brennock"][1])))
w("")
w("Tempting wrong approaches:")
w("1. Posting fitted across defendants on the amount and the covariates at hand, with or without the ties score, "
  "or within each judge's defendants: Dunmore %s, %s or %s per cent held, %s beds, a unit. Ruled out by the rotation "
  "check (judges' slope %s observed, %s and %s predicted) and by the within-judge fit's wrong sign." % (
      f2(R1["cross-section"]["Dunmore"]), f2(R1["ties score added"]["Dunmore"]),
      f2(R1["judge fixed effects"]["Dunmore"]), f2(RT["step 1 cross-section"]["Dunmore"]), "%.3f" % RF["observed"],
      "%.3f" % RF["naive"], "%.3f" % RF["proxy"]))
w("2. Step 2 with the days in jail of 2025 carried into 2027, scaled by the judges' ratio or trended: Calloway %s days "
  "and %s beds, a unit; Brennock %s days and %s beds, none. Ruled out by the appointments order and the caseload "
  "statistics, which put Calloway's 2027 backlog at %s months of capacity against %s in December 2025 and Brennock's "
  "at %s. Reading the backlog instead as closing pending over the month's dispositions gives Dunmore %s days and %s "
  "beds, a unit: ruled out by Dunmore's own record, since below the working floor a court disposes of its pending "
  "over the floor, so the ratio sits at %s at every such court whatever its stock, and the fit puts Dunmore's January "
  "to June 2025 cohorts at %s days against %s recorded (the line on months of capacity, %s)." % (
      f2(R2["2025 level"]["Calloway"]), f2(RT["step 2 2025 level"]["Calloway"]), f2(R2["2025 level"]["Brennock"]),
      f2(RT["step 2 2025 level"]["Brennock"]), f2(Q["backlog 2027 months"]["Calloway"]),
      f2(Q["backlog dec 2025 months"]["Calloway"]), f2(Q["backlog 2027 months"]["Brennock"]),
      f2(REF[PDK]["2027"]["Dunmore"]), f2(RT["step 2 " + PDK]["Dunmore"]), f2(REF[PDK]["2027 measure"]["Dunmore"]),
      f2(REF[PDK]["2025 fit"]["Dunmore"]), f2(BC["recorded"]["Dunmore"]), f2(BC["golden"]["Dunmore"])))

with open(os.path.join(TASK, "submission.md"), "w") as f:
    f.write("\n".join(TEXT) + "\n")
print("submission.md", sum(len(t.split()) for t in TEXT), "words")
