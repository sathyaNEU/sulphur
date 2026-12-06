"""The golden deliverables the prompt asks for: the 2026 engineer hours workbook (the call and each depot's figures on
the first sheet, then the build-up, the fitted quantities and the checks) and three slides for the roster budget
(the call first). Every graded number comes from figures.json, the working from results.run on the cut pack."""
import os
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
import postprocess  # noqa: E402

FILES = {"wb": "corvane_engineer_hours_2026.xlsx", "deck": "corvane_roster_call_2026.pptx"}
ORG = "Corvane Lift Services Ltd"
AUTHOR = "Mathew Cooper"          # Planning (guard.py names --locale en_GB --seed 3011)
DEPOTS = ["Harnsea", "Colby Vale", "Thirlmoss", "Wexbourne", "Pennar", "Stowick"]
HEAD = Font(name="Calibri", bold=True, size=10, color="FFFFFF")
BODY = Font(name="Calibri", size=10)
BOLD = Font(name="Calibri", size=10, bold=True)
TITLE = Font(name="Calibri", size=13, bold=True)
NOTE = Font(name="Calibri", size=9, italic=True, color="595959")
FILL = PatternFill("solid", fgColor="2E4057")
PICK = PatternFill("solid", fgColor="FCE4D6")
THIN = Side(style="thin", color="BFBFBF")
BOX = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)
INK, INK2, GRID, NAVY, RUST, SAND = "1F1F1F", "595959", "D9D9D9", "2E4057", "C0504D", "BFB8A5"
N0, N3 = "#,##0", "0.000"


def n0(x):
    return "{:,.0f}".format(float(x))


def _hdr(ws, row, values, widths=None):
    for j, v in enumerate(values, 1):
        c = ws.cell(row=row, column=j, value=v)
        c.font, c.fill, c.border = HEAD, FILL, BOX
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[row].height = 30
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


def _title(ws, text, sub):
    ws["A1"] = text
    ws["A1"].font = TITLE
    ws["A2"] = sub
    ws["A2"].font = NOTE


