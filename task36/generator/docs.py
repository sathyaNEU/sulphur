"""Cressfield Homes' documents and workbooks in target/, beside the exports pack.py writes:

  asset_strategy_2025.pdf                  the asset strategy paper to the Asset and Development Committee
  improvement_table.xlsx                   the asset team's typical SAP improvement by measure, and the band scale
  tenant_satisfaction_measures_2024.xlsx   the 2024 tenant satisfaction measures by estate

Each document says what a thing is, never how a figure is estimated. The PDF is exported by a word processor
(officepdf.build); the workbooks pass through postprocess.normalize_ooxml in build.py.
"""
import datetime as dt
import os
import sys

import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
import core as C  # noqa: E402
import officepdf as O  # noqa: E402
import world as WD  # noqa: E402

F = WD.FILES
ORG = WD.ORG
PEOPLE = WD.PEOPLE
UTC = dt.timezone.utc
# (file, creator, last saved by, created, modified)
OFFICE = [
    (F["table"], "Asset Data Team", "Asset Data Team", "2019-02-11T09:02:00Z", "2024-10-03T14:27:51Z"),
    (F["tsm"], "Customer Insight", "Customer Insight", "2024-11-18T10:15:00Z", "2024-12-09T16:52:08Z"),
]
# the filed sentences the design note's pinning list homes, held verbatim for checks.py and verify.py
LITERAL = {
    "void": "Since 1 April 2021 every home that falls empty is brought up to at least band C before it is let again "
            "(the void standard).",
    "empty": "A home falls empty when a tenancy ends and the keys come back to us. A succession or a mutual exchange "
             "passes the home straight to the next tenant: the home does not fall empty and the void standard does "
             "not apply.",
    "rule": "An estate goes into the 2025 to 2029 retrofit programme if one home in five or more would still be below "
            "band C on 1 January 2030 with nothing done but the void standard's works.",
    "band": "For the programme, a home's band is the one the programme's full SAP assessment would give it. Band C "
            "is a SAP rating of 69 to 80.",
}
# the scheme's typical improvement, as the asset team files it (core.py's TABLE), with measures the log never holds
TABLE_ROWS = [
    ("Gas boiler replacing a non-condensing boiler", "boiler_nc", 1850, 1700),
    ("Gas boiler replacing a condensing boiler", "boiler_like", 1850, 1700),
    ("High heat retention storage heaters", "storage_hhr", 3400, 2900),
    ("Loft insulation top-up to 270mm", "loft_270", 420, 380),
    ("Cavity wall insulation", "cavity", 980, 640),
    ("External wall insulation", "ewi", 14500, 9800),
    ("Double glazing (whole home)", "glazing", 5200, 3600),
    ("Solar PV", "solar", 5400, 4100),
    ("Air source heat pump", None, 11800, 9600),
    ("Internal wall insulation", None, 9400, 6100),
    ("Heating controls upgrade", None, 380, 320),
]
EXTRA = {"Air source heat pump": (8, 7), "Internal wall insulation": (6, 5), "Heating controls upgrade": (1, 1)}
BANDS = [("A", 92, 100), ("B", 81, 91), ("C", 69, 80), ("D", 55, 68), ("E", 39, 54), ("F", 21, 38), ("G", 1, 20)]


def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9.4, leading=12.8, spaceAfter=5)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=13.0, leading=16.2,
                        spaceAfter=4)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=10.2, leading=13.2,
                        spaceBefore=8, spaceAfter=3, keepWithNext=1)
    cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.6, leading=10.6)
    hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=8.6, leading=10.6)
    return body, h1, h2, cell, hdr


