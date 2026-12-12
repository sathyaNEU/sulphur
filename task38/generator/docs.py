#!/usr/bin/env python3
"""docs.py: Generates the two office containers under target/:
  1. limmat_board_risk_mandate_2028.pdf  (LibreOffice Writer via officepdf.build, strictly WHAT-only)
  2. limmat_commercial_outlook_2028.xlsx (openpyxl workbook, normalized by postprocess in build.py)
"""
import os
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(
    os.path.dirname(os.path.dirname(HERE)),
    ".claude",
    "skills",
    "reduce-house-fixes",
    "scripts",
    "writers",
)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import core as C  # noqa: E402
import officepdf as O  # noqa: E402
import world as WD  # noqa: E402

# Verbatim WHAT clauses held here so checks.py and verify.py can confirm PDF round-trip extraction
MANDATE_CLAUSES = {
    "window": (
        "The assessment as-of date is 31 December 2027, drawing on closed operational records spanning "
        "1 January 2025 through 31 December 2027 to evaluate calendar year 2028 (1 January 2028 through "
        "31 December 2028)."
    ),
    "perimeter": (
        "Evaluated scope covers active commercial merchant-acquiring and instant-payment clearing fraud "
        "exposures during calendar years 2025 through 2027. Accounts closed prior to 1 January 2025, "
        "cancelled or sandbox test entries, and non-fraud corporate real-estate or commercial "
        "fee-accounting schedules fall outside fraud-loss scope."
    ),
    "dedup": (
        "Where automated gateway retries or batch billing retransmissions produce repeated records carrying "
        "an identical primary identifier, each unique alert, review case, merchant-month, or registry record "
        "counts once."
    ),
    "objective": (
        "All ten filed 2028 candidate configurations (Suite A through Suite J) operate within the same "
        "Board-approved CHF 8.5 million annual operating envelope. Each candidate configuration is scored "
        "by the additive sum of projected calendar year 2028 prevented illicit losses in CHF millions across "
        "three disjoint channels: Card-Not-Present Card-Testing Fraud Prevention, Instant-Wire Recall "
        "Recovery, and Merchant Bust-Out Fraud Prevention."
    ),
    "ranking": (
        "Limmat Merchant Clearing AG adopts the single configuration delivering the highest unrounded "
        "combined 2028 prevented illicit losses across the three channels. Reported figures are displayed "
        "to two decimal places in CHF millions; if two configurations were tied to four decimal places, "
        "preference goes to the configuration with the smaller aggregate card-not-present challenge lift."
    ),
    "cnp_what": (
        "Channel 1 measures projected 2028 prevented card-not-present card-testing fraud losses across "
        "Limmat's twelve Swiss acquiring vertical-tiers under the 2028 commercial volume outlook and "
        "2028 Swiss acquiring market conditions. Effective 1 January 2028, Limmat replaces legacy "
        "dispersed 2025-2027 merchant-level gateway settings with a single uniform 3DS2 challenge rate "
        "applied identically across all merchants within each vertical-tier. Channel 1 evaluates each "
        "candidate configuration's uniform 2028 tier target (cnp_target_3ds2_challenge_rate_pct) "
        "relative to the standardized year-end 2027 tier-level gateway baseline "
        "(dec_2027_deployed_3ds2_pct) filed in the 2028 commercial outlook and suite catalogue, with "
        "cnp_challenge_increment_pp defined solely as target minus baseline under the uniform tier "
        "policy and not as an additive shift on legacy dispersed merchant settings."
    ),
    "wire_what": (
        "Channel 2 measures projected annual 2028 Swiss francs recovered on confirmed fraudulent SIC and "
        "SEPA Instant wires flagged by each configuration's module score cutoffs, annualized across the "
        "full three-year 2025 through 2027 alert run-rate (three-year total divided by three), consistent "
        "with flat projected 2028 instant-wire alert volume. Under Fraud Operations Desk Standard Operating "
        "Procedure, analysts pick up flagged alerts strictly in arrival-time order and complete any review "
        "already in progress prior to shift handover under the published 2028 hourly staffing roster."
    ),
    "bustout_what": (
        "Channel 3 measures projected 2028 prevented merchant bust-out fraud losses across Limmat's four "
        "commercial portfolio segments, applying each configuration's filed segment control effectiveness "
        "to projected 2028 baseline bust-out exposure under the 2028 commercial expansion outlook."
    ),
    "validation_what": (
        "Any projection specification adopted for calendar year 2028 is expected to remain consistent with "
        "observable historical dynamics across the closed 2025 through 2027 operational archives rather than "
        "rely solely on summary in-sample fit."
    ),
    "deliverables": (
        "Fraud Engineering requires a CSV ranking all ten candidate configurations from highest to lowest "
        "combined projected 2028 prevented illicit losses with each channel's breakdown, supported by an "
        "Excel workbook opening directly on the recommended configuration and ten-suite comparison."
    ),
}