def workbook(F, X, path):
    W = X["W"]
    wb = Workbook()
    ws = wb.active
    ws.title = "2026 call"
    _title(ws, "Engineer hours by depot, 2026: %s are short of their budgeted rosters" % F["call_text"],
           "Under the 2026 visit schedule and the remote desk from January. Roster cover is budgeted engineers at "
           "1,760 net hours each.")
    _hdr(ws, 4, ["Depot", "Budgeted engineers", "Roster cover (hours)", "2026 engineer hours", "Band",
                 "Over (under) cover", "Short", "Call-outs the desk clears", "Hours the planned visits take"],
         [14, 11, 13, 13, 20, 13, 8, 14, 15])
    for i, m in enumerate(DEPOTS):
        s = m in F["call"]
        _row(ws, 5 + i, [m, F["budgeted"][m], F["lines"][m], F["hours"][m],
                         "%s to %s" % (n0(F["hours_bands"][m][0]), n0(F["hours_bands"][m][1])), F["gap_to_line"][m],
                         "Yes" if s else "No", F["desk_clears"][m], F["planned"][m]],
             [None, "0", N0, N0, None, '#,##0;(#,##0)', None, N0, N0], BOLD if s else BODY, PICK if s else None)
    nw = F["network"]
    _row(ws, 11, ["Network", sum(F["budgeted"].values()), nw["line"], nw["hours"], None, nw["hours"] - nw["line"], None,
                  nw["desk_clears"], nw["planned"]], [None, "0", N0, N0, None, '#,##0;(#,##0)', None, N0, N0], BOLD)
    ws["A13"] = "Engineer hours the remote desk frees across the network in 2026"
    ws["A13"].font = BOLD
    ws["F13"] = F["freed"]
    ws["F13"].number_format = N0
    ws["F13"].font = BOLD
    ws["G13"] = "band %s to %s" % (n0(F["freed_band"][0]), n0(F["freed_band"][1]))
    ws["G13"].font = NOTE
    ws["A15"] = ("Call-outs the desk clears: 85 per cent of the scheduled call-outs on gateway-connected lifts that are "
                 "controller faults. Hours the planned visits take: every scheduled job with its site visits, call-outs "
                 "excluded. Bands: the range of the admitted rebuilds of both fits, widened by a quarter each side.")
    ws["A15"].font = NOTE
    ws["A16"] = ("Component bands: Wexbourne desk clears %s to %s, Pennar %s to %s; Stowick planned-visit hours %s to "
                 "%s, Colby Vale %s to %s." % (n0(F["c1_bands"]["Wexbourne"][0]), n0(F["c1_bands"]["Wexbourne"][1]),
                                               n0(F["c1_bands"]["Pennar"][0]), n0(F["c1_bands"]["Pennar"][1]),
                                               n0(F["c2_bands"]["Stowick"][0]), n0(F["c2_bands"]["Stowick"][1]),
                                               n0(F["c2_bands"]["Colby Vale"][0]), n0(F["c2_bands"]["Colby Vale"][1])))
    ws["A16"].font = NOTE
    ws.freeze_panes = "B5"
    # the build-up by depot
    ws = wb.create_sheet("Build-up")
    sched = W["sched"]
    _title(ws, "2026 engineer hours, built up by depot", "Planned work from the visit schedule; call-outs after the "
                                                          "remote desk, each attended on a site visit of its own.")
    _hdr(ws, 4, ["Depot", "Planned site visits", "Planned jobs", "Time per site visit (hours)", "Hours the planned "
                 "visits take", "Call-outs scheduled", "On gateway-connected lifts", "Controller share",
                 "Call-outs the desk clears", "Call-outs attended", "Hours per call-out attended", "Call-out hours",
                 "2026 engineer hours"], [14, 11, 11, 11, 13, 11, 12, 10, 11, 11, 11, 11, 12])
    for i, m in enumerate(DEPOTS):
        d = i
        allin = F["visit_time"][m] + F["job_hours"][m]["Call-out"]
        _row(ws, 5 + i, [m, int(sched["visits"][d]), int(sched["jobs"][d].sum()), F["visit_time"][m], F["planned"][m],
                         int(sched["calls"][d]), int(sched["gateway"][d]), F["controller_share"][m], F["desk_clears"][m],
                         int(round(sched["calls"][d] - W["R"]["golden"]["cleared_d"][d])), round(allin, 3),
                         F["reactive"][m], F["hours"][m]],
             [None, N0, N0, N3, N0, N0, N0, N3, N0, N0, N3, N0, N0])
    ws.freeze_panes = "B5"
    # the fitted quantities
    ws = wb.create_sheet("Fitted by depot")
    _title(ws, "What a site visit and a job take, and the controller share of gateway call-outs",
           "Hours fit: each depot's engineer-days, paid hours less the vehicle record's drive on site visits and jobs "
           "by kind, 2023 to 2025. Cause: latent classes on the close code, the parts issue and the event class.")
    kinds = list(F["job_hours_fleet"])
    _hdr(ws, 4, ["Depot", "Drive per site visit", "Access per site visit", "Time per site visit"] +
         ["Hours per job: %s" % k.lower() for k in kinds] + ["Controller share", "Close code read raw",
                                                             "Event class read raw"],
         [14, 10, 10, 10] + [11] * len(kinds) + [10, 10, 10])
    for i, m in enumerate(DEPOTS):
        _row(ws, 5 + i, [m, F["drive_per_visit"][m], F["access_per_visit"][m], F["visit_time"][m]] +
             [F["job_hours"][m][k] for k in kinds] + [F["controller_share"][m], F["share_code"][m], F["share_event"][m]],
             [None] + [N3] * (6 + len(kinds)))
    r = 12
    ws.cell(row=r, column=1, value="Hours booked per job on the timesheet, for comparison").font = BOLD
    _hdr(ws, r + 1, ["Depot"] + [k for k in kinds])
    for i, m in enumerate(DEPOTS):
        _row(ws, r + 2 + i, [m] + [F["booked_per_job"][m][k] for k in kinds], [None] + [N3] * len(kinds))
    ws.freeze_panes = "B5"
    # the checks
    ws = wb.create_sheet("Checks")
    ch = F["checks"]
    _title(ws, "Checks on the depots' own records", "Each statistic as the estimate predicts it over what the records "
                                                   "show.")
    _hdr(ws, 4, ["Check", "Observed", "Golden, predicted over observed", "Shortcut, predicted over observed",
                 "Shortcut"], [62, 11, 14, 14, 34])
    _row(ws, 5, ["Share of gateway call-outs where the parts issue and the event class name one cause and the close code "
                 "another", ch["agreement observed"], ch["agreement golden ratio"], ch["agreement close code ratio"],
                 "close code read as the cause"], [None, "0.0000", "0.0000", "0.000"])
    _row(ws, 6, ["Mean paid hours on engineer-days at or above the ninetieth percentile of jobs per site visit (%s "
                 "jobs a visit; %s days)" % ("%.1f" % F["top_decile"]["threshold"], n0(F["top_decile"]["days"])),
                 ch["day hours observed"], ch["day hours golden ratio"], ch["day hours booked ratio"],
                 "booked hours per job"], [None, "0.00", "0.0000", "0.000"])
    _hdr(ws, 8, ["Rebuild of the hours fit", "Largest gap to a depot's paid hours (standard errors)", "Admitted"])
    ws["A7"] = ("A depot's predicted paid hours price each site visit at the fitted time per site visit (its drive per "
                "site visit included) and each job at its fitted hours. "
                "A standard error is the standard deviation of the golden fit's day residuals at a depot times the square "
                "root of its engineer-days: %s hours. A rebuild is admitted under %d at every depot." % (
                    ", ".join("%s %s" % (m, n0(F["admission_se"][m])) for m in DEPOTS), F["admit_z"]))
    ws["A7"].font = NOTE
    names = {"ols": "least squares by depot (the golden)", "wls": "weighted by the inverse of site visits",
             "trim": "days beyond three standard deviations trimmed", "recent": "2024 and 2025 only",
             "pool50": "half pooled to the fleet", "pool70": "30 per cent pooled to the fleet", "huber": "Huber weights",
             "multi": "days with two or more site visits", "nodrive": "the drive left to a per-visit term",
             "icpt": "a fixed part per day", "keyedw": "keyed days, weighted by one over the keyed share in the day's "
             "tenth of paid hours over standard times, 30 per cent of the fleet's hours per job",
             "keyedw_own": "the same weighted keyed days, each depot's hours per job its own", "pooljobs": "job hours pooled over the fleet, "
             "each depot's own site-visit term", "y2023": "2023 alone", "y2024": "2024 alone", "y2025": "2025 alone",
             "wlsjobs": "weighted by the inverse of the day's jobs", "drivereg": "the drive kept as a regressor",
             "no16": "days paid over sixteen hours left out", "no2": "days paid under two hours left out",
             "pool0": "every depot pooled", "pct199": "days outside the 1st to 99th percentiles of paid hours left out",
             "no14": "days paid over fourteen hours left out", "no12": "days paid over twelve hours left out",
             "stdonly": "the spread days only"}
    for i, (a, z) in enumerate(F["paid_hours_z_max"].items()):
        _row(ws, 9 + i, [names[a], z, "Yes" if z < F["admit_z"] else "No"], [None, "0.0"])
    r = 9 + len(F["paid_hours_z_max"]) + 1
    _hdr(ws, r, ["Latent classes", "Log likelihood", "Parameters", "AIC", "BIC"])
    for i, K in enumerate(("K3", "K4", "K5")):
        c = F["classes"][K]
        _row(ws, r + 1 + i, ["%s classes%s" % (K[1], " (the golden)" if K == "K4" else ""), c["log_likelihood"],
                             c["parameters"], c["aic"], c["bic"]], [None, "#,##0.0", "0", "#,##0.0", "#,##0.0"])
    # notes: the definitions the figures rest on, as the pack files them
    ws = wb.create_sheet("Notes")
    _title(ws, "Notes", "Records to 31 December 2025, exported in the first week of January 2026.")
    notes = [
        "Engineer hours are paid field hours, every hour of a field day whatever it was spent on (field resource "
        "plan brief, 2.1).",
        "A site visit is one engineer at one site on one day; a call-out is attended on a site visit of its own "
        "(brief, 2.2 and 2.4).",
        "The remote desk runs from 1 January 2026 and clears 85 per cent of the call-outs on gateway-connected lifts "
        "that are controller faults (desk agreement CLS-RMD-2025-03, 3.1).",
        "Roster cover is budgeted engineers at 1,760 net hours each (roster budget 2026, Basis).",
        "Timesheet lines sent twice after a handheld resync are counted once (FS-07, 5.1); depot codes from before "
        "the 2024 reorganisation are read through the depot register.",
        "Hours are shown to the whole hour and call-outs to the whole call-out; fitted rates to three decimals.",
    ]
    for i, t in enumerate(notes):
        c = ws.cell(row=4 + i, column=1, value=t)
        c.font = BODY
        c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.column_dimensions["A"].width = 96
    wb.properties.title = "Engineer hours by depot 2026"
    wb.save(path)


