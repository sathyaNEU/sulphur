"""Ferralba Suministros' documents and working files in target/, beside the system exports pack.py writes:

  carriage_contract_2025_2027.pdf        the framework contract for branch distribution, the sections that apply to
                                         every carrier (clause 14 and schedules 3 and 4 among them); a word processor's
                                         export (officepdf.build)
  receiving_procedures_RP-03.pdf         Branch Operations' goods-in procedure: receiving modes, arrival and check-in,
                                         claims, stock control
  draft_award_2027.xlsx                  Transport Procurement's draft award: planned 2027 carriage by carrier and
                                         lane type
  carriage_invoices_2026.xlsx            Accounts Payable: the carriers' monthly carriage invoices as booked

The contract and the procedures say what the organisation counts and how its people record; neither says how a figure
is estimated. The invoices answer another question and no result reads them.
"""
import datetime as dt
import os
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402

import core  # noqa: E402
import officepdf as O  # noqa: E402
import pack  # noqa: E402

ORG = pack.ORG
CET = dt.timezone(dt.timedelta(hours=1))
CEST = dt.timezone(dt.timedelta(hours=2))
PEOPLE = {"procurement": "Concha Páez", "branch_ops": "Goyo Villalonga", "stock": "Apolinar Gallart",
          "payables": "Juliana Ballester"}           # guard.py names --geo Spain --seed 3106
FILES = {"contract": "carriage_contract_2025_2027.pdf", "procedures": "receiving_procedures_RP-03.pdf",
         "award": "draft_award_2027.xlsx", "invoices": "carriage_invoices_2026.xlsx"}
DISTRACTORS = [pack.FILES["fuel"], pack.FILES["inspections"], FILES["invoices"]]
# the workbooks' own authors and saves: (file, creator, last saved by, created, modified)
OFFICE = [
    (FILES["award"], PEOPLE["procurement"], PEOPLE["procurement"], "2026-11-30T09:12:00Z", "2027-01-19T16:41:27Z"),
    (FILES["invoices"], PEOPLE["payables"], PEOPLE["payables"], "2026-01-29T10:03:00Z", "2027-01-15T12:27:44Z"),
]
LITERAL = {  # the sentences the design note's Literal reader executes, held verbatim
    "c14_1": "For each award year the Service Failure Charge of the Carrier is the late-arrival credit of Schedule 3 "
             "plus the loss credit of Schedule 4, on the Carrier's delivered Consignments whose booked slot fell in "
             "the previous calendar year, calculated lane type by lane type and weighted by the Carriage the draft "
             "award plans for the Carrier on each lane type in the award year, and stated as a percentage of that "
             "planned Carriage.",
    "c14_2": "A Service Failure Charge below 2.5 per cent renews the Carrier's lanes for the award year. A charge of "
             "2.5 per cent or more places the Carrier on an improvement notice for the award year, and a charge of "
             "3.5 per cent or more puts its lanes out to re-tender. The charge is compared with these lines as "
             "calculated, before any rounding.",
    "c14_3": "Arrival is the vehicle reaching the Branch gate. No record kept by either party is conclusive of the "
             "time of arrival; the charge is settled on a reasonable estimate made from the records of both parties.",
    "s3_1": "A Consignment is late when its vehicle arrives after the end of the booked slot. Arrival at or before "
            "the end of the slot is on time; arrival before the slot opens is not a service failure.",
    "s3_2": "The booked slot is the slot in force: the booking last confirmed before the delivery day. A slot moved on "
            "the delivery day does not change the slot in force.",
    "s3_3": "The late-arrival credit is 20 per cent of the Carriage of each late Consignment.",
    "s3_4": "The on-time share is the share of the Carrier's delivered Consignments, each counted once, whose vehicle "
            "arrives on time.",
    "s4_1": "Units lost in transit are the units consigned on the advice note that did not reach the Branch, whether "
            "or not a shortage was booked at receipt and whether or not a claim was raised.",
    "s4_2": "Loss is stated per 1,000 units consigned on the advice notes, lane type by lane type.",
    "s4_3": "The loss credit is three times the Carriage attributable to the units lost, the Carriage of a lane type "
            "being attributed to its units consigned pro rata.",
    "rp_modes": "Branches on direct lanes count every delivery at the door against the advice note and book the "
                "units counted; a shortage is booked at the door. Branches on cross-dock lanes receive by exception: "
                "the delivery is booked to the advice note and no count is made at the door.",
    "rp_arrival": "The driver confirms arrival on the carrier's handheld after arriving at the branch.",
    "rp_checkin": "The goods-in desk checks the consignment in on the goods-in system when the driver presents the "
                  "advice note.",
    "rp_order": "The proof of delivery cannot be signed on the handheld before the arrival confirmation, and a "
                "consignment cannot be booked into stock before it is checked in. The desk signs the proof of "
                "delivery on the driver's handheld once the consignment is checked in.",
    "rp_count": "The difference between book stock and counted stock is written off at the count, category by "
                "category, as book stock less counted stock; a gain is written back.",
    "rp_cycle": "A receipt belongs to the count cycle under which the stock system booked it.",
}
HEAD = Font(name="Calibri", bold=True, size=10)
BODY = Font(name="Calibri", size=10)
TITLE = Font(name="Calibri", bold=True, size=12)
FILL = PatternFill("solid", fgColor="DDEBF7")
THIN = Side(style="thin", color="A6A6A6")
BOX = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)