def _pdf_styles():
    ss = getSampleStyleSheet()
    kicker = ParagraphStyle(
        "kicker",
        parent=ss["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.5,
        leading=11.0,
        textColor=colors.HexColor("#1B365D"),
        spaceAfter=2,
    )
    title = ParagraphStyle(
        "title",
        parent=ss["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=13.5,
        leading=16.5,
        textColor=colors.HexColor("#111827"),
        spaceAfter=4,
    )
    meta = ParagraphStyle(
        "meta",
        parent=ss["Normal"],
        fontName="Helvetica",
        fontSize=8.6,
        leading=11.6,
        textColor=colors.HexColor("#4B5563"),
        spaceAfter=6,
    )
    h2 = ParagraphStyle(
        "h2",
        parent=ss["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=10.2,
        leading=13.0,
        textColor=colors.HexColor("#1B365D"),
        spaceBefore=8,
        spaceAfter=3,
        keepWithNext=1,
    )
    body = ParagraphStyle(
        "body",
        parent=ss["Normal"],
        fontName="Helvetica",
        fontSize=9.1,
        leading=12.4,
        textColor=colors.HexColor("#1F2937"),
        spaceAfter=4.5,
    )
    cell = ParagraphStyle("cell", fontName="Helvetica", fontSize=8.2, leading=10.2)
    hdr = ParagraphStyle("hdr", fontName="Helvetica-Bold", fontSize=8.2, leading=10.2, textColor=colors.HexColor("#1B365D"))
    return kicker, title, meta, h2, body, cell, hdr


def _pdf_table(rows, col_widths_mm, cell, hdr):
    styled = [[Paragraph(str(v), hdr if r_i == 0 else cell) for v in row] for r_i, row in enumerate(rows)]
    t = Table(styled, colWidths=[w * 2.8346 for w in col_widths_mm], repeatRows=1)
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD5E1")),
    ]))
    return t


