"""The cooperative's two governing documents in target/, beside the system exports pack.py writes:

  board_policy_412.pdf          Board Policy 412, Worst-Performing Circuits: what an interruption, a customer,
                                customers interrupted, customer-minutes, SAIDI, the reporting year and the exclusions
                                are, and the 300-minute line
  outage_ticket_procedure.pdf   Operations procedure OP-07: how the outage system and the outage line write each
                                field of a ticket and a call, and what the connectivity model and the switching log hold

Each says what a thing is or how a system writes a field, never how a figure is estimated. Both are exported by a
word processor (officepdf.build); the two workbooks pass through postprocess.normalize_ooxml in build.py.
"""
import datetime as dt
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import officepdf as O  # noqa: E402
import world as W  # noqa: E402

F = W.FILES
ORG = W.ORG
PEOPLE = W.PEOPLE
MST = dt.timezone(dt.timedelta(hours=-7))
LETTER = (215.9, 279.4)
# (file, creator, last saved by, created, modified): the two workbooks
OFFICE = [
    (F["switching"], PEOPLE["dispatch_super"], PEOPLE["dispatchers"][1], "2019-10-01T14:06:00Z",
     "2026-10-01T15:42:19Z"),
    (F["register"], PEOPLE["engineer"], PEOPLE["engineer"], "2017-02-13T16:25:00Z", "2026-09-29T22:17:43Z"),
]
# the filed sentences the design note's pinning list and fork table home, held verbatim for checks.py and verify.py
LITERAL = {
    "sustained": "An interruption is a loss of electric supply to one or more services that lasts more than five "
                 "minutes.",
    "ticket": "Each outage ticket is one interruption. Where two tickets overlap at a service, each is counted.",
    "customer": "A customer is an active service location. A member with several services is several customers.",
    "ci": "Customers interrupted is the number of services that lost supply, summed over interruptions.",
    "duration": "For each service that lost supply, the duration of an interruption is measured from the loss of "
                "supply at the service to the restoration of that service.",
    "charged": "Customer-minutes are the durations summed over the services interrupted, and are charged to the "
               "circuit the service is normally fed from, whichever breaker or circuit fed it at the time.",
    "saidi": "A circuit's SAIDI for a reporting year is its customer-minutes of interruption in the year divided by "
             "the number of customers normally fed from the circuit on the last day of the year.",
    "year": "The reporting year runs from October 1 to September 30.",
    "membership": "An interruption belongs to the reporting year in which its outage ticket was opened, with its "
                  "whole duration.",
    "exclude": "An interruption is excluded when its outage ticket was opened on a declared major event day.",
    "line": "A circuit whose SAIDI for the reporting year is over 300 minutes is placed on the worst-performing-"
            "circuit list for the following calendar year.",
    "clock": "All of the Cooperative's operating systems (the outage management system, the outage line, SCADA and the "
             "dispatch switching log) keep Mountain Standard Time the year round, to the second.",
    "open_scada": "Substation breakers report to SCADA. When a breaker locks out, the outage management system opens "
                  "a ticket on the breaker at the time SCADA logs the breaker's first trip of the sequence.",
    "open_call": "Line recloser banks, tap fuses and transformers carry no telemetry. A ticket on one of them is "
                 "opened by the first outage report from a service behind it, at the time of that call.",
    "affected": "Customers affected is the number of active services downstream of the ticket's device on the "
                "connectivity model.",
    "phasing": "The connectivity model holds no phasing below the substation.",
    "bank": "A line recloser bank is three single-phase units; each unit senses and locks out on its own phase.",
    "message": "Once a ticket's device is confirmed, the outage line plays a recorded known-outage message to "
               "callers whose service is behind the device; a caller may still leave an outage report after the "
               "message.",
}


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


# --------------------------------------------------------------------------------------------- Board Policy 412
def policy(out):
    body, h1, h2, cell, hdr = _styles()
    p = lambda t: Paragraph(t, body)
    L = LITERAL
    s = [
        Paragraph(ORG.upper() + " | BOARD OF DIRECTORS", h2),
        Paragraph("Board Policy 412: Worst-Performing Circuits", h1),
        p("Adopted March 29, 2022 (Resolution R2022-06); revised June 24, 2025 (Resolution R2025-14). Responsible "
          "officer: " + PEOPLE["gm"] + ", General Manager. Attest: " + PEOPLE["board_secretary"] + ", Secretary."),
        Spacer(1, 4),
        Paragraph("Purpose", h2),
        p("The Cooperative identifies each year the distribution circuits whose members spend the most time without "
          "power, and places them on the worst-performing-circuit program for the following calendar year: a full "
          "line patrol, right-of-way work ahead of the trim cycle, and a review of the circuit's sectionalizing and "
          "protection. This policy defines the measure and the list."),
        Paragraph("1. Interruptions", h2),
        p("1.1 " + L["sustained"] + " A loss of supply of five minutes or less is momentary and is not counted."),
        p("1.2 " + L["ticket"]),
        Paragraph("2. Customers", h2),
        p("2.1 " + L["customer"]),
        p("2.2 " + L["ci"]),
        Paragraph("3. Customer-minutes", h2),
        p("3.1 " + L["duration"]),
        p("3.2 " + L["charged"]),
        Paragraph("4. SAIDI", h2),
        p("4.1 " + L["saidi"] + " The customers normally fed from a circuit are the active services the connectivity "
          "model and the customer file show on the circuit on that day."),
        Paragraph("5. The reporting year", h2),
        p("5.1 " + L["year"]),
        p("5.2 " + L["membership"]),
        Paragraph("6. Exclusions", h2),
        p("6.1 Interruptions for planned work, scheduled with the members affected in advance, are not counted."),
        p("6.2 Member-side trouble (the member's own wiring, main breaker or meter base) is not counted."),
        p("6.3 " + L["exclude"] + " Major event days are declared by the Board, on the General Manager's report of "
          "the storm, by numbered declaration at its next regular meeting, and are kept on the major event day "
          "calendar."),
        Paragraph("7. The list", h2),
        p("7.1 " + L["line"]),
        p("7.2 The General Manager reports the list for the coming calendar year to the Board at its October meeting, "
          "with the measure for every circuit."),
        p("7.3 A circuit stays on the program for the calendar year whatever its measure in later months."),
        Spacer(1, 6),
        _grid([["Revision", "Date", "Resolution", "Change"],
               ["Original", "March 29, 2022", "R2022-06", "Adopted"],
               ["1", "June 24, 2025", "R2025-14", "Line raised to 300 minutes; exclusions restated"]],
              [20, 32, 26, 92], cell, hdr),
    ]
    O.build(os.path.join(out, F["policy"]), s, title="Board Policy 412: Worst-Performing Circuits",
            author=PEOPLE["board_secretary"], subject="Worst-performing circuits",
            footer="Board Policy 412, revised June 24, 2025", created=dt.datetime(2025, 6, 24, 19, 41, 0, tzinfo=MST),
            modified=dt.datetime(2025, 6, 27, 9, 12, 0, tzinfo=MST), header=ORG + " | Board Policy 412",
            page_mm=LETTER)


