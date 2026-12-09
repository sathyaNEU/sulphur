"""The goldens in golden/, from generator/figures.json and core.py's tables, and the golden ZIP:

  area_jobs_2027.csv          one row per lettings area for the rostering system: the year's jobs of each kind, the
                              engineer-hours and the engineers
  heating_engineers_2027.xlsx the recommendation and the engineers by area on the first sheet; the working of each
                              kind of job on its own sheet; what the quicker readings give on the last

    python3 task6/generator/deliver.py
"""
import csv
import json
import os
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
_argv, sys.argv = sys.argv, [sys.argv[0]]
import core as C  # noqa: E402
sys.argv = _argv
import postprocess  # noqa: E402
import world as WD  # noqa: E402

TASK = os.path.dirname(HERE)
GOLDEN = os.path.join(TASK, "golden")
FIG = json.load(open(os.path.join(HERE, "figures.json")))
A = C.AREAS
CSV_NAME, XLSX_NAME = "area_jobs_2027.csv", "heating_engineers_2027.xlsx"
BOLD = Font(bold=True)
HEAD = PatternFill("solid", fgColor="DDEBF7")
THIN = Border(bottom=Side(style="thin", color="8EA9DB"))


def call_sentence():
    return ("Set the 2027 establishment of the in-house heating service at fifteen engineers: three each in "
            "Glan-y-Don, Pen-y-Bryn and Tan-y-Coed and two each in Bryn Heulog, Cwm Tawel and Maes Derw, not the "
            "split that puts the third engineer in Maes Derw rather than Glan-y-Don.")


def area_csv():
    path = os.path.join(GOLDEN, CSV_NAME)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\r\n")
        w.writerow(["area", "returning_boiler_replacements", "check_repairs", "heat_pump_callouts", "engineer_hours",
                    "engineers"])
        for a in A:
            w.writerow([a, "%.1f" % FIG["step1 replacements"][a], "%.1f" % FIG["step2 repairs"][a],
                        "%.1f" % FIG["step3 call-outs"][a], "%d" % FIG["hours"][a], FIG["call"][a]])
    return path


def _table(ws, r0, header, rows, widths=None, fmt=None):
    if ws.freeze_panes is None:                       # the sheet's first table keeps its header in view
        ws.freeze_panes = ws.cell(row=r0 + 1, column=1).coordinate
    for j, h in enumerate(header, 1):
        c = ws.cell(row=r0, column=j, value=h)
        c.font, c.fill, c.border = BOLD, HEAD, THIN
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for i, row in enumerate(rows, r0 + 1):
        for j, v in enumerate(row, 1):
            c = ws.cell(row=i, column=j, value=v)
            if fmt and j - 1 < len(fmt) and fmt[j - 1] and isinstance(v, (int, float)):
                c.number_format = fmt[j - 1]
    return r0 + len(rows) + 2


def _title(ws, title, lines):
    ws["A1"] = title
    ws["A1"].font = Font(bold=True, size=13)
    r = 2
    for ln in lines:
        ws.cell(row=r, column=1, value=ln).alignment = Alignment(wrap_text=False)
        r += 1
    return r + 1


def _widths(ws, widths):
    for i, w in enumerate(widths):
        ws.column_dimensions[chr(65 + i)].width = w


