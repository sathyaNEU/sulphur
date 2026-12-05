"""The golden deliverables the prompt asks for: the channel workbook (each channel's 2027 credit default rate beside
its appetite call on the first sheet, then the backup) and the Credit Risk Committee's slides (the call first).
Every number comes from figures.json or from results.run on the cut pack."""
import os
import sys

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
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

FILES = {"wb": "ls27_channel_default_forecast.xlsx", "deck": "ls27_credit_risk_committee.pptx"}
ORG = "Northmere Financial"
AUTHOR = "Brian Glover"
CH = ["branch", "online", "broker", "comparison", "motor", "retail"]
NAME = {"branch": "Branch", "online": "Online", "broker": "Broker", "comparison": "Comparison site",
        "motor": "Motor dealer", "retail": "Retail partner"}
REFER = ["branch", "comparison", "motor", "retail"]
TYPE_NAME = {"broker": "Broker", "comparison site": "Comparison site", "motor dealer": "Motor dealer",
             "retail partner": "Retail partner"}
CHECK_LABEL = {
    "S1 lost (the approved loans' rate for everyone referred)": "Refer band at the approved referrals' default rate",
    "S1 raw (the declined at their starter-loan rate)": "Declined referrals at their Starter Loan default rate",
    "S1 over (the declined at their starter loans' arrears rate)": "Declined referrals at their Starter Loan arrears rate",
    "S2 lost (confirmed fraud only)": "Only confirmed fraud taken out",
    "S2 cut (two payments or fewer is fraud)": "Defaults with fewer than two instalments paid taken as fraud",
    "S3 lost (income at face value)": "Income as submitted",
    "S3 flat (one haircut from the hub-checked pairs)": "One income haircut from the Credit Hub pairs",
    "direct": "As reported: every default counted, approved referrals' rate, income as submitted",
    "rigorous": "Declined referrals at their Starter Loan default rate, confirmed fraud only, income as submitted",
}
HEAD = Font(name="Calibri", bold=True, size=10, color="FFFFFF")
BODY = Font(name="Calibri", size=10)
BOLD = Font(name="Calibri", size=10, bold=True)
TITLE = Font(name="Calibri", size=13, bold=True)
NOTE = Font(name="Calibri", size=9, italic=True, color="595959")
FILL = PatternFill("solid", fgColor="1F4E79")
FLAG = {"over limit": PatternFill("solid", fgColor="F4B6B6"), "over trigger": PatternFill("solid", fgColor="FBE3B5"),
        "within appetite": PatternFill("solid", fgColor="D9EAD3")}
THIN = Side(style="thin", color="BFBFBF")
BOX = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)
INK, INK2, GRID, BLUE, ORANGE, GREY = "1F1F1F", "595959", "D9D9D9", "1F4E79", "C55A11", "A6A6A6"


def _hdr(ws, row, values, widths=None):
    for j, v in enumerate(values, 1):
        c = ws.cell(row=row, column=j, value=v)
        c.font, c.fill, c.border = HEAD, FILL, BOX
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[row].height = 30
    if widths:
        for j, w in enumerate(widths):
            ws.column_dimensions[chr(65 + j)].width = w


def _row(ws, row, values, fmts=None, font=BODY):
    for j, v in enumerate(values, 1):
        c = ws.cell(row=row, column=j, value=v)
        c.font, c.border = font, BOX
        if fmts and j - 1 < len(fmts) and fmts[j - 1]:
            c.number_format = fmts[j - 1]


def _title(ws, text, sub):
    ws["A1"] = text
    ws["A1"].font = TITLE
    ws["A2"] = sub
    ws["A2"].font = NOTE