def _grid(rows, widths, cell, hdr):
    styled = [[Paragraph(str(c), hdr if i == 0 else cell) for c in r] for i, r in enumerate(rows)]
    t = Table(styled, colWidths=[w * 2.83 for w in widths], repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9AA0AB")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t


def strategy(out):
    W = WD.world()
    body, h1, h2, cell, hdr = _styles()
    p = lambda t: Paragraph(t, body)
    homes = {e: int((W["est"] == e).sum()) for e in C.MEMBERS}
    built = {"Tanyard": "before 1930, terraces", "Linnet Rise": "1985 to 1986, houses",
             "Ferrier Fields": "1992 to 1993, houses", "Calder Mount": "1978 to 1979, bungalows for people of 60 "
             "and over", "Hobart Green": "2004 to 2006, houses and flats", "Mossgate": "1966 to 1967, "
             "system-built flats and maisonettes", "Ravel Court": "1930s and 1940s, houses"}
    heat = {e: ("electric storage heating" if e == "Mossgate" else "gas central heating") for e in C.MEMBERS}
    rows = [["Estate", "Homes", "Built", "Heating"]] + [[e, "{:,}".format(homes[e]), built[e], heat[e]]
                                                         for e in C.MEMBERS]
    rows.append(["All estates", "{:,}".format(sum(homes.values())), "", ""])
    s = [
        Paragraph(ORG.upper() + " | ASSET MANAGEMENT", h2),
        Paragraph("Asset Strategy 2025 to 2030: Energy Performance", h1),
        p("Paper AD/24/31 to the Asset and Development Committee, 21 November 2024 | Author: " + PEOPLE["assets"] +
          ", Head of Asset Management | Committee chair: " + PEOPLE["chair"]),
        Spacer(1, 4),
        Paragraph("1. Purpose", h2),
        p("1.1 This paper sets out how we will bring our homes to energy performance certificate band C by 2030, and "
          "asks the Committee to agree the rule that decides which estates go into the 2025 to 2029 retrofit "
          "programme. The Committee will approve the programme's estates at its meeting in February 2025."),
        p("1.2 The Board's commitment, made in 2020, is that every home we let will be at band C or better by 2030. "
          "It applies to all " + "{:,}".format(sum(homes.values())) + " of our general needs and older persons' "
          "homes."),
        Paragraph("2. Our homes", h2),
        p("2.1 Our homes are on seven estates. Every home is let on an assured tenancy at a social rent."),
        _grid(rows, [34, 16, 70, 48], cell, hdr),
        Spacer(1, 4),
        Paragraph("3. What we have done so far", h2),
        p("3.1 Since 2008 we have replaced boilers as they reach the end of their lives, topped up loft insulation "
          "across the stock (2012 to 2014) and filled cavity walls at Calder Mount (2011 to 2012). Under the 2022 "
          "funding round we filled cavities at Ravel Court, fitted high heat retention storage heaters in part of "
          "Mossgate and ran a wall insulation pilot at Tanyard. Every completed job is recorded in the asset system's "
          "works log."),
        p("3.2 The asset team keeps a table of the typical SAP improvement each measure gives in our house types, "
          "with its typical cost, for planning works."),
        Paragraph("4. The void standard", h2),
        p("4.1 " + LITERAL["void"] + " The voids team orders the works with the rest of the void works and a new "
          "certificate is lodged before the home is let."),
        p("4.2 " + LITERAL["empty"]),
        Paragraph("5. The 2025 to 2029 retrofit programme", h2),
        p("5.1 The programme treats whole estates. Each estate in it is surveyed and every home below band C is "
          "treated in one contract, which costs far less per home than treating homes one at a time."),
        p("5.2 Homes on estates outside the programme reach band C through the void standard, or are treated one by "
          "one after 2029."),
        p("5.3 " + LITERAL["rule"]),
        p("5.4 " + LITERAL["band"] + " The programme's surveyors carry out that assessment on every home before "
          "the works are designed."),
        p("5.5 The Board has set aside 14.6 million pounds for the programme over the five years. If the estates "
          "that meet the rule need more than that, the Committee will phase them."),
        Paragraph("6. Delivery", h2),
        p("6.1 Each estate in the programme will be let as one design and build contract, procured through our "
          "framework in the spring of 2025. Contractors will be asked to price fabric measures first (insulation, "
          "windows and doors) and heating second, so that new heating is sized for the improved home."),
        p("6.2 A resident liaison officer will be appointed for each estate. No tenant will need to move out while "
          "works are carried out. Where a tenant refuses works, the home will be treated when it next falls empty."),
        p("6.3 We will bid for government grant in each funding round that opens during the programme. Grant is not "
          "assumed in the budget in 5.5."),
        _grid([["When", "What"],
               ["February 2025", "Committee approves the programme's estates"],
               ["April to September 2025", "Full SAP assessments on the programme's estates; contracts procured"],
               ["October 2025 to March 2029", "Works, estate by estate"],
               ["April to December 2029", "Post-works certificates lodged; programme closed"]], [46, 120], cell, hdr),
        Spacer(1, 4),
        Paragraph("7. Risks", h2),
        p("7.1 Contractor capacity: the region's insulation installers are in demand under the same grant schemes. "
          "We will procure early and keep the estates in one framework lot."),
        p("7.2 Cost: insulation and heating prices rose sharply in 2022 and 2023. The budget in 5.5 includes a "
          "contingency of 12 per cent."),
        p("7.3 Moisture and ventilation: every fabric measure will be designed with its ventilation, and the "
          "contractor will survey each home for damp and mould before works start."),
        p("7.4 Tenant take-up: we expect a small number of refusals on each estate (6.2)."),
        Paragraph("8. Monitoring", h2),
        p("8.1 The Committee will receive a progress report twice a year: homes surveyed, homes treated, spend "
          "against budget and certificates lodged after works."),
        Paragraph("9. Recommendations", h2),
        p("9.1 The Committee is asked to agree the rule in 5.3 and 5.4, to note the void standard in section 4 and "
          "to receive the list of estates that meet the rule at its February 2025 meeting."),
    ]
    O.build(os.path.join(out, F["strategy"]), s, title="AD/24/31 Asset Strategy 2025 to 2030: Energy Performance",
            author=PEOPLE["assets"], subject="Energy performance, the void standard and the 2025 to 2029 retrofit "
            "programme", footer="AD/24/31 | " + ORG + " Asset Management",
            created=dt.datetime(2024, 11, 8, 10, 14, 0, tzinfo=UTC),
            modified=dt.datetime(2024, 11, 13, 15, 48, 0, tzinfo=UTC), header=ORG + " | Asset and Development "
            "Committee, 21 November 2024")


HEAD = Font(name="Calibri", bold=True, size=10, color="FFFFFF")
FILL = PatternFill("solid", fgColor="375623")
TITLE = Font(name="Calibri", bold=True, size=12)
NOTE = Font(name="Calibri", italic=True, size=9, color="595959")


def _sheet(ws, title, sub, header, rows, widths, start=4):
    ws["A1"] = title
    ws["A1"].font = TITLE
    if sub:
        ws["A2"] = sub
        ws["A2"].font = NOTE
    for j, h in enumerate(header, 1):
        c = ws.cell(row=start, column=j, value=h)
        c.font, c.fill = HEAD, FILL
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for i, r in enumerate(rows, start + 1):
        for j, v in enumerate(r, 1):
            ws.cell(row=i, column=j, value=v)
    for j, w in enumerate(widths):
        col = ws.cell(row=start, column=j + 1).column_letter
        ws.column_dimensions[col].width = w
    ws.freeze_panes = ws.cell(row=start + 1, column=2)


def table(out):
    rows = []
    for name, key, ch, cf in TABLE_ROWS:
        ph, pf = (C.TABLE[key]["house"], C.TABLE[key]["flat"]) if key else EXTRA[name]
        rows.append([name, ph, pf, ch, cf])
    wb = Workbook()
    ws = wb.active
    ws.title = "Typical improvement"
    _sheet(ws, "Typical SAP improvement by measure", "Asset Management. Reviewed October 2024.",
           ["Measure", "House or bungalow (SAP points)", "Flat or maisonette (SAP points)",
            "Typical cost, house or bungalow (GBP)", "Typical cost, flat or maisonette (GBP)"], rows,
           [44, 16, 16, 18, 18])
    for row in ws.iter_rows(min_row=5, min_col=4, max_col=5):
        for c in row:
            c.number_format = "#,##0"
    ws2 = wb.create_sheet("Band scale")
    _sheet(ws2, "Energy efficiency bands", None, ["Band", "SAP from", "SAP to"],
           [[b, lo, hi] for b, lo, hi in BANDS], [8, 10, 10])
    wb.save(os.path.join(out, F["table"]))


def tsm(out):
    """The 2024 tenant satisfaction measures by estate (texture: the golden never reads it)."""
    rs = np.random.default_rng([C.SEED, 91])
    W = WD.world()
    base = {"Tanyard": 66, "Linnet Rise": 74, "Ferrier Fields": 76, "Calder Mount": 81, "Hobart Green": 78,
            "Mossgate": 61, "Ravel Court": 70}
    measures = ["Overall satisfaction", "Satisfaction with repairs", "Home is well maintained", "Home is safe",
                "Listens to views and acts on them", "Keeps tenants informed", "Treated fairly and with respect",
                "Approach to complaints handling", "Communal areas kept clean and well maintained",
                "Positive contribution to neighbourhood", "Approach to anti-social behaviour"]
    rows = []
    for e in C.MEMBERS:
        n = int(rs.integers(60, 150)) if (W["est"] == e).sum() > 500 else int(rs.integers(45, 90))
        vals = [round(float(np.clip(base[e] + rs.normal(0, 6) - (8 if "complaints" in m else 0), 30, 95)), 1)
                for m in measures]
        rows.append([e, n] + vals)
    wb = Workbook()
    ws = wb.active
    ws.title = "TSM 2024"
    _sheet(ws, "Tenant satisfaction measures 2024 by estate (per cent satisfied)",
           "Perception survey, telephone and online, September to October 2024.", ["Estate", "Responses"] + measures,
           rows, [16, 10] + [14] * len(measures))
    wb.save(os.path.join(out, F["tsm"]))


def write_all(out):
    strategy(out)
    table(out)
    tsm(out)