def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9.3, leading=12.8, spaceAfter=5)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=13.0, leading=16.4,
                        spaceAfter=4)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=10.2, leading=13.4,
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


# ------------------------------------------------------------------------------------------------ the contract
def contract(out):
    body, h1, h2, cell, hdr = _styles()
    p = lambda t: Paragraph(t, body)
    parties = [["Code", "Carrier", "Main region"]]
    for c in range(core.C):
        parties.append([pack.CODE[c], pack.NAME[c], pack.REGIONS[c]])
    s = [
        Paragraph(ORG.upper() + " | TRANSPORT PROCUREMENT", h2),
        Paragraph("Framework contract for branch distribution by road, 2025 to 2027", h1),
        p("Contract FS-TR-2025 | Signed 18 December 2024 | Term 1 January 2025 to 31 December 2027 | Contract owner: "
          + PEOPLE["procurement"] + ", Head of Transport Procurement"),
        p("This framework is signed in the same terms by each of the six carriers below. The sections reproduced here "
          "apply to every Carrier alike; the rate cards of Schedule 2 and the insurance certificates are held "
          "separately for each Carrier."),
        _grid(parties, [16, 52, 96], cell, hdr),
        Spacer(1, 6),
        Paragraph("1. Definitions", h2),
        p("<b>Branch</b>: a trade counter of the Distributor listed in the branch register. <b>Consignment</b>: the "
          "goods of one advice note carried to one Branch under one booking. <b>Advice note</b>: the Distributor's "
          "list of the units consigned, by line, issued when the Consignment is collected. <b>Carriage</b>: the "
          "amount charged by the Carrier for a Consignment under Schedule 2, before fuel surcharge and VAT. "
          "<b>Lane type</b>: direct, where the Branch is served from a distribution centre without handling on the "
          "way, or cross-dock, where the goods pass through a cross-dock; each Branch's lane type is the one in the "
          "branch register."),
        Paragraph("5. Bookings and slots", h2),
        p("5.1 Every Consignment is booked to a delivery slot at the Branch through the Distributor's transport "
          "system. A booking may be moved by either party up to the day before delivery; the transport system keeps "
          "each booking and its status."),
        p("5.2 The Carrier collects Consignments from the distribution centre against the advice note and delivers "
          "them to the Branch gate within the booked slot."),
        Paragraph("6. Records", h2),
        p("6.1 The Carrier keeps a handheld platform on which its drivers record collection, arrival and the proof "
          "of delivery for each Consignment, and sends the Distributor the platform's export each day. The Carrier "
          "keeps the register of handhelds issued to its drivers up to date in the Distributor's handheld "
          "register."),
        p("6.2 The Distributor keeps the goods-in log of its Branches, its stock records and the claims register, "
          "and gives the Carrier access to the records that concern its Consignments."),
        Paragraph("9. Fuel surcharge", h2),
        p("9.1 Carriage is adjusted each month by the fuel surcharge set from the diesel index kept by the "
          "Distributor's Purchasing department. The surcharge is invoiced as a separate line and is not Carriage."),
        Paragraph("14. Annual service review", h2),
        p("14.1 " + LITERAL["c14_1"]),
        p("14.2 " + LITERAL["c14_2"]),
        p("14.3 " + LITERAL["c14_3"]),
        p("14.4 The review is presented to the Distributor's carrier review panel before the award year begins. The "
          "charge is deducted from the Carrier's invoices for the award year in twelve equal parts."),
        Paragraph("Schedule 3. Late arrival", h2),
        p("3.1 " + LITERAL["s3_1"]),
        p("3.2 " + LITERAL["s3_2"]),
        p("3.3 " + LITERAL["s3_3"]),
        p("3.4 " + LITERAL["s3_4"]),
        Paragraph("Schedule 4. Loss in transit", h2),
        p("4.1 " + LITERAL["s4_1"]),
        p("4.2 " + LITERAL["s4_2"]),
        p("4.3 " + LITERAL["s4_3"]),
        p("4.4 Damage to goods that reach the Branch is handled under clause 11 and is not loss in transit."),
    ]
    O.build(os.path.join(out, FILES["contract"]), s, title="Framework contract for branch distribution by road",
            author=PEOPLE["procurement"], subject="Contract FS-TR-2025, sections common to every carrier",
            footer="FS-TR-2025 | Transport Procurement",
            created=dt.datetime(2024, 12, 18, 12, 4, 0, tzinfo=CET),
            modified=dt.datetime(2024, 12, 18, 12, 4, 0, tzinfo=CET),
            header=ORG + " | Contract FS-TR-2025", producer="LibreOffice 24.8")