def workbook(F, X, path):
    wb = Workbook()
    ws = wb.active
    ws.title = "Channel call"
    _title(ws, "Lending Standard 2027: 12-month credit default rate on 2027 lending, by channel",
           "First applications received 1 Jan 2024 to 30 Nov 2025, re-decided as the Standard decides them; credit "
           "default as the Risk Appetite Statement 2027 defines it. Portfolio Analytics, January 2027.")
    _hdr(ws, 4, ["Channel", "2027 credit default rate (%)", "Band low (%)", "Band high (%)", "Trigger (%)",
                 "Limit (%)", "Appetite call"], [18, 16, 12, 12, 11, 11, 18])
    for i, m in enumerate(CH, 5):
        _row(ws, i, [NAME[m], F["rate"][m], F["band"][m][0], F["band"][m][1], F["lines"][m][0], F["lines"][m][1],
                     F["call"][m]], [None, "0.000", "0.000", "0.000", "0.00", "0.00", None])
        ws.cell(row=i, column=7).fill = FLAG[F["call"][m]]
    ws["A12"] = ("Over trigger: branch, online and broker. Over limit: motor dealer. Within appetite: comparison site "
                 "and retail partner.")
    ws["A12"].font = BOLD
    ws["A13"] = ("Band: the spread of %d defensible variants of the three estimates, with a quarter of its width each "
                 "side. No variant changes a channel's call." % F["n_variants"])
    ws["A13"].font = NOTE
    ch = BarChart()
    ch.type = "bar"
    ch.title = "2027 credit default rate against trigger and limit (%)"
    ch.y_axis.title = "Per cent"
    ch.height, ch.width = 9.0, 17.0
    data = Reference(ws, min_col=2, min_row=4, max_row=10)
    lines = Reference(ws, min_col=5, max_col=6, min_row=4, max_row=10)
    cats = Reference(ws, min_col=1, min_row=5, max_row=10)
    ch.add_data(data, titles_from_data=True)
    ch.add_data(lines, titles_from_data=True)
    ch.set_categories(cats)
    ws.add_chart(ch, "I4")

    ws = wb.create_sheet("2027 book")
    _title(ws, "The 2027 book by channel: accounts the Standard approves, weighted by the chance each is genuine and "
               "passes the 45 per cent test on the verification basis",
           "Score 620 and over: booked loans' own outcomes. Score 560 to 619: the refer band's rate with every "
           "referral approved (sheet Refer band).")
    _hdr(ws, 4, ["Channel", "620 and over: accounts", "620 and over: default rate (%)", "560 to 619: accounts",
                 "560 to 619: default rate (%)", "560 to 619 share of the book (%)", "2027 rate (%)"],
         [18, 16, 16, 16, 16, 16, 12])
    for i, m in enumerate(CH, 5):
        b = X["book"][m]
        share = b.get("ref_n", 0.0) / (b["auto_n"] + b.get("ref_n", 0.0)) * 100
        _row(ws, i, [NAME[m], round(b["auto_n"], 1), round(b["auto_rate"], 3),
                     round(b["ref_n"], 1) if "ref_n" in b else None, round(b["ref_rate"], 3) if "ref_rate" in b else None,
                     round(share, 1), F["rate"][m]], [None, "#,##0", "0.000", "#,##0", "0.000", "0.0", "0.000"])

    ws = wb.create_sheet("Refer band")
    _title(ws, "The refer band (560 to 619) with every referral approved: the standard and Starter Loan books across "
               "the Credit Hubs' underwriters",
           "Per referral, standard-loan defaults plus the ratio times Starter Loan accounts two or more instalments "
           "behind (grossed up for take-up) is the same for every underwriter on a rota.")
    _hdr(ws, 4, ["Item", "Value"], [44, 14])
    _row(ws, 5, ["Ratio, standard-loan defaults per Starter Loan account two or more behind", F["ratio"]], [None, "0.000"])
    _row(ws, 6, ["Jackknife standard error over underwriters", F["ratio_se"]], [None, "0.0000"])
    r = 8
    _hdr(ws, r, ["Channel", "Starter take-up", "Approved referrals' default rate (%)",
                 "Starter accounts two or more behind (%)", "Starter defaults (%)",
                 "Refer band, everyone approved (%)"])
    for i, m in enumerate(REFER, r + 1):
        _row(ws, i, [NAME[m], F["takeup"][m], F["approved_rate"][m], F["starter_arrears_rate"][m],
                     F["starter_default_rate"][m], F["refer_rate"][m]], [None, "0.000", "0.00", "0.00", "0.00", "0.00"])
    r = r + 7
    _hdr(ws, r, ["Credit Hub", "Underwriter", "In role since", "Referrals", "Approved", "Approval share",
                 "Standard-loan defaults", "Starter loans", "Starter two or more behind", "Starter defaults"])
    for i, u in enumerate(sorted(X["uw_table"], key=lambda u: (u["hub"], u["share"])), r + 1):
        _row(ws, i, [u["hub"].title(), u["id"], u["since"], u["referrals"], u["approved"], round(u["share"], 3),
                     u["defaults"], u["starter"], u["starter_arrears"], u["starter_defaults"]],
             [None, None, None, "#,##0", "#,##0", "0.000", "#,##0", "#,##0", "#,##0", "#,##0"])

    ws = wb.create_sheet("Fraud share")
    _title(ws, "Application fraud among recorded defaults, by channel, linked applications and score band",
           "A mixture of two profiles of instalments paid before default (credit, from branch and broker single "
           "applications; fraud, from defaults linked to four or more others), fitted cell by cell.")
    _hdr(ws, 4, ["Channel", "Estimated fraud, share of booked accounts (%)", "Confirmed fraud, share (%)"],
         [18, 22, 18, 16, 16, 16])
    for i, m in enumerate(CH, 5):
        _row(ws, i, [NAME[m], F["fraud_est"][m], F["fraud_conf"][m]], [None, "0.00", "0.00"])
    r = 13
    _hdr(ws, r, ["Channel", "Linked applications", "Score band", "Recorded defaults", "Confirmed fraud",
                 "Fitted fraud share of defaults"])
    for i, c in enumerate(X["cells"], r + 1):
        _row(ws, i, [NAME[c["channel"]], c["linked"], c["score"], c["defaults"], c["confirmed"], round(c["share"], 3)],
             [None, None, None, "#,##0", "#,##0", "0.000"])

    ws = wb.create_sheet("Income conventions")
    _title(ws, "Each introducer's income figure against the Northmere verification basis",
           "Fitted over %s customers evidenced twice inside 120 days by two sources (the Credit Hub second on %s); "
           "log points above the basis, thin introducers drawn to their type." % (
               "{:,}".format(F["counts"]["pairs"]), "{:,}".format(F["counts"]["pairs_hub_second"])))
    _hdr(ws, 4, ["Introducer", "Type", "Customers evidenced twice", "Convention (log points over the basis)",
                 "Booked loans", "Mean chance of passing 45 per cent on the basis"], [14, 18, 16, 20, 12, 22])
    for i, q in enumerate(sorted(X["intro_rows"], key=lambda q: (q["type"], q["id"])), 5):
        _row(ws, i, [q["id"], TYPE_NAME[q["type"].lower()], q["pairs"], round(q["conv"], 3), q["booked"],
                     None if q["pass"] is None else round(q["pass"], 3)], [None, None, "#,##0", "0.000", "#,##0", "0.000"])

    ws = wb.create_sheet("Checks")
    _title(ws, "Three checks on the half of the reference book each fit did not use, in standard errors",
           "F1: the two books' total per referral, lenient half of underwriters less strict half. F2: the share of "
           "online defaults with four or more instalments paid. F3: the same customer's income gap between the "
           "brokers ranked highest and lowest. Sum of squares, chi-square on 3 degrees of freedom (95 per cent: "
           "7.81).")
    ck = F["check"]
    _hdr(ws, 4, ["Reading", "Sum of squares"], [64, 16])
    rows = [("This estimate", ck["golden"])] + [(CHECK_LABEL[k], v) for k, v in sorted(ck["rivals"].items(),
                                                                                         key=lambda kv: kv[1])]
    for i, (k, v) in enumerate(rows, 5):
        _row(ws, i, [k, v], [None, "#,##0.00"])
    _hdr(ws, 16, ["Part", "This estimate"])
    for i, (k, v) in enumerate([("F1", ck["f1"]), ("F2", ck["f2"]), ("F3", ck["f3"])], 17):
        _row(ws, i, [k, v], [None, "0.00"])
    cz = F["closures"]
    pop, rr, lr, ng, tu = cz["population"], cz["ratio"], cz["linked classes"], cz["negative"], cz["take-up"]
    rf = F["ratio_fits"]
    part = ["comparison", "motor", "retail"]
    other = [
        ("One fraud share for the defaults the 2027 book keeps and those it drops", "Refused",
         "Pass chance on the basis: confirmed frauds %s, other defaults %s" % (
             ", ".join("%.3f" % pop[m]["conf"] for m in part), ", ".join("%.3f" % pop[m]["other"] for m in part)),
         cz["one share for kept and dropped"]),
        ("The two-book ratio on the referrals as recorded", "Same call",
         "Ratio %.3f against %.3f on the 2027 book's referrals; inside every band" % (rr["recorded"], rr["kept"]),
         cz["ratio fitted on the referrals as recorded"]),
        ("The two-book ratio by least squares across underwriters", "Same call",
         "Ratio %.3f; inside every band" % rf["r_pool"], rf["pool"]),
        ("The two-book ratio by least squares across underwriter and channel cells", "Refused",
         "Ratio %.3f; balance check failed on all %d random halves (median z %.1f)" % (
             rf["r_cell"], rf["z_halves"]["cell"]["n"], rf["z_halves"]["cell"]["median"]),
         rf["cell"]),
        ("One fraud share for a whole channel", "Refused",
         "Likelihood ratio %s to %s on %d df against a share by linked class and score band" % (
             "{:,.0f}".format(min(lr["lr"].values())), "{:,.0f}".format(max(lr["lr"].values())), lr["df"]),
         cz["one fraud share for a whole channel"]),
        ("Frauds taken out of the defaults and the accounts at full weight", "Refused",
         "%s of the partner channels' %s defaults weighted below zero" % (
             "{:,}".format(ng["n"]), "{:,}".format(ng["of"])),
         cz["frauds out of the defaults and the accounts at full weight"]),
        ("One Starter take-up for every channel", "Refused",
         "Take-up differs by channel, chi-square %s on 3 df" % "{:,.0f}".format(tu["chi_channels"]),
         cz["one take-up for every channel"]),
    ]
    _hdr(ws, 22, ["Other rebuild (per cent)", "Ruling", "Figure that rules on it"] + [NAME[m] for m in CH],
         [64, 16, 66] + [12] * 6)
    for i, (lab, ruling, why, f) in enumerate(other, 23):
        _row(ws, i, [lab, ruling, why] + [f[m] for m in CH], [None, None, None] + ["0.000"] * 6)

    ws = wb.create_sheet("Readings compared")
    _title(ws, "Other readings of the reference book on the same footing (per cent)",
           "Each reading files a different appetite call; none passes the checks.")
    labels = {"reflex": "Approved referrals' rate, confirmed fraud only, income as submitted",
              "direct": "As reported: every default counted, approved referrals' rate, income as submitted",
              "rigorous": "Declines at the Starter Loan default rate, confirmed fraud only, income as submitted",
              "generous": "Declines at the Starter arrears rate, defaults inside five payments or linked as fraud, "
                          "top convention by type",
              "calibrated": "Starter rate scaled by the two books, the investigations' confirmation rate carried, "
                            "Credit Hub pairs only",
              "cutoff": "Most lenient underwriters, one payment or fewer as fraud, recorded ratios of 0.40 or more "
                        "dropped"}
    _hdr(ws, 4, ["Reading"] + [NAME[m] for m in CH], [70] + [12] * 6)
    _row(ws, 5, ["This estimate"] + [F["rate"][m] for m in CH], [None] + ["0.000"] * 6, BOLD)
    for i, k in enumerate(["reflex", "direct", "rigorous", "generous", "calibrated", "cutoff"], 6):
        _row(ws, i, [labels[k]] + [F["routes"][k][m] for m in CH], [None] + ["0.000"] * 6)
    wb.save(path)


