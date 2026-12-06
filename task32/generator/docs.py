"""The hub's documents and working files in target/, beside the system exports pack.py writes:

  QS-4_payment_quality_standard.pdf     Payment Quality, exported by a word processor (officepdf.build)
  roster_plan_2027.xlsx                 Workforce Planning: each desk's keying by stint of a maker's watch, 2027
  bench_plan_2027.xlsx                  the release bench: each desk's release by stint of an approver's watch, 2027
  client_service_report_2024_2026.xlsx  Client Services: contacts by desk and month
  headcount_and_leave_2024_2026.xlsx    Workforce Planning: staff rostered and days away, by desk and month
  system_outage_log_2024_2026.csv       IT service management: incidents on the hub's systems
  training_register_2024_2026.csv       Learning and Development: courses attended

QS-4 says what the hub counts (a wrong payment, a desk's errors made and leaving, the rate's base, the watch and
its stints, the second check, the reversal's window); it says nothing about how any figure is estimated. The plans carry
2027's shares and nothing about what they are for. The last four answer other questions and no result reads them.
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
GMT = dt.timezone(dt.timedelta(hours=0))
IST = dt.timezone(dt.timedelta(hours=1))
PEOPLE = {"quality": "Susan McEntaggart", "workforce": "Lisa McGrath", "bench": "Hollie Liston"}   # guard.py names --geo Ireland --seed 3207
FILES = {"qs4": "QS-4_payment_quality_standard.pdf", "roster": "roster_plan_2027.xlsx",
         "bench": "bench_plan_2027.xlsx", "service": "client_service_report_2024_2026.xlsx",
         "headcount": "headcount_and_leave_2024_2026.xlsx", "outages": "system_outage_log_2024_2026.csv",
         "training": "training_register_2024_2026.csv"}
DISTRACTORS = [FILES["service"], FILES["headcount"], FILES["outages"], FILES["training"]]
# the workbooks' own authors and saves: (file, creator, last saved by, created, modified)
OFFICE = [
    (FILES["roster"], PEOPLE["workforce"], PEOPLE["workforce"], "2026-10-26T10:12:00Z", "2026-11-27T16:48:31Z"),
    (FILES["bench"], PEOPLE["bench"], PEOPLE["bench"], "2026-11-03T09:41:00Z", "2026-12-01T15:22:07Z"),
    (FILES["service"], "Client Services Reporting", "Client Services Reporting", "2024-02-02T08:30:00Z",
     "2027-01-14T11:06:52Z"),
    (FILES["headcount"], PEOPLE["workforce"], PEOPLE["workforce"], "2024-02-05T14:02:00Z", "2027-01-07T09:55:16Z"),
]
LITERAL = {  # QS-4's sentences that the design note's Literal reader executes, held verbatim
    "s2": "A wrong payment is a payment released with a wrong beneficiary, amount, value date or reference, whether "
          "or not it is later reversed or recovered.",
    "s3": "Rates are stated per 1,000 payments keyed at the desk.",
    "s4": "A watch runs from clock-on; its stints are two hours, and the fifth holds any time past the tenth hour.",
    "s5": "The second check falls on payments whose reference hashes even, and stays so in 2027.",
    "s5r": "The release system routes those payments to an approver of the desk as the batch is submitted; the "
           "approver checks them and then releases the batch.",
    "s6": "A reversal is booked within 60 days of release.",
    "made": "A desk's errors of a kind are the payments keyed at that desk with an error of that kind, whether the "
            "second check stops them or they are released. A count or rate of a desk's errors is of all of them, the "
            "desk's wrong payments made, unless it is stated as leaving; those released are the desk's wrong payments "
            "leaving the hub.",
}
HEAD = Font(name="Calibri", bold=True, size=10)
BODY = Font(name="Calibri", size=10)
TITLE = Font(name="Calibri", bold=True, size=12)
FILL = PatternFill("solid", fgColor="DDEBF7")
THIN = Side(style="thin", color="A6A6A6")
BOX = Border(top=THIN, bottom=THIN, left=THIN, right=THIN)


# ------------------------------------------------------------------------------------------------ QS-4
def _styles():
    ss = getSampleStyleSheet()
    body = ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica", fontSize=9.4, leading=12.9, spaceAfter=5)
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


def qs4(out):
    body, h1, h2, cell, hdr = _styles()
    p = lambda t: Paragraph(t, body)
    kinds = [["Code", "Kind", "What it covers"],
             ["S", "Keying slip", "A figure, name, date or reference keyed other than as instructed"],
             ["W", "Missed warning", "A payment keyed through a screen warning that should have stopped it"],
             ["J", "Judgement error", "An instruction read or applied wrongly, such as the wrong one of a client's "
                                      "beneficiaries chosen or the wrong value date applied to a run"]]
    s = [
        Paragraph(ORG.upper() + " | PAYMENT QUALITY", h2),
        Paragraph("QS-4 Payment Quality Standard: South hub", h1),
        p("Reference QS-4, issue 3 | Approved by the Operations Committee on 21 November 2023 | Effective 1 January "
          "2024 | Section 5 amended 17 November 2026 | Owner: " + PEOPLE["quality"] + ", Head of Payment Quality"),
        Spacer(1, 5),
        Paragraph("1. Scope", h2),
        p("1.1 This standard applies to every payment keyed and released at the six desks of the South hub: "
          "Suppliers, Payroll, Cross-border, Tax and statutory, Same-day and Treasury."),
        p("1.2 It sets what the hub counts as a wrong payment and how the hub states its rates. Cut-off times and "
          "service levels are agreed with each client and are not part of it."),
        Paragraph("2. Wrong payments", h2),
        p("2.1 " + LITERAL["s2"]),
        p("2.2 " + LITERAL["made"]),
        p("2.3 Every error is recorded by kind on one list, used alike by the release bench and by payment "
          "investigations:"),
        _grid(kinds, [14, 32, 118], cell, hdr),
        Spacer(1, 6),
        Paragraph("3. Rates", h2),
        p("3.1 " + LITERAL["s3"]),
        p("3.2 A figure for a coming year is stated on the desk's record over the three calendar years before it, with "
          "its clients, volumes and mix of work as recorded, under the roster plan and the bench plan filed for that "
          "year."),
        Paragraph("4. Watches", h2),
        p("4.1 Makers and approvers work watches of eight or ten hours. " + LITERAL["s4"] + " Clock-on and clock-off "
          "are taken at the hub's time and attendance terminals."),
        p("4.2 The roster plan and the bench plan for a year are filed by stint of the watch, desk by desk."),
        Paragraph("5. The second check", h2),
        p("5.1 " + LITERAL["s5"] + " " + LITERAL["s5r"]),
        p("5.2 A payment the second check stops is held back from the release, repaired on the bench's repair screen "
          "and released under a new reference. The repaired payment does not enter the batch ledger."),
        Paragraph("6. Reversals", h2),
        p("6.1 " + LITERAL["s6"]),
        p("6.2 Payment investigations books each reversal against the reference and the batch of the payment it "
          "reverses, with the kind of error it found."),
    ]
    O.build(os.path.join(out, FILES["qs4"]), s, title="QS-4 Payment Quality Standard", author=PEOPLE["quality"],
            subject="What the South hub counts as a wrong payment and how its rates are stated",
            footer="QS-4 issue 3 | Payment Quality",
            created=dt.datetime(2026, 11, 17, 11, 38, 0, tzinfo=GMT),
            modified=dt.datetime(2026, 11, 17, 11, 38, 0, tzinfo=GMT),
            header=ORG + " | QS-4 Payment Quality Standard", producer="LibreOffice 26.2")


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
        for j, w in enumerate(widths):
            ws.column_dimensions[chr(65 + j)].width = w
    return r0 + len(rows) + 2


STINT_HEAD = ["Stint 1 (hours 0 to 2)", "Stint 2 (hours 2 to 4)", "Stint 3 (hours 4 to 6)", "Stint 4 (hours 6 to 8)",
              "Stint 5 (hours 8 to 10)"]


def roster(out):
    wb = Workbook()
    ws = wb.active
    ws.title = "Roster 2027"
    ws["A1"] = "South hub maker roster 2027: keying by stint of a maker's watch"
    ws["A1"].font = TITLE
    ws["A2"] = ("Applies from 1 January 2027. Share of each desk's keying planned in each two-hour stint of a maker's "
                "watch, counted from clock-on, and the share of watches planned at ten hours.")
    ws["A2"].font = BODY
    rows = [[core.DESKS[d]] + [float(x) for x in core.W27K[d]] + [float(core.P10_27[d])] for d in range(core.ND)]
    r = _table(ws, 4, ["Desk"] + STINT_HEAD + ["Ten-hour watches"], rows, [20, 13, 13, 13, 13, 13, 13],
               [None] + ["0%"] * 6)
    ws.cell(row=r, column=1, value="Workforce Planning, South hub. Prepared by " + PEOPLE["workforce"] +
            ", 27 November 2026.").font = BODY
    ws.freeze_panes = "B5"
    wb.properties.title = "South hub maker roster 2027"
    wb.save(os.path.join(out, FILES["roster"]))


def bench(out):
    wb = Workbook()
    ws = wb.active
    ws.title = "Bench 2027"
    ws["A1"] = "South hub release bench 2027: release by stint of an approver's watch"
    ws["A1"].font = TITLE
    ws["A2"] = ("Applies from 1 January 2027. Share of each desk's payments planned for release in each two-hour "
                "stint of the releasing approver's watch, counted from clock-on.")
    ws["A2"].font = BODY
    rows = [[core.DESKS[d]] + [float(x) for x in core.W27R[d]] for d in range(core.ND)]
    r = _table(ws, 4, ["Desk"] + STINT_HEAD, rows, [20, 13, 13, 13, 13, 13], [None] + ["0%"] * 5)
    ws.cell(row=r, column=1, value="Release bench, South hub. Prepared by " + PEOPLE["bench"] +
            ", 1 December 2026.").font = BODY
    ws.freeze_panes = "B5"
    wb.properties.title = "South hub release bench 2027"
    wb.save(os.path.join(out, FILES["bench"]))


def _months():
    return [(y, m) for y in (2024, 2025, 2026) for m in range(1, 13)]


def _desk_month(W, P, weights):
    """Sum of a batch quantity by desk and month of the watch date."""
    md = P["md_date"][P["md_of"]]
    ym = np.array([(d.year - 2024) * 12 + d.month - 1 for d in md])
    out = np.zeros((core.ND, 36))
    np.add.at(out, (W["desk"], ym), weights)
    return out


def service(out, W, P):
    rng = np.random.default_rng(pack.SEED + 11)
    pay = _desk_month(W, P, W["n"].astype(float))
    wb = Workbook()
    ws = wb.active
    ws.title = "By desk and month"
    ws["A1"] = "Client Services: client contacts by desk and month, South hub"
    ws["A1"].font = TITLE
    ws["A2"] = ("Contacts logged in the client service system, by the desk the client's payments are keyed at. "
                "Status enquiries ask where a payment is; amendment requests ask to change a payment before its "
                "value date.")
    ws["A2"].font = BODY
    rows = []
    share = {0: (0.36, 0.30), 1: (0.42, 0.22), 2: (0.47, 0.18), 3: (0.30, 0.26), 4: (0.55, 0.12), 5: (0.40, 0.20)}
    for t, (y, m) in enumerate(_months()):
        for d in range(core.ND):
            base = pay[d, t] / 1000.0
            calls = int(rng.poisson(base * (1.9 + 0.1 * (m in (1, 12)))))
            mails = int(rng.poisson(base * 1.3))
            portal = int(rng.poisson(base * (0.4 + 0.25 * t / 35.0)))
            tot = calls + mails + portal
            st = int(rng.binomial(tot, share[d][0]))
            am = int(rng.binomial(tot - st, share[d][1]))
            rows.append(["%04d-%02d" % (y, m), core.DESKS[d], calls, mails, portal, st, am, tot - st - am])
    _table(ws, 4, ["Month", "Desk", "Calls", "Emails", "Portal messages", "Status enquiries", "Amendment requests",
                   "Other"], rows, [10, 18, 9, 9, 10, 11, 12, 9], [None, None] + ["#,##0"] * 6)
    ws.freeze_panes = "C5"
    ws.auto_filter.ref = "A4:H%d" % (4 + len(rows))
    wb.properties.title = "Client contacts by desk and month"
    wb.save(os.path.join(out, FILES["service"]))


def training_records(W, P):
    """Courses attended, each on a business day the person had no watch."""
    rng = np.random.default_rng(pack.SEED + 13)
    worked = {}
    for sid, d in zip(P["md_staff"], P["md_date"]):
        worked.setdefault(int(sid), set()).add(d)
    for sid, d in zip(P["aw_staff"], P["aw_date"]):
        worked.setdefault(int(sid), set()).add(d)
    approvers = {int(s) for v in P["ap_pool"].values() for s in v}
    courses = [("PAY-101", "SEPA scheme rules refresher", 3.5), ("FCC-210", "Sanctions screening", 3.5),
               ("FCC-114", "Fraud and social engineering awareness", 1.5),
               ("HSE-020", "Workstation and display screen set-up", 1.5), ("DPR-030", "Client data protection", 1.5),
               ("PAY-140", "Cross-border payment messages", 7.0), ("REL-200", "Release bench procedures", 7.0),
               ("HSE-041", "Fire warden", 3.5)]
    days = [d for a, b in pack.PERIODS for d in pack.business_days(a, b)]
    rows = []
    for sid in sorted(worked):
        free = [d for d in days if d not in worked[sid]]
        if not free:
            continue
        for y in (2024, 2025, 2026):
            fy = [d for d in free if d.year == y]
            k = int(rng.integers(2, 5))
            menu = [c for c in courses if c[0] != "REL-200" or sid in approvers]
            pick = rng.choice(len(menu), size=min(k, len(menu)), replace=False)
            when = sorted(rng.choice(len(fy), size=len(pick), replace=False))
            for j, w in zip(sorted(pick), when):
                code, title, hrs = menu[j]
                rows.append([fy[w].isoformat(), "S%05d" % sid, code, title, hrs, "Completed"])
    rows.sort()
    return rows


def headcount(out, W, P, train_rows):
    rng = np.random.default_rng(pack.SEED + 17)
    mk, ap = {}, {}
    for sid, d, dk in zip(P["md_staff"], P["md_date"], P["md_desk"]):
        mk.setdefault((int(dk), d.year, d.month), set()).add(int(sid))
    for sid, d, dk in zip(P["aw_staff"], P["aw_date"], P["aw_desk"]):
        ap.setdefault((int(dk), d.year, d.month), set()).add(int(sid))
    desk_of = {}
    for d_, ids in P["mk_pool"].items():
        for s in ids:
            desk_of[s] = d_
    for d_, ids in P["ap_pool"].items():
        for s in ids:
            desk_of[s] = d_
    tr = {}
    for date, sid, code, title, hrs, _ in train_rows:
        y, m = int(date[:4]), int(date[5:7])
        k = (desk_of[int(sid[1:])], y, m)
        tr[k] = tr.get(k, 0.0) + hrs / 7.0
    wb = Workbook()
    ws = wb.active
    ws.title = "Headcount"
    ws["A1"] = "South hub: makers and approvers rostered, by desk and month"
    ws["A1"].font = TITLE
    ws["A2"] = "Staff with at least one watch in the month, from time and attendance."
    ws["A2"].font = BODY
    rows = []
    for y, m in _months():
        for d in range(core.ND):
            rows.append(["%04d-%02d" % (y, m), core.DESKS[d], len(mk.get((d, y, m), ())), len(ap.get((d, y, m), ()))])
    _table(ws, 4, ["Month", "Desk", "Makers rostered", "Approvers rostered"], rows, [10, 18, 12, 12],
           [None, None, "0", "0"])
    ws.freeze_panes = "C5"
    ws2 = wb.create_sheet("Days away")
    ws2["A1"] = "South hub: days away from the desk, by desk and month"
    ws2["A1"].font = TITLE
    ws2["A2"] = ("Annual leave and sick days as recorded in the HR system; training days from the training register "
                 "(seven hours a day).")
    ws2["A2"].font = BODY
    rows = []
    for y, m in _months():
        for d in range(core.ND):
            staff = len(mk.get((d, y, m), ())) + len(ap.get((d, y, m), ()))
            al = int(rng.poisson(staff * (2.0 + 1.6 * (m in (7, 8)) + 1.2 * (m == 12) - 0.6 * (m in (1, 2, 11)))))
            sk = int(rng.poisson(staff * (0.55 + 0.35 * (m in (1, 2, 12)))))
            rows.append(["%04d-%02d" % (y, m), core.DESKS[d], al, sk, round(tr.get((d, y, m), 0.0), 1)])
    _table(ws2, 4, ["Month", "Desk", "Annual leave days", "Sick days", "Training days"], rows, [10, 18, 12, 10, 11],
           [None, None, "0", "0", "0.0"])
    ws2.freeze_panes = "C5"
    wb.properties.title = "Headcount and leave by desk and month"
    wb.save(os.path.join(out, FILES["headcount"]))


def outages(out, P):
    """Incidents on the systems around keying and release: the gateways, the client portal, telephony and the
    reporting warehouse in the working day, and planned work on the keying and release systems on Saturday nights."""
    rng = np.random.default_rng(pack.SEED + 19)
    systems = [("SEPA gateway", "SUP PAY TAX SDY", 0.22), ("SWIFT gateway", "XBR TRS", 0.22),
               ("Client portal", "all South", 0.2), ("Telephony", "all South", 0.14),
               ("Reporting warehouse", "all South", 0.12), ("Time and attendance terminals", "all South", 0.1)]
    days = [d for a, b in pack.PERIODS for d in pack.business_days(a, b)]
    sats = [d for d in (dt.date(2024, 1, 6) + dt.timedelta(days=7 * k) for k in range(157)) if d.year <= 2026]
    rows = []
    for _ in range(84):
        name, desks, _w = systems[int(rng.choice(len(systems), p=[s[2] for s in systems]))]
        d = days[int(rng.integers(len(days)))]
        start = dt.datetime.combine(d, dt.time(7, 0)) + dt.timedelta(minutes=int(rng.integers(0, 600)))
        dur = int(np.clip(np.round(rng.lognormal(3.4, 0.8)), 4, 360))
        sev = "P1" if dur > 120 else ("P2" if dur > 30 else "P3")
        if name == "Time and attendance terminals":
            note = "Clock-on and clock-off keyed by supervisors from the paper sheet"
        elif name in ("SEPA gateway", "SWIFT gateway"):
            note = "Released payments queued and sent on restore"
        else:
            note = "No payment impact"
        rows.append((start, name, desks, start + dt.timedelta(minutes=dur), sev, note, "Unplanned"))
    for _ in range(18):
        d = sats[int(rng.integers(len(sats)))]
        start = dt.datetime.combine(d, dt.time(3, 0)) + dt.timedelta(minutes=30 * int(rng.integers(0, 4)))
        name = ["Payment keying system", "Release workflow"][int(rng.integers(2))]
        rows.append((start, name, "all South", start + dt.timedelta(minutes=60 * int(rng.integers(1, 3))), "P4",
                     "Planned release of the application", "Planned"))
    rows.sort()
    out_rows = [["INC%06d" % (40211 + 37 * i), r[1], r[2], r[0].strftime("%Y-%m-%d %H:%M"),
                 r[3].strftime("%Y-%m-%d %H:%M"), r[4], r[6], r[5]] for i, r in enumerate(rows)]
    pack._write(os.path.join(out, FILES["outages"]), ["incident_id", "system", "desks_affected", "started_at",
                                                      "restored_at", "priority", "type", "note"], out_rows)


def write_all(out, W, P):
    qs4(out)
    roster(out)
    bench(out)
    service(out, W, P)
    tr = training_records(W, P)
    pack._write(os.path.join(out, FILES["training"]), ["delivered_on", "staff_id", "course_code", "course",
                                                       "duration_hours", "status"], tr)
    headcount(out, W, P, tr)
    outages(out, P)