# ---------------------------------------------------------------- the deck
def _text(slide, x, y, w, h, text, size=14, bold=False, color=INK):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, ln in enumerate(text if isinstance(text, list) else [text]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = ln
        p.font.size = Pt(size)
        p.font.bold = bold
        p.font.color.rgb = RGBColor.from_string(color)
        p.space_after = Pt(6)
    return tb


def _table(slide, x, y, w, rows, widths, size=12, bold_rows=()):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(0.38 * len(rows)))
    t = shape.table
    for j, wd in enumerate(widths):
        t.columns[j].width = Inches(wd)
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            cell = t.cell(i, j)
            cell.text = str(v)
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(size)
                p.font.bold = i == 0 or i in bold_rows
    return t


def _chart(slide, x, y, w, h, cats, series, title, colors=(NAVY, SAND)):
    cd = CategoryChartData()
    cd.categories = cats
    for name, vals in series:
        cd.add_series(name, vals)
    ch = slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x), Inches(y), Inches(w), Inches(h), cd).chart
    ch.has_title = True
    ch.chart_title.text_frame.text = title
    ch.chart_title.text_frame.paragraphs[0].font.size = Pt(13)
    ch.has_legend = True
    ch.legend.position = XL_LEGEND_POSITION.TOP
    ch.legend.include_in_layout = False
    ch.legend.font.size = Pt(11)
    pl = ch.plots[0]
    pl.gap_width = 70
    pl.has_data_labels = True
    pl.data_labels.number_format = "#,##0"
    pl.data_labels.number_format_is_linked = False
    pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    pl.data_labels.font.size = Pt(9)
    for sr, col in zip(pl.series, colors):
        sr.format.fill.solid()
        sr.format.fill.fore_color.rgb = RGBColor.from_string(col)
    for ax in (ch.category_axis, ch.value_axis):
        ax.tick_labels.font.size = Pt(11)
        ax.tick_labels.font.color.rgb = RGBColor.from_string(INK2)
    ch.value_axis.has_major_gridlines = True
    ch.value_axis.major_gridlines.format.line.color.rgb = RGBColor.from_string(GRID)
    ch.value_axis.minimum_scale = 0
    ch.value_axis.tick_labels.number_format = "#,##0"
    ch.value_axis.tick_labels.number_format_is_linked = False
    return ch


