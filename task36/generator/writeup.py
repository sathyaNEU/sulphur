"""submission.md from generator/figures.json: every figure in the answer blocks is a figure the generator wrote.

    python3 task36/generator/writeup.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
F = json.load(open(os.path.join(HERE, "figures.json")))
G, ES, RT, RC = F["graded"], F["estates"], F["routes"], F["route calls"]
M = ["Tanyard", "Linnet Rise", "Ferrier Fields", "Calder Mount", "Hobart Green", "Mossgate", "Ravel Court"]
A, EV, HZ, PP, RR = F["assembly"], F["error variance"], F["hazard"], F["pool profile"], F["re-read check"]
S1R, S2R, S1F, S2F = F["step 1 routes"], F["step 2 routes"], F["step 1 family"], F["step 2 family"]
BAT = F["battery"]


def n(x, dp=2):
    return format(x, ",.%df" % dp)


def bnd(key, dp=2):
    lo, hi = G[key]["band"]
    return "band %s to %s" % (n(lo, dp), n(hi, dp))


def lst(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def fam(F_, e, pre=""):
    v = [r[e] for k, r in F_.items() if k.startswith(pre)]
    return "%s to %s" % (n(min(v)), n(max(v)))


def others(key, keep, dp=2):
    return ", ".join("%s %s" % (e, n(ES[e][key], dp)) for e in M if e not in keep)


def main():
    IN, OUT = F["call"], F["out"]
    out = []
    w = out.append
    w("# task36: which estates go into the 2025 to 2029 energy retrofit programme\n")
    w("## Tags\n")
    w("**Domain:** Property & Real Estate Management (social housing asset management).")
    w("**Task type:** which estates enter a retrofit programme under a filed rule. **Analysis type:** Descriptive "
      "Distribution.\n")
    w("## Final Recommendation\n")
    w("Put %s into the 2025 to 2029 retrofit programme, and leave %s to the void standard. Counting each home below "
      "band C on its latest certificate and carrying the homes forward on tenancy length alone would also bring in "
      "Linnet Rise, Calder Mount and Ravel Court, but certificates scatter around a home's own rating, the homes "
      "still to be re-let hold older tenants who leave far sooner than their tenancy length suggests, and the works "
      "done since each home's last assessment have already lifted part of Ravel Court to band C.\n" % (lst(IN),
                                                                                                      lst(OUT)))
    w("## Supplementary Questions\n")
    w("### estate_retrofit_need_2030.csv")
    w("One row per estate: homes, homes not fallen empty since 1 April 2021, their share below band C at the last "
      "assessment, their share that will fall empty before 1 January 2030, the average SAP points works since the "
      "last assessment have added, the share of all homes still below band C on 1 January 2030, and the programme "
      "flag.\n")
    w("1. Share of the homes not fallen empty since 1 April 2021 that were below band C at their last assessment, as "
      "the programme's full assessment would rate them, per cent:")
    w("   a. Linnet Rise %s per cent (%s)." % (n(G["below_linnet"]["golden"]), bnd("below_linnet")))
    w("   b. Ferrier Fields %s per cent (%s)." % (n(G["below_ferrier"]["golden"]), bnd("below_ferrier")))
    w("2. Share of those homes that will fall empty before 1 January 2030, per cent:")
    w("   a. Calder Mount %s per cent (%s)." % (n(G["empty_calder"]["golden"]), bnd("empty_calder")))
    w("   b. Hobart Green %s per cent (%s)." % (n(G["empty_hobart"]["golden"]), bnd("empty_hobart")))
    w("3. SAP points the works completed since each such home's last assessment have added, on average:")
    w("   a. Ravel Court %s points (%s)." % (n(G["works_ravel"]["golden"]), bnd("works_ravel")))
    w("   b. Mossgate %s points (%s).\n" % (n(G["works_mossgate"]["golden"]), bnd("works_mossgate")))
    w("### retrofit_programme_2025_2029.xlsx")
    w("Opens on the programme list (the call, the estates in and out with the share of their homes still below band C "
      "on 1 January 2030), then the estate table, the certificates' own reading error, the re-let projection, the "
      "works since, the readings set aside, and notes.\n")
    w("## Step-by-Step\n")
    # step 1
    w("**Independent step 1: each estate's homes not fallen empty since 1 April 2021 that were below band C at their "
      "last assessment, as a full assessment would rate them**")
    w("1. From `tenancy_register.csv` (%s rows) and `voids_2019_2024.csv`, the homes with no tenancy ending in a void "
      "since 1 April 2021 and a tenancy running at the end of 2024 (a succession or a mutual exchange passes the "
      "home on, per `asset_strategy_2025.pdf` 4.2): %s of %s homes. From `epc_certificates.csv`, %s superseded "
      "lodgements out leaves %s readings; each such home's last one." % (
          n(A["register rows"], 0), n(F["pool total"], 0), n(F["homes total"], 0), A["superseded lodgements"],
          n(A["certificates"], 0)))
    w("2. The quick read counts each home whose latest certificate is below 69 (the programme's band C starts at SAP "
      "69): Linnet Rise %s and Ferrier Fields %s per cent. The certificates refute it: in %s pairs of consecutive "
      "readings of one home with no completed job in `works_log.csv` and no void between, the two readings differ by "
      "%s points on average and %s per cent of pairs by five or more; of the %s such homes read below C, %s per cent "
      "are read at C or above the next time with nothing done." % (
          n(S1R["face value"]["Linnet Rise"]), n(S1R["face value"]["Ferrier Fields"]), n(EV["clean pairs"], 0),
          n(EV["pair differences"]["mean abs"]), n(EV["pairs five or more apart pct"], 1),
          RR["pairs"], n(RR["observed pct"], 1)))
    w("3. Half the mean squared difference of those pairs is the variance of one reading about the home's own rating, "
      "%s SAP points squared. Within each estate and dwelling form, the variance of the homes' own ratings is the "
      "variance of their last readings less that (Linnet Rise %s of %s, Ferrier Fields %s of %s). Each home's "
      "rating is its last reading pulled toward its group's mean by the share that is the homes' own (Linnet Rise "
      "%s, Ferrier Fields %s), with that share of the reading variance left; its chance of being below band C is the "
      "normal chance of a rating under 68.5. A home with no certificate takes its group's mean and spread." % (
          n(EV["golden"]), n(F["groups"]["Linnet Rise, house"]["spread variance"]),
          n(F["groups"]["Linnet Rise, house"]["variance"]), n(F["groups"]["Ferrier Fields, house"]["spread variance"]),
          n(F["groups"]["Ferrier Fields, house"]["variance"]),
          n(F["groups"]["Linnet Rise, house"]["weight on own reading"], 3),
          n(F["groups"]["Ferrier Fields, house"]["weight on own reading"], 3)))
    w("4. Check: on the homes read below C and read again with nothing done between, this model expects %s per cent "
      "of second readings at C or above against %s observed; readings taken as exact expect %s, and the reading "
      "variance with no pull toward the group expects %s." % (n(RR["golden model pct"], 1), n(RR["observed pct"], 1),
                                                              n(RR["face value pct"], 1), n(RR["flat prior pct"], 1)))
    w("5. Result: share of those homes below band C at their last assessment, Linnet Rise %s per cent (%s) and "
      "Ferrier Fields %s per cent (%s); at the other estates %s per cent." % (
          n(G["below_linnet"]["golden"]), bnd("below_linnet"), n(G["below_ferrier"]["golden"]), bnd("below_ferrier"),
          others("below pct", ("Linnet Rise", "Ferrier Fields"))))
    w("")
    # step 2
    w("**Independent step 2: each estate's homes not fallen empty since 1 April 2021 that will fall empty before 1 "
      "January 2030**")
    w("1. The same %s homes, each with its running tenancy's start date and the lead tenant's birth year from "
      "`tenancy_register.csv`. From the register's tenancies running between January 2010 and December 2024, %s "
      "person-years at risk and %s tenancy ends that left the home empty, by whole years since the tenancy began and "
      "the lead tenant's age reached (from the birth year at mid-year), flats and maisonettes apart; a tenancy the "
      "old system holds with no start date began before 1950." % (
          n(F["pool total"], 0), n(HZ["person-years 2010-24"], 0), n(HZ["ends that left the home empty 2010-24"], 0)))
    w("2. The quick read runs the homes forward on a curve by tenancy length alone: Calder Mount %s and Hobart Green "
      "%s per cent fall empty. The register refutes it: at any tenancy length the ending rate rises with the age "
      "the tenant has reached, from %s times the youngest band's rate at 50 to 64 to %s from 85 and %s from 90, and the homes still to be re-let are not the register's mix (Calder Mount's median lead tenant is %s, "
      "%s per cent of them 75 or over; Hobart Green's is %s)." % (
          n(S2R["tenancy length only"]["Calder Mount"]), n(S2R["tenancy length only"]["Hobart Green"]),
          n(HZ["age multipliers"]["50+"], 3), n(HZ["age multipliers"]["85+"], 3), n(HZ["age multipliers"]["90+"], 3),
          n(PP["Calder Mount"]["median age"], 1), n(PP["Calder Mount"]["share 75 or over pct"], 1),
          n(PP["Hobart Green"]["median age"], 1)))
    w("3. Fitted a Poisson model of those ends on their person-years: tenancy-length bands from 0, 1, 2, 3, 10 and "
      "20 years, times age-reached bands from 0, 25, 35, 50, 65, 75, 80, 85 and 90, times a flat term (base %s a "
      "year, flats x %s). Ran each home forward month by month from January 2025 to December 2029, its tenancy "
      "length and its tenant's age rising each month; the chance it falls empty is one less the survival. No step "
      "draws at random." % (n(HZ["base per year"], 4), n(HZ["flat multiplier"], 3)))
    w("4. Result: share of those homes that will fall empty before 1 January 2030, Calder Mount %s per cent (%s) and "
      "Hobart Green %s per cent (%s); at the other estates %s per cent." % (
          n(G["empty_calder"]["golden"]), bnd("empty_calder"), n(G["empty_hobart"]["golden"]), bnd("empty_hobart"),
          others("fall empty pct", ("Calder Mount", "Hobart Green"))))
    w("")
    # step 3
    w("**Independent step 3: the SAP points the works completed since each such home's last assessment have added**")
    w("1. `works_log.csv` holds %s completed jobs since 2008, dated in two formats across contractors; "
      "`improvement_table.xlsx` gives each measure's typical SAP improvement for a house or bungalow and for a flat "
      "or maisonette, a boiler counted by the boiler it replaced." % n(A["works"], 0))
    w("2. The quick read takes each home's last certificate as its rating today, so the works since add nothing (0 "
      "points); at Ravel Court the cavity fills of 2022 to 2024 came after most homes' 2019 survey reading.")
    w("3. For each home not fallen empty since 1 April 2021, summed the table's points for the jobs completed after "
      "its last certificate's inspection date, and averaged over the estate's such homes.")
    w("4. Result: SAP points added by works since the last assessment, Ravel Court %s points on average (%s) and "
      "Mossgate %s (%s); at the other estates %s." % (
          n(G["works_ravel"]["golden"]), bnd("works_ravel"), n(G["works_mossgate"]["golden"]), bnd("works_mossgate"),
          others("works points", ("Ravel Court", "Mossgate"))))
    w("")
    w("**Combine**")
    w("1. An estate's share still below band C on 1 January 2030 is the sum, over its homes not fallen empty since 1 "
      "April 2021, of each home's chance of being below C today (its rating from the first result moved up by its "
      "works points from the third) times its chance of not falling empty first (the second), over all the estate's "
      "homes: %s; the programme takes one home in five or more, per the asset strategy's programme rule." % ", ".join(
          "%s %s" % (e, n(ES[e]["still below 2030 pct"], 1)) for e in M))
    w("2. Each step left out: certificates read as exact put Linnet Rise at %s (in); a tenancy-length curve puts "
      "Calder Mount at %s (in); the works since left out put Ravel Court at %s (in). Both hard steps left out bring "
      "in %s." % (n(RT["face value"]["Linnet Rise"], 1), n(RT["tenancy length only"]["Calder Mount"], 1),
                  n(RT["works since left out"]["Ravel Court"], 1), lst(RC["face value, tenancy length only"])))
    w("3. Every one of the %d variants in the Alternative Answers files the same programme; the nearest any reading "
      "comes to the line is %s at %s (%s points short)." % (
          BAT["readings"], BAT["nearest estate"], n(BAT["nearest reading"]), n(BAT["nearest"][BAT["nearest estate"]])))
    w("")
    w("## Alternative Answers / Paths\n")
    w("Valid routes:")
    w("1. Every reading of a home, each carried to the last assessment by the table's points for the works between, "
      "pooled with the group's mean: Linnet Rise %s, Ferrier Fields %s per cent below C; same programme." % (
          fam(S1F, "Linnet Rise", "every"), fam(S1F, "Ferrier Fields", "every")))
    w("2. The reading variance from clean pairs no more than 8 or 5 years apart, or with pairs beyond four standard "
      "deviations left out: %s to %s; Linnet Rise %s per cent below C over the 16 step 1 forms; same programme." % (
          n(min(EV["forms"].values())), n(max(EV["forms"].values())), fam(S1F, "Linnet Rise")))
    w("3. Groups by estate instead of estate and dwelling form: the same figures at every estate but Hobart Green, "
      "same programme.")
    w("4. Tenancy-length bands from 0, 1, 2, 5, 10, 20 and 30 years or from 0, 1, 2, 3, 5, 10, 15, 20 and 30, age "
      "bands in fives from 60, the fit on 2015 to 2024 only, or an estate term added: Calder Mount %s, Hobart Green "
      "%s per cent falling empty; same programme." % (fam(S2F, "Calder Mount"), fam(S2F, "Hobart Green")))
    w("5. The works since are forced: the log, the inspection dates and the table give one answer.")
    w("")
    w("Tempting wrong approaches:")
    w("1. The latest certificate at face value with the works since, carried on a tenancy-length curve: Linnet Rise "
      "%s, Calder Mount %s and Ravel Court %s per cent, the programme %s. Ruled out by the clean repeat readings (%s "
      "per cent of homes read below C with nothing done are read at C or above next time) and by the register's "
      "person-years by age reached." % (
          n(RT["face value, tenancy length only"]["Linnet Rise"], 1),
          n(RT["face value, tenancy length only"]["Calder Mount"], 1),
          n(RT["face value, tenancy length only"]["Ravel Court"], 1), lst(RC["face value, tenancy length only"]),
          n(RR["observed pct"], 1)))
    w("2. Each estate's own 2022 to 2024 turnover carried to 2030: Mossgate %s per cent, out, the programme %s. Ruled "
      "out because the homes re-let since 2021 are mostly short tenancies, which the register shows end at %s times "
      "the rate of tenancies of 10 to 19 years at the same age." % (
          n(RT["turnover 2022-24"]["Mossgate"], 1), lst(RC["turnover 2022-24"]),
          n(1.0 / HZ["length multipliers"]["10+"], 1)))
    open(os.path.join(TASK, "submission.md"), "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
