"""The golden deliverables the prompt asks for: the CSV the warning system loads (one row per town, the three expected
counts and their total) and the council's workbook (the list on its first sheet, then how each town's figures were
reached). Every number comes from figures.json, which results.py wrote from the cut pack.

    python3 task33/generator/deliver.py            -> writes task33/golden/
    python3 task33/generator/deliver.py --zips     -> cuts target.zip and the golden ZIP from the final build
"""
import csv
import datetime as dt
import json
import os
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
import postprocess  # noqa: E402

FILES = {"csv": "flood_alerts_2027_by_town.csv", "wb": "frequent_alert_list_2027.xlsx"}
ORG = "Lorne Firth Council"
AUTHOR = "Alexandra Thompson"
REVIEWER = "Donald Warren"
TOWNS = ["Arnmouth", "Brackley Quay", "Carran", "Dunlin Bay", "Elmsford", "Fennick", "Glenarrow", "Hallowmoss"]
COMP = ["coastal alert tides", "river alert floods", "surface-water alert storms"]
CSV_COLS = ["town", "coastal_alert_tides_2027", "river_alert_floods_2027", "surface_water_alert_storms_2027",
            "expected_alerts_2027"]
HEAD = Font(name="Arial", bold=True, size=9, color="FFFFFF")
BODY = Font(name="Arial", size=9)
BOLD = Font(name="Arial", size=9, bold=True)
TITLE = Font(name="Arial", size=12, bold=True, color="0B3C49")
NOTE = Font(name="Arial", size=8, italic=True, color="555555")
FILL = PatternFill("solid", fgColor="0B3C49")
LISTED = PatternFill("solid", fgColor="DCEBEF")
THIN = Side(style="thin", color="B7C4C8")
BOX = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)
ROUTE_LABEL = {
    "hedge": "The office's 2027 tables; each young town gauge's own years counted; the tips as logged",
    "hedge:office tables": "The office's 2027 tables; each young town gauge's own years; the maker's correction",
    "hedge:latest year": "The latest year's tide; each young town gauge's own years; the maker's correction",
    "calibrated": "The latest year's tide; regression on the upstream gauge with its residual spread; Glenarrow's "
                  "weighing-gauge loss for every gauge",
    "cutoff": "The tide since 2025; the extension on the paired floods alone; the maker's correction above 90 mm/h",
    "cutoff:2024 and 60 mm/h": "The tide since 2024; the paired floods alone; the maker's correction above 60 mm/h",
    "cutoff:2025 and 120 mm/h": "The tide since 2025; the paired floods alone; the maker's correction above 120 mm/h",
    "cutoff:2026 and 90 mm/h": "The tide since 2026; the paired floods alone; the maker's correction above 90 mm/h",
    "generous": "The 13.5 m design depth; the town's whole spread on the paired line; the checks' average loss held",
}
LEFT_LABEL = {
    "S1": "Coastal from the office's 2027 tables, the rest as here",
    "S2": "River from an ordinary regression on the upstream gauge, the rest as here",
    "S3": "Surface water from the tips as logged, the rest as here",
    "S1+S2": "Coastal and river both short, surface water as here",
    "S1+S3": "Coastal and surface water both short, river as here",
    "S2+S3": "River and surface water both short, coastal as here",
    "S1+S2+S3": "All three short (tables, regression, tips as logged)",
}


def _hdr(ws, row, values, widths=None, height=30):
    for j, v in enumerate(values, 1):
        c = ws.cell(row=row, column=j, value=v)
        c.font, c.fill, c.border = HEAD, FILL, BOX
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[row].height = height
    if widths:
        for j, w in enumerate(widths):
            ws.column_dimensions[chr(65 + j)].width = w


def _row(ws, row, values, fmts=None, font=BODY, fill=None):
    for j, v in enumerate(values, 1):
        c = ws.cell(row=row, column=j, value=v)
        c.font, c.border = font, BOX
        if fill is not None:
            c.fill = fill
        if fmts and j - 1 < len(fmts) and fmts[j - 1]:
            c.number_format = fmts[j - 1]


def _title(ws, text, sub=None):
    ws["A1"] = text
    ws["A1"].font = TITLE
    if sub:
        ws["A2"] = sub
        ws["A2"].font = NOTE


