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
BAT, FK, MG = F["battery"], F["forks"], F["margin"]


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
      "69), over the homes with a certificate: Linnet Rise %s and Ferrier Fields %s per cent. The certificates "
      "refute it: in %s pairs of consecutive readings of one home with no completed job in `works_log.csv` and no "
      "void since 1 April 2021 between, the two readings differ by %s points on average and %s per cent of pairs by "
      "five or more; of the %s such pairs at these homes whose first reading is below C (%s homes), %s per cent read "
      "at C or above the second time with nothing done." % (
          n(S1R["face value"]["Linnet Rise"]), n(S1R["face value"]["Ferrier Fields"]), n(EV["clean pairs"], 0),
          n(EV["pair differences"]["mean abs"]), n(EV["pairs five or more apart pct"], 1),
          RR["pairs"], RR["homes"], n(RR["observed pct"], 1)))
    w("3. Half the mean squared difference of those pairs is the variance of one reading about the home's own rating, "
      "%s SAP points squared. Within each estate and dwelling form, the variance of the homes' own ratings is the "
      "variance of their last readings less that (Linnet Rise %s of %s, Ferrier Fields %s of %s). Each home's "
      "rating is its last reading pulled toward its group's mean by the share that is the homes' own (Linnet Rise "
      "%s, Ferrier Fields %s), with that share of the reading variance left. The band is the one the full assessment "
      "gives the home, so it is set by the home's own rating, the level its certificates scatter around, with no "
      "further reading error on top. Ratings and the band edges are whole numbers (every one of the readings; "
      "`improvement_table.xlsx` Band scale, C 69 to 80), so 68 and 69 part at 68.5: a home's chance of being below "
      "band C is the normal chance of a rating under 68.5. A home with no certificate takes its group's mean and "
      "spread." % (
          n(EV["golden"]), n(F["groups"]["Linnet Rise, house"]["spread variance"]),
          n(F["groups"]["Linnet Rise, house"]["variance"]), n(F["groups"]["Ferrier Fields, house"]["spread variance"]),
          n(F["groups"]["Ferrier Fields, house"]["variance"]),
          n(F["groups"]["Linnet Rise, house"]["weight on own reading"], 3),
          n(F["groups"]["Ferrier Fields, house"]["weight on own reading"], 3)))
    w("4. Check: on those %s pairs, this model, run from each pair's first reading, expects %s per cent of second "
      "readings at C or above against %s observed; readings taken as exact expect %s, and the second reading "
      "spread around the first by twice the reading variance, with no pull toward the group, expects %s." % (RR["pairs"],n(RR["golden model pct"], 1), n(RR["observed pct"], 1),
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
      "`tenancy_register.csv`. From the register's tenancies running between January 2010 and December 2024, "
      "counted by calendar month (a tenancy at risk from the month after the one it began in to the month it ended), "
      "%s person-years at risk and %s tenancy ends that left the home empty (every end in those months but a "
      "succession or a mutual exchange, per `asset_strategy_2025.pdf` 4.2), by whole years since the tenancy began "
      "and the lead tenant's age reached (from the birth year at mid-year), flats and maisonettes apart; a tenancy "
      "the old system holds with no start date began before 1950." % (
          n(F["pool total"], 0), n(HZ["person-years 2010-24"], 0), n(HZ["ends that left the home empty 2010-24"], 0)))
    w("2. The quick read runs the homes forward on a curve by tenancy length alone: Calder Mount %s and Hobart Green "
      "%s per cent fall empty. The register refutes it: at any tenancy length the ending rate rises with the age "
      "the tenant has reached, from about a third of the youngest band's rate at 50 to 64 to two and a half times "
      "from 85 and nearly four times from 90, and the homes still to be re-let are not the register's mix (Calder "
      "Mount's median lead tenant is %s, %s per cent of them 75 or over; Hobart Green's is %s)." % (
          n(S2R["tenancy length only"]["Calder Mount"]), n(S2R["tenancy length only"]["Hobart Green"]),
          n(PP["Calder Mount"]["median age"], 1), n(PP["Calder Mount"]["share 75 or over pct"], 1),
          n(PP["Hobart Green"]["median age"], 1)))
    w("3. Fitted a Poisson model of those ends on their person-years: tenancy-length bands from 0, 1, 2, 3, 10 and "
      "20 years, times age-reached bands from 0, 25, 35, 50, 65, 75, 80, 85 and 90, times a flat term. Ran each "
      "home forward month by month from January 2025 to December 2029, its tenancy length and its tenant's age "
      "rising each month; the chance it falls empty is one less the survival. No step draws at random.")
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
    w("3. For each home not fallen empty since 1 April 2021, summed the table's points (the typical improvement "
      "each measure gives, which the asset team keeps for planning works, `asset_strategy_2025.pdf` 3.2) for the "
      "jobs completed after its last certificate's inspection date, and averaged over the estate's such homes; a home with no "
      "certificate (%s of them) has no assessment to count from and adds 0 points." % FK["no certificate, all works"][
          "homes"])
    w("4. Result: SAP points added by works since the last assessment, Ravel Court %s points on average (%s) and "
      "Mossgate %s (%s); at the other estates %s." % (
          n(G["works_ravel"]["golden"]), bnd("works_ravel"), n(G["works_mossgate"]["golden"]), bnd("works_mossgate"),
          others("works points", ("Ravel Court", "Mossgate"))))
    w("")
    w("**Combine**")
    w("1. An estate's share still below band C on 1 January 2030 is the sum, over its homes not fallen empty since 1 "
      "April 2021, of each home's chance of being below C today (its rating from the first result moved up by its "
      "works points from the third) times its chance of not falling empty first (the second), over all the estate's "
      "homes: %s; the programme takes one home in five or more, per the asset strategy's programme rule. A home "
      "fallen empty since 1 April 2021 was brought to at least band C before it was let again "
      "(`asset_strategy_2025.pdf` 4.1) and adds nothing; the %s of them whose latest certificate, taken after the "
      "void, reads below 69 show one reading's scatter, not a home below C." % (", ".join(
          "%s %s" % (e, n(ES[e]["still below 2030 pct"], 1)) for e in M),
          FK["fell empty, read below C after"]["latest"]))
    w("2. Each step left out: certificates read as exact (a home with no certificate counted as not below C) put "
      "Linnet Rise at %s (in); a tenancy-length curve puts "
      "Calder Mount at %s (in); the works since left out put Ravel Court at %s (in). Both hard steps left out bring "
      "in %s." % (n(RT["face value"]["Linnet Rise"], 1), n(RT["tenancy length only"]["Calder Mount"], 1),
                  n(RT["works since left out"]["Ravel Court"], 1), lst(RC["face value, tenancy length only"])))
    assert MG["every variant files the call"]
    w("3. Every one of the %d variants run, the valid routes in the Alternative Answers, files the same programme. "
      "The thinnest margin is %s, %s points short of the line; the nearest any variant comes to it is %s at %s, "
      "%s points %s, with the %s." % (
          MG["variants"], MG["golden nearest estate"], n(MG["golden nearest short"]), MG["nearest estate"],
          n(MG["nearest reading"]), n(MG["nearest gap"]), "above it" if MG["nearest side"] == "above" else "short",
          "group's own ratings on a grid prior" if MG["nearest label"].startswith("grid prior") else
          MG["nearest label"]))
    w("")
    w("## Alternative Answers / Paths\n")
    w("Valid routes:")
    t1 = FK["every reading to today, by arch"]["below"]
    t2 = FK["every reading to today, by estate"]["below"]
    def wide(e):
        v = [r[e] for k, r in S1F.items() if k.startswith("every")] + [t1[e], t2[e]]
        return "%s to %s" % (n(min(v)), n(max(v)))
    w("1. Every reading of a home pooled with its group, each carried by the table's points for the works since it: "
      "to the last assessment with the group's mean and spread from the last readings, or to today with them from "
      "the homes' averaged readings: Linnet Rise %s, Ferrier Fields %s per cent below C; same programme." % (
          wide("Linnet Rise"), wide("Ferrier Fields")))
    w("2. The reading variance from clean pairs no more than 8 or 5 years apart by inspection month, or with pairs "
      "beyond four standard deviations left out (%s to %s), or groups by estate alone instead of estate and dwelling "
      "form: every step 1 share inside its band; same programme." % (n(min(EV["forms"].values())),
                                                                    n(max(EV["forms"].values()))))
    gp = {k: v for k, v in S1F.items() if k.startswith("grid prior")}
    gp30 = {k: v for k, v in F["step 1 family 2030"].items() if k.startswith("grid prior")}
    rng = lambda D, e: "%s to %s" % (n(min(r[e] for r in D.values())), n(max(r[e] for r in D.values())))
    w("3. The group's spread of own ratings estimated on a grid (a nonparametric prior) instead of taken as normal: "
      "Linnet Rise %s, Ferrier Fields %s per cent below C; Ferrier Fields %s per cent below C in 2030; same "
      "programme." % (rng(gp, "Linnet Rise"), rng(gp, "Ferrier Fields"), rng(gp30, "Ferrier Fields")))
    w("4. Tenancy-length bands from 0, 1, 2, 5, 10, 20 and 30 years or from 0, 1, 2, 3, 5, 10, 15, 20 and 30, age "
      "bands in fives from 60 and the fit on 2015 to 2024 only, alone or together, or an estate term added: Calder "
      "Mount %s, Hobart Green %s per cent falling empty; same programme." % (fam(S2F, "Calder Mount"),
                                                                           fam(S2F, "Hobart Green")))
    w("5. The works since are forced: the log, the inspection dates and the table give one answer. A home with no "
      "certificate counted with every job the log holds for it gives Ravel Court %s points on average; same "
      "programme." % n(FK["no certificate, all works"]["works"]["Ravel Court"]))
    w("")
    w("Tempting wrong approaches:")
    c69, fr = FK["cut 69"], FK["fresh reading"]
    assert c69["call"] == fr["call"] == RC["face value"] and "Linnet Rise" in c69["call"]
    w("1. The band read with part of the certificates' own error left in: the latest certificate at face value (a home "
      "with no certificate counted as not below C), the chance of a rating under 69 instead of under 68.5, or the full assessment taken as one more reading with the "
      "certificates' scatter. Linnet Rise is then %s, %s or %s per cent below C and %s, %s or %s per cent below C "
      "in 2030, and the programme becomes %s. Ruled out by the clean repeat readings (%s per cent of first readings "
      "below C read at C or above the second time with nothing done), by the whole-number scale (Band scale: D 55 "
      "to 68, C 69 to 80, so a cut at 69 calls a home rated 69 below C half the time), and by the prompt's "
      "definition: the band is the one the full assessment gives the home, and no file gives that assessment a "
      "scatter of its own (the call moves only once it scatters by %s SAP points or more)." % (
          n(S1R["face value"]["Linnet Rise"]), n(c69["below"]["Linnet Rise"]), n(fr["below"]["Linnet Rise"]),
          n(RT["face value"]["Linnet Rise"], 1), n(c69["2030"]["Linnet Rise"], 1), n(fr["2030"]["Linnet Rise"], 1),
          lst(c69["call"]), n(RR["observed pct"], 1), n(fr["crossing sd"], 1)))
    w("2. The re-let share read off the register's history without the tenant's age: a curve by tenancy length alone "
      "(Calder Mount %s per cent falling empty, %s per cent below C in 2030, the programme %s) or each estate's own "
      "2022 to 2024 turnover carried to 2030 (Mossgate %s per cent, out, the programme %s). Ruled out by the "
      "register's person-years: at any tenancy length the ending rate rises with the age the tenant has reached, "
      "and the homes re-let since 2021 are mostly short tenancies, which end at more than four times the rate of "
      "tenancies of 10 to 19 years at the same age." % (
          n(S2R["tenancy length only"]["Calder Mount"]), n(RT["tenancy length only"]["Calder Mount"], 1),
          lst(RC["tenancy length only"]), n(RT["turnover 2022-24"]["Mossgate"], 1), lst(RC["turnover 2022-24"])))
    open(os.path.join(TASK, "submission.md"), "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
