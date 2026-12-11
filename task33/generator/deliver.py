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
CSV_COLS = ["sector_code", "sector", "expected_genuine_discharges_2027", "patrol_tier_2027",
            "share_of_genuine_discharges_radar_reported_2021_2026", "share_of_alerts_genuine_2021_2026",
            "transits_2027"]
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


def jn(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def call_sentence(F):
    s = F["call sets"]
    return ("Daily patrols over %s, weekly over %s, and radar only with aircraft on alert over %s; the plan that "
            "keeps only Ellery Bank on patrol is not supported." % (jn(s["daily"]), jn(s["weekly"]),
                                                                      jn(s["radar only"])))


def write_csv(F, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(CSV_COLS)
        for n in SECTORS:
            s = F["sectors"][n]
            w.writerow([CODES[n], n, "%.1f" % s["discharges 2027"], s["tier"], "%.4f" % s["catch raw"],
                        "%.4f" % s["genuine share raw"], "%d" % s["transits 2027"]])


def sheet_tiers(wb, F):
    ws = wb.active
    ws.title = "Tiers 2027"
    _title(ws, "Three sectors daily, two weekly, two on radar only in 2027", "Calder Aerial Surveillance Ltd, proposal to the Counter-Pollution "
           "Branch under Schedule 4 of contract CCA/AS/2020/04, January 2027")
    ws.cell(row=3, column=1, value=call_sentence(F)).font = BOLD
    _hdr(ws, 5, ["Sector code", "Sector", "Expected genuine discharges 2027", "Tier 2027", "Nearest line",
                 "Margin to the line", "Share of 2021-26 genuine discharges the radar reported",
                 "Share of 2021-26 alerts that were genuine", "Transits 2027", "Alerts 2021-26",
                 "Transits 2021-26", "Genuine discharges 2021-26 (counted)"],
         [11, 17, 14, 12, 9, 10, 16, 15, 11, 9, 11, 13], height=54)
    r = 6
    for n in SECTORS:
        s = F["sectors"][n]
        _row(ws, r, [CODES[n], n, s["discharges raw"], s["tier"], s["nearest line"], s["margin"], s["catch raw"],
                     s["genuine share raw"], s["transits 2027"], s["alerts"], s["transits 2021 to 2026"],
                     s["counted 2021 to 2026"]],
             [None, None, "0.0", None, "0", "+0.0;-0.0", "0.0000", "0.0000", "#,##0", "#,##0", "#,##0", "0.0"],
             fill=TIERFILL[s["tier"]])
        r += 1
    r += 1
    for t in ("Expected genuine discharges 2027 = alerts 2021-26 x genuine share x share of slicks lasting an hour "
              "or more / radar's share of all slicks, per transit 2021-26, x transits 2027 (Schedule 4, 3.5).",
              "Tiers (Schedule 4, 2.1): under 75 radar only; 75 to 150 weekly; over 150 daily.",
              "A genuine discharge is a ship's oily discharge whose slick stays on the water an hour or more "
              "(Schedule 4, 3.1 and 3.2), named or not, confirmed or not.",
              "Each figure is worked on its own sheet: Step 1 (radar's share), Step 2 (genuine share), Step 3 "
              "(transits). Shares to four decimals, discharges to one, transits whole."):
        r = _note(ws, r, t)
    ws.freeze_panes = "C6"


def sheet_life(wb, F):
    ws = wb.create_sheet("S1 Slick life")
    s1 = F["step1"]
    _title(ws, "Slick lifetime from the tracking log: log-logistic best by AIC",
           "%d finds, %d looks on station and on later sorties within 48 h; each look sees a live slick 9 in 10 "
           "times (operations manual C2.1); a find is a slick alive at a random sortie time" % (s1["finds"],
                                                                                               s1["looks"]))
    _hdr(ws, 4, ["Form", "Parameter 1", "Parameter 2", "Log-likelihood", "AIC over best", "Used"],
         [16, 12, 12, 14, 12, 26])
    r = 5
    for f in sorted(s1["aic over best"], key=lambda x: s1["aic over best"][x]):
        p = s1["fits"][f] + [None]
        _row(ws, r, [f, p[0], p[1], s1["loglik"][f], s1["aic over best"][f],
                     "golden" if f == s1["law"] else ("rebuild (within 7)" if f in s1["admitted"] else "same tiers, poorer fit")],
             [None, "0.000", "0.000", "0.00", "0.0", None])
        r += 1
    r += 1
    _row(ws, r, ["Mean life (h)", s1["mean life h"]], [None, "0.00"], font=BOLD)
    _row(ws, r + 1, ["Share of slicks under an hour", s1["under an hour"]], [None, "0.0000"], font=BOLD)
    r += 3
    _note(ws, r, "Log-logistic parameters are scale (h) and shape; lognormal log-median and log-spread; Weibull "
                 "shape and scale; gamma shape and scale; exponential mean.")


def sheet_catch(wb, F):
    ws = wb.create_sheet("S1 Catch by hour")
    _title(ws, "Radar's chance of reporting a counted discharge made at each hour (UTC), by sector",
           "Each sector's usable scenes 2021-26 (2.5 to 11 m/s), report chance 0.85 per usable scene while the "
           "slick lasts (handbook 2.2, 2.3), the log-logistic life; days weighted by the month's transits")
    _hdr(ws, 4, ["Hour (UTC)"] + SECTORS, [11] + [13] * 7)
    for h in range(24):
        _row(ws, 5 + h, ["%02d:00" % h] + [F["step1"]["catch by hour"][n][h] for n in SECTORS],
             [None] + ["0.000"] * 7)
    ws.freeze_panes = "B5"


def sheet_clock(wb, F):
    ws = wb.create_sheet("S1 Discharge clock")
    s1 = F["step1"]
    _title(ws, "Hours ships discharge: the named passage hours weighted by the inverse of the catch",
           "Named passage hours on the scene date in 1-hour bins, less each sector's chance names: its shifted-date "
           "rate c times the alerts not truly named, (alerts - (named - c x alerts) / (1 - c)), spread over the "
           "shifted runs' passage hours; each sector's netted hours divided by its catch at that hour, summed")
    _hdr(ws, 4, ["Hour (UTC)"] + ["%s netted" % n for n in SECTORS] + ["Discharge clock (golden)",
                                                                       "Caught hours as they come"],
         [11] + [11] * 7 + [13, 13], height=44)
    for h in range(24):
        _row(ws, 5 + h, ["%02d:00" % h] + [s1["netted hours"][n]["netted by hour"][h] for n in SECTORS] +
             [s1["clock by hour"][h][1], s1["clock by hour"][h][2]], [None] + ["0.00"] * 7 + ["0.000", "0.000"])
    r = 30
    _row(ws, r, ["Own ships named"] + [s1["netted hours"][n]["own ships"] for n in SECTORS], [None] + ["0.0"] * 7,
         font=BOLD)
    r += 2
    _hdr(ws, r, ["Sector", "Radar's share of counted discharges (golden clock)", "Caught hours as the clock",
                 "Any hour"], height=44)
    for i, n in enumerate(SECTORS):
        _row(ws, r + 1 + i, [n, s1["catch"][n], s1["catch caught hours"][n], s1["catch any hour"][n]],
             [None, "0.0000", "0.0000", "0.0000"])
    r += 10
    fa = F["falsification"]
    _hdr(ws, r, ["Check: mean age at first report of the alerts whose own ship was named (h)", "Value",
                 "Off the record"], height=44)
    _row(ws, r + 1, ["Observed (chance names netted)", fa["observed"], None], [None, "0.00", None])
    _row(ws, r + 2, ["Predicted by the golden clock", fa["golden"], fa["off"]["golden"]], [None, "0.00", "0.00"])
    for i, (a, b) in enumerate(sorted(fa["rivals"].items())):
        _row(ws, r + 3 + i, ["Predicted, %s" % a, b, fa["off"][a]], [None, "0.00", "0.00"])
    _note(ws, r + 6, "Observed: the named alerts' ages less c x (alerts not truly named) x the shifted runs' mean "
                     "age, over the truly named alerts, all sectors; the same netting as the clock.")
    r += 8
    jf = F["judge forks"]
    _hdr(ws, r, ["Other forms of the clock", "Brannock Deep", "Glasson Outer", "Predicted age (h)",
                 "Dunmore Lane discharges", "Tiers that change"], height=44)
    lname = {"loglogistic": "log-logistic (golden)", "lognormal": "lognormal", "weibull": "Weibull", "gamma": "gamma",
             "exp": "exponential"}
    rows = [("Lifetime law: %s" % lname[a], v["F1"], v["F2"], None, v["totals"]["Dunmore Lane"], v["moved"])
            for a, v in jf["lifetime laws"].items()]
    rows += [("Clock on %s bins from 00:00" % a, v["F1"], v["F2"], v["predicted age h"],
              v["totals"]["Dunmore Lane"], v["moved"]) for a, v in jf["clock bins"].items()
             if isinstance(v, dict) and "totals" in v]
    nb = jf["clock bins"]["no bins"]
    rows.append(("Clock on its quarter-hour points, no bins", nb["F1"], nb["F2"], nb["predicted age h"], None, {}))
    pc = jf["clock per sector"]
    rows.append(("One clock per sector, each on its own names", pc["F1"], pc["F2"], None,
                 pc["totals"]["Dunmore Lane"], pc["moved"]))
    for i, (a, b, c, d, e, mv) in enumerate(rows):
        _row(ws, r + 1 + i, [a, b, c, d, e, ", ".join("%s %s" % x for x in mv.items()) or "none"],
             [None, "0.0000", "0.0000", "0.00", "0.0", None])
    ws.freeze_panes = "B5"


def sheet_ages(wb, F):
    ws = wb.create_sheet("S2 Age and survival")
    s2 = F["step2"]
    _title(ws, "Age of a genuine slick at its first report, and its chance of lasting to the flight",
           "Report time less the named ship's passage time, chance names netted with the shifted-date runs' "
           "offsets, all sectors; survival from the log-logistic life given that age")
    _hdr(ws, 4, ["Age from (h)", "Age to (h)", "Share of genuine alerts"], [12, 12, 14])
    for i, (a, b, v) in enumerate(s2["age law"]):
        _row(ws, 5 + i, [a, b, v], ["0", "0", "0.0000"])
    _row(ws, 5 + len(s2["age law"]), ["Mean age (h)", None, s2["age mean h"]], [None, None, "0.00"], font=BOLD)
    _hdr_at(ws, 4, 5, ["Flight delay (h)", "Alive at the flight, averaged over the age law",
                       "Alive at the flight, at the mean age", "Alive, equilibrium residual life"])
    for c, w in zip("EFGH", (11, 16, 16, 16)):
        ws.column_dimensions[c].width = w
    sm = F["judge forks"]["survival at the mean age 1 to 4 h"]
    for i in range(4):
        _row_at(ws, 5 + i, 5, [i + 1, s2["survival given age 1 to 4 h"][i], sm[i],
                               s2["survival equilibrium 1 to 4 h"][i]], ["0", "0.000", "0.000", "0.000"])
    ws.freeze_panes = "A5"


def _hdr_at(ws, row, col, values):
    for j, v in enumerate(values):
        c = ws.cell(row=row, column=col + j, value=v)
        c.font, c.fill, c.border = HEAD, FILL, BOX
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[row].height = 44


def _row_at(ws, row, col, values, fmts):
    for j, v in enumerate(values):
        c = ws.cell(row=row, column=col + j, value=v)
        c.font, c.border = BODY, BOX
        if fmts[j]:
            c.number_format = fmts[j]


def sheet_likelihood(wb, F):
    ws = wb.create_sheet("S2 Genuine share")
    s2 = F["step2"]
    _title(ws, "Share of alerts that were genuine: one likelihood over names, shifted-date runs and flights",
           "Genuine alert names a ship at the naming rate plus chance; a look-alike by chance only; a flown genuine "
           "alert found at the find chance x survival over the delay; flights enter given the named status")
    _hdr(ws, 4, ["Sector", "Alerts", "Named on scene date", "Chance rate (shifted dates)", "Flown, named",
                 "Flown, not named", "OIL found", "Genuine share (golden)"], [17, 9, 11, 12, 10, 10, 10, 13], height=44)
    for i, n in enumerate(SECTORS):
        s = F["sectors"][n]
        _row(ws, 5 + i, [n, s["alerts"], s["named"], s["chance rate"], s["flown named"], s["flown unnamed"],
                         s["oil found"], s["genuine share raw"]],
             [None, "0", "0", "0.0000", "0", "0", "0", "0.0000"])
    r = 13
    _row(ws, r, ["Naming rate of a genuine slick", s2["naming rate"]], [None, "0.000"], font=BOLD)
    _row(ws, r + 1, ["Find chance of a flight at a live slick", s2["find chance"]], [None, "0.000"], font=BOLD)
    r += 3
    _hdr(ws, r, ["Rebuild", "Avon Lane", "Dunmore Lane", "Naming rate", "Find chance"], height=30)
    for i, (v, x) in enumerate(s2["family"].items()):
        _row(ws, r + 1 + i, [v, x["F3"], x["F4"], x["naming rate"], x["find chance"]],
             [None, "0.0000", "0.0000", "0.000", "0.000"])
    ws.freeze_panes = "B5"


def sheet_routes2(wb, F):
    ws = wb.create_sheet("S2 Other estimates")
    _title(ws, "Other estimates of the genuine share, and why they were not used",
           "Bootstrap sd: %d draws from numpy's default_rng seeded %d; each draw resamples every sector's alerts "
           "with replacement (each with its shifted-date runs and its flight), holds the tracking log, and refits "
           "each estimate" % (F["bootstrap"]["draws"], F["bootstrap"]["seed"]))
    _hdr(ws, 4, ["Estimate", "Avon Lane", "Dunmore Lane", "Bootstrap sd, Avon Lane", "Bootstrap sd, Dunmore Lane",
                 "Same tiers", "Tiers that change", "Why not used"], [52, 11, 11, 12, 12, 9, 46, 60], height=44)
    order = ["golden", "eq_fit", "eq_090", "tasking", "pooled", "strat_cond", "strat_cond_090", "strat_eq_090",
             "strat_eq_1", "strat_raw", "rigorous", "hurried", "flights", "over"]
    byk = {v["key"]: (lab, v) for lab, v in F["step2 routes"].items()}
    for i, key in enumerate(order):
        lab, v = byk[key]
        moved = ", ".join("%s %s" % (a, b) for a, b in v["call"].items() if b != F["call"][a])
        _row(ws, 5 + i, [lab, v["F3"], v["F4"], v.get("sd F3"), v.get("sd F4"), "yes" if v["same call"] else "no",
                         moved, WHY2[key]], [None, "0.0000", "0.0000", "0.0000", "0.0000", None, None, None],
             font=BOLD if key == "golden" else BODY)
    ps = F["judge forks"]["naming rate per sector"]
    _row(ws, 5 + len(order), ["one naming rate per sector in the same likelihood", ps["F3"], ps["F4"], None, None,
                              "yes" if ps["same call"] else "no",
                              ", ".join("%s %s" % x for x in ps["moved"].items()),
                              "Dunmore Lane's rate rests on its own %d flights and stops at %.3f; seven rates against "
                              "one: likelihood ratio %.2f on %d df, p %.2f" % (
                                  ps["Dunmore Lane flights"], ps["rates"]["Dunmore Lane"], ps["likelihood ratio"],
                                  ps["df"], ps["p"])],
         [None, "0.0000", "0.0000", None, None, None, None, None])
    ws.freeze_panes = "B5"


WHY2 = {
    "golden": "used",
    "eq_fit": "same model with the slick's life at the flight taken from a random find, not its age at the report",
    "eq_090": "as above with the manual's 0.90 as the find chance",
    "tasking": "leaves the flights' NIL outcomes, their delays and the ages unused",
    "pooled": "as above, tasking rates pooled over sectors",
    "strat_cond": "leaves the shifted-date runs and the names of alerts never flown unused",
    "strat_cond_090": "as above with the manual's 0.90",
    "strat_eq_090": "as above on the random-find life",
    "strat_eq_1": "as above with every live slick found",
    "strat_raw": "takes every flown genuine slick as found, whatever the delay",
    "rigorous": "flights go to named alerts far more often, so found slicks are named more often than genuine ones",
    "hurried": "a ship not transmitting on AIS is never named, so not every genuine slick names its ship",
    "flights": "flown alerts are not a sample of all alerts, and slicks gone by the flight read as look-alikes",
    "over": "the tasking correction applied twice",
}
V3NAME = {"v3_harmonic_gompertz": "Gompertz split, harmonic season", "v3_harmonic_cloglog":
          "complementary log-log split, harmonic season", "v3_dummies_logistic": "logistic split, monthly dummies",
          "v3_dummies_gompertz": "Gompertz split, monthly dummies", "v3_dummies_cloglog":
          "complementary log-log split, monthly dummies"}


def sheet_transits(wb, F):
    ws = wb.create_sheet("S3 Transits")
    s3 = F["step3"]
    _title(ws, "Transits 2027: the northbound flow off Carrick split between CRK-N and DML-NI",
           "Log monthly counts of CRK-S, DML and the CRK-N plus DML-NI flow, each on an intercept, 12 and 6-month "
           "harmonics and a linear trend, least squares 2021-26, back-transformed with the mean exponentiated "
           "residual; DML-NI's share: a least-squares line of its logit on months since July 2025, read for each "
           "2027 month and applied to that month's fitted flow")
    _hdr(ws, 4, ["Month", "DML-NI share of the northbound flow"], [12, 14], height=44)
    r = 5
    for m, v in s3["offshore share by month"]:
        _row(ws, r, [m, v], [None, "0.000"])
        r += 1
    _hdr_at(ws, 4, 4, ["2027 month", "DML-NI share, fitted"])
    ws.column_dimensions["D"].width = 60
    ws.column_dimensions["E"].width = 14
    for i, v in enumerate(s3["offshore share 2027 fitted"]):
        _row_at(ws, 5 + i, 4, ["2027-%02d" % (i + 1), v], [None, "0.000"])
    rr = 19
    _row_at(ws, rr, 4, ["Northbound flow 2027", s3["northbound flow 2027"]], [None, "#,##0"])
    _row_at(ws, rr + 1, 4, ["CRK-S 2027", s3["own lanes 2027"]["CRK-S"]], [None, "#,##0"])
    _row_at(ws, rr + 2, 4, ["DML 2027", s3["own lanes 2027"]["DML"]], [None, "#,##0"])
    _row_at(ws, rr + 3, 4, ["DML-NI share 2027", s3["offshore share 2027 mean"]], [None, "0.000"])
    rr += 5
    _hdr_at(ws, rr, 4, ["Sector", "Transits 2027"])
    for i, n in enumerate(SECTORS):
        _row_at(ws, rr + 1 + i, 4, [n, s3["transits"][n]], [None, "#,##0"])
    rr += 10
    _hdr_at(ws, rr, 4, ["Other model", "Carrick Inshore", "Dunmore Lane"])
    rows = [(V3NAME[v], x["Carrick Inshore"], x["Dunmore Lane"]) for v, x in sorted(s3["battery"].items())]
    rows += [("each sector's total: log counts on 12 monthly dummies, a trend and a step from July 2025, "
              "back-transformed the same way", s3["level step"]["Carrick Inshore"],
              s3["level step"]["Dunmore Lane"]),
             ("split held at its post-scheme mean", s3["split held"]["Carrick Inshore"], s3["split held"]["Dunmore Lane"])]
    rows += [(lab, v["F5"], v["F6"]) for lab, v in F["step3 routes"].items()]
    for i, row in enumerate(rows):
        _row_at(ws, rr + 1 + i, 4, list(row), [None, "#,##0", "#,##0"])
    ws.column_dimensions["F"].width = 13
    ws.freeze_panes = "A5"


def sheet_battery(wb, F):
    ws = wb.create_sheet("Battery and routes")
    _title(ws, "Expected genuine discharges 2027 under the twelve rebuilds and the shortcut routes",
           "Rebuilds cross the admitted lifetime forms and clock bins, the likelihood's variants and the split forms")
    _hdr(ws, 4, ["Route"] + SECTORS, [44] + [12] * 7)
    r = 5
    _row(ws, r, ["Golden"] + [F["sectors"][n]["discharges raw"] for n in SECTORS], [None] + ["0.0"] * 7, font=BOLD)
    r += 1
    _row(ws, r, ["Rebuilds, lowest"] + [F["battery"]["range"][n][0] for n in SECTORS], [None] + ["0.0"] * 7)
    _row(ws, r + 1, ["Rebuilds, highest"] + [F["battery"]["range"][n][1] for n in SECTORS], [None] + ["0.0"] * 7)
    r += 3
    labels = {"S1": "Discharges at any hour", "S2": "Every genuine slick named", "S3": "Level step at July 2025",
              "S1+S2": "Any hour; every slick named", "S1+S3": "Any hour; level step",
              "S2+S3": "Every slick named; level step", "S1+S2+S3": "All three"}
    for key, lab in labels.items():
        _row(ws, r, [lab] + [F["lattice totals"][key][n] for n in SECTORS], [None] + ["0.0"] * 7)
        r += 1
    _row(ws, r, ["Caught hours as the clock; found slicks as they come; split held"] +
         [F["rigorous route"][n] for n in SECTORS], [None] + ["0.0"] * 7)
    ar = F["judge forks"]["admitted range"]
    r += 2
    _row(ws, r, ["Every admitted form crossed (%d), lowest" % ar["combinations"]] +
         [ar["by sector"][n][0] for n in SECTORS], [None] + ["0.0"] * 7)
    _row(ws, r + 1, ["Every admitted form crossed (%d), highest" % ar["combinations"]] +
         [ar["by sector"][n][1] for n in SECTORS], [None] + ["0.0"] * 7)
    ws.freeze_panes = "B5"


def sheet_notes(wb, F):
    ws = wb.create_sheet("Notes")
    _title(ws, "Notes")
    ws.column_dimensions["A"].width = 120
    rows = ["Record: 1 January 2021 to 31 December 2026; tasking year: calendar 2027 (Schedule 4, 2.2).",
            "Alerts: radar_alerts_2021_2026.csv, re-processed deliveries dropped by alert id (%d rows); the 2023 "
            "deliveries' local times put back on UTC (%d rows)." % (F["dedup"], F["offset rows"]),
            "A scene is usable for oil at 2.5 to 11 m/s; a slick in a usable scene is reported 85 times in 100 "
            "(radar service handbook 2.2, 2.3).",
            "Flight outcomes: OIL counts as found; NIL and 'nothing found' in either spelling count as not found.",
            "An alert's named status is the scene-date run (shift 0); the shifted dates give each sector's chance rate.",
            "Transits are ships through the sector in either direction as the AIS service counts them (Schedule 4, "
            "3.6); three receiver-outage months are used as filled from the neighbouring station.",
            "Prepared by %s; reviewed by %s." % (AUTHOR, REVIEWER)]
    for i, t in enumerate(rows):
        ws.cell(row=3 + i, column=1, value=t).font = BODY


def write_workbook(F, path):
    wb = Workbook()
    sheet_tiers(wb, F)
    sheet_life(wb, F)
    sheet_catch(wb, F)
    sheet_clock(wb, F)
    sheet_ages(wb, F)
    sheet_likelihood(wb, F)
    sheet_routes2(wb, F)
    sheet_transits(wb, F)
    sheet_battery(wb, F)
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