def _note(ws, row, text):
    ws.cell(row=row, column=1, value=text).font = NOTE


def renewal_date(t):
    """a decimal year (days since 1 January 2000 over the mean year) back to the register's date."""
    d = dt.datetime(2000, 1, 1) + dt.timedelta(days=(t - 2000.0) * 365.2425)
    return dt.datetime(d.year, d.month, d.day) + (dt.timedelta(days=1) if d.hour >= 12 else dt.timedelta(0))


def _fig(F, fid):
    return F["figures"][fid]


def write_csv(F, path):
    raw = F["towns raw"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(CSV_COLS)
        for t in TOWNS:
            c = raw[t]
            w.writerow([t] + ["%.2f" % x for x in c] + ["%.2f" % sum(c)])


def sheet_list(wb, F):
    ws = wb.active
    ws.title = "List 2027"
    _title(ws, "Frequent-alert list 2027: " + F["call sentence"],
            "Expected flood alerts in 2027 by town under the Flood Warning Policy 2027; the list line is 8.0")
    ws["A3"] = ("On the list: %s. Off the list: %s. The office's 2027 tide tables, the young town gauges' own "
                "years and the rain gauges' logged tips would have left only Arnmouth and Hallowmoss on it."
                % (F["call sentence"], " and ".join([", ".join(F["off the list"][:-1]), F["off the list"][-1]])))
    ws["A3"].font = BOLD
    ws["A3"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells("A3:G3")
    ws.row_dimensions[3].height = 40
    _hdr(ws, 5, ["Town", "Coastal alert tides", "River alert floods", "Surface-water alert storms",
                 "Expected alerts 2027", "Over the line by", "On the list"], [16, 13, 13, 15, 13, 12, 10])
    raw = F["towns raw"]
    r = 6
    for t in sorted(TOWNS, key=lambda x: -sum(raw[x])):
        c = raw[t]
        tot = sum(c)
        on = t in F["call"]
        _row(ws, r, [t, c[0], c[1], c[2], tot, tot - F["line"], "Yes" if on else "No"],
             [None, "0.00", "0.00", "0.00", "0.00", "+0.00;-0.00", None], fill=LISTED if on else None)
        r += 1
    ws.freeze_panes = "B6"
    _note(ws, r + 1, "Towns outside a policy table get no alerts of that kind (policy 1.2) and count zero. "
                     "Totals are summed before rounding, so a row can differ from its rounded parts by 0.01.")
    _note(ws, r + 2, "Coastal: tide gauge high waters 2012 to 2026 against the 2027 channel. River: peaks 1987 to "
                     "2026. Surface water: the rain gauges' tips 2012 to 2026. Sheets Coastal, River and Surface "
                     "water show the working; Routes shows the shorter methods and where they leave the list.")


def sheet_coastal(wb, F):
    ws = wb.create_sheet("Coastal")
    T = F["tide"]
    _title(ws, "Coastal alert tides 2027: the firth's tide read at the redredged channel",
           "High waters at or above each town's coastal alert level (policy Table 1), on the 2027 channel")
    _hdr(ws, 4, ["Gauge", "Quarters analysed", "Amplitude per m of depth (m)", "r with surveyed depth",
                 "Office 2022 amplitude (m)", "Latest year amplitude (m)", "2027 mean amplitude (m)"],
         [24, 11, 14, 12, 13, 13, 13])
    r = 5
    for t, a in T["amplitude"].items():
        _row(ws, r, [t, a["quarters"], a["slope m per m"], a["r"], a["office amplitude m"],
                     a["latest year amplitude m"], a["2027 mean amplitude m"]],
             [None, "0", "0.0000", "0.00", "0.000", "0.000", "0.000"])
        r += 1
    _row(ws, r, ["Arnmouth", "whole record", "outside the dredged reach", None, None, None, None])
    r += 2
    _hdr(ws, r, ["Channel", "Depth (m)"], height=18)
    r += 1
    for lab, v in (("Mean maintained depth 2026", T["2026 mean depth m"]),
                   ("Mean maintained depth 2027 (plan)", T["2027 mean depth m"]),
                   ("Maintenance dredge depth from 20 April 2027", T["plan depth m"]),
                   ("Design depth (2029 phase, not 2027)", T["design depth m"]),
                   ("Siltation after a campaign, m a year", T["siltation m per year"])):
        _row(ws, r, [lab, v], [None, "0.00"])
        r += 1
    r += 1
    _hdr(ws, r, ["Town", "Alert level (m CD)", "Coastal alert tides 2027", "Band", "Office tables",
                 "Latest year", "Last five years counted", "Design depth"], height=30)
    r += 1
    band = {"Brackley Quay": _fig(F, "F1"), "Carran": _fig(F, "F2")}
    sh = F["shortcuts"]
    code = {"Arnmouth": "A", "Brackley Quay": "B", "Carran": "C", "Dunlin Bay": "D"}
    for t in ("Arnmouth", "Brackley Quay", "Carran", "Dunlin Bay"):
        b = band.get(t)
        _row(ws, r, [t, T["alert levels"][code[t]], F["towns raw"][t][0], b["band shown"] if b else None,
                     sh["office tables"].get(t), sh["latest year"].get(t), sh["last five years counted"].get(t),
                     sh["design depth"].get(t)], [None, "0.00", "0.00", None, "0.00", "0.00", "0.00", "0.00"])
        r += 1
    r += 1
    _hdr(ws, r, ["Other defensible forms", "Brackley Quay", "Carran"], height=18)
    r += 1
    V = F["valid routes"]
    for lab in ("log depth relation", "quadratic depth relation", "monthly analyses"):
        _row(ws, r, [lab, V[lab]["Brackley Quay"], V[lab]["Carran"]], [None, "0.00", "0.00"])
        r += 1
    r += 1
    for line in F["refusals"]:
        if "amplitude" in line or "half-year" in line or "skew-surge" in line:
            _note(ws, r, line)
            r += 1
    _note(ws, r, "%d high-water cycles kept after %d repeated telemetry rows were dropped; Dunlin Bay before the "
                 "May 2018 relocation put on chart datum from the register." % (T["cycles kept"], T["duplicate rows"]))
    ws.freeze_panes = "B5"


def sheet_river(wb, F):
    ws = wb.create_sheet("River")
    R = F["river"]
    _title(ws, "River alert floods 2027: the young town gauges carried back on the upstream record",
           "Peaks at or above each town's warning flow (policy Table 2), 72 hours apart, on %d years of "
           "upstream record" % R["record years"])
    _hdr(ws, 4, ["Town gauge", "Paired floods", "Correlation (log flows)", "Extended floods",
                 "Town-only floods", "Town-only a year", "Extended sd, line of organic correlation",
                 "Extended sd, ordinary regression", "Town gauge's own sd"], [16, 10, 12, 10, 10, 10, 14, 14, 12])
    r = 5
    for t, e in R["extension"].items():
        _row(ws, r, [t, e["paired floods"], e["correlation"], e["extended floods"], e["town-only floods"],
                     e["town-only per year"], e["move sd"], e["ols sd"], e["town own sd"]],
             [None, "0", "0.000", "0", "0", "0.00", "0.000", "0.000", "0.000"])
        r += 1
    r += 1
    _hdr(ws, r, ["Town", "Warning flow (m3/s)", "River alert floods 2027", "Band", "Ordinary regression",
                 "Regression with residual spread", "Town gauge's own years", "Variance-preserving, second form",
                 "Empirical exceedance"], height=42)
    r += 1
    band = {"Brackley Quay": _fig(F, "F3"), "Elmsford": _fig(F, "F4")}
    sh, V = F["shortcuts"], F["valid routes"]
    for t in ("Brackley Quay", "Elmsford", "Fennick", "Hallowmoss"):
        b = band.get(t)
        _row(ws, r, [t, R["warning flows"][t], F["towns raw"][t][1], b["band shown"] if b else None,
                     sh["ordinary regression"].get(t), sh["regression with its residual spread"].get(t),
                     sh["town gauge's own years"].get(t), V["MOVE.2"].get(t), V["empirical exceedance"].get(t)],
             [None, "0.0", "0.00", None, "0.00", "0.00", "0.00", "0.00", "0.00"])
        r += 1
    r += 1
    _note(ws, r, "Fennick and Hallowmoss are counted on their own long records (1987 on). Brackley Quay's and "
                 "Elmsford's town gauges start in 2019 (%d years)." % R["town years"])
    r += 1
    for line in F["refusals"]:
        if "regression" in line:
            _note(ws, r, line)
            r += 1
    ws.freeze_panes = "B5"


def sheet_rain(wb, F):
    ws = wb.create_sheet("Surface water")
    W = F["rain"]
    _title(ws, "Surface-water alert storms 2027: the rain that fell, rebuilt from the tips",
           "Storms whose rain in any 60 consecutive minutes reaches the town's threshold (policy Table 3)")
    _hdr(ws, 4, ["Town gauge", "Pivot renewed", "Field checks", "Checks' average loss per mm/h",
                 "Loss growth per mm/h a year", "Loss end 2026 per mm/h", "Storms 2012 to 2026",
                 "Threshold (mm in 60 min)"], [16, 10, 9, 13, 13, 12, 10, 12])
    r = 5
    for t in TOWNS:
        w = W["wear"][t]
        _row(ws, r, [t, renewal_date(w["renewal"]), w["checks"], w["checks' average loss"], w["wear per year"],
                     w["loss end 2026"], w["storms"], W["thresholds"][t]],
             [None, "dd/mm/yyyy", "0", "0.00000", "0.000000", "0.00000", "0", "0.0"])
        r += 1
    _note(ws, r, "Loss path anchored at the manual's new-bucket loss %.4f per mm/h at each pivot renewal and "
                 "fitted to the gauge's field checks; each tip's 0.2 mm spread over the time since the last tip."
          % W["maker loss"])
    r += 2
    _hdr(ws, r, ["Town", "Surface-water alert storms 2027", "Band", "Tips as logged", "Maker's correction",
                 "Checks' average loss held", "Average loss on the hour", "Tips binned by the minute",
                 "5-minute inversion"], height=42)
    r += 1
    band = {"Carran": _fig(F, "F5"), "Elmsford": _fig(F, "F6")}
    sh, V = F["shortcuts"], F["valid routes"]
    for t in TOWNS:
        b = band.get(t)
        _row(ws, r, [t, F["towns raw"][t][2], b["band shown"] if b else None, sh["tips as logged"].get(t),
                     sh["maker's correction"].get(t), sh["checks' average loss held"].get(t),
                     sh["checks' average loss on the hour"].get(t), V["tips binned by the minute"].get(t),
                     V["5-minute inversion"].get(t)],
             [None, "0.00", None, "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"])
        r += 1
    r += 1
    ref = F["referee"]
    _hdr(ws, r, ["Glenarrow, 2021 to 2026", "Storm peaks summed (mm in 60 min)", "Off the weighing gauge by"],
         height=30)
    r += 1
    _row(ws, r, ["Weighing gauge (%d storms)" % ref["storms"], ref["truth"], None], [None, "0.0", None])
    r += 1
    _row(ws, r, ["As estimated here", ref["golden"], ref["golden error"]], [None, "0.0", "0.0"], font=BOLD)
    r += 1
    for lab, v in ref["rivals"].items():
        _row(ws, r, [lab[0].upper() + lab[1:], v, ref["rival errors"][lab]], [None, "0.0", "0.0"])
        r += 1
    r += 1
    for line in F["refusals"]:
        if "gauge" in line and ("wear" in line or "loss" in line):
            _note(ws, r, line)
            r += 1
    _note(ws, r, "%d repeated tip rows from re-sent uploads dropped; %d tips logged on UTC+1 after battery swaps put "
                 "back on UTC." % (W["duplicate tips"], W["tips on UTC+1"]))
    ws.freeze_panes = "B5"


def sheet_routes(wb, F):
    ws = wb.create_sheet("Routes")
    _title(ws, "Shorter methods move towns off the list in pairs, not one at a time",
           "Expected alerts 2027 by town on each shorter method; a town at 8.0 or more is listed")
    _hdr(ws, 4, ["Method"] + TOWNS + ["List"], [58] + [10] * 8 + [40], height=30)
    r = 5
    _row(ws, r, ["As estimated here"] + [round(sum(F["towns raw"][t]), 2) for t in TOWNS] + [", ".join(F["call"])],
         [None] + ["0.00"] * 8, font=BOLD)
    r += 1
    for key in ("S1", "S2", "S3", "S1+S2", "S1+S3", "S2+S3", "S1+S2+S3"):
        tot = F["lattice totals"][key]
        _row(ws, r, [LEFT_LABEL[key]] + [tot[t] for t in TOWNS] + [", ".join(F["lattice calls"][key])],
             [None] + ["0.00"] * 8)
        r += 1
    r += 1
    for key, lab in ROUTE_LABEL.items():
        tot = F["run routes"][key]
        _row(ws, r, [lab] + [tot[t] for t in TOWNS] + [", ".join(F["run route calls"][key])], [None] + ["0.00"] * 8)
        r += 1
    r += 1
    B = F["battery"]
    _note(ws, r, "%d alternative forms of the three estimates (depth relation, surge tail, extension, tails, loss "
                 "path, inversion grain) all give the same list; the widest spread is Arnmouth's %.2f." %
          (B["variants"], B["spread by town"]["Arnmouth"]))
    ws.freeze_panes = "B5"


def sheet_notes(wb, F):
    ws = wb.create_sheet("Notes")
    ws.column_dimensions["A"].width = 110
    _title(ws, "Definitions and conventions")
    lines = [
        "Expected alerts: the alerts a town can expect in 2027 as planned (channel, defences and gauges as they will "
        "stand in 2027), on each record's long-run climate (Flood Warning Policy 2027).",
        "Coastal alert tide: a high water at the town's gauge at or above its alert level, metres above chart datum "
        "(policy Table 1).",
        "River alert flood: a peak at or above the town's warning flow; peaks under 72 hours apart are one flood "
        "(policy Table 2).",
        "Surface-water alert storm: a storm (rain separated by six hours without a tip) whose rain that fell in any "
        "60 consecutive minutes reaches the town's threshold (policy Table 3).",
        "The 2027 channel: 11.5 m maintained depth from 20 April 2027 (port dredging plan 2027); the 13.5 m design "
        "depth belongs to the 2029 phase.",
        "Counts are shown to two decimals and losses to five; totals are summed before rounding.",
        "The flood line call log and the coastal defence inspections were read and not used: neither records an "
        "alert as the policy defines one.",
        "Prepared by %s, flood warning; gauges reviewed with %s, hydrometry. Records to 31 December 2026."
        % (AUTHOR, REVIEWER),
    ]
    for i, s in enumerate(lines, 3):
        c = ws.cell(row=i, column=1, value=s)
        c.font = BODY
        c.alignment = Alignment(wrap_text=True, vertical="top")


def write_workbook(F, path):
    wb = Workbook()
    sheet_list(wb, F)
    sheet_coastal(wb, F)
    sheet_river(wb, F)
    sheet_rain(wb, F)
    sheet_routes(wb, F)
    sheet_notes(wb, F)
    wb.save(path)


def build(out=None):
    out = out or os.path.join(os.path.dirname(HERE), "golden")
    F = json.load(open(os.path.join(HERE, "figures.json")))
    os.makedirs(out, exist_ok=True)
    for n in os.listdir(out):
        os.remove(os.path.join(out, n))
    write_csv(F, os.path.join(out, FILES["csv"]))
    wp = os.path.join(out, FILES["wb"])
    write_workbook(F, wp)
    postprocess.normalize_ooxml(wp, AUTHOR, AUTHOR, "2027-01-11T09:12:00Z", "2027-01-14T16:47:23Z", excel=True,
                                company=ORG)
    postprocess.own_mtimes(out, {FILES["csv"]: dt.datetime(2027, 1, 14, 16, 52, 8, tzinfo=dt.timezone.utc)})
    return out


def cut_zips():
    """target.zip and the golden ZIP from the final build, each entry at its file's own save time (stage 5 only)."""
    task = os.path.dirname(HERE)
    postprocess.zip_folder(os.path.join(task, "target"), os.path.join(task, "target.zip"))
    postprocess.zip_folder(os.path.join(task, "golden"), os.path.join(task, "task33_golden.zip"))


if __name__ == "__main__":
    if "--zips" in sys.argv:
        cut_zips()
        sys.exit(0)
    o = build()
    for n in sorted(os.listdir(o)):
        print(n, os.path.getsize(os.path.join(o, n)))