def _footer(slide, n):
    _text(slide, 0.6, 7.0, 11.0, 0.35, "Job register, timesheet, stores, vehicle telematics and remote gateway, 2023 to "
                                       "2025; visit schedule 2026; roster budget 2026. Planning.", 9, False, INK2)
    _text(slide, 12.3, 7.0, 0.6, 0.35, str(n), 9, False, INK2)


def deck(F, X, path):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    blank = prs.slide_layouts[6]
    H, L = F["hours"], F["lines"]
    s = prs.slides.add_slide(blank)
    _text(s, 0.6, 0.35, 12.2, 0.9, "%s are short of their budgeted rosters in 2026; Harnsea, Colby Vale and Thirlmoss "
                                   "are not" % F["call_text"], 24, True)
    _chart(s, 0.6, 1.4, 8.2, 5.4, DEPOTS, [("2026 engineer hours", [H[m] for m in DEPOTS]),
                                          ("Roster cover", [L[m] for m in DEPOTS])],
           "Engineer hours needed in 2026 against roster cover, by depot")
    _text(s, 9.1, 1.4, 3.8, 5.2, [
        "Wexbourne needs %s hours against cover of %s, Pennar %s against %s and Stowick %s against %s." % (
            n0(H["Wexbourne"]), n0(L["Wexbourne"]), n0(H["Pennar"]), n0(L["Pennar"]), n0(H["Stowick"]),
            n0(L["Stowick"])),
        "Colby Vale is the close one: %s hours against %s." % (n0(H["Colby Vale"]), n0(L["Colby Vale"])),
        "The remote desk frees %s engineer hours across the network." % n0(F["freed"])], 13, False, INK2)
    _footer(s, 1)
    s = prs.slides.add_slide(blank)
    assert max(F["planned"], key=F["planned"].get) == "Stowick"
    _text(s, 0.6, 0.35, 12.2, 0.9, "The desk clears %s call-outs in 2026, and Stowick's planned visits take the most "
                                   "hours of any depot" % n0(F["network"]["desk_clears"]), 22, True)
    rows = [["Depot", "Call-outs the desk clears", "Hours the planned visits take", "Time per site visit (hours)",
             "Controller share of gateway call-outs"]]
    for m in DEPOTS:
        rows.append([m, n0(F["desk_clears"][m]), n0(F["planned"][m]), "%.2f" % F["visit_time"][m],
                     "%.3f" % F["controller_share"][m]])
    _table(s, 0.6, 1.45, 12.0, rows, [2.4, 2.3, 2.5, 2.3, 2.5], 13)
    _text(s, 0.6, 4.4, 12.0, 2.4, [
        "The desk clears controller faults on gateway-connected lifts; which call-outs those are comes from the close "
        "code, the parts issue and the gateway event fitted together, since each records the cause with errors of "
        "its own.",
        "A site visit carries its own drive and access, so the planned visits are priced per visit and per job from "
        "the engineers' day hours, not from the hours booked to each job."], 13, False, INK2)
    _footer(s, 2)
    s = prs.slides.add_slide(blank)
    _text(s, 0.6, 0.35, 12.2, 0.9, "Read off the booked hours or the close code, the call comes out wrong", 22, True)
    rows = [["Reading", "Short depots"], ["This estimate", F["call_text"]],
            ["Booked hours per job, close code as the cause", ", ".join(F["reflex"]["call"])],
            ["Booked hours per job, cause fitted", ", ".join(F["s2_lost"]["call"])],
            ["Hours fitted, close code as the cause", ", ".join(F["s1_lost"]["call"])],
            ["Hours fitted, any controller sign as the cause", ", ".join(F["any_sign"]["call"])]]
    _table(s, 0.6, 1.45, 12.0, rows, [6.0, 6.0], 13, bold_rows=(1,))
    _footer(s, 3)
    prs.save(path)


def build(out, F, X):
    os.makedirs(out, exist_ok=True)
    wp = os.path.join(out, FILES["wb"])
    workbook(F, X, wp)
    postprocess.normalize_ooxml(wp, AUTHOR, AUTHOR, "2026-01-12T09:14:00Z", "2026-01-15T16:38:41Z", excel=True,
                                company=ORG)
    dp = os.path.join(out, FILES["deck"])
    deck(F, X, dp)
    postprocess.normalize_pptx(dp, AUTHOR, AUTHOR, "2026-01-14T10:02:00Z", "2026-01-15T17:21:09Z",
                               "Engineer hours and the 2026 roster budget", ORG)