def _text(slide, x, y, w, h, text, size=14, bold=False, color=INK):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    lines = text if isinstance(text, list) else [text]
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = ln
        p.font.size = Pt(size)
        p.font.bold = bold
        p.font.color.rgb = RGBColor.from_string(color)
    return tb


def _table(slide, x, y, w, rows, widths, size=12):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(0.4 * len(rows)))
    t = shape.table
    for j, wd in enumerate(widths):
        t.columns[j].width = Inches(wd)
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            cell = t.cell(i, j)
            cell.text = str(v)
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(size)
                p.font.bold = i == 0
    return t


def _bars(slide, x, y, w, h, cats, series, title, fmt="0.0"):
    cd = CategoryChartData()
    cd.categories = cats
    for name, vals in series:
        cd.add_series(name, vals)
    gf = slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(x), Inches(y), Inches(w), Inches(h), cd)
    ch = gf.chart
    ch.has_title = True
    ch.chart_title.text_frame.text = title
    ch.chart_title.text_frame.paragraphs[0].font.size = Pt(13)
    ch.has_legend = len(series) > 1
    if ch.has_legend:
        ch.legend.position = XL_LEGEND_POSITION.TOP
        ch.legend.include_in_layout = False
        ch.legend.font.size = Pt(11)
    pl = ch.plots[0]
    pl.gap_width = 70
    pl.has_data_labels = True
    pl.data_labels.number_format = fmt
    pl.data_labels.number_format_is_linked = False
    pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    pl.data_labels.font.size = Pt(10)
    for sr, col in zip(pl.series, (BLUE, ORANGE, GREY)):
        sr.format.fill.solid()
        sr.format.fill.fore_color.rgb = RGBColor.from_string(col)
    for ax in (ch.category_axis, ch.value_axis):
        ax.tick_labels.font.size = Pt(11)
        ax.tick_labels.font.color.rgb = RGBColor.from_string(INK2)
    ch.value_axis.has_major_gridlines = True
    ch.value_axis.major_gridlines.format.line.color.rgb = RGBColor.from_string(GRID)
    ch.value_axis.minimum_scale = 0
    return ch


