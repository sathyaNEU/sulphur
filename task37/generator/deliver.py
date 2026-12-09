"""The golden deliverables the prompt asks for, every figure from generator/figures.json:

  pretrial_unit_beds_2027.csv   one row per court
  pretrial_units_2027.xlsx      the units first, then each figure's working, the rotation check, the routes set
                                aside, and the definitions

    python3 task37/generator/deliver.py      -> writes task37/golden/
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
CSV_NAME = "pretrial_unit_beds_2027.csv"
XLSX_NAME = "pretrial_units_2027.xlsx"
FIG = json.load(open(os.path.join(HERE, "figures.json")))
STAMPS = {CSV_NAME: dt.datetime(2026, 2, 17, 22, 4, 51, tzinfo=dt.timezone.utc)}
CT = FIG["courts"]
IN = FIG["call"]
OUT = FIG["out"]
NAMES = C.NAMES


def lst(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


CALL = ("Open pretrial release units at %s in 2027; %s stay under 20 held beds on an average day and get none."
        % (lst(IN), lst(OUT)))


def write_csv():
    with open(os.path.join(GOLD, CSV_NAME), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\r\n")
        w.writerow(["court", "held_72h_share_2027_pct", "days_held_2027", "money_bail_arraignments_2027",
                    "held_beds_avg_day_2027", "release_unit_2027"])
        for c in NAMES:
            v = CT[c]
            w.writerow([c, "%.2f" % v["held share pct"], "%.2f" % v["days held"], v["arraignments"],
                        "%.2f" % v["beds"], "yes" if v["unit"] else "no"])


HEAD = Font(name="Calibri", bold=True, size=10, color="FFFFFF")
FILL = PatternFill("solid", fgColor="203864")
TITLE = Font(name="Calibri", bold=True, size=13)
SUB = Font(name="Calibri", italic=True, size=9, color="595959")
BOLD = Font(name="Calibri", bold=True, size=10)


def table(ws, r0, header, rows, fmts=None, widths=None):
    for j, h in enumerate(header, 1):
        c = ws.cell(row=r0, column=j, value=h)
        c.font, c.fill = HEAD, FILL
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for i, r in enumerate(rows, r0 + 1):
        for j, v in enumerate(r, 1):
            c = ws.cell(row=i, column=j, value=v)
            if fmts and fmts[j - 1]:
                c.number_format = fmts[j - 1]
    if widths:
        for j, wd in enumerate(widths, 1):
            ws.column_dimensions[ws.cell(row=r0, column=j).column_letter].width = wd
    return r0 + len(rows) + 1


def write_xlsx():
    wb = Workbook()
    G = FIG["graded"]
    # 1. the units
    ws = wb.active
    ws.title = "Units 2027"
    ws["A1"] = CALL
    ws["A1"].font = TITLE
    ws["A2"] = ("Held beds on an average day of 2027 = money-bail arraignments x share still held at 72 hours under "
                "the 2027 schedule x days in jail from arraignment / 365; a unit at 20 beds or more (Pretrial Plan "
                "2027, 3.1).")
    ws["A2"].font = SUB
    rows = [[c, "Unit" if CT[c]["unit"] else "No unit", CT[c]["beds"], CT[c]["arraignments"],
             CT[c]["held share pct"] / 100.0, CT[c]["days held"]] for c in sorted(NAMES, key=lambda c: -CT[c]["beds"])]
    table(ws, 4, ["Court", "2027", "Held beds, average day", "Money-bail arraignments", "Held at 72 hours",
                  "Days in jail"], rows, [None, None, "0.00", "#,##0", "0.0%", "0.0"], [14, 10, 14, 16, 14, 12])
    ws.freeze_panes = "B5"
    # 2. step 1
    ws = wb.create_sheet("Held at 72 hours")
    ws["A1"] = "Share of July to December 2025 money-bail defendants still held at 72 hours, under the 2027 caps"
    ws["A1"].font = TITLE
    ws["A2"] = ("Posting fitted on the amount with the judge's own amount level from the arraignment calendar's "
                "rotation (first stage: log amount on class, income, risk, court and the judge's level from the "
                "judge's other defendants; second stage: a logit of posting within 72 hours with the first stage's "
                "residual), 2021 to 2025; each defendant repriced at the cap.")
    ws["A2"].font = SUB
    a = FIG["assembly"]
    r1 = FIG["step 1 routes"]
    rows = [[c, a["pool"][c], a["pool above cap pct"][c] / 100.0, a["pool held recorded pct"][c] / 100.0,
             CT[c]["held share pct"] / 100.0, r1["cross-section"][c] / 100.0] for c in NAMES]
    r = table(ws, 4, ["Court", "Defendants, July to December 2025", "Amount above its class's cap",
                      "Held at 72 hours as recorded", "Held at 72 hours under the caps",
                      "Cross-section (set aside)"], rows, [None, "#,##0", "0.0%", "0.0%", "0.0%", "0.0%"],
              [14, 16, 16, 16, 16, 16])
    pr = FIG["posting response"]
    ws.cell(row=r + 1, column=1, value="Posting response per log unit of the amount: %.3f from the rotation; %.3f "
            "across defendants; %.3f within each judge's defendants (wrong sign)." % (
                pr["golden"], pr["cross-section"], pr["judge fixed effects"])).font = SUB
    ws.freeze_panes = "B5"
    # 3. step 2
    ws = wb.create_sheet("Days in jail")
    ws["A1"] = "Days in jail from arraignment for a 2027 defendant still held at 72 hours"
    ws["A1"].font = TITLE
    q = FIG["queue"]
    ws["A2"] = ("Monthly stock of pending cases run from December 2025 with 2025's filings and the appointments "
                "order's judges; days held fitted on each month's opening pending over disposition capacity (court-month "
                "cohorts, January 2021 to June 2025, weighted by held defendants): %.2f + %.2f days per month of "
                "backlog." % tuple(q["days on backlog"]))
    ws["A2"].font = SUB
    r2_ = FIG["step 2 routes"]
    rows = [[c, q["pending dec 2025"][c], q["filings 2025 a month"][c], q["capacity 2027 a month"][c],
             q["backlog dec 2025 months"][c], q["backlog 2027 months"][c], CT[c]["days held"],
             r2_["2025 level"][c]] for c in NAMES]
    table(ws, 4, ["Court", "Pending, December 2025", "Filings a month, 2025", "Disposition capacity a month, 2027",
                  "Backlog, December 2025 (months)", "Backlog, 2027 (months)", "Days in jail, 2027",
                  "2025 level (set aside)"], rows, [None, "#,##0", "0.0", "0.0", "0.00", "0.00", "0.00", "0.00"],
          [14, 14, 14, 16, 16, 14, 14, 14])
    ws.freeze_panes = "B5"
    # 4. step 3
    ws = wb.create_sheet("Arraignments 2027")
    ws["A1"] = "Money-bail arraignments in 2027"
    ws["A1"].font = TITLE
    ws["A2"] = ("July to December 2025, under the cite-and-release act, carried to a full year on each court's "
                "monthly pattern of 2021 to 2024, no growth (Pretrial Plan 2027, 5.1).")
    ws["A2"].font = SUB
    r3 = FIG["step 3 routes"]
    rows = [[c, a["arraignments h2 2025"][c], CT[c]["arraignments"], r3["2025 calendar year"][c],
             r3["July to December 2025 doubled"][c]] for c in NAMES]
    table(ws, 4, ["Court", "July to December 2025", "2027", "2025 calendar year (set aside)",
                  "Second half doubled (set aside)"], rows, [None, "#,##0", "#,##0", "#,##0", "#,##0"],
          [14, 14, 12, 18, 18])
    ws.freeze_panes = "B5"
    # 5. the rotation check
    ws = wb.create_sheet("Rotation check")
    ws["A1"] = "Each judge's posting share against the judge's own amount level, 2021 to 2025"
    ws["A1"].font = TITLE
    rc = FIG["rotation check"]
    rows = [["Observed", rc["observed"]], ["Posting model fitted from the rotation", rc["golden"]],
            ["Cross-section", rc["naive"]], ["Cross-section with the ties score", rc["proxy"]]]
    table(ws, 3, ["Slope of posting share per log unit of the judge's level (net of class and court)", "Slope"],
          rows, [None, "0.000"], [58, 10])
    # 6. routes
    ws = wb.create_sheet("Routes set aside")
    ws["A1"] = "What each shortcut gives, beside the plan's figures (held beds, average day of 2027)"
    ws["A1"].font = TITLE
    keys = [("golden", "This plan"), ("step 1 cross-section", "Posting fitted across defendants"),
            ("step 1 judge fixed effects", "Posting fitted within each judge's defendants"),
            ("step 2 2025 level", "2025's days held carried into 2027"),
            ("step 2 2025 level scaled by the judges", "2025's days scaled by the judges' ratio"),
            ("step 2 pending over dispositions, closing pending", "Backlog as closing pending over dispositions"),
            ("step 3 2025 calendar year", "2025 calendar year's arraignments"),
            ("both hard steps hurried", "Cross-section and 2025's days")]
    rows = [[lab] + [FIG["routes"][k][c] for c in NAMES] + [lst(FIG["route calls"][k])] for k, lab in keys]
    table(ws, 3, ["Route"] + NAMES + ["Units"], rows, [None] + ["0.00"] * len(NAMES) + [None],
          [40] + [11] * len(NAMES) + [46])
    # 7. definitions
    ws = wb.create_sheet("Definitions")
    ws["A1"] = "Definitions and conventions"
    ws["A1"].font = TITLE
    notes = [
        ("Siting rule", "Pretrial Plan 2027, 3.1: a unit if money-bail defendants still held 72 hours after "
                        "arraignment fill 20 or more of the court's jail beds on an average day in 2027."),
        ("72 hours", "From the arraignment time the clerk records (Plan 4.2)."),
        ("Days in jail", "Arraignment to release on any ground, a sentence included; a move between facilities is "
                         "not a release (Plan 4.3). A stay open at the extract of January 9, 2026 counts to it."),
        ("Average day", "The year's bed-days over 365 (Plan 4.4)."),
        ("Court", "The arraigning court (Plan 4.5)."),
        ("Caps", "Uniform Bail Schedule 2027, 2.2: an amount above its class's cap is set at the cap; class B "
                 "uncapped."),
        ("Planning basis", "Plan 5.1 and 5.2: arraignments at the level since July 1, 2025 for a full year, no "
                           "growth; filings at 2025's level; judges per Administrative Order 2025-17."),
        ("Records", "%s money-bail arraignments, 2021 to 2025; %s rows with no risk score (weekend "
                    "arraignments of 2021) left out of the posting fit." % ("{:,}".format(a["rows"]),
                                                                           "{:,}".format(a["risk blank"]))),
        ("Rounding", "Shares and days to two decimals, arraignments to whole defendants, beds to two decimals."),
    ]
    table(ws, 3, ["Item", "Definition"], [list(n) for n in notes], None, [18, 110])
    wb.save(os.path.join(GOLD, XLSX_NAME))
    postprocess.normalize_ooxml(os.path.join(GOLD, XLSX_NAME), WD.PEOPLE["analyst"], WD.PEOPLE["analyst"],
                                "2026-02-10T15:32:00Z", "2026-02-17T21:48:13Z", excel=True, company=WD.ORG)


def main():
    if os.path.isdir(GOLD):
        shutil.rmtree(GOLD)
    os.makedirs(GOLD)
    write_csv()
    write_xlsx()
    postprocess.own_mtimes(GOLD, STAMPS)
    print(open(os.path.join(GOLD, CSV_NAME)).read())


if __name__ == "__main__":
    main()