def write_mandate_pdf(out_dir):
    """Build target/limmat_board_risk_mandate_2028.pdf via LibreOffice Writer (officepdf.build)."""
    kicker, title, meta, h2, body, cell, hdr = _pdf_styles()
    p = lambda txt: Paragraph(txt, body)

    created, modified = WD.PDF_STAMPS[WD.FILES["mandate"]]
    story = [
        Paragraph("LIMMAT MERCHANT CLEARING AG  |  BOARD RISK COMMITTEE", kicker),
        Paragraph("2028 Fraud-Control Suite Selection Mandate (LMC-BRM-2028-03)", title),
        Paragraph(
            f"Issued: 20 December 2027  |  Zurich and Basel, Switzerland  |  Chair: {WD.PEOPLE['chair']}  |  "
            f"Chief Risk Officer: {WD.PEOPLE['cro']}",
            meta,
        ),
        Spacer(1, 3),
        Paragraph("1. Governance Scope, Evaluation Horizon, and Record Perimeter", h2),
        p(
            "1.1 Purpose. Limmat Merchant Clearing AG operates licensed Swiss commercial merchant acquiring "
            "and real-time instant-payment clearing across SIC and SEPA Instant rails. Ahead of the 2028 "
            "operating cycle, Fraud Engineering filed ten candidate fraud-control configurations covering "
            "card-not-present authentication, instant-wire recall operations, and commercial merchant bust-out "
            "controls. This mandate establishes the binding business definitions, evaluation perimeter, and "
            "ranking criterion for selecting one configuration for 2028 deployment."
        ),
        p("1.2 Window and Reporting Basis. " + MANDATE_CLAUSES["window"] + " All monetary loss and prevention projections are stated in millions of Swiss francs (CHF M) on an annual 2028 basis."),
        p("1.3 Operational Scope and Exclusions. " + MANDATE_CLAUSES["perimeter"]),
        p("1.4 Primary Identifier Uniqueness. " + MANDATE_CLAUSES["dedup"]),
        Paragraph("2. Decision Objective, Operating Envelope, and Ranking Rule", h2),
        p("2.1 Budget Parity and Additive Yield. " + MANDATE_CLAUSES["objective"]),
        p("2.2 Selection Criterion and Tie-Break. " + MANDATE_CLAUSES["ranking"]),
        Paragraph("3. Channel Scope Definitions", h2),
        p("3.1 Channel 1: Card-Not-Present Card-Testing Fraud Prevention. " + MANDATE_CLAUSES["cnp_what"]),
        p("3.2 Channel 2: Instant-Wire Recall Recovery. " + MANDATE_CLAUSES["wire_what"]),
        p("3.3 Channel 3: Merchant Bust-Out Fraud Prevention. " + MANDATE_CLAUSES["bustout_what"]),
        Paragraph("4. Archive Consistency and Required Deliverables", h2),
        p("4.1 Empirical Archive Consistency. " + MANDATE_CLAUSES["validation_what"]),
        p("4.2 Deliverables for Fraud Engineering and Board Sign-Off. " + MANDATE_CLAUSES["deliverables"]),
    ]

    # Alphabetical register of filed candidate suites (strictly neutral, zero ranking or performance figures)
    suite_rows = [["Configuration", "Operating Envelope", "2028 Filing Status", "Governance Scope"]]
    for m in C.SUITES:
        suite_rows.append([m, "CHF 8.5 M", "Filed for 2028 review", "All three fraud channels"])
    story.append(Spacer(1, 3))
    story.append(KeepTogether([
        Paragraph("5. Filed 2028 Candidate Configurations (Alphabetical Register)", h2),
        _pdf_table(suite_rows, [28, 30, 44, 68], cell, hdr),
    ]))

    # Sign-off block using only the approved Swiss personas
    sig_rows = [
        ["Governance Role", "Signatory", "Location", "Sign-Off Date"],
        ["Chair, Board Risk Committee", WD.PEOPLE["chair"], "Zurich", "20 December 2027"],
        ["Chief Risk Officer", WD.PEOPLE["cro"], "Zurich", "20 December 2027"],
        ["Head of Commercial Planning", WD.PEOPLE["planning"], "Zurich", "18 December 2027"],
        ["Director of Fraud Operations", WD.PEOPLE["fraud_ops"], "Basel", "18 December 2027"],
        ["Principal Quantitative Risk Reviewer", WD.PEOPLE["analyst"], "Zurich", "19 December 2027"],
    ]
    story.append(KeepTogether([
        Paragraph("6. Committee Sign-Off", h2),
        _pdf_table(sig_rows, [56, 44, 30, 40], cell, hdr),
    ]))

    out_path = os.path.join(out_dir, WD.FILES["mandate"])
    O.build(
        path=out_path,
        story=story,
        title="Limmat Merchant Clearing AG 2028 Fraud-Control Suite Mandate (LMC-BRM-2028-03)",
        author=WD.PEOPLE["chair"],
        subject="Board Risk Committee Mandate LMC-BRM-2028-03",
        footer="Limmat Merchant Clearing AG  |  Mandate LMC-BRM-2028-03  |  20 December 2027",
        created=created,
        modified=modified,
        header="Limmat Merchant Clearing AG  |  Board Risk Committee",
        page_of=True,
    )
    return out_path


