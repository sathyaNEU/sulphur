"""The golden deliverables the prompt asks for, every figure from generator/figures.json:

  estate_retrofit_need_2030.csv        one row per estate
  retrofit_programme_2025_2029.xlsx    the programme list first, then the estate table, the readings' own error, the
                                       re-let projection, the works since, the routes set aside, notes

    python3 task36/generator/deliver.py      -> writes task36/golden/
"""
import csv
import datetime as dt
import json
import os
import shutil
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
sys.dont_write_bytecode = True
import postprocess  # noqa: E402
import core as C  # noqa: E402
import world as WD  # noqa: E402

TASK = os.path.dirname(HERE)
GOLD = os.path.join(TASK, "golden")
CSV_NAME = "estate_retrofit_need_2030.csv"
XLSX_NAME = "retrofit_programme_2025_2029.xlsx"
FIG = json.load(open(os.path.join(HERE, "figures.json")))
STAMPS = {CSV_NAME: dt.datetime(2025, 1, 29, 16, 12, 37, tzinfo=dt.timezone.utc)}
ES = FIG["estates"]
IN = FIG["call"]
OUT = FIG["out"]


def lst(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


CALL = ("Put %s into the 2025 to 2029 retrofit programme. Leave %s to the void standard: on 1 January 2030 fewer than "
        "one home in five on each of them would still be below band C, once the certificates are read for what a full "
        "assessment would find, the homes that will fall empty first are taken out and the works done since each "
        "home's last assessment are counted." % (lst(IN), lst(OUT)))


def write_csv():
    with open(os.path.join(GOLD, CSV_NAME), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\r\n")
        w.writerow(["estate", "homes", "homes_not_fallen_empty_since_2021_04_01", "below_band_c_at_last_assessment_pct",
                    "fall_empty_before_2030_pct", "sap_points_from_works_since_last_assessment",
                    "all_homes_still_below_band_c_2030_pct", "programme_2025_2029"])
        for e in C.MEMBERS:
            r = ES[e]
            w.writerow([e, r["homes"], r["pool"], "%.2f" % r["below pct"], "%.2f" % r["fall empty pct"],
                        "%.2f" % r["works points"], "%.2f" % r["still below 2030 pct"],
                        "In" if r["programme"] == "in" else "Out"])


HEAD = Font(name="Calibri", bold=True, size=10, color="FFFFFF")
FILL = PatternFill("solid", fgColor="375623")
TITLE = Font(name="Calibri", bold=True, size=13)
BOLD = Font(name="Calibri", bold=True, size=11)
NOTE = Font(name="Calibri", italic=True, size=9, color="595959")
YES = PatternFill("solid", fgColor="E2EFDA")


def table(ws, r0, header, rows, fmts=None, widths=None):
    for j, h in enumerate(header, 1):
        c = ws.cell(row=r0, column=j, value=h)
        c.font, c.fill = HEAD, FILL
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for i, row in enumerate(rows, r0 + 1):
        for j, v in enumerate(row, 1):
            c = ws.cell(row=i, column=j, value=v)
            if fmts and fmts[j - 1] and isinstance(v, (int, float)):
                c.number_format = fmts[j - 1]
    if widths:
        for j, wdt in enumerate(widths, 1):
            ws.column_dimensions[ws.cell(row=r0, column=j).column_letter].width = wdt
    return r0 + len(rows) + 1


def write_xlsx():
    wb = Workbook()
    ws = wb.active
    ws.title = "Programme"
    ws["A1"] = "Retrofit programme 2025 to 2029: %s" % lst(IN)
    ws["A1"].font = TITLE
    ws["A2"] = CALL
    ws["A2"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells("A2:F2")
    ws.row_dimensions[2].height = 62
    ws["A3"] = ("Share of all the estate's homes still below band C (SAP under 69) on 1 January 2030 with only the void "
                "standard's works; an estate goes in at one home in five (AD/24/31, 5.3 and 5.4).")
    ws["A3"].font = NOTE
    order = sorted(IN, key=lambda e: -ES[e]["still below 2030 pct"]) + \
        sorted(OUT, key=lambda e: -ES[e]["still below 2030 pct"])
    rows = [[e, ES[e]["homes"], ES[e]["still below 2030 pct"], "In" if e in IN else "Out"] for e in order]
    table(ws, 5, ["Estate", "Homes", "Still below band C on 1 January 2030 (%)", "Programme"], rows,
          [None, "#,##0", "0.0", None], [18, 10, 22, 12])
    for i in range(6, 6 + len(IN)):
        for j in range(1, 5):
            ws.cell(row=i, column=j).fill = YES
    ws.freeze_panes = "A6"

    ws = wb.create_sheet("Estates")
    ws["A1"] = "By estate: the homes not fallen empty since 1 April 2021 and what happens to them by 2030"
    ws["A1"].font = TITLE
    rows = [[e, ES[e]["homes"], ES[e]["pool"], ES[e]["below pct"], ES[e]["fall empty pct"], ES[e]["works points"],
             ES[e]["still below 2030 pct"], "In" if e in IN else "Out"] for e in C.MEMBERS]
    rows.append(["All estates", FIG["homes total"], FIG["pool total"], None, None, None, None, None])
    table(ws, 3, ["Estate", "Homes", "Not fallen empty since 1 April 2021", "Of those, below band C at last "
                  "assessment (%)", "Of those, will fall empty before 1 January 2030 (%)",
                  "SAP points from works since last assessment (average)", "All homes still below band C on 1 "
                  "January 2030 (%)", "Programme"], rows,
          [None, "#,##0", "#,##0", "0.00", "0.00", "0.00", "0.00", None], [16, 9, 14, 16, 16, 16, 16, 11])
    ws.freeze_panes = "B4"

    ws = wb.create_sheet("Assessment error")
    ev = FIG["error variance"]
    ws["A1"] = "How far a certificate's rating sits from the home's own rating"
    ws["A1"].font = TITLE
    ws["A2"] = ("Consecutive certificates of one home with no completed works and no void between them: %s pairs. Half "
                "their mean squared difference is the variance of one reading about the home's rating." % format(
                    ev["clean pairs"], ","))
    ws["A2"].font = NOTE
    pdiff = ev["pair differences"]
    rows = [["All clean pairs (used)", ev["forms"]["all"]], ["Pairs no more than 8 years apart", ev["forms"]["gap96"]],
            ["Pairs no more than 5 years apart", ev["forms"]["gap60"]],
            ["Pairs beyond four standard deviations left out", ev["forms"]["trim"]]]
    r = table(ws, 4, ["Clean pairs", "Reading variance (SAP points squared)"], rows, [None, "0.00"], [46, 18])
    ws.cell(row=r + 1, column=1, value="Mean absolute difference between the two readings (SAP points)")
    ws.cell(row=r + 1, column=2, value=pdiff["mean abs"]).number_format = "0.00"
    ws.cell(row=r + 2, column=1, value="Share of pairs five or more points apart")
    ws.cell(row=r + 2, column=2, value=pdiff["share 5 or more apart"]).number_format = "0.0%"
    form = {"house": "houses and bungalows", "flat": "flats and maisonettes"}
    rows = [[k.split(", ")[0] + ", " + form[k.split(", ")[1]], v["homes read"], v["mean"], v["variance"],
             v["spread variance"], v["weight on own reading"]] for k, v in FIG["groups"].items()]
    r = table(ws, r + 4, ["Homes not fallen empty, by estate and form", "With a certificate",
                          "Mean last rating", "Variance of last ratings", "Variance of homes' own ratings",
                          "Weight on a home's own reading"], rows,
              [None, "#,##0", "0.00", "0.00", "0.00", "0.000"])
    ws.cell(row=r + 1, column=1, value=(
        "Each home's own rating is estimated from its last certificate, pulled toward its group's mean by the weight "
        "shown; its chance of being below band C is read from that estimate and its uncertainty. A home with no "
        "certificate takes its group's spread.")).font = NOTE
    rc = FIG["re-read check"]
    rows = [["Observed", rc["observed pct"]], ["This model", rc["golden model pct"]],
            ["Certificates read as exact", rc["face value pct"]],
            ["Reading error alone, no pull toward the group", rc["flat prior pct"]]]
    table(ws, r + 3, ["Homes read below band C and read again with nothing done between: second reading at C or above "
                      "(per cent, %d pairs)" % rc["pairs"], "Per cent"], rows, [None, "0.0"])

    ws = wb.create_sheet("Falling empty")
    hz = FIG["hazard"]
    ws["A1"] = "Tenancies ending with the home handed back, 2010 to 2024"
    ws["A1"].font = TITLE
    ws["A2"] = ("Fitted on the register's %s person-years and %s tenancy ends that left the home empty (a succession "
                "or a mutual exchange passes the home on). Yearly rate = base x length multiplier x age multiplier "
                "(x the flat multiplier for a flat or maisonette)." % (format(hz["person-years 2010-24"], ",.0f"),
                                                                       format(hz["ends that left the home empty 2010-24"],
                                                                              ",")))
    ws["A2"].font = NOTE
    ws["A3"] = "Base rate per year: %.4f; flat or maisonette: x %.3f" % (hz["base per year"], hz["flat multiplier"])
    rows = [["Tenancy %s years" % k, v] for k, v in hz["length multipliers"].items()]
    r = table(ws, 5, ["Years since the tenancy began", "Multiplier"], rows, [None, "0.000"], [34, 12])
    rows = [["Lead tenant aged %s" % k, v] for k, v in hz["age multipliers"].items()]
    r = table(ws, r + 2, ["Lead tenant's age reached", "Multiplier"], rows, [None, "0.000"])
    pp = FIG["pool profile"]
    rows = [[e, pp[e]["median tenancy years"], pp[e]["median age"], pp[e]["share 75 or over"], ES[e]["fall empty pct"]]
            for e in C.MEMBERS]
    table(ws, r + 2, ["Homes not fallen empty since 1 April 2021", "Median tenancy length on 1 January 2025 (years)",
                      "Median lead tenant age", "Share aged 75 or over", "Will fall empty before 1 January 2030 (%)"],
          rows, [None, "0.0", "0.0", "0.0%", "0.00"])

    ws = wb.create_sheet("Works since")
    ws["A1"] = "Works completed after each home's last assessment, valued by the improvement table"
    ws["A1"].font = TITLE
    rows = [[e, ES[e]["pool"], ES[e]["works points"]] for e in C.MEMBERS]
    table(ws, 3, ["Estate", "Homes not fallen empty since 1 April 2021", "Average SAP points added"], rows,
          [None, "#,##0", "0.00"], [16, 18, 16])
    ws["A13"] = ("A job counts when it was completed after the inspection date of the home's last certificate; a boiler "
                 "counts by the boiler it replaced.")
    ws["A13"].font = NOTE

    ws = wb.create_sheet("Routes")
    ws["A1"] = "Other readings, the figure each files, and why each is set aside"
    ws["A1"].font = TITLE
    rt, rc_ = FIG["routes"], FIG["route calls"]
    why = {
        "golden": "This plan.",
        "face value": "Counts each certificate's rating as the home's own: a quarter of the homes read below C with "
                      "nothing done are read at C or above next time (Assessment error sheet).",
        "tenancy length only": "Reads the ending rate by tenancy length alone: the register's person-years rise "
                               "steeply with the tenant's age reached, and the homes not yet re-let are older "
                               "tenancies with older tenants (Falling empty sheet).",
        "face value, tenancy length only": "Both of the above.",
        "turnover 2022-24": "Each estate's own recent turnover carried to 2030: the homes re-let since 2021 are "
                            "mostly short tenancies, which end far faster than the homes still waiting.",
        "nothing falls empty": "Ignores the void standard's re-lets before 2030.",
        "works since left out": "Reads the last certificate as today's rating, missing works completed since.",
        "run: calibrated": "Reading error added on top of the fitted estimate, and each estate's own 2020 pool's "
                           "five-year record.",
    }
    label = {"golden": "This plan", "face value": "Certificates read as exact",
             "tenancy length only": "Falling empty by tenancy length alone",
             "face value, tenancy length only": "Both of the above", "turnover 2022-24": "Each estate's 2022 to 2024 "
             "turnover", "nothing falls empty": "No home falls empty before 2030",
             "works since left out": "Works since the last assessment left out",
             "run: calibrated": "Reading error added on top; each estate's 2020 homes"}
    rows = [[label[k]] + [rt[k][e] for e in C.MEMBERS] + [", ".join(rc_[k]), why[k]] for k in why]
    table(ws, 3, ["Reading"] + C.MEMBERS + ["Estates in", "Why set aside"], rows,
          [None] + ["0.0"] * 7 + [None, None], [30] + [10] * 7 + [40, 90])

    ws = wb.create_sheet("Notes")
    notes = [
        "Records to 31 December 2024, pulled 13 January 2025.",
        "A home's band for the programme is the one the programme's full SAP assessment would give it; band C is SAP "
        "69 to 80 (AD/24/31, 5.4).",
        "The homes the programme must treat are those not fallen empty since 1 April 2021: a home that fell empty "
        "since was brought to band C before it was let again (AD/24/31, 4.1). Homes void on 31 December 2024 are "
        "being brought to band C.",
        "Superseded lodgements are left out; a corrected lodgement of the same inspection is the reading.",
        "Tenancies the old system holds without a start date began before 1950 and fall in the longest length band.",
        "Every one of %d variants of the three steps (error variance four ways, last or every reading, two "
        "groupings; three length schemes, two age schemes, two fit windows, estate effects) files the same "
        "programme; the nearest any reading comes to the line is %.2f points (%s)." % (
            FIG["battery"]["readings"], FIG["battery"]["nearest"][FIG["battery"]["nearest estate"]],
            FIG["battery"]["nearest estate"]),
    ]
    ws["A1"] = "Notes"
    ws["A1"].font = TITLE
    for i, n in enumerate(notes, 3):
        ws.cell(row=i, column=1, value=n)
    ws.column_dimensions["A"].width = 130
    wb.save(os.path.join(GOLD, XLSX_NAME))
    postprocess.normalize_ooxml(os.path.join(GOLD, XLSX_NAME), WD.PEOPLE["assets"], WD.PEOPLE["assets"],
                                "2025-01-27T09:21:00Z", "2025-01-29T17:04:52Z", excel=True, company=WD.ORG)


def main():
    if os.path.isdir(GOLD):
        shutil.rmtree(GOLD)
    os.makedirs(GOLD)
    write_csv()
    write_xlsx()
    postprocess.own_mtimes(GOLD, STAMPS)
    print(sorted(os.listdir(GOLD)))


if __name__ == "__main__":
    main()
