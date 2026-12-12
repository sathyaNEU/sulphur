#!/usr/bin/env python3
"""
task22/generator/docs.py
========================
Builds Rete Elettrica Padana S.p.A.'s governing circular (rete_padana_2028_reliability_circular.pdf)
through the house LibreOffice Writer PDF writer (.claude/skills/reduce-house-fixes/scripts/writers/officepdf.py).

Strictly WHAT-only: pins horizons, population, additive identity, tier thresholds, discrete-tick
FLISR freshness rule, neutral desk/2G-AMI operational workflow, archive conformance exclusions,
out-of-time 2026 accuracy criterion, and deliverable formats. Zero method names, zero column lists,
zero distractor mentions, zero announcements, zero em dashes.
"""
import os
import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_JUSTIFY
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
WRITERS = os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import officepdf  # noqa: E402
import world as W  # noqa: E402


def _styles():
    navy = colors.HexColor("#1B365D")
    slate = colors.HexColor("#4A5568")
    dark = colors.HexColor("#1A202C")
    return {
        "kicker": ParagraphStyle("kicker", fontName="Helvetica-Bold", fontSize=8.5, textColor=slate, spaceBefore=0, spaceAfter=2),
        "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=14.5, textColor=navy, spaceBefore=2, spaceAfter=4),
        "subtitle": ParagraphStyle("subtitle", fontName="Helvetica", fontSize=9.5, textColor=slate, spaceBefore=0, spaceAfter=8),
        "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=11.0, textColor=navy, spaceBefore=10, spaceAfter=4),
        "body": ParagraphStyle("body", fontName="Helvetica", fontSize=9.3, textColor=dark, spaceBefore=0, spaceAfter=5, alignment=TA_JUSTIFY),
        "bullet": ParagraphStyle("bullet", fontName="Helvetica", fontSize=9.2, textColor=dark, spaceBefore=0, spaceAfter=3.5, alignment=TA_LEFT),
        "tbl_hdr": ParagraphStyle("tbl_hdr", fontName="Helvetica-Bold", fontSize=8.3, textColor=navy, spaceBefore=0, spaceAfter=0),
        "tbl_cell": ParagraphStyle("tbl_cell", fontName="Helvetica", fontSize=8.2, textColor=dark, spaceBefore=0, spaceAfter=0),
        "meta": ParagraphStyle("meta", fontName="Helvetica", fontSize=8.3, textColor=slate, spaceBefore=0, spaceAfter=2),
    }


