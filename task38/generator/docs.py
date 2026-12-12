#!/usr/bin/env python3
"""task38/generator/docs.py: Generate coralpay_risk_committee_minute_fy28.pdf under task38/target/
strictly via officepdf.build (Word -> LibreOffice Writer PDF export, clean container metadata).

Pins every WHAT definition (SF1 to SF12) in plain Australian corporate Risk Committee governance
prose with zero method hints, zero snake_case data column names, and zero em dashes.
"""
import os
import sys

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402

if WD.WRITERS_DIR not in sys.path:
    sys.path.insert(0, WD.WRITERS_DIR)
import officepdf  # noqa: E402


def _styles():
    navy = colors.HexColor("#0F2942")
    teal = colors.HexColor("#0D7377")
    slate = colors.HexColor("#475569")
    return {
        "org": ParagraphStyle("ORG", fontName="Helvetica-Bold", fontSize=9.2, textColor=teal, spaceBefore=0, spaceAfter=2),
        "title": ParagraphStyle("T", fontName="Helvetica-Bold", fontSize=13.5, textColor=navy, spaceBefore=0, spaceAfter=4),
        "meta": ParagraphStyle("M", fontName="Helvetica", fontSize=8.4, textColor=slate, spaceBefore=0, spaceAfter=8),
        "h1": ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=10.6, textColor=navy, spaceBefore=10, spaceAfter=4),
        "body": ParagraphStyle("B", fontName="Helvetica", fontSize=9.2, textColor=colors.black, spaceBefore=0, spaceAfter=5),
        "tbl_hdr": ParagraphStyle("TH", fontName="Helvetica-Bold", fontSize=8.3, textColor=navy, spaceBefore=0, spaceAfter=0),
        "tbl_txt": ParagraphStyle("TT", fontName="Helvetica", fontSize=8.2, textColor=colors.black, spaceBefore=0, spaceAfter=0),
        "sign": ParagraphStyle("SG", fontName="Helvetica-Oblique", fontSize=8.6, textColor=slate, spaceBefore=8, spaceAfter=2),
    }


