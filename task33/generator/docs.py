#!/usr/bin/env python3
"""task33/generator/docs.py: Build AURC_Recalibration_Governance_FY27.pdf via LibreOffice Writer (officepdf.py).

Pins WHAT to estimate (SF1-SF7):
  - Candidate 11-quarter campaign grid 2027-Q4..2030-Q2 (q = 2..12 post-2027Q2) and tie-break
  - Exact annualized equivalent QA cost objective J(q) and CLP unit rates
  - Five-year 2022-2026 baseline conformance (mW/cm^2 -> W/m^2, kW -> W, UTC-04:00 -> UTC, mV via latest cert)
  - Operational estimands for primary spectral origination, fixed-schedule broadband Q90 at X_amb = 0,
    and BSRN continuous-duty two-sided +-12.2 W/m^2 cavity-watchdog dispatches across 365 sunlit blocks/qtr
  - Generic exclusion of non-cost-scope meteorology and optical-coupon archives
  - Full-archive empirical consistency requirement

Contains ZERO estimation formulas, ZERO snake_case column names, and ZERO statistical method hints.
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
        "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=14.0, textColor=NAVY, spaceAfter=4),
        "subtitle": ParagraphStyle("subtitle", fontName="Helvetica", fontSize=9.0, textColor=SLATE, spaceAfter=7),
        "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=10.5, textColor=NAVY, spaceBefore=8, spaceAfter=3),
        "body": ParagraphStyle("body", fontName="Helvetica", fontSize=9.0, leading=12.0, textColor=DARK, spaceAfter=4.5),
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
        _p("Primary Reference Recalibration Timing and Quality-Assurance Governance", st["title"]),
        _p(
            f"Document Ref: AURC-CAL-2027-09 | Issued: 2027-01-08 | Authors: {WD.PERSONAS['director']} "
            f"(Calibration Operations Lead) and {WD.PERSONAS['ops_planner']} (Operations Planning)",
            st["subtitle"],
        ),
        Spacer(1, 2 * mm),
        _p("1. Scope and Network Coverage", st["h1"]),
        _p(
            "<b>1.1 Operating Mandate.</b> The Andean University Radiometry Consortium operates six northern Chilean "
            "high-altitude solar radiometry observatories: Atacama Crest, Copiapo Mesa, Elqui Ridge, Huasco Bench, "
            "Pampa Salar, and Taltal Bluff. Following the scheduled 2027-Q2 network baseline certification, Calibration "
            "Operations selects one network-wide primary reference recalibration campaign quarter across the "
            "FY2027/28 through FY2029/30 planning window. Selecting that campaign quarter fixes the recurring "
            "network recalibration cycle length in operating quarters.",
            st["body"],
        ),
        _p(
            "<b>1.2 In-Scope Radiometric Subsystems.</b> Annualized quality-assurance cost accounting covers "
            "three radiometric subsystems: primary spectral-tracker fault exposure, post-recalibration broadband "
            "pyranometer dome thermal stability, and cavity-radiometer thermal-balance watchdog dispatches.",
            st["body"],
        ),
        _p("2. Candidate Campaign Horizon and Five-Year Archive Conformance", st["h1"]),
        _p(
            "<b>2.1 Eleven-Quarter Campaign Grid and Tie-Breaking.</b> Network logistics permit scheduling the next "
            "primary reference recalibration campaign in any single calendar quarter from 2027-Q4 through 2030-Q2, "
            "corresponding to recurring cycle intervals q = 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, or 12 operating quarters "
            "after the 2027-Q2 baseline certification (cycle quarter k = 1 is 2027-Q3, k = 2 is 2027-Q4, through "
            "k = 12 in 2030-Q2). The adopted schedule is the single campaign quarter minimizing annualized equivalent "
            "quality-assurance cost J(q) in nominal FY2027/28 Chilean Pesos (CLP millions per year, with no consumer "
            "price indexing). In the event of an exact cost tie between candidate quarters, the earlier campaign "
            "quarter governs.",
            st["body"],
        ),
        _p(
            "<b>2.2 Multi-Archive Historical Conformance (2022-2026).</b> All forward parameters rest on the complete "
            "five-year historical baseline spanning 2022-01-01 through 2026-12-31 (1,825 observing days; 2024-02-29 "
            "was a scheduled 24-hour leap-day telemetry maintenance outage across all stations). Radiometric records "
            "must be harmonized to consistent SI units and Coordinated Universal Time (UTC): early-2022 spectral "
            "irradiance residuals logged in milliwatts per square centimeter convert to W/m^2 by multiplying by 10; "
            "pre-July-2024 pyranometer dome calibration checks recorded in kilowatts combine with post-July-2024 "
            "checks in watts (1 kW equals 1,000 W); and early-2022 raw cavity thermopile millivolt block readings "
            "convert to W/m^2 using each observatory's latest effective calibration certificate revision prior to 2022 "
            "(dividing millivolts by the sensitivity expressed in millivolts per W/m^2, i.e., microvolts per W/m^2 "
            "divided by 1,000).",
            st["body"],
        ),
        _p("3. Operational Subsystem Estimands", st["h1"]),
        _p(
            "<b>3.1 Primary Spectral-Tracker Fault Exposure (H_up, H_down).</b> The six observatories are partitioned "
            "into an upstream reference backbone (Atacama Crest, Copiapo Mesa, Elqui Ridge, Huasco Bench) and a "
            "downstream receiver tier (Pampa Salar, Taltal Bluff). Automated spectral alerts in the 2022-2026 archive "
            "triggered at 15.0 W/m^2. Each logged spectral fault episode carries one fixed episode duration in hours "
            "that must be credited once to the single observatory where the primary optical-bench fault physically "
            "originated, never split or double-counted across multiple responding stations. Each observatory's "
            "projected annual exposure equals its five-year attributed primary fault hours divided by 5, multiplied "
            "by its FY2027/28 operating duty ratio in the operations schedule workbook. Tier totals H_up and H_down "
            "sum the projected annual primary fault hours across upstream and downstream observatories respectively.",
            st["body"],
        ),
        _p(
            "<b>3.2 Broadband Pyranometer Post-Recalibration Drift (Q90_s).</b> Each observatory's broadband "
            "pyranometer stability metric Q90_s(d_s) (in W/m^2) is the 90th-percentile signed clear-sky broadband "
            "calibration drift expected when dome-heater power is fixed to that observatory's planned "
            "FY2027/28 operating duty level d_s (in Watts, filed in the operations schedule workbook) evaluated at "
            "climatological reference sky-cooling conditions (zero sky-cooling index, X_amb = 0).",
            st["body"],
        ),
        _p(
            "<b>3.3 BSRN Continuous-Duty Cavity-Watchdog Dispatches (N_cav_s).</b> Beginning after the 2027-Q2 "
            "baseline certification, AURC adopts its BSRN Continuous-Duty Protocol, removing automated historical "
            "shutter curtailment and holding each observatory's PMO6 active cavity radiometer at its fixed planned "
            "daytime aperture-open shutter load L_plan_s (hours per 3-hour sunlit observing block, filed in the "
            "operations schedule workbook) across 365 sunlit 3-hour daytime blocks per operating quarter (4 blocks "
            "per day times 91.25 days per quarter) as cumulative optical-window exposure K_s(k) advances over cycle "
            "quarters k = 1, ..., 12. One field-verification dispatch is triggered on any sunlit block whose cavity "
            "thermal-balance drift exits the safe band (-12.2, +12.2) W/m^2 across either the +12.2 W/m^2 or "
            "-12.2 W/m^2 limit (two-sided excursions |Y_s| >= 12.2 W/m^2). N_cav_s(k) denotes the expected count of "
            "cavity-watchdog field-verification dispatches at observatory s during cycle quarter k under stationary "
            "optical-window fouling conditions.",
            st["body"],
        ),
        KeepTogether([
            _p("4. Annualized Equivalent Quality-Assurance Cost Objective", st["h1"]),
            _p(
                "For any candidate campaign cycle length q in {2, ..., 12} operating quarters (corresponding to "
                "campaign quarters 2027-Q4 through 2030-Q2), total annualized equivalent quality-assurance cost "
                "J(q) in CLP millions per year is defined as:",
                st["body"],
            ),
            _p(
                "<b>J(q) = (4 / q) * [ K_mob + c_bb * sum_s(w_s * Q90_s(d_s)^2) + "
                "sum_{k=1..q}( 0.25 * c_spec * (H_up * m_up(k) + H_down * m_down(k)) + "
                "c_disp * sum_s(N_cav_s(k)) ) ]</b>",
                st["body"],
            ),
            Table(
                [
                    [_p("Cost Parameter", st["th"]), _p("Approved Rate (CLP M)", st["th"]), _p("Accounting Basis", st["th"])],
                    [
                        _p("Fixed network campaign mobilization (K_mob)", st["td"]),
                        _p("CLP 1,820.0 M per campaign", st["td"]),
                        _p("Full-network mobile standard transfer and primary recalibration logistics", st["td"]),
                    ],
                    [
                        _p("Broadband re-equilibration uncertainty (c_bb)", st["td"]),
                        _p("CLP 1.32 M per weighted (W/m^2)^2", st["td"]),
                        _p("Applied per campaign to solar-capacity-weighted sum_s(w_s * Q90_s(d_s)^2)", st["td"]),
                    ],
                    [
                        _p("Unflagged primary spectral fault loss (c_spec)", st["td"]),
                        _p("CLP 2.02 M per unflagged fault-hour", st["td"]),
                        _p("Quarterly tier exposure (0.25 * H) weighted by ISO-9060 miss curves m_up(k), m_down(k)", st["td"]),
                    ],
                    [
                        _p("Cavity-watchdog field dispatch (c_disp)", st["td"]),
                        _p("CLP 1.16 M per dispatch", st["td"]),
                        _p("Expected sunlit-block excursion dispatches summed across six observatories", st["td"]),
                    ],
                ],
                colWidths=[54 * mm, 44 * mm, 76 * mm],
            ),
        ]),
        _p(
            "Station solar-capacity weights w_s (summing to 1.00), quarterly optical-miss probability curves "
            "m_up(k) and m_down(k) for k = 1..12, FY2027/28 spectral duty ratios, planned dome-heater duty levels "
            "d_s, planned BSRN continuous-duty shutter targets L_plan_s, and quarterly cumulative optical-window "
            "exposure schedules K_s(k) are issued in the FY2027/28 radiometry operations schedule workbook.",
            st["body"],
        ),
        KeepTogether([
            _p("5. Empirical Consistency and Observatory Scope", st["h1"]),
            _p(
                "<b>5.1 Empirical Verification Standard.</b> Every fitted subsystem quantity entering J(q) must be "
                "estimated strictly from the complete 2022-2026 operational archives and verified for empirical "
                "consistency against the consortium's telemetry records.",
                st["body"],
            ),
            Table(
                [
                    [
                        _p("Observatory", st["th"]),
                        _p("Region", st["th"]),
                        _p("Elev. (m)", st["th"]),
                        _p("Tier", st["th"]),
                        _p("Weight", st["th"]),
                        _p("Heater (W)", st["th"]),
                        _p("Shutter (h)", st["th"]),
                    ],
                ] + [
                    [
                        _p(obs, st["td"]),
                        _p(WD.STATION_META[obs]["region"], st["td"]),
                        _p(f"{WD.STATION_META[obs]['elevation_m']:,}", st["td"]),
                        _p(WD.STATION_META[obs]["tier"], st["td"]),
                        _p(f"{float(core.STATION_WEIGHTS[i]):.2f}", st["td"]),
                        _p(f"{float(core.S2_D_PLAN_2027[i]):.1f}", st["td"]),
                        _p(f"{float(core.S3_L_PLAN_2027[i]):.2f}", st["td"]),
                    ]
                    for i, obs in enumerate(core.OBSERVATORIES)
                ],
                colWidths=[31 * mm, 24 * mm, 20 * mm, 24 * mm, 21 * mm, 27 * mm, 27 * mm],
            ),
        ]),
        Spacer(1, 2 * mm),
        _p(
            "Approved for FY2027/28-FY2029/30 primary recalibration planning: Calibration Operations Desk, "
            "Andean University Radiometry Consortium, Antofagasta / Santiago, Chile.",
            st["subtitle"],
        ),
    ]

    created, modified = WD.CONTAINER_STAMPS["governance_pdf"]
    officepdf.build(
        pdf_path,
        story,
        title="Primary Reference Recalibration Timing and Quality-Assurance Governance",
        author=WD.PERSONAS["director"],
        subject="FY2027/28-FY2029/30 Primary Radiometer Recalibration Timing Governance",
        footer="AURC-CAL-2027-09 | Andean University Radiometry Consortium",
        created=created,
        modified=modified,
        header="Andean University Radiometry Consortium | Calibration Operations",
        page_of=True,
    )
    return pdf_path


if __name__ == "__main__":
    p = build_docs()
    print("Built governance PDF:", p)