def _footer(slide, n):
    _text(slide, 0.6, 7.0, 11.0, 0.35, "Reference applications 1 Jan 2024 to 30 Nov 2025; servicing and Credit Hub "
                                       "extracts to 31 Dec 2026. Portfolio Analytics.", 9, False, INK2)
    _text(slide, 12.3, 7.0, 0.6, 0.35, str(n), 9, False, INK2)


def deck(F, X, path):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    blank = prs.slide_layouts[6]
    r1 = F["rate_1dp"]
    # 1 the call
    s = prs.slides.add_slide(blank)
    _text(s, 0.6, 0.35, 12.2, 0.9, "Under Lending Standard 2027 branch, online and broker go over trigger and motor "
                                   "dealer over its limit", 24, True)
    rows = [["Channel", "2027 credit default rate (%)", "Trigger (%)", "Limit (%)", "Call"]]
    order = sorted(CH, key=lambda m: (-["within appetite", "over trigger", "over limit"].index(F["call"][m]), m))
    for m in order:
        rows.append([NAME[m], "%.1f" % r1[m], "%.2f" % F["lines"][m][0], "%.2f" % F["lines"][m][1], F["call"][m]])
    _table(s, 0.6, 1.4, 8.4, rows, [2.0, 2.2, 1.3, 1.3, 1.6], 13)
    _text(s, 9.3, 1.4, 3.6, 4.5, [
        "Motor dealer: %.1f against a %.2f limit." % (r1["motor"], F["lines"]["motor"][1]),
        "Branch %.1f, online %.1f, broker %.1f: each over its trigger, under its limit." % (
            r1["branch"], r1["online"], r1["broker"]),
        "Comparison site %.1f and retail partner %.1f stay within appetite." % (r1["comparison"], r1["retail"]),
        "Read as reported, the book puts branch within appetite and the other five over their limits."], 13, False,
        INK2)
    _footer(s, 1)
    # 2 branch: the refer band
    s = prs.slides.add_slide(blank)
    _text(s, 0.6, 0.35, 12.2, 0.9, "Branch: the 560 to 619 band defaults at %.1f per cent once every referral is "
                                   "approved, not the %.1f the approved referrals show" % (
                                       F["refer_rate"]["branch"], F["approved_rate"]["branch"]), 22, True)
    _bars(s, 0.6, 1.4, 7.6, 5.2, [NAME[m] for m in REFER],
          [("Approved referrals' default rate", [F["approved_rate"][m] for m in REFER]),
           ("Refer band, everyone approved", [F["refer_rate"][m] for m in REFER])],
          "Refer band default rate (%)", "0.0")
    _text(s, 8.5, 1.4, 4.3, 5.0, [
        "The declined referrals' outcomes sit on the Starter Loan book: a fifth of the amount, weekly instalments.",
        "Across %d underwriters on the Hubs' rotas, standard-loan defaults per referral plus %.3f times Starter "
        "accounts two or more behind (grossed up for take-up) is the same whoever underwrites." % (
            F["counts"]["underwriters"], F["ratio"]),
        "The refer band is %.1f per cent of branch's 2027 book." % F["refer_share"]["branch"]], 13, False, INK2)
    _footer(s, 2)
    # 3 online: fraud
    s = prs.slides.add_slide(blank)
    _text(s, 0.6, 0.35, 12.2, 0.9, "Online: %.2f per cent of the booked book is application fraud, against %.2f "
                                   "confirmed; the credit measure counts genuine accounts only" % (
                                       F["fraud_est"]["online"], F["fraud_conf"]["online"]), 22, True)
    remote = ["online", "comparison", "motor", "retail"]
    _bars(s, 0.6, 1.4, 7.6, 5.2, [NAME[m] for m in remote],
          [("Estimated", [F["fraud_est"][m] for m in remote]), ("Confirmed", [F["fraud_conf"][m] for m in remote])],
          "Application fraud, share of booked accounts (%)", "0.00")
    _text(s, 8.5, 1.4, 4.3, 5.0, [
        "Investigations open only on early defaults of CAD 10,000 or more and on applications linked to four or "
        "more others.",
        "The rest is read from instalments paid before default, channel by channel, against branch and broker, "
        "where identity is sighted in person."], 13, False, INK2)
    _footer(s, 3)
    # 4 broker: income
    s = prs.slides.add_slide(blank)
    cv = F["conventions"]["broker"]
    _text(s, 0.6, 0.35, 12.2, 0.9, "Broker: %d of %d brokers evidence income %d log points or more above the "
                                   "verification basis, so fewer of their loans pass both tests" % (
                                       cv["high"], cv["n"], 20), 22, True)
    types = ["broker", "comparison site", "motor dealer", "retail partner"]
    _bars(s, 0.6, 1.4, 7.6, 5.2, [TYPE_NAME[t] for t in types],
          [("Under 10 log points above the basis", [F["conventions"][t]["near"] for t in types]),
           ("10 to 20", [F["conventions"][t]["mid"] for t in types]),
           ("20 or more", [F["conventions"][t]["high"] for t in types])], "Introducers by convention", "0")
    _text(s, 8.5, 1.4, 4.3, 5.0, [
        "%s customers applied twice inside 120 days through two sources; the Credit Hub was the second on %s." % (
            "{:,}".format(F["counts"]["pairs"]), "{:,}".format(F["counts"]["pairs_hub_second"])),
        "Every introducer's convention is fitted jointly over those pairs, with the Northmere basis at zero."],
        13, False, INK2)
    _footer(s, 4)
    # 5 checks
    s = prs.slides.add_slide(blank)
    ck = F["check"]
    _text(s, 0.6, 0.35, 12.2, 0.9, "Checked on the half of the book each fit did not use: %.2f against a 7.81 bound "
                                   "at 95 per cent; every other reading scores %.1f or more" % (
                                       ck["golden"], min(ck["rivals"].values())), 22, True)
    rows = [["Reading", "Sum of squares, 3 df"], ["This estimate", "%.2f" % ck["golden"]]]
    for k, v in sorted(ck["rivals"].items(), key=lambda kv: kv[1]):
        rows.append([CHECK_LABEL[k], "{:,.1f}".format(v)])
    _table(s, 0.6, 1.4, 10.0, rows, [7.6, 2.4], 11)
    _footer(s, 5)
    prs.save(path)


def build(out, F, X):
    os.makedirs(out, exist_ok=True)
    wp = os.path.join(out, FILES["wb"])
    workbook(F, X, wp)
    postprocess.normalize_ooxml(wp, AUTHOR, AUTHOR, "2027-01-11T15:42:00Z", "2027-01-14T22:18:36Z", excel=True,
                                company=ORG)
    dp = os.path.join(out, FILES["deck"])
    deck(F, X, dp)
    postprocess.normalize_pptx(dp, AUTHOR, AUTHOR, "2027-01-13T16:05:00Z", "2027-01-15T00:41:12Z",
                               "Lending Standard 2027: channel credit default", ORG)