def write_minute_pdf(out_dir=WD.TARGET_DIR):
    st = _styles()
    cro_name, cro_title = WD.PERSONAS["cro"]
    chair_name, chair_title = WD.PERSONAS["chair"]
    ops_name, ops_title = WD.PERSONAS["ops"]
    trs_name, trs_title = WD.PERSONAS["treasury"]

    opt_rows = [
        [
            Paragraph("Disruption Order", st["tbl_hdr"]),
            Paragraph("Candidate Option", st["tbl_hdr"]),
            Paragraph("Est. Annual Alerts", st["tbl_hdr"]),
            Paragraph("Operational Control Summary", st["tbl_hdr"]),
        ],
        [
            Paragraph("1 (Least friction)", st["tbl_txt"]),
            Paragraph("Keep Current", st["tbl_txt"]),
            Paragraph("18,400", st["tbl_txt"]),
            Paragraph("Baseline FY2026/27 velocity caps, historical training pools, QR Merchant breaker only.", st["tbl_txt"]),
        ],
        [
            Paragraph("2", st["tbl_txt"]),
            Paragraph("Rule A", st["tbl_txt"]),
            Paragraph("24,800", st["tbl_txt"]),
            Paragraph("Tighter PayID P2P and QR Merchant caps, customer app crowd-report pool, PayID P2P and Gig Payout breakers.", st["tbl_txt"]),
        ],
        [
            Paragraph("3", st["tbl_txt"]),
            Paragraph("Rule B", st["tbl_txt"]),
            Paragraph("33,500", st["tbl_txt"]),
            Paragraph("Tighter Outbound Remittance and Gig Payout caps, Forensic Desk plus Partner Bank pool, Outbound Remittance and Gig Payout breakers.", st["tbl_txt"]),
        ],
        [
            Paragraph("4 (Most friction)", st["tbl_txt"]),
            Paragraph("Rule C", st["tbl_txt"]),
            Paragraph("46,200", st["tbl_txt"]),
            Paragraph("High-friction caps on all four rails, expanded Forensic Desk and Partner Bank pool, breakers on all four rails.", st["tbl_txt"]),
        ],
    ]
    opt_table = Table(opt_rows, colWidths=[72, 74, 72, 268])

    story = [
        Paragraph("CORALPAY INSTANT CLEARING PTY LTD (ABN 49 618 402 917)", st["org"]),
        Paragraph("Board Risk Committee Minute CP-RC-FY28-04: FY2027/28 NPP Real-Time AML Monitoring Rule Mandate", st["title"]),
        Paragraph(
            f"Meeting Date: 30 June 2027 | Location: Sydney (with Melbourne office video link) | "
            f"Chair: {chair_name} ({chair_title}) | Minute Author: {cro_name} ({cro_title}) | "
            f"In Attendance: {ops_name} ({ops_title}), {trs_name} ({trs_title})",
            st["meta"],
        ),
        Spacer(1, 3),
        Paragraph("1. Purpose, Evaluation Window, Scope, and Record Conventions", st["h1"]),
        Paragraph(
            "1.1 Mandate. Ahead of the FY2027/28 Australian financial year, the Board Risk Committee records the binding "
            "evaluation terms for CoralPay's New Payments Platform (NPP) real-time anti-money-laundering (AML) and "
            "financial-crime monitoring configuration. The assessment covers projected annual unmitigated illicit "
            "outflows across CoralPay's four domestic and cross-border digital-wallet product rails: PayID P2P, "
            "QR Merchant, Outbound Remittance, and Gig Payout.",
            st["body"],
        ),
        Paragraph(
            "1.2 As-Of Date and Evaluation Window. All forward projections cover the FY2027/28 financial year "
            "(1 July 2027 to 30 June 2028) prepared as of 30 June 2027 using closed historical operational records "
            "spanning FY2024/25 through FY2026/27 (1 July 2024 to 30 June 2027). All monetary figures are denominated "
            "in Australian dollars (AUD millions per financial year unless stated otherwise).",
            st["body"],
        ),
        Paragraph(
            "1.3 Commercial Perimeter and Exclusions. The safeguarding total measures strictly unmitigated customer "
            "illicit outflows leaving CoralPay across the four NPP wallet rails under the three independent exposure "
            "layers defined in Section 3. General corporate overhead, operations-centre staff badge-in attendance "
            "records for Sydney and Melbourne offices, and wholesale NPP scheme interchange fee rebates and liquidity "
            "sweeps fall outside the illicit outflow perimeter and are excluded from all safeguarding totals.",
            st["body"],
        ),
        Paragraph(
            "1.4 Operational Archive Conventions. Closed FY2024/25 to FY2026/27 exports originate from production "
            "Australian clearing and compliance systems. Timestamps across compliance exports appear in either "
            "Australian DD/MM/YYYY or ISO-8601 YYYY-MM-DD formats recorded in UTC, while weekly clearing schedules "
            "and hour-of-week indices follow Australian Eastern Standard Time (AEST, fixed UTC+10, Monday hour 0 "
            "through Sunday hour 167). Occasional batch retransmissions appear in raw system extracts; each operational "
            "event is counted once per unique record identifier.",
            st["body"],
        ),
        Paragraph("2. Safeguarding Ceiling and Candidate Configuration Order", st["h1"]),
        Paragraph(
            "2.1 Safeguarding Test and Additive Identity. For each candidate monitoring configuration, total projected "
            "FY2027/28 annual unmitigated illicit outflows (AUD millions) equal the exact sum of the three disjoint "
            "annual exposure layers defined in Section 3: Layer 1 (persistent mule-wallet outflows), Layer 2 "
            "(real-time scam and account-takeover detector leakage), and Layer 3 (multi-hop instant-rail cascade "
            "outflows), computed from unrounded layer figures prior to rounding for presentation. The Board Risk "
            "Committee establishes a binding FY2027/28 safeguarding ceiling of AUD 50.00 million. A candidate option "
            "qualifies only if its total projected FY2027/28 unmitigated illicit outflows fall strictly below "
            "AUD 50.00 million. CoralPay adopts the least-disruptive qualifying candidate option; if no candidate "
            "option falls strictly below AUD 50.00 million, CoralPay initiates an emergency platform throttle.",
            st["body"],
        ),
        KeepTogether([
            Paragraph(
                "2.2 Operational Disruption Ordering. Customer false-positive friction and investigator workload increase "
                "monotonically across the four candidate configurations filed in the FY2027/28 NPP rule catalogue. "
                "The binding disruption order (strictly 1 through 4, resolving any tie on projected outflow in favour "
                "of the lower disruption order) is recorded below:",
                st["body"],
            ),
            opt_table,
        ]),
        Paragraph("3. Independent Annual Exposure Layer Definitions", st["h1"]),
        Paragraph(
            "3.1 Layer 1: Persistent Mule-Wallet Illicit Outflows. Layer 1 measures projected FY2027/28 annual "
            "unmitigated illicit outflows from persistent mule wallets across the four NPP rails. The historical "
            "panel perimeter covers strictly the active FY2024/25 to FY2026/27 monitored wallet cohort; accounts "
            "closed prior to 1 July 2024 fall outside the active panel. For each rail, unmitigated FY2027/28 "
            "baseline exposure equals projected FY2027/28 active monitored wallets (per the approved FY2027/28 "
            "operating volume forecast) multiplied by the continuous active time-in-state prevalence of mule status "
            "across the monitored panel and the mean verified annualised illicit outflow per active mule wallet-year. "
            "Each candidate configuration's rail velocity cap reduces that rail's persistent mule outflow by the "
            "cap reduction fraction filed in the FY2027/28 rule catalogue, leaving the unmitigated residual summed "
            "across all four rails.",
            st["body"],
        ),
        Paragraph(
            "3.2 Layer 2: Real-Time Scam and Account-Takeover Detector Leakage. Layer 2 measures projected FY2027/28 "
            "annual unmitigated scam and account-takeover outflows missed by CoralPay's real-time detection engine "
            "after updating on a candidate configuration's proposed labelled training pool. Approved FY2027/28 gross "
            "pre-detector scam and account-takeover exposure is AUD 60.0 million per the Treasury operating forecast. "
            "Unmitigated Layer 2 leakage equals AUD 60.0 million multiplied by the candidate configuration's "
            "projected post-update detector miss rate. Historical FY2024/25 to FY2026/27 detector refresh cycles "
            "document realized miss rates across the three legacy production feeds, while independent dual-reviewer "
            "alert disposition audit records cover all five feeds (including the two newly proposed FY2027/28 feeds: "
            "the Customer App Crowd-Report Feed and the Dedicated Forensic Investigation Desk) without a separate "
            "retrospective verified outcome key.",
            st["body"],
        ),
        Paragraph(
            "3.3 Layer 3: Multi-Hop Instant-Rail Cascade Outflows. Layer 3 measures projected FY2027/28 annual "
            "unmitigated net external illicit outflows from rapid multi-hop NPP layering cascades. Closed FY2024/25 "
            "to FY2026/27 incident logs and minute-level rail settlement telemetry record 240 historical multi-hop "
            "cascades alongside clean background rail settlement baselines. Annualised FY2024/25 to FY2026/27 net "
            "external cascade outflows attributed to each cascade's true starting entry rail are scaled to FY2027/28 "
            "using the approved rail volume growth multipliers in the FY2027/28 operating forecast. Under operational "
            "testing certified by NPP Clearing Operations and filed in the rule catalogue, a candidate option's "
            "real-time circuit breaker prevents 80% (0.80) of net external outflow for cascades starting on a rail "
            "equipped with a circuit breaker, and prevents 15% (0.15) of net external outflow when circuit breakers "
            "cover only non-starting transit or cash-out rails.",
            st["body"],
        ),
        Paragraph("4. Estimation Standard and Committee Deliverables", st["h1"]),
        Paragraph(
            "4.1 Accuracy Standard. Because continuous wallet state between compliance touchpoints, FY2027/28 "
            "out-of-sample detector performance for newly proposed label feeds, and starting-rail tags on multi-hop "
            "cascades are not directly tabulated as retrospective verified columns in historical exports, all three "
            "exposure layers are estimated to the highest accuracy that CoralPay's closed FY2024/25 to FY2026/27 "
            "operational archives honestly support and checked against observable historical archive diagnostics "
            "prior to committee sign-off.",
            st["body"],
        ),
        Paragraph(
            "4.2 Compliance Outputs. The FY2027/28 rule assessment delivers two outputs for Compliance Operations and "
            "the Board Risk Committee: a structured CSV option table carrying each candidate option's projected "
            "FY2027/28 Layer 1, Layer 2, Layer 3, and total outflows against the AUD 50.00 million ceiling alongside "
            "its qualifying status, and a concise slide deck opening with the adopted configuration, comparing all "
            "candidate options, and documenting the path from historical archives to each projected figure.",
            st["body"],
        ),
        Paragraph(
            f"Signed and entered into the Board Risk Committee Register on 30 June 2027: "
            f"{chair_name} ({chair_title}) and {cro_name} ({cro_title}).",
            st["sign"],
        ),
    ]

    c_dt, m_dt = WD.TARGET_STAMPS[WD.FILES["minute_pdf"]]
    out_path = os.path.join(out_dir, WD.FILES["minute_pdf"])
    officepdf.build(
        path=out_path,
        story=story,
        title="CoralPay Board Risk Committee Minute CP-RC-FY28-04",
        author=cro_name,
        subject="FY2027/28 NPP Real-Time AML Monitoring Rule Evaluation Mandate",
        footer=f"CoralPay Instant Clearing Pty Ltd | {WD.MINUTE_REF} | 30 June 2027",
        created=c_dt,
        modified=m_dt,
        header=f"{WD.ORG} | Board Risk Committee Minute {WD.MINUTE_REF}",
        page_of=True,
    )
    return out_path


def build_docs(out_dir=WD.TARGET_DIR):
    os.makedirs(out_dir, exist_ok=True)
    return [write_minute_pdf(out_dir)]


if __name__ == "__main__":
    p = build_docs()
    print("Built PDF:", p)