def workbook():
    wb = Workbook()
    # 1. the recommendation
    ws = wb.active
    ws.title = "Recommendation"
    r = _title(ws, "Heating engineers by area for 2027", [
        call_sentence(),
        "Engineer-hours are the year's jobs at the standard times in the Heating Service Standard 2027 (14 hours a "
        "replacement, 2 a repair, 2.5 a call-out); engineers are the hours over 1,480, rounded up.",
    ])
    rows = [[a, FIG["call"][a], FIG["hours"][a], FIG["step1 replacements"][a], FIG["step2 repairs"][a],
             FIG["step3 call-outs"][a]] for a in A]
    rows.append(["All areas", FIG["engineers in all"], int(sum(FIG["hours"][a] for a in A)), None, None, None])
    r = _table(ws, r, ["Area", "Engineers", "Engineer-hours", "Returning boilers replaced", "Repairs from checks",
                       "Heat-pump call-outs"], rows, fmt=[None, "0", "#,##0", "0.0", "#,##0.0", "#,##0.0"])
    ws.cell(row=r, column=1, value="Each kind of job is worked on its own sheet; the Routes sheet sets out what the "
                                   "quicker readings of the same records give.")
    _widths(ws, (16, 11, 15, 16, 14, 14))
    # 2. the returning boilers
    s1w = FIG["step1 working"]
    ws = wb.create_sheet("Returning boilers")
    r = _title(ws, "Breakdown replacements of the boilers returning from the heat lease, 2027", [
        "Chance of failing in a year fitted on the asset register's boiler-years, each boiler at risk from the year "
        "after its fitting, or from the register's go-live on 1 January 2016 if later, to its removal or the end of "
        "2026 (%s boiler-years, %s removals): one level for each year of age to 37 and one for 38 and over, times the "
        "home's annual gas use (kWh over %s, a reference home's year) to the power %.3f." % (
            "{:,}".format(FIG["boiler-years"]),
                                                       "{:,}".format(s1w["removals in the fit"]), "11,500",
                                                       s1w["theta"]),
        "Each returning boiler read at its 2027 age and its own home's gas use. The returning homes burn %.2f times "
        "the gas of the homes on the Council's own boilers." % s1w["returning homes' gas use over the owned boilers' homes"],
    ])
    rows = [[a, s1w["returning boilers by area"][a], FIG["step1 replacements"][a],
             FIG["forms"]["step1"]["age_only"][a]] for a in A]
    r = _table(ws, r, ["Area", "Returning boilers", "Expected replacements 2027",
                       "Age table alone (for comparison)"], rows, fmt=[None, "#,##0", "0.0", "0.0"])
    ws.cell(row=r - 1, column=1, value="Check against the register: its boilers in fifths by their home's gas use, "
                                       "removals 2016 to 2026 in each fifth, observed and as each fit expects over "
                                       "the fifth's boiler-years").font = BOLD
    fifth = s1w["removals by fifth of gas use"]
    rows = [["Fifth %d" % (k + 1), fifth["observed"][k], fifth["golden"][k], fifth["age_only"][k],
             fifth["proportional"][k]] for k in range(5)]
    rows.append(["Chi-square (5 groups)", None, s1w["removals by fifth chi-square"]["golden"],
                 s1w["removals by fifth chi-square"]["age_only"], s1w["removals by fifth chi-square"]["proportional"]])
    r = _table(ws, r, ["Gas use", "Removals", "Age and gas use (this fit)", "Age only", "Failures in proportion to use"],
               rows, fmt=[None, "#,##0", "#,##0.0", "#,##0.0", "#,##0.0"])
    rows = [list(x) for x in s1w["chance at ages"]]
    ws.cell(row=r - 1, column=1, value="Chance of failing in the year at the returning boilers' ages").font = BOLD
    _table(ws, r, ["Age in 2027", "Home using 11,500 kWh a year", "Home at the returning homes' average use"], rows,
           fmt=[None, "0.0000", "0.0000"])
    _widths(ws, (22, 18, 24, 22, 24))
    # 3. the repairs
    s2w = FIG["step2 working"]
    ws = wb.create_sheet("Check repairs")
    r = _title(ws, "Repairs raised by the 2027 gas safety checks", [
        "Defects recorded on the 2022 to 2026 checks (%s completed checks on %s engineer-days, each day's list the "
        "completed checks one engineer did on the date) fitted jointly on the area, who did the check and the "
        "length of the day's list." % ("{:,}".format(s2w["completed checks"]), "{:,}".format(FIG["engineer-days"])),
        "A contractor's check records %.3f of the defects an in-house check does, and each further check on the "
        "day's list %.4f in the log. From 2027 every check is in-house on a list of nine, one a year in every home "
        "with a gas boiler, one repair for each defect." % (s2w["contractor"], s2w["per check on the day"]),
    ])
    rows = [[a, s2w["checks in 2027"][a], s2w["recorded rate"][a], s2w["rate at the 2027 standard"][a],
             FIG["step2 repairs"][a], FIG["forms"]["step2"]["face"][a]] for a in A]
    r = _table(ws, r, ["Area", "Checks in 2027", "Defects a check, as recorded", "Defects a check, in-house on a "
                       "list of nine", "Repairs 2027", "At the recorded rate (for comparison)"], rows,
               fmt=[None, "#,##0", "0.0000", "0.0000", "#,##0.0", "#,##0.0"])
    ws.cell(row=r - 1, column=1, value="Check against the record, in Glan-y-Don and Maes Derw (both kinds of check): "
                                       "defects recorded over each fit's own expected on lists of twelve or more, "
                                       "divided by the same on lists of nine or fewer").font = BOLD
    fl = s2w["flatness"]
    rows = [["Joint fit (this sheet)", fl["golden"]], ["Recorded rate, no adjustment", fl["face"]],
            ["Who checked only", fl["type_only"]]]
    _table(ws, r, ["Adjustment", "Ratio (1.0 is flat)"], rows, fmt=[None, "0.000"])
    _widths(ws, (34, 14, 18, 22, 14, 22))
    # 4. the call-outs
    s3w = FIG["step3 working"]
    ws = wb.create_sheet("Heat-pump call-outs")
    r = _title(ws, "Fault call-outs in 2027 on the heat pumps commissioned by December 2026", [
        "Each commissioning quarter's units at that quarter's own call-outs per unit (cohorts with less than three "
        "years on file completed at equal age from what they have shown; the youngest, with one quarter on file, at "
        "the level of the 2024 Q1 to 2026 Q2 cohorts), spread over the quarters since commissioning by the profile "
        "of the 2021 to 2023 cohorts.",
        "No units are commissioned after December 2026, so the call-outs in 2027 come from the units already in.",
    ])
    rows = [[a, s3w["units by area"][a], s3w["units commissioned in 2026"][a], s3w["last year's call-outs"][a],
             FIG["step3 call-outs"][a], FIG["forms"]["step3"]["trend8"][a]] for a in A]
    r = _table(ws, r, ["Area", "Units commissioned 2019 to 2026", "Of them in 2026", "Call-outs in 2026",
                       "Call-outs 2027", "Series' line carried forward (for comparison)"], rows,
               fmt=[None, "#,##0", "#,##0", "#,##0", "#,##0.0", "#,##0.0"])
    ws.cell(row=r - 1, column=1, value="Call-outs in the commissioning quarter and the three after it, per unit, by "
                                       "commissioning year (the units with four quarters on file)").font = BOLD
    rows = [[int(k), v] for k, v in sorted(s3w["first-year call-outs per unit"].items())]
    r = _table(ws, r, ["Commissioned", "Call-outs per unit, first four quarters"], rows, fmt=[None, "0.000"])
    ws.cell(row=r - 1, column=1, value="Share of a unit's three-year call-outs by quarter since commissioning "
                                       "(cohorts 2021 to 2023)").font = BOLD
    rows = [[q, v] for q, v in enumerate(s3w["lag profile"])]
    r = _table(ws, r, ["Quarters since commissioning", "Share"], rows, fmt=[None, "0.000"])
    # the cohort table: units and call-outs on file by commissioning quarter
    rows = []
    for c in range(C.NQ):
        on_file = int((C.CB[:, c, :] * C.OBS[c][None, :]).sum())
        rows.append(["%d Q%d" % (2019 + c // 4, c % 4 + 1), int(C.INST[:, c].sum()), on_file,
                     min(C.NQ - c, C.NL)])
    ws.cell(row=r - 1, column=1, value="Units and call-outs on file by commissioning quarter, all areas").font = BOLD
    _table(ws, r, ["Commissioned", "Units", "Call-outs on file", "Quarters on file"], rows,
           fmt=[None, "#,##0", "#,##0", "0"])
    _widths(ws, (26, 18, 16, 16, 15, 26))
    # 5. the routes
    ws = wb.create_sheet("Routes")
    r = _title(ws, "What the quicker readings of the same records give", [
        "Engineers by area under each reading; the recommendation's figures are on the first sheet.",
    ])
    names = [("Recommendation", FIG["call"], FIG["engineers in all"]),
             ("Age table, recorded defect rate, call-out series' line (eight quarters)",
              FIG["lattice"]["S1+S2+S3"]["engineers"], FIG["lattice"]["S1+S2+S3"]["engineers in all"]),
             ("Area level on the age table (indirect standardisation), who checked fitted, series' line (twelve "
              "quarters)",
              FIG["routes"]["rigorous"]["engineers"], FIG["routes"]["rigorous"]["engineers in all"]),
             ("Removals per boiler, recorded defect rate, last year's call-outs",
              FIG["routes"]["direct"]["engineers"], FIG["routes"]["direct"]["engineers in all"]),
             ("Returning boilers on the age table, the rest as recommended", FIG["lattice"]["S1"]["engineers"],
              FIG["lattice"]["S1"]["engineers in all"]),
             ("Repairs at the recorded defect rate, the rest as recommended", FIG["lattice"]["S2"]["engineers"],
              FIG["lattice"]["S2"]["engineers in all"]),
             ("Call-outs on the series' line, the rest as recommended", FIG["lattice"]["S3"]["engineers"],
              FIG["lattice"]["S3"]["engineers in all"])]
    rows = [[n] + [e[a] for a in A] + [t] for n, e, t in names]
    _table(ws, r, ["Reading"] + list(A) + ["All areas"], rows)
    _widths(ws, (64, 12, 12, 12, 12, 12, 12, 10))
    # 6. the notes: the records read and the conventions the working keeps, each from the pack or the standard
    ws = wb.create_sheet("Notes")
    r = _title(ws, "Notes", [])
    notes = [
        ("Records", "The asset register, the gas safety check visits, the heat-pump register and the call-out tickets "
                    "to 31 December 2026, as exported on 4 and 5 January 2027; each home's 2026 gas use from the "
                    "supplier's meter data, as received on 6 January 2027."),
        ("Returning boilers", "The boilers listed in Schedule A of the heat lease notice. Replacing the Council's own "
                              "boilers stays with the capital works programme (Heating Service Standard 2027, 2.2). "
                              "A boiler condemned as unsafe and taken out counts as a breakdown beyond repair (2.1)."),
        ("Boiler-years", "Each boiler on the register is at risk from the year after its fitting (none was removed in "
                         "its fitting year), or from 1 January 2016 when the register went live if that is later, to "
                         "its removal or the end of 2026."),
        ("Gas use", "Each home's 2026 consumption as supplied, estimated and part-year reads included."),
        ("Checks", "One check a year in every home with a gas boiler, in-house on a day's list of nine, and one repair "
                   "for each defect recorded (standard 3.1 and 3.2)."),
        ("Visits", "A row re-sent by an engineer's tablet is the same visit (one visit id) and is counted once. A "
                   "no-access visit is not a check and is not on the day's list of checks."),
        ("Visit dates", "The contractor's visits are dated day first (dd/mm/yyyy) and the in-house team's year first; "
                        "both are read as the date of the visit."),
        ("Call-outs", "A ticket re-opened for the same fault is one call-out (standard 4.1); the re-opens are not "
                      "added. No heat pumps are commissioned under the grant round after December 2026."),
        ("Hours", "Standard times from the standard's section 5: 14 hours a replacement, 2 a repair, 2.5 a call-out; "
                  "an engineer's productive year is 1,480 hours (6.1)."),
        ("Rounding", "Jobs to one decimal place; engineer-hours are the jobs as shown at the standard times, to the "
                     "whole hour; each area's engineers are its hours over 1,480, rounded up to a whole engineer "
                     "(6.2)."),
    ]
    _table(ws, r, ["Item", "Note"], [list(n) for n in notes])
    for i in range(len(notes)):
        ws.cell(row=r + 1 + i, column=2).alignment = Alignment(wrap_text=True, vertical="top")
        ws.cell(row=r + 1 + i, column=1).alignment = Alignment(vertical="top")
    _widths(ws, (20, 100))
    path = os.path.join(GOLDEN, XLSX_NAME)
    wb.save(path)
    postprocess.normalize_ooxml(path, WD.PEOPLE["gas"], WD.PEOPLE["gas"], "2027-01-11T09:02:00Z",
                                "2027-01-13T16:48:31Z", title="Heating engineers by area for 2027", excel=True,
                                company=WD.ORG)
    return path


def main():
    os.makedirs(GOLDEN, exist_ok=True)
    for name in os.listdir(GOLDEN):
        if name not in (CSV_NAME, XLSX_NAME):
            os.remove(os.path.join(GOLDEN, name))
    area_csv()
    workbook()
    import datetime as dt
    postprocess.own_mtimes(GOLDEN, {CSV_NAME: dt.datetime(2027, 1, 13, 16, 52, 7, tzinfo=dt.timezone.utc)})
    zpath = os.path.join(TASK, "golden.zip")
    postprocess.zip_folder(GOLDEN, zpath)
    print("golden:", sorted(os.listdir(GOLDEN)), "->", zpath)


if __name__ == "__main__":
    main()
