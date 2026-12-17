#!/usr/bin/env python3
"""task33/generator/docs.py: Build AURC_Watchdog_Governance_FY26_27.pdf via LibreOffice Writer (officepdf.py).

Pins WHAT to estimate, the discrete threshold grid, cost objective, CLP rates, 5-year historical
baseline conformance, active roster climatology, single-origin spectral attribution, latest
effective-date certificate precedence, distractor scope, and archive consistency.
Contains ZERO estimation formulas, ZERO column names verbatim, and ZERO method hints.
"""
import os
import sys
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import world as WD  # noqa: E402

if WD.WRITERS_DIR not in sys.path:
    sys.path.insert(0, WD.WRITERS_DIR)
import officepdf  # noqa: E402


NAVY = colors.HexColor("#1B365D")
SLATE = colors.HexColor("#334155")
MUTED = colors.HexColor("#475569")
DARK = colors.HexColor("#0F172A")


def _styles():
    return {
        "kicker": ParagraphStyle("kicker", fontName="Helvetica-Bold", fontSize=8.0, textColor=MUTED, spaceAfter=2),
        "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=14.5, textColor=NAVY, spaceAfter=4),
        "subtitle": ParagraphStyle("subtitle", fontName="Helvetica", fontSize=9.5, textColor=SLATE, spaceAfter=8),
        "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=10.5, textColor=NAVY, spaceBefore=9, spaceAfter=3),
        "body": ParagraphStyle("body", fontName="Helvetica", fontSize=9.0, leading=12.2, textColor=DARK, spaceAfter=4.5),
        "th": ParagraphStyle("th", fontName="Helvetica-Bold", fontSize=8.0, textColor=NAVY),
        "td": ParagraphStyle("td", fontName="Helvetica", fontSize=8.0, textColor=DARK),
    }


def _p(text, style):
    return Paragraph(text, style)