def _style_table_sheet(ws, header, rows, fmts, widths, total_row=None):
    hdr_font = Font(name="Calibri", bold=True, size=10, color="FFFFFF")
    hdr_fill = PatternFill("solid", fgColor="1B365D")
    tot_font = Font(name="Calibri", bold=True, size=10, color="111827")
    tot_fill = PatternFill("solid", fgColor="E8EEF5")
    body_font = Font(name="Calibri", size=10, color="1F2937")
    thin = Side(style="thin", color="CBD5E1")
    border_body = Border(bottom=thin)
    border_tot = Border(top=Side(style="medium", color="1B365D"), bottom=Side(style="double", color="1B365D"))

    r0 = 4
    for j, h in enumerate(header, 1):
        cell = ws.cell(row=r0, column=j, value=h)
        cell.font = hdr_font
        cell.fill = hdr_fill
        cell.alignment = Alignment(horizontal="center" if j > 2 else "left", vertical="center", wrap_text=True)
    ws.row_dimensions[r0].height = 26

    for idx, rvals in enumerate(rows, r0 + 1):
        for j, v in enumerate(rvals, 1):
            cell = ws.cell(row=idx, column=j, value=v)
            cell.font = body_font
            cell.border = border_body
            if fmts[j - 1]:
                cell.number_format = fmts[j - 1]
                cell.alignment = Alignment(horizontal="right", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)

    if total_row is not None:
        tr = r0 + len(rows) + 1
        for j, v in enumerate(total_row, 1):
            cell = ws.cell(row=tr, column=j, value=v)
            cell.font = tot_font
            cell.fill = tot_fill
            cell.border = border_tot
            if fmts[j - 1]:
                cell.number_format = fmts[j - 1]
                cell.alignment = Alignment(horizontal="right", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center")

    for j, w in enumerate(widths, 1):
        col_ltr = ws.cell(row=r0, column=j).column_letter
        ws.column_dimensions[col_ltr].width = w
    ws.freeze_panes = "B5"


def write_outlook_xlsx(out_dir, w):
    """Build target/limmat_commercial_outlook_2028.xlsx (clean 3-sheet 2028 commercial forecast)."""
    s3 = w["s3_exact"]
    wb = Workbook()
    title_font = Font(name="Calibri", bold=True, size=13, color="1B365D")
    sub_font = Font(name="Calibri", italic=True, size=9.5, color="4B5563")

    # Sheet 1: CNP_Volume_2028
    ws1 = wb.active
    ws1.title = "CNP_Volume_2028"
    ws1["A1"] = "Limmat Merchant Clearing AG: 2028 Card-Not-Present Acquiring Volume Outlook"
    ws1["A1"].font = title_font
    ws1["A2"] = (
        "Commercial Planning forecast approved 29 December 2027 (Mandate LMC-BRM-2028-03): effective "
        "1 January 2028, Limmat replaces legacy dispersed 2025-2027 merchant-level gateway settings "
        "with a single uniform 3DS2 challenge rate per vertical-tier, evaluating each suite's uniform "
        "2028 tier target (cnp_target_3ds2_challenge_rate_pct) relative to the standardized "
        "dec_2027_deployed_3ds2_pct baseline filed here and in the suite catalogue (with "
        "cnp_challenge_increment_pp equal to target minus baseline, not an additive shift on legacy "
        "dispersed merchant settings)."
    )
    ws1["A2"].font = sub_font

    cnp_rows = []
    for i, vert in enumerate(C.VERTICALS):
        cnp_rows.append([
            vert,
            WD.VERTICAL_DISPLAY[vert],
            round(float(C.S1_VOL_2028[i]), 2),
            round(float(C.X_BASE_2027[i]), 2),
            round(float(C.R_2028[i]), 2),
        ])
    cnp_tot = [
        "TOTAL",
        "All 12 Swiss CNP Vertical-Tiers",
        "=SUM(C5:C16)",
        "=SUMPRODUCT(C5:C16,D5:D16)/SUM(C5:C16)",
        "=SUMPRODUCT(C5:C16,E5:E16)/SUM(C5:C16)",
    ]
    _style_table_sheet(
        ws1,
        [
            "vertical_tier",
            "vertical_display",
            "projected_2028_cnp_volume_chf_m",
            "dec_2027_deployed_3ds2_pct",
            "scheme_2028_market_3ds2_pct",
        ],
        cnp_rows,
        [None, None, "#,##0.00", "0.00", "0.00"],
        [28, 34, 24, 22, 22],
        total_row=cnp_tot,
    )

    # Sheet 2: BustOut_Outlook_2028
    ws2 = wb.create_sheet("BustOut_Outlook_2028")
    ws2["A1"] = "Limmat Merchant Clearing AG: 2028 Commercial Merchant Book Expansion Plan"
    ws2["A1"].font = title_font
    ws2["A2"] = (
        "Projected calendar year 2028 annual active merchant-months, gross new merchant onboardings, "
        "scheduled account closures, and cleared commercial volume by portfolio segment (reflecting "
        "2028 API self-onboarding rollout in digital segments and multi-year lock-in contracts in mature segments)."
    )
    ws2["A2"].font = sub_font

    bo_rows = []
    for s_idx, seg in enumerate(C.PORT_SEGMENTS):
        bo_rows.append([
            seg,
            WD.SEGMENT_DISPLAY[seg],
            round(float(s3["stock_2028"][s_idx]), 1),
            int(round(float(s3["open_2028"][s_idx]))),
            int(round(float(s3["close_2028"][s_idx]))),
            round(float(s3["vol_2028_chf_m"][s_idx]) * 1e6, 2),
        ])
    bo_tot = [
        "TOTAL",
        "All 4 Commercial Segments",
        "=SUM(C5:C8)",
        "=SUM(D5:D8)",
        "=SUM(E5:E8)",
        "=SUM(F5:F8)",
    ]
    _style_table_sheet(
        ws2,
        [
            "segment",
            "segment_display",
            "active_merchant_months",
            "projected_openings",
            "projected_closures",
            "projected_volume_chf",
        ],
        bo_rows,
        [None, None, "#,##0.0", "#,##0", "#,##0", "#,##0.00"],
        [24, 28, 22, 18, 18, 22],
        total_row=bo_tot,
    )

    # Sheet 3: Wire_Corridor_Notes
    ws3 = wb.create_sheet("Wire_Corridor_Notes")
    ws3["A1"] = "Limmat Merchant Clearing AG: 2028 Instant-Wire Corridor Planning Assumptions"
    ws3["A1"].font = title_font
    ws3["A2"] = (
        "Instant-payment corridor volume run-rate guidance for calendar year 2028: overall alert traffic "
        "is planned flat against the 2025 through 2027 annual average run-rate across all four rails, "
        "with unchanged Fraud Operations Desk shift coverage."
    )
    ws3["A2"].font = sub_font

    wc_rows = []
    for cor in C.CORRIDORS:
        cm = WD.CORRIDOR_META[cor]
        wc_rows.append([
            cor,
            cm["display"],
            cm["rail"],
            0.0,
            cm["typical_ticket_chf"],
            cm["notes"],
        ])
    _style_table_sheet(
        ws3,
        [
            "corridor",
            "corridor_display",
            "settlement_rail",
            "projected_2028_traffic_growth_pct",
            "typical_fraud_wire_chf",
            "operating_profile",
        ],
        wc_rows,
        [None, None, None, "0.0%", "#,##0", None],
        [22, 30, 22, 22, 20, 56],
        total_row=None,
    )

    out_path = os.path.join(out_dir, WD.FILES["outlook"])
    wb.save(out_path)
    return out_path


def write_all(out_dir, w=None):
    if w is None:
        w = WD.build_world(C.PRIMARY_SEED)
    p1 = write_mandate_pdf(out_dir)
    p2 = write_outlook_xlsx(out_dir, w)
    return [p1, p2]


if __name__ == "__main__":
    tgt = os.path.join(os.path.dirname(HERE), "target")
    os.makedirs(tgt, exist_ok=True)
    print(write_all(tgt))