# --------------------------------------------------------------------------------------------- the ticket procedure
def procedure(out):
    body, h1, h2, cell, hdr = _styles()
    p = lambda t: Paragraph(t, body)
    L = LITERAL
    s = [
        Paragraph(ORG.upper() + " | OPERATIONS", h2),
        Paragraph("OP-07 Outage Tickets and Calls", h1),
        p("Revision 4, November 12, 2024 | Owner: " + PEOPLE["ops_manager"] + ", Manager of Operations | Applies to: "
          "system dispatch, member services and line crews"),
        Spacer(1, 4),
        Paragraph("1. Scope", h2),
        p("1.1 This procedure sets out how the outage management system and the outage line create, group and close "
          "outage tickets, and what each field of a ticket and of a call record holds. Switching is directed under "
          "the switching and tagging procedure, OP-03."),
        Paragraph("2. Time", h2),
        p("2.1 " + L["clock"]),
        Paragraph("3. Tickets", h2),
        p("3.1 " + L["open_scada"]),
        p("3.2 " + L["open_call"] + " Later reports from services behind a device under an open ticket are grouped to "
          "that ticket."),
        p("3.3 The ticket's device is the device the crew finds open, and its circuit is the device's circuit on the "
          "connectivity model."),
        p("3.4 " + L["affected"]),
        p("3.5 The confirmed time is entered when the dispatcher or the crew confirms the open device."),
        p("3.6 The restored time is entered when the crew reports the device closed and the last service back. A "
          "ticket closed while members are still out is re-opened under the same number and closed again; each "
          "closing is kept as a revision of the ticket, numbered from 1."),
        p("3.7 Ticket class: UNPL for an unplanned outage; PLAN for planned work, entered by the dispatcher before "
          "the work starts; MBR where the crew finds the trouble on the member's side of the meter."),
        Paragraph("4. Calls", h2),
        p("4.1 The outage line answers through the automated line (IVR) and member services representatives (CSR). "
          "Every connected call is logged with the time it was received, the service location, a call type and the "
          "ticket it is grouped to."),
        p("4.2 Call types: OUT, an outage report; ST, a status inquiry about an outage already reported; CB, a "
          "callback by the Cooperative to a member, to confirm restoration or to check on a member still out."),
        p("4.3 A member who rings again on the same outage is logged again."),
        Paragraph("5. The connectivity model and devices", h2),
        p("5.1 The connectivity model holds each service location's transformer, tap fuse, line section and the "
          "circuit it is normally fed from. Retired service locations stay on the model until the mapping crew "
          "removes the service drop; the customer file holds each location's status."),
        p("5.2 " + L["phasing"]),
        p("5.3 " + L["bank"]),
        p("5.4 Line sections run from a circuit's getaway to its first recloser bank, and from each bank to the "
          "next; each section is named for its circuit and its order from the substation."),
        Paragraph("6. Confirmation and the outage message", h2),
        p("6.1 " + L["message"]),
        Paragraph("7. Switching records", h2),
        p("7.1 The dispatcher records every operation of a substation breaker, getaway disconnect or feeder tie, and of "
          "a sectionalizing air break or tie switch, in the dispatch switching log under a switching order, each step "
          "with the time it was performed and the time it was entered, and the line sections it put back in service. "
          "Line crews close recloser units, replace fuses and change transformers under the ticket, without a "
          "switching order."),
        p("7.2 A substation's two circuits can be fed from either circuit's breaker through the feeder tie, for "
          "breaker and relay work."),
        Spacer(1, 6),
        _grid([["Revision", "Date", "Change"],
               ["3", "August 9, 2021", "Mapping system replaced July 12, 2021; tap fuse and transformer names changed"],
               ["4", "November 12, 2024", "Re-opened tickets kept as revisions; call types restated"]],
              [20, 32, 118], cell, hdr),
    ]
    O.build(os.path.join(out, F["procedure"]), s, title="OP-07 Outage Tickets and Calls", author=PEOPLE["ops_manager"],
            subject="Outage tickets and calls", footer="OP-07 revision 4 | Operations",
            created=dt.datetime(2024, 11, 12, 10, 3, 0, tzinfo=MST),
            modified=dt.datetime(2024, 11, 12, 15, 26, 0, tzinfo=MST), header=ORG + " | OP-07 Outage Tickets and Calls",
            page_mm=LETTER)


def write_all(out):
    policy(out)
    procedure(out)