def build_docs(out_dir=None):
    out_dir = os.path.abspath(out_dir) if out_dir else WD.TARGET_DIR
    os.makedirs(out_dir, exist_ok=True)
    pdf_path = os.path.join(out_dir, WD.TARGET_FILES["governance_pdf"])
    st = _styles()

    story = [
        _p("ANDEAN UNIVERSITY RADIOMETRY CONSORTIUM (AURC) | CALIBRATION OPERATIONS DESK", st["kicker"]),
        _p("FY2027/28 Automated Radiometry Watchdog Calibration Governance", st["title"]),
        _p(
            f"Document Ref: AURC-CAL-2027-04 | Issued: 2027-01-08 | Authors: {WD.PERSONAS['director']} "
            f"(Calibration Operations Lead) and {WD.PERSONAS['ops_planner']} (Operations Planning)",
            st["subtitle"],
        ),
        Spacer(1, 2 * mm),
        _p("1. Scope and Network Coverage", st["h1"]),
        _p(
            "<b>1.1 Operating Mandate.</b> The Andean University Radiometry Consortium operates six northern Chilean "
            "high-altitude solar radiometry observatories: Atacama Crest, Copiapo Mesa, Elqui Ridge, Huasco Bench, "
            "Pampa Salar, and Taltal Bluff. Ahead of the FY2027/28 observing season, Calibration Operations sets a "
            "single network-wide automated quality-control watchdog residual alert threshold governing automated "
            "field verification dispatches and unflagged sensor degradation screening across all six stations.",
            st["body"],
        ),
        _p(
            "<b>1.2 In-Scope Radiometric Channels and Excluded Archives.</b> Annual watchdog cost accounting covers "
            "three radiometric instrument channels: ventilated pyrheliometer enclosure thermal drift, primary "
            "spectral-tracker fault exposure, and broadband pyranometer watchdog false-alarm dispatches. Routine "
            "upper-air atmospheric sounding and hemispherical sky-camera climatology records are maintained separately "
            "for regional atmospheric reporting and are outside automated watchdog cost accounting.",
            st["body"],
        ),
        _p("2. Candidate Threshold Grid, Cost Objective, and Historical Basis", st["h1"]),
        _p(
            "<b>2.1 Discrete Threshold Grid and Tie-Breaking.</b> Automated watchdog firmware accepts eleven integer "
            "residual threshold settings spanning 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, and 16 W/m^2. The legacy "
            "operating threshold in service through 2026 is 15 W/m^2. The adopted FY2027/28 threshold is the single "
            "integer setting in this eleven-point grid minimizing total expected annual quality-assurance cost; in "
            "the event of an exact cost tie between adjacent integer thresholds, the tighter (lower) W/m^2 setting "
            "governs.",
            st["body"],
        ),
        _p(
            "<b>2.2 Annual Quality-Assurance Cost Objective.</b> For each candidate integer threshold tau in "
            "{6, ..., 16} W/m^2, total expected FY2027/28 annual quality-assurance cost C(tau) combines expected "
            "broadband pyranometer false-alarm field dispatches N_FA(tau), expected network pyrheliometer enclosure "
            "thermal-drift hours D_encl, and expected primary spectral-tracker fault hours split into upstream "
            "(H_up) and downstream (H_down) network tiers:",
            st["body"],
        ),
        _p(
            "<b>C(tau) = 985,000 * N_FA(tau) + 760,000 * D_encl * m_encl(tau) + "
            "1,060,000 * [H_up * m_up(tau) + H_down * m_down(tau)]</b>  (expressed in Chilean Pesos, CLP).",
            st["body"],
        ),
        KeepTogether([
            _p("Table 1. Approved FY2027/28 Unit Quality-Assurance Cost Schedule", st["h1"]),
            Table(
                [
                    [_p("Cost Component", st["th"]), _p("Unit Rate (CLP)", st["th"]), _p("Exposure Basis", st["th"])],
                    [
                        _p("Watchdog false-alarm field dispatch", st["td"]),
                        _p("CLP 985,000 / dispatch", st["td"]),
                        _p("Expected annual broadband pyranometer exceedances across 36 units", st["td"]),
                    ],
                    [
                        _p("Unflagged enclosure thermal drift", st["td"]),
                        _p("CLP 760,000 / drift-hour", st["td"]),
                        _p("Expected network enclosure drift-hours weighted by ISO-9060 miss rate", st["td"]),
                    ],
                    [
                        _p("Unflagged primary spectral fault", st["td"]),
                        _p("CLP 1,060,000 / fault-hour", st["td"]),
                        _p("Expected upstream and downstream fault-hours weighted by tier miss rates", st["td"]),
                    ],
                ],
                colWidths=[54 * mm, 42 * mm, 78 * mm],
            ),
        ]),
        _p(
            "ISO-9060 step-response bench acceptance miss probabilities m_encl(tau), m_up(tau), and m_down(tau) for "
            "each integer setting 6 through 16 W/m^2 are published in the FY2027/28 radiometry operations schedule "
            "workbook alongside station operating plans.",
            st["body"],
        ),
        _p(
            "<b>2.3 Five-Year Historical Reference Window and Archive Conformance.</b> All forward projections rest "
            "on the complete five-year observational baseline spanning 2022-01-01 through 2026-12-31. Historical "
            "facility and telemetry records are harmonized across the July 2024 SCADA pressure schema transition, "
            "standardized to kilopascals (kPa) for pressure and watts per square metre (W/m^2) for irradiance "
            "residuals (1 mW/cm^2 equals 10 W/m^2), and aligned on Coordinated Universal Time (UTC; station DC power "
            "bus records are logged in Chilean Standard Time, UTC-04:00). Where an instrument's bench or calibration "
            "record contains multiple historical revisions, the certification carrying the latest effective date "
            "governs.",
            st["body"],
        ),
        _p("3. Pyrheliometer Enclosure Thermal-Drift Forecast Basis", st["h1"]),
        _p(
            "<b>3.1 Active FY2027/28 Roster.</b> Forward thermal-drift exposure D_encl aggregates expected annual "
            "out-of-tolerance thermal-drift hours over the 120 active ventilated pyrheliometer enclosures (20 active "
            "enclosures per observatory) scheduled for FY2027/28 under their planned seasonal purge-flow adjustments.",
            st["body"],
        ),
        _p(
            "<b>3.2 Reference Climatology and Aging.</b> Forward quarterly thermal-drift projections evaluate each "
            "active enclosure at its FY2027/28 operating age (advancing by 0.25 years per quarter across four "
            "quarters) using each observatory's five-year (2022-2026) quarterly mean ambient temperature and positive "
            "normalized dust-soiling index.",
            st["body"],
        ),
        KeepTogether([
            _p("4. Primary Spectral-Tracker Fault Exposure Basis", st["h1"]),
            _p(
                "<b>4.1 Network Tiers and Operating Duty.</b> The consortium partitions its six observatories into an "
                "upstream reference tier (Atacama Crest, Copiapo Mesa, Elqui Ridge, Huasco Bench) and a downstream "
                "receiver tier (Pampa Salar, Taltal Bluff). Automated spectral alerts in the 2022-2026 archive triggered "
                "at the legacy 15.0 W/m^2 residual line; station FY2027/28 operating duty ratios are issued in the "
                "operations schedule workbook.",
                st["body"],
            ),
        ]),
        _p(
            "<b>4.2 Single-Origin Episode Accounting.</b> Each logged spectral fault episode carries a single fixed "
            "episode duration. That duration is credited once to the single physical originating observatory rather "
            "than split or double-counted across multiple responding stations, annualized over the five-year "
            "historical window, and scaled by the originating observatory's FY2027/28 duty ratio.",
            st["body"],
        ),
        _p("5. Broadband Pyranometer False-Alarm Load and Archive Verification", st["h1"]),
        _p(
            "<b>5.1 Empirical Consistency Across Complete Operational Archives.</b> Forward projections for every "
            "radiometric channel are required to agree with the full set of 2022-2026 operational instrument, "
            "facility, and station records maintained by the consortium.",
            st["body"],
        ),
        _p(
            "<b>5.2 Pyranometer Check Volume and Operating Schedule.</b> Expected annual broadband pyranometer "
            "false-alarm dispatches N_FA(tau) are projected across all 36 deployed pyranometers (6 per observatory) "
            "at 220 scheduled daylight watchdog checks per pyranometer per year under the FY2027/28 station DC power "
            "bus float-voltage schedule.",
            st["body"],
        ),
        KeepTogether([
            _p("Table 2. Observatory Directory and FY2027/28 Operating Scope", st["h1"]),
            Table(
                [
                    [
                        _p("Observatory", st["th"]),
                        _p("Region", st["th"]),
                        _p("Elevation (m)", st["th"]),
                        _p("Spectral Tier", st["th"]),
                        _p("Active Encl. / Pyran.", st["th"]),
                    ],
                ] + [
                    [
                        _p(obs, st["td"]),
                        _p(WD.STATION_META[obs]["region"], st["td"]),
                        _p(f"{WD.STATION_META[obs]['elevation_m']:,}", st["td"]),
                        _p(WD.STATION_META[obs]["tier"], st["td"]),
                        _p(f"{core.N_ENC_ACTIVE} / {core.N_PYR_PER_OBS}", st["td"]),
                    ]
                    for obs in core.OBSERVATORIES
                ],
                colWidths=[36 * mm, 30 * mm, 28 * mm, 32 * mm, 48 * mm],
            ),
        ]),
        _p(
            "Approved for FY2027/28 technical calibration review: Calibration Operations Desk, Andean University "
            "Radiometry Consortium, Antofagasta / Santiago, Chile.",
            st["subtitle"],
        ),
    ]

    created, modified = WD.CONTAINER_STAMPS["governance_pdf"]
    officepdf.build(
        pdf_path,
        story,
        title="FY2027/28 Automated Radiometry Watchdog Calibration Governance",
        author=WD.PERSONAS["director"],
        subject="FY2027/28 Automated Watchdog Threshold Calibration Governance",
        footer="AURC-CAL-2027-04 | Andean University Radiometry Consortium",
        created=created,
        modified=modified,
        header="Andean University Radiometry Consortium | Calibration Operations",
        page_of=True,
    )
    return pdf_path


if __name__ == "__main__":
    p = build_docs()
    print("Built governance PDF:", p)