# ------------------------------------------------------------------------------------------------ RP-03
def procedures(out):
    body, h1, h2, cell, hdr = _styles()
    p = lambda t: Paragraph(t, body)
    s = [
        Paragraph(ORG.upper() + " | BRANCH OPERATIONS", h2),
        Paragraph("RP-03 Goods-in receiving procedure", h1),
        p("Issue 5 | Effective 1 January 2026 | Owner: " + PEOPLE["branch_ops"] + ", Branch Operations Manager | "
          "Section 5 agreed with " + PEOPLE["stock"] + ", Stock Control Lead"),
        Paragraph("1. Scope", h2),
        p("1.1 This procedure applies to every delivery made to a branch by a contracted carrier from a distribution "
          "centre. Collections by customers and transfers between branches follow RP-05."),
        Paragraph("2. Receiving modes", h2),
        p("2.1 " + LITERAL["rp_modes"]),
        p("2.2 Each branch's lane type and receiving mode are those in the branch register."),
        Paragraph("3. Arrival and check-in", h2),
        p("3.1 " + LITERAL["rp_arrival"]),
        p("3.2 " + LITERAL["rp_checkin"] + " The clerks on goods-in duty each day are those in the desk roster."),
        p("3.3 " + LITERAL["rp_order"]),
        p("3.4 A consignment the branch cannot accept (wrong branch, unsafe load) is refused at the desk and returned "
          "with the carrier; it is not checked in."),
        Paragraph("4. Shortages and claims", h2),
        p("4.1 At a branch that counts at the door, a shortage against the advice note is booked at the door and the "
          "units counted are booked in."),
        p("4.2 A branch that receives by exception and later finds units missing from a delivery may raise a claim "
          "against the carrier in the claims register, giving the count cycle in which the delivery was booked."),
        Paragraph("5. Stock control", h2),
        p("5.1 Each branch counts its stock by category every second Saturday after closing; the count cycle runs "
          "from the day after one count to the next count."),
        p("5.2 " + LITERAL["rp_count"]),
        p("5.3 " + LITERAL["rp_cycle"]),
    ]
    O.build(os.path.join(out, FILES["procedures"]), s, title="RP-03 Goods-in receiving procedure",
            author=PEOPLE["branch_ops"], subject="Receiving at branches: modes, arrival, check-in, claims and counts",
            footer="RP-03 issue 5 | Branch Operations",
            created=dt.datetime(2025, 12, 11, 9, 47, 0, tzinfo=CET),
            modified=dt.datetime(2025, 12, 11, 9, 47, 0, tzinfo=CET),
            header=ORG + " | RP-03 Goods-in receiving procedure", producer="LibreOffice 25.8")


# ------------------------------------------------------------------------------------------------ workbooks
def _table(ws, r0, header, rows, widths=None, fmt=None):
    for j, h in enumerate(header):
        c = ws.cell(row=r0, column=j + 1, value=h)
        c.font, c.fill, c.border = HEAD, FILL, BOX
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = ws.cell(row=r0 + 1 + i, column=j + 1, value=v)
            c.font, c.border = BODY, BOX
            if fmt and j < len(fmt) and fmt[j]:
                c.number_format = fmt[j]
    if widths:
        for j, wd in enumerate(widths):
            ws.column_dimensions[chr(65 + j)].width = wd
    return r0 + len(rows) + 2


