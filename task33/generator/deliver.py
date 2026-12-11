"""The golden deliverables the prompt asks for: the CSV the patrol planner loads (one row per sector: the expected
genuine discharges in 2027 and the tier, with the figures behind them) and the contractor's workbook (the tiers on its first
sheet, then how each sector's figures were reached). Every number comes from figures.json, which results.py wrote from
the cut pack.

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

FILES = {"csv": "patrol_tiers_2027_by_sector.csv", "wb": "patrol_tiers_2027.xlsx"}
ORG = "Calder Aerial Surveillance Ltd"
AUTHOR = "Graham Thomas"
REVIEWER = "Kate Reid"
SECTORS = ["Avon Lane", "Brannock Deep", "Carrick Inshore", "Dunmore Lane", "Ellery Bank", "Fenwick Shoal",
           "Glasson Outer"]
CODES = dict(zip(SECTORS, ["CAL-01", "CAL-02", "CAL-03", "CAL-04", "CAL-05", "CAL-06", "CAL-07"]))
CSV_COLS = ["sector_code", "sector", "expected_genuine_discharges_2027", "patrol_tier",
            "share_of_discharges_radar_reported", "genuine_share_of_alerts", "transits_2027"]
HEAD = Font(name="Arial", bold=True, size=9, color="FFFFFF")
BODY = Font(name="Arial", size=9)
BOLD = Font(name="Arial", size=9, bold=True)
TITLE = Font(name="Arial", size=12, bold=True, color="1F3A5F")
NOTE = Font(name="Arial", size=8, italic=True, color="555555")
FILL = PatternFill("solid", fgColor="1F3A5F")
TIERFILL = {"daily": PatternFill("solid", fgColor="F4D9C6"), "weekly": PatternFill("solid", fgColor="E3ECF5"),
            "radar only": None}
THIN = Side(style="thin", color="B8C2CC")
BOX = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)
ROUTE_LABEL = {
    "S1": "Re-sightings read as lifetimes, the rest as here",
    "S2": "Named vessel or flight's oil as the genuine share, the rest as here",
    "S1+S2": "Both of those",
    "calibrated": "Interval-censored lognormal lifetime; the flights' confirmed share",
    "calibrated:Weibull lifetime": "Interval-censored Weibull lifetime; the flights' confirmed share",
    "cutoff": "Lifetime fitted inside 24 hours; chance netted, every slick taken to carry its vessel",
    "cutoff:24 h window and the half-life": "The re-sighting half-life as an exponential life; chance netted only",
    "generous": "Length-bias shift on the lifetime fit; named share over the confirmed named share, no netting",
    "hedge": "Re-sightings read as lifetimes; the named-vessel share; the last twelve months' transits",
    "hedge:flag share": "Re-sightings read as lifetimes; named vessel or oil found; the last twelve months",
    "hedge:flights' share": "Re-sightings read as lifetimes; the flights' confirmed share; the last twelve months",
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
        if fmts and fmts[j - 1]:
            c.number_format = fmts[j - 1]


def _title(ws, text, sub=None):
    ws.cell(row=1, column=1, value=text).font = TITLE
    if sub:
        ws.cell(row=2, column=1, value=sub).font = NOTE


def _note(ws, row, text):
    c = ws.cell(row=row, column=1, value=text)
    c.font = NOTE
    return row + 1


def call_sentence(F):
    s = F["call sets"]
    j = lambda xs: xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]
    moved = F["lattice moved"]["S1+S2"]
    down_radar = [n for n in SECTORS if moved.get(n) == "radar only"]
    down_week = [n for n in SECTORS if moved.get(n) == "weekly"]
    return ("Daily patrols for %s, weekly for %s, radar only with aircraft on alert for %s; not the plan that drops "
            "%s to radar only and %s to weekly." % (j(s["daily"]), j(s["weekly"]), j(s["radar only"]),
                                                    j(down_radar), j(down_week)))


def write_csv(F, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(CSV_COLS)
        for n in SECTORS:
            s = F["sectors"][n]
            w.writerow([CODES[n], n, "%.1f" % s["discharges 2027"], s["tier"], "%.3f" % s["catch"],
                        "%.3f" % s["genuine share"], "%d" % int(round(s["transits 2027"], -1))])


def sheet_tiers(wb, F):
    ws = wb.active
    ws.title = "Tiers 2027"
    _title(ws, "Aerial patrol tiers for 2027", "Calder Aerial Surveillance Ltd, prepared for the Contract Manager, January "
           "2027")
    c = ws.cell(row=3, column=1, value=call_sentence(F))
    c.font = BOLD
    c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.merge_cells("A3:H3")
    ws.row_dimensions[3].height = 42
    _hdr(ws, 5, ["Sector", "Expected genuine discharges 2027", "Tier", "Radar alerts 2021 to 2026",
                 "Share of discharges the radar reported", "Genuine share of alerts", "Transits 2021 to 2026",
                 "Transits 2027"], [18, 15, 12, 13, 15, 13, 14, 12], height=44)
    r = 6
    for n in SECTORS:
        s = F["sectors"][n]
        _row(ws, r, [n, round(s["discharges 2027"], 1), s["tier"], s["alerts"], s["catch"], s["genuine share"],
                     s["transits 2021 to 2026"], int(round(s["transits 2027"], -1))],
             [None, "0.0", None, "#,##0", "0.000", "0.000", "#,##0", "#,##0"], fill=TIERFILL[s["tier"]])
        r += 1
    r += 1
    r = _note(ws, r, "Tier lines per the tasking rules 2027 (2.1): under 75 radar only, 75 to 150 weekly, over 150 daily.")
    r = _note(ws, r, "Expected genuine discharges = alerts x genuine share / share reported, per 2021 to 2026 transit, "
                     "x 2027 transits (one rate per transit for the six years, tasking rules 3.5). Discharges are "
                     "counted when the slick stays visible an hour or more.")
    _note(ws, r, "Transits shown to the nearest ten; discharges to one decimal, from unrounded figures.")
    ws.freeze_panes = "A6"


def sheet_life(wb, F):
    ws = wb.create_sheet("Slick lifetime")
    s1 = F["step1"]
    _title(ws, "How long a slick lasts, and what the radar saw",
           "Slick tracking log, %d finds and %d checks; report chance %.2f per usable scene, sighting %.2f on the "
           "return leg" % (s1["finds"], s1["checks"], s1["report chance"], s1["sighting rate"]))
    _hdr(ws, 4, ["Fit to the tracking log", "mu", "sigma", "Log-likelihood"], [44, 12, 12, 14])
    _row(ws, 5, ["Residual life of a slick found alive (lognormal lifetime)", s1["lognormal"][0], s1["lognormal"][1],
                 s1["loglik"]["lognormal"]], [None, "0.000", "0.000", "0.0"], font=BOLD)
    _row(ws, 6, ["Residual life, Weibull lifetime", None, None, s1["loglik"]["Weibull"]], [None, None, None, "0.0"])
    _row(ws, 7, ["Residual life, Erlang-2 lifetime (refused)", None, None, s1["loglik"]["Erlang-2"]],
         [None, None, None, "0.0"])
    _row(ws, 8, ["Re-sightings read as lifetimes (not used)", s1["read as lifetime"][0], s1["read as lifetime"][1],
                 None], [None, "0.000", "0.000", None])
    _hdr(ws, 10, ["Lifetime law", "Median life (h)", "Share of counted slicks lasting 12 h or more",
                  "Glasson Outer share reported"], height=44)
    lab = {"golden": "Lognormal residual life, 48 h (used)", "v_weibull": "Weibull residual life, 48 h",
           "v_36": "Lognormal residual life, 36 h", "v_24": "Lognormal residual life, 24 h",
           "v_w36": "Weibull residual life, 36 h", "v_w24": "Weibull residual life, 24 h",
           "hurried": "Re-sightings read as lifetimes", "rigorous": "Weibull lifetime on the re-sightings",
           "cut24": "Lifetime fitted inside 24 h"}
    r = 11
    for k, t in lab.items():
        L = s1["laws"][k]
        _row(ws, r, [t, L["median h"], L["12 h share"], L["Glasson Outer catch"]], [None, "0.00", "0.000", "0.000"],
             font=BOLD if k == "golden" else BODY)
        r += 1
    r += 1
    _hdr(ws, r, ["Sector", "Usable scenes", "Scenes", "Share of discharges the radar reported",
                 "Same, re-sightings read as lifetimes"], height=44)
    ws.column_dimensions["E"].width = 16
    r += 1
    for n in SECTORS:
        s = F["sectors"][n]
        _row(ws, r, [n, s["usable scenes"], s["scenes"], s["catch"], s["catch read as lifetime"]],
             [None, "#,##0", "#,##0", "0.000", "0.000"])
        r += 1
    r += 1
    _hdr(ws, r, ["Residual-life law and tracking log used", "Share of counted slicks lasting 12 h or more",
                 "Glasson Outer share reported"], height=44)
    r += 1
    for k in sorted(s1["family F1"]):
        _row(ws, r, [k, s1["family F1"][k], s1["family F2"][k]], [None, "0.000", "0.000"],
             font=BOLD if k == "lognormal, 48 h" else BODY)
        r += 1
    r += 1
    _note(ws, r, "Discharges at any hour, spread evenly within each month of 2021 to 2026 in proportion to its "
                 "transits; the share reported integrated exactly over discharge times and the lifetime law.")


def sheet_genuine(wb, F):
    ws = wb.create_sheet("Genuine share")
    s2 = F["step2"]
    _title(ws, "Share of radar alerts that were genuine oil",
           "AIS matching runs at the scene date and %d shifted dates; verification flights" % s2["shifted runs"])
    _hdr(ws, 4, ["Sector", "Alerts", "Vessel named at the scene date", "Vessel named at shifted dates",
                 "Flights flown", "Oil found", "Genuine share of alerts", "Named vessel or oil found (not used)"],
         [18, 9, 13, 13, 10, 10, 13, 15], height=44)
    r = 5
    for n in SECTORS:
        s = F["sectors"][n]
        _row(ws, r, [n, s["alerts"], s["named share"], s["chance rate"], s["verified"], s["confirmed"],
                     s["genuine share"], s["flag share"]], [None, "#,##0", "0.000", "0.000", "0", "0", "0.000",
                                                             "0.000"])
        r += 1
    r += 1
    _row(ws, r, ["Oil found by a flight", s2["confirmed"]], [None, "0"])
    _row(ws, r + 1, ["  of which a vessel was named", s2["confirmed named"]], [None, "0"])
    _row(ws, r + 2, ["Share of genuine slicks whose vessel the run names, net of chance", s2["attribution"]],
         [None, "0.000"], font=BOLD)
    _note(ws, r + 4, "Genuine share = (named share - shifted-date share) / (named share of genuine slicks x "
                     "(1 - shifted-date share)).")
    ws.column_dimensions["A"].width = 30


def sheet_transits(wb, F):
    ws = wb.create_sheet("Transits")
    s3 = F["step3"]
    _title(ws, "Ship transits in 2027", "AIS monthly transits, every lane summed; the scheme in force from 1 July 2025")
    _hdr(ws, 4, ["Sector", "Transits 2021 to 2026", "Average a year 2021 to 2026", "Transits 2027"], [18, 14, 14, 13])
    r = 5
    for n in SECTORS:
        s = F["sectors"][n]
        _row(ws, r, [n, s["transits 2021 to 2026"], s["transits average"], int(round(s["transits 2027"], -1))],
             [None, "#,##0", "#,##0", "#,##0"])
        r += 1
    r += 1
    _hdr(ws, r, ["Model for 2027", "Carrick Inshore", "Dunmore Lane"])
    lab = {"golden": "Log level, trend, harmonic season and the scheme's step (used)", "dummies": "Monthly dummies",
           "post_only": "Months since the scheme, season and trend from before",
           "last12": "Last twelve months grown a year by the fitted trend", "last12_flat": "Last twelve months",
           "mean": "2021 to 2026 average (not used)"}
    r += 1
    for k, t in lab.items():
        src = s3["last12 exact"] if k == "last12" else s3[k]
        rnd = 0 if k in ("last12", "mean") else -1
        _row(ws, r, [t, int(round(src["Carrick Inshore"], rnd)), int(round(src["Dunmore Lane"], rnd))],
             [None, "#,##0", "#,##0"], font=BOLD if k == "golden" else BODY)
        r += 1
    ws.column_dimensions["A"].width = 52


def sheet_checks(wb, F):
    ws = wb.create_sheet("Checks")
    fa = F["falsification"]
    _title(ws, "Checks on the tiers", "Age at first report of confirmed alerts with a named vessel, and the battery")
    _hdr(ws, 4, ["Mean hours from the named vessel's passage to first report (%d alerts)" % fa["alerts"], "Hours"],
         [58, 12], height=36)
    _row(ws, 5, ["Observed", fa["observed"]], [None, "0.00"])
    _row(ws, 6, ["Predicted by the lifetime used", fa["golden"]], [None, "0.00"], font=BOLD)
    r = 7
    for a, b in fa["rivals"].items():
        _row(ws, r, ["Predicted by " + a, b], [None, "0.00"])
        r += 1
    _row(ws, r, ["Predicted by the other residual-life laws, lowest (log-logistic)", fa["honest range"][0]],
         [None, "0.00"])
    _row(ws, r + 1, ["Predicted by the other residual-life laws, highest (gamma)", fa["honest range"][1]],
         [None, "0.00"])
    r += 3
    for t in ("Prediction: for each sector, discharges at any hour, evenly within each month in proportion to its "
              "transits, every lifetime from the law; the slick's age at the usable scene that first reports it "
              "(0.85 a scene), weighted by the chance it still lives when the flight arrives, the delay spread "
              "evenly over %.2f to %.2f hours after the scene (the flights' own range)." % tuple(fa["delay range h"]),
              "A named vessel is the slick's own with chance %.3f / (%.3f + (1 - %.3f) x the sector's shifted-date "
              "share), otherwise a chance vessel passing %.2f hours before the search on average (the shifted-date "
              "runs); sectors weighted by their confirmed, named alerts." % (fa["attribution"], fa["attribution"],
                                                                             fa["attribution"], fa["chance offset h"])):
        r = _note(ws, r, t)
    r += 1
    b = F["battery"]
    _row(ws, r, ["Rebuilds with other lifetime laws, tracking cuts, shifted-date halves and transit models", b["variants"]],
         [None, "0"])
    _row(ws, r + 1, ["  filing the same tiers", b["calls agreeing"]], [None, "0"])
    _row(ws, r + 2, ["Glasson Outer lowest: " + b["Glasson Outer low"]["variant"], b["Glasson Outer low"]["total"]],
         [None, "0.0"])
    _row(ws, r + 3, ["Glasson Outer highest: " + b["Glasson Outer high"]["variant"], b["Glasson Outer high"]["total"]],
         [None, "0.0"])
    r += 5
    nps = F["naming per sector"]
    _row(ws, r, ["Naming rate per sector in place of one: Fenwick Shoal's genuine share (not used)",
                 nps["genuine share"]["Fenwick Shoal"]], [None, "0.000"])
    _row(ws, r + 1, ["  one rate for the record, chi-square on 6 df", nps["chi-square"]], [None, "0.00"])
    _row(ws, r + 2, ["  p", nps["p"]], [None, "0.00"])
    r += 4
    _hdr(ws, r, ["Sector", "Nearest tier line", "Distance", "Largest rebuild move"])
    r += 1
    for n in SECTORS:
        x = F["nearest"][n]
        _row(ws, r, [n, x["line"], x["distance"], b["spread"][n]], [None, "0", "0.0", "0.0"])
        r += 1


def sheet_routes(wb, F):
    ws = wb.create_sheet("Other routes")
    _title(ws, "What the shortcuts would have filed", "Expected genuine discharges 2027 under each route")
    _hdr(ws, 3, ["Route"] + SECTORS, [52] + [12] * 7, height=36)
    r = 4
    _row(ws, r, ["Used for the tiers"] + [round(F["sectors"][n]["discharges 2027"], 1) for n in SECTORS],
         [None] + ["0.0"] * 7, font=BOLD)
    r += 1
    for key in ("S1", "S2", "S1+S2"):
        _row(ws, r, [ROUTE_LABEL[key]] + [F["lattice totals"][key][n] for n in SECTORS], [None] + ["0.0"] * 7)
        r += 1
    for key in sorted(F["run routes"]):
        _row(ws, r, [ROUTE_LABEL[key]] + [F["run routes"][key][n] for n in SECTORS], [None] + ["0.0"] * 7)
        r += 1
    _row(ws, r, ["The 2021 to 2026 average transits in place of 2027's"] +
         [F["average transits route"]["totals"][n] for n in SECTORS], [None] + ["0.0"] * 7)
    r += 1
    _row(ws, r, ["Verification flights' share corrected for slicks gone before the flight (filed, not used)"] +
         [F["flight route"]["totals"][n] for n in SECTORS], [None] + ["0.0"] * 7)
    r += 1
    _row(ws, r, ["  that share of alerts"] + [F["flight route"]["share"][n] for n in SECTORS], [None] + ["0.000"] * 7)
    r += 2
    _note(ws, r, "The flights' route rests on the verified alerts alone and %d of %d flights fall outside 08:00 to "
                 "16:00, where no sighting rate is filed; tasking rules 3.6 take the matching run on every alert." % (
                     F["flight route"]["outside 08 to 16"], F["flight route"]["flights"]))


def sheet_notes(wb, F):
    ws = wb.create_sheet("Notes")
    ws.column_dimensions["A"].width = 120
    ws.cell(row=1, column=1, value="Notes").font = TITLE
    lines = [
        "Genuine discharge: oil discharged from a ship, whether or not a flight confirmed it (tasking rules 2027, "
        "3.2). Counted when the slick stays visible an hour or more (3.1). One rate per transit over 2021 to 2026, "
        "times 2027's transits (3.5); the estimate the whole record supports most tightly (3.6).",
        "Radar: usable scenes 2.5 to 11 m/s and 85 per cent reported per usable scene (service product description, "
        "2.2 and 2.3). Aircraft: 9 in 10 sighted, return leg 1 to 3.5 hours (operations manual C2).",
        "Alerts counted once per alert id (%d re-processed rows dropped); the 2023 deliveries' local times read "
        "through the scene catalogue." % F["dedup"],
        "AIS transits summed over lanes, the withdrawn Carrick northbound lane and the new Dunmore inshore lane "
        "included; the three receiver-outage months kept as filled.",
        "The aircraft maintenance log, the wave buoy record and the fishing licence register were read and not used.",
        "Prepared by %s, analyst; reviewed by %s, operations. Records to 31 December 2026." % (AUTHOR, REVIEWER),
    ]
    for i, s in enumerate(lines, 3):
        c = ws.cell(row=i, column=1, value=s)
        c.font = BODY
        c.alignment = Alignment(wrap_text=True, vertical="top")


def write_workbook(F, path):
    wb = Workbook()
    sheet_tiers(wb, F)
    sheet_life(wb, F)
    sheet_genuine(wb, F)
    sheet_transits(wb, F)
    sheet_checks(wb, F)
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
    postprocess.normalize_ooxml(wp, AUTHOR, REVIEWER, "2027-01-13T09:41:00Z", "2027-01-15T15:22:47Z", excel=True,
                                company=ORG)
    postprocess.own_mtimes(out, {FILES["csv"]: dt.datetime(2027, 1, 15, 15, 31, 12, tzinfo=dt.timezone.utc)})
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