def write_circular(target_dir):
    st = _styles()
    story = []

    # Institutional circular header block
    story.append(Paragraph("RETE ELETTRICA PADANA S.P.A.  |  DIREZIONE PIANIFICAZIONE AFFIDABILITA RETE MT", st["kicker"]))
    story.append(Paragraph("2028 ARERA TIQE Standby Restoration Readiness Circular", st["title"]))
    story.append(Paragraph("Circular Ref. REP-TIQE-2028-04  |  Issued 8 March 2027  |  Effective as of 15 March 2027", st["subtitle"]))

    meta_rows = [
        [Paragraph("<b>Issuing Office</b>", st["tbl_hdr"]),
         Paragraph("Grid Reliability Planning, Milan (Gemma Salgari, Head of Grid Reliability Planning)", st["tbl_cell"])],
        [Paragraph("<b>Distribution</b>", st["tbl_hdr"]),
         Paragraph("Provincial MV Operations (Bergamo, Brescia, Modena, Novara, Verona); SCADA &amp; Automation; Substation Metering; Regulatory Reporting", st["tbl_cell"])],
        [Paragraph("<b>Reference Horizon</b>", st["tbl_hdr"]),
         Paragraph("Closed operational archives through 31 December 2026 (2023 to 2026 outage ledgers; 2025 to 2026 feeder telemetry); planning target year 2028", st["tbl_cell"])],
        [Paragraph("<b>Regulatory Basis</b>", st["tbl_hdr"]),
         Paragraph("ARERA TIQE medium-voltage (20 kV) continuity of supply, annual unplanned SAIDI (customer-minutes per served customer POD per year)", st["tbl_cell"])],
    ]
    story.append(KeepTogether([Table(meta_rows, colWidths=[115, 375])]))
    story.append(Spacer(1, 4))

    # Section 1
    story.append(Paragraph("1. Scope, Exposure Identity, and 2028 Readiness Tiers", st["h1"]))
    story.append(Paragraph(
        "This circular establishes the operational definitions and readiness tier rules governing Rete Elettrica Padana "
        "S.p.A.'s 2028 standby restoration readiness allocation across its five 20 kV provincial operating areas: "
        "Bergamo, Brescia, Modena, Novara, and Verona. Readiness classification applies to projected 2028 annual "
        "unplanned outage exposure evaluated as of 15 March 2027 from closed operational records through 31 December 2026.",
        st["body"],
    ))
    story.append(Paragraph(
        "For each provincial operating area a, projected 2028 annual unplanned SAIDI is defined as the exact additive "
        "sum of three mutually exclusive medium-voltage interruption streams expressed in customer-minutes per 2028 "
        "planned served customer POD per year (min/cust/yr): SAIDI_2028(a) = E1(a) + E2(a) + E3(a). All three streams "
        "share the 2028 planned served customer count filed in the 2028 operating plan as their common denominator "
        "(Bergamo 480,000; Brescia 540,000; Modena 340,000; Novara 260,000; Verona 420,000 PODs). Non-outage asset "
        "maintenance logs sit outside TIQE continuity accounting.",
        st["body"],
    ))

    tier_rows = [
        [Paragraph("<b>Readiness Tier</b>", st["tbl_hdr"]),
         Paragraph("<b>Projected 2028 SAIDI Band</b>", st["tbl_hdr"]),
         Paragraph("<b>2028 Operational Disposition</b>", st["tbl_hdr"])],
        [Paragraph("Defer", st["tbl_cell"]),
         Paragraph("Strictly below 36.0 min/cust/yr", st["tbl_cell"]),
         Paragraph("Baseline provincial staffing and routine preventive maintenance only.", st["tbl_cell"])],
        [Paragraph("Hold", st["tbl_cell"]),
         Paragraph("From 36.0 up to strictly below 48.0 min/cust/yr", st["tbl_cell"]),
         Paragraph("Conditional standby watch with pre-positioned material kits and quarterly review.", st["tbl_cell"])],
        [Paragraph("Activate", st["tbl_cell"]),
         Paragraph("At 48.0 min/cust/yr or above", st["tbl_cell"]),
         Paragraph("Full 2028 standby restoration crew commitment and accelerated feeder hardening.", st["tbl_cell"])],
    ]
    story.append(KeepTogether([Table(tier_rows, colWidths=[85, 165, 240])]))
    story.append(Spacer(1, 2))

    # Section 2
    story.append(Paragraph("2. Overhead Feeder Unplanned Outages (Component E1)", st["h1"]))
    story.append(Paragraph(
        "Component E1 captures annual unplanned interruptions on 20 kV overhead feeders arising from weather, "
        "vegetation, equipment failure, wildlife, and third-party contact. Legacy provincial call-center intake "
        "and field-crew dispatch systems operate without a shared global incident key; the legacy nightly batch "
        "associates intake tickets and crew work orders within each provincial area using a four-attribute "
        "operational key combining substation sector, event date, feeder class, and cause code. Separate substation "
        "fault-passage indicator (FPI) relays record tripped electrical phase on equipped feeders, alongside repaired phase "
        "recorded by field crews upon fault isolation.",
        st["body"],
    ))
    story.append(Paragraph(
        "Projected 2028 E1 equals each area's expected annual overhead customer-minutes across all distinct "
        "physical overhead outage events during the closed 2023 to 2026 archive, scaled forward to 2028 using "
        "the area overhead exposure growth factor filed in the 2028 operating plan and divided by 2028 planned "
        "served customer PODs.",
        st["body"],
    ))

    # Section 3
    story.append(Paragraph("3. Automation-Degraded FLISR Manual-Restoration Excess (Component E2)", st["h1"]))
    story.append(Paragraph(
        "Component E2 captures incremental manual-restoration customer-minutes on the company's 120 automated "
        "20 kV feeders when Fault Location, Isolation, and Service Restoration (FLISR) automation locks out "
        "because remote terminal unit (RTU) communication telemetry has expired. Only the incremental excess "
        "duration over normal automated switching (the feeder manual-restoration excess minutes listed in the "
        "automated feeder register) belongs to E2, keeping it disjoint from base overhead and underground outage "
        "accounting.",
        st["body"],
    ))
    story.append(Paragraph(
        "FLISR checks telemetry freshness at each scheduled polling tick across the feeder's configured cache "
        "validity window. If no valid RTU heartbeat has arrived within the preceding cache validity window "
        "(meaning every scheduled poll spanning that window failed), automatic switching remains locked out until "
        "the next valid heartbeat, and any feeder fault occurring during lockout requires manual sectionalizing. "
        "During the closed 2025 to 2026 telemetry archive, legacy SCADA polled RTUs every 1.5 hours under a "
        "uniform 6.0-hour cache validity window (four consecutive polling ticks). Under the 2028 IEC-104 "
        "modernization schedule, RTU polling tightens to a 1.0-hour cycle with tier-specific cache validity "
        "windows of 3.0 hours on URBAN_RING and SUBURBAN_TIE feeders (three consecutive ticks) and 4.0 hours on "
        "ALPINE_RADIAL feeders (four consecutive ticks).",
        st["body"],
    ))
    story.append(Paragraph(
        "Projected 2028 E2 equals each area's sum over its automated feeders of the feeder's projected 2028 "
        "FLISR lockout probability multiplied by its 2028 expected faults, 2028 feeder customers, and manual-restoration "
        "excess minutes, divided by the area's 2028 planned served customer PODs.",
        st["body"],
    ))

    # Section 4
    story.append(Paragraph("4. Underground Cable and Switchgear Outages (Component E3)", st["h1"]))
    story.append(Paragraph(
        "Component E3 covers all unplanned interruptions on 20 kV underground cables and secondary ring-main "
        "unit (RMU) switchgear across both legacy non-AMI substations and modern 2G smart-meter pilot substations. "
        "Both substation generations remain fully included in provincial E3 totals.",
        st["body"],
    ))
    story.append(Paragraph(
        "Operational workflow across the 2023 to 2026 underground archive follows three stages. First, the Outage "
        "Management System (OMS) logs a provisional restoration duration at initial incident closure for every "
        "underground outage. Second, provincial operations clerks perform routine post-event desk reconciliations "
        "directly inside the OMS workstation, where the provisional OMS duration is pre-populated on screen during "
        "the review. Third, substations participating in the 2G AMI smart-meter pilot undergo separate verification "
        "using automated smart-meter last-gasp and restoration-gasp timestamps compiled independently without OMS "
        "workstation access.",
        st["body"],
    ))
    story.append(Paragraph(
        "Projected 2028 E3 equals each area's expected annual underground customer-minutes based on completed "
        "restoration durations across all substations during 2023 to 2026, scaled to 2028 by the area cable "
        "exposure growth factor filed in the 2028 operating plan and divided by 2028 planned served customer PODs.",
        st["body"],
    ))

    # Section 5
    story.append(Paragraph("5. Archive Conformance, Estimation Basis, and Deliverables", st["h1"]))
    story.append(Paragraph(
        "Archive conformance excludes exact duplicate export retransmissions (retaining a single copy per unique "
        "record identifier) and excludes cancelled or diagnostic test entries from active outage and telemetry "
        "counts. Provincial exports reflect legacy IT conventions: Modena and Novara feeds emit calendar dates "
        "in European DD/MM/YYYY format while Bergamo, Brescia, and Verona emit ISO YYYY-MM-DD dates, and area "
        "labels occasionally carry extra whitespace or casing differences that resolve to the five canonical "
        "provincial names.",
        st["body"],
    ))
    story.append(Paragraph(
        "Where indirect or incomplete archival records require statistical estimation to project 2028 exposure, "
        "candidate specifications are selected and verified by out-of-time predictive accuracy on closed 2026 "
        "operational records across feeder classes, feeder exposure tiers, and substation groups. Calculations "
        "carry full floating-point precision through component summation before reporting.",
        st["body"],
    ))
    story.append(Paragraph(
        "Required outputs for the 2028 readiness review are: (1) a dispatch CSV with one row per provincial "
        "operating area carrying the assigned 2028 readiness tier (Defer, Hold, or Activate), projected total "
        "2028 SAIDI, and the three component exposures E1, E2, and E3; and (2) an accompanying Excel workbook "
        "opening on the five-area readiness schedule with linked component calculations, archive conformance "
        "controls, and 2026 out-of-time historical checks.",
        st["body"],
    ))

    comp_rows = [
        [Paragraph("<b>Component</b>", st["tbl_hdr"]),
         Paragraph("<b>20 kV Operational Scope</b>", st["tbl_hdr"]),
         Paragraph("<b>Archive Window</b>", st["tbl_hdr"]),
         Paragraph("<b>2028 Forward Driver</b>", st["tbl_hdr"])],
        [Paragraph("E1", st["tbl_cell"]),
         Paragraph("Overhead feeder unplanned faults", st["tbl_cell"]),
         Paragraph("2023 to 2026", st["tbl_cell"]),
         Paragraph("Area overhead exposure scale and 2028 PODs", st["tbl_cell"])],
        [Paragraph("E2", st["tbl_cell"]),
         Paragraph("FLISR stale-telemetry manual excess", st["tbl_cell"]),
         Paragraph("2025 to 2026", st["tbl_cell"]),
         Paragraph("1.0 h polling, 3.0 h / 4.0 h TTLs, 2028 feeder plan", st["tbl_cell"])],
        [Paragraph("E3", st["tbl_cell"]),
         Paragraph("Underground cable &amp; RMU outages", st["tbl_cell"]),
         Paragraph("2023 to 2026", st["tbl_cell"]),
         Paragraph("Area cable exposure scale and 2028 PODs", st["tbl_cell"])],
    ]
    story.append(KeepTogether([Table(comp_rows, colWidths=[60, 175, 85, 170])]))

    out_path = os.path.join(target_dir, W.FILES["circular"])
    officepdf.build(
        path=out_path,
        story=story,
        title="2028 ARERA TIQE Standby Restoration Readiness Circular",
        author=W.PEOPLE["planning"],
        subject="Rete Elettrica Padana 2028 MV Reliability Readiness Policy",
        footer="Rete Elettrica Padana S.p.A.  |  Circular REP-TIQE-2028-04  |  Effective 15 March 2027",
        created=W.CIRCULAR_CREATED,
        modified=W.CIRCULAR_MODIFIED,
        header="Rete Elettrica Padana S.p.A.  |  Grid Reliability Planning",
        page_of=True,
    )
    return out_path


if __name__ == "__main__":
    out_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), "target")
    os.makedirs(out_dir, exist_ok=True)
    p = write_circular(out_dir)
    print("Wrote:", p, os.path.getsize(p), "bytes")