def carriage_2026(w):
    """The 2026 carriage of the delivered consignments by carrier and lane type, to the cent."""
    g = w["car"] * 2 + w["st"]
    cents = np.bincount(g, weights=np.rint(w["charge"] * 100.0), minlength=2 * core.C).reshape(core.C, 2)
    return cents / 100.0


def award(out, w):
    W26 = carriage_2026(w)
    wb = Workbook()
    ws = wb.active
    ws.title = "Award 2027"
    ws["A1"] = "Draft award 2027: planned carriage by carrier and lane type"
    ws["A1"].font = TITLE
    ws["A2"] = ("Draft for the carrier review panel. Planned 2027 carriage is each carrier's 2026 carriage on the lane "
                "type moved by the change in its allocation under the draft award, before fuel surcharge and VAT.")
    ws["A2"].font = BODY
    rows = []
    for c in range(core.C):
        for t, lane in ((0, "direct"), (1, "cross-dock")):
            rows.append([pack.CODE[c], pack.NAME[c], lane, float(W26[c, t]), round(float(core.PLAN[c, t]) - 1.0, 4),
                         round(float(W26[c, t]) * float(core.PLAN[c, t]), 2)])
    r = _table(ws, 4, ["Carrier code", "Carrier", "Lane type", "Carriage 2026 (EUR)", "Change in allocation",
                       "Planned carriage 2027 (EUR)"], rows, [12, 28, 12, 20, 14, 24],
               [None, None, None, "#,##0.00", "+0%;-0%;0%", "#,##0.00"])
    ws.cell(row=r, column=1, value="Transport Procurement. Prepared by " + PEOPLE["procurement"] +
            "; panel review January 2027.").font = BODY
    ws.freeze_panes = "A5"
    wb.properties.title = "Draft award 2027"
    wb.save(os.path.join(out, FILES["award"]))


def invoices(out, w):
    """Each carrier's monthly carriage invoice as Accounts Payable booked it: the delivered consignments invoiced,
    their carriage, and the fuel surcharge line."""
    rng = np.random.default_rng(pack.SEED + 7)
    month = np.array([pack.WORKDAYS[d].month for d in w["day"]])
    fuel = []
    with open(os.path.join(out, pack.FILES["fuel"]), encoding="utf-8") as f:
        next(f)
        for line in f:
            fuel.append(float(line.strip().split(",")[3]))
    wb = Workbook()
    ws = wb.active
    ws.title = "Invoices 2026"
    ws["A1"] = "Carriage invoices booked, 2026"
    ws["A1"].font = TITLE
    ws["A2"] = "Accounts Payable ledger extract: one row per carrier invoice, booked on receipt."
    ws["A2"].font = BODY
    rows = []
    for m in range(1, 13):
        for c in range(core.C):
            sel = (w["car"] == c) & (month == m)
            carriage = round(float(np.rint(w["charge"][sel] * 100).sum()) / 100.0, 2)
            sur = round(carriage * fuel[m - 1] / 100.0, 2)
            booked = dt.date(2026 + (m == 12), m % 12 + 1, 1) + dt.timedelta(days=int(rng.integers(3, 15)))
            rows.append(["%s/26/%02d" % (pack.CODE[c], m), pack.CODE[c], pack.NAME[c], "2026-%02d" % m,
                         booked.isoformat(), int(sel.sum()), carriage, sur, round(carriage + sur, 2)])
    r = _table(ws, 4, ["Invoice", "Carrier code", "Carrier", "Month", "Booked on", "Consignments invoiced",
                       "Carriage (EUR)", "Fuel surcharge (EUR)", "Net total (EUR)"], rows,
               [13, 12, 28, 10, 12, 14, 16, 16, 16], [None] * 5 + ["#,##0", "#,##0.00", "#,##0.00", "#,##0.00"])
    ws.cell(row=r, column=1, value="Accounts Payable. Extracted by " + PEOPLE["payables"] + ".").font = BODY
    ws.freeze_panes = "A5"
    wb.properties.title = "Carriage invoices 2026"
    wb.save(os.path.join(out, FILES["invoices"]))


def write_all(out, w):
    contract(out)
    procedures(out)
    award(out, w)
    invoices(out, w)
