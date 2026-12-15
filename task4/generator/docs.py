#!/usr/bin/env python3
"""docs.py: Generates the two PDFs in task4/target/ exclusively through officepdf.build().

1. predictive_risk_governance_standard_PRG-2027.pdf (3 pp, Janice Bailey, 2026-12-18 14:22 UTC)
   Pins every WHAT definition (as-of timestamp, 72-hour horizon, 12.5 escalation threshold,
   top-3 population common-mode factor variance, multi-horizon cumulative drift SD, non-additive
   envelope formula, override threshold rule E_h >= C_h, final settlement authority, and a general
   empirical accuracy criterion) while keeping every estimation HOW completely open.
2. prior_cycle_model_review_2025.pdf (2 pp, Charles Anderson, 2026-02-12 10:15 UTC)
   Retrospective FY2025 operational review computed strictly from 2025 slices of the shipped
   archives; establishes domain terminology without mentioning or ranking 2027-2028 checkpoints.
"""
import datetime as dt
import os
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, Spacer, Table

import officepdf

PRODUCER = "LibreOffice 24.2"

PRG_CREATED = dt.datetime(2026, 12, 18, 14, 22, 0, tzinfo=dt.timezone.utc)
PRG_MODIFIED = dt.datetime(2026, 12, 18, 14, 22, 0, tzinfo=dt.timezone.utc)

REV_CREATED = dt.datetime(2026, 2, 12, 10, 15, 0, tzinfo=dt.timezone.utc)
REV_MODIFIED = dt.datetime(2026, 2, 12, 10, 15, 0, tzinfo=dt.timezone.utc)


def _styles():
    navy = colors.HexColor("#1B365D")
    slate = colors.HexColor("#4A5568")
    ink = colors.HexColor("#1A202C")
    return {
        "kicker": ParagraphStyle("kicker", fontName="Helvetica-Bold", fontSize=8.5, textColor=slate, spaceBefore=0, spaceAfter=2),
        "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=15.0, textColor=navy, spaceBefore=2, spaceAfter=6),
        "meta": ParagraphStyle("meta", fontName="Helvetica", fontSize=8.8, textColor=slate, spaceBefore=0, spaceAfter=8),
        "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=11.0, textColor=navy, spaceBefore=10, spaceAfter=4),
        "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=9.6, textColor=ink, spaceBefore=7, spaceAfter=3),
        "body": ParagraphStyle("body", fontName="Helvetica", fontSize=9.1, textColor=ink, spaceBefore=0, spaceAfter=5),
        "formula": ParagraphStyle("formula", fontName="Helvetica-Bold", fontSize=9.2, textColor=navy, spaceBefore=4, spaceAfter=6),
        "cell": ParagraphStyle("cell", fontName="Helvetica", fontSize=8.3, textColor=ink, spaceBefore=0, spaceAfter=0),
        "cell_b": ParagraphStyle("cell_b", fontName="Helvetica-Bold", fontSize=8.3, textColor=navy, spaceBefore=0, spaceAfter=0),
        "sig": ParagraphStyle("sig", fontName="Helvetica-Oblique", fontSize=8.6, textColor=slate, spaceBefore=8, spaceAfter=2),
    }


def _build_prg_2027(out_dir):
    st = _styles()
    story = [
        Paragraph("ALDERCREST STATISTICAL SYSTEMS INC. | QUANTITATIVE RISK GOVERNANCE", st["kicker"]),
        Paragraph("Predictive Risk Governance Standard PRG-2027", st["title"]),
        Paragraph(
            "<b>Document ID:</b> PRG-2027-REV1 &nbsp;&nbsp;|&nbsp;&nbsp; <b>Effective Date:</b> December 18, 2026 "
            "&nbsp;&nbsp;|&nbsp;&nbsp; <b>Approving Officer:</b> Janice Bailey, Chief Statistician<br/>"
            "<b>Applicability:</b> AtlasForecast 4 Production Platform (2027 and 2028 Semi-Annual SLA Review Cycle) "
            "&nbsp;&nbsp;|&nbsp;&nbsp; <b>Location:</b> Toronto, Ontario",
            st["meta"],
        ),
        Paragraph("1. Scope, Valuation Date, and Specification Criterion", st["h1"]),
        Paragraph("1.1 Purpose and Scope", st["h2"]),
        Paragraph(
            "This standard defines the statistical risk quantities, archive authority rules, and checkpoint threshold "
            "criteria governing Service Level Agreement (SLA) reserve overrides for the AtlasForecast 4 enterprise "
            "probabilistic forecasting platform. Every semi-annual review checkpoint across 2027 and 2028 is classified "
            "either as an SLA Reserve Override (OVERRIDE), requiring pre-allocated reserve compute capacity and manual "
            "oversight, or as Standard Automated Operation (STANDARD).",
            st["body"],
        ),
        Paragraph("1.2 Operating Valuation Timestamp", st["h2"]),
        Paragraph(
            "All forward predictive risk components for the 2027-2028 governance cycle are evaluated as of "
            "<b>December 31, 2026 18:00 UTC</b>. Every quantitative assessment draws on the complete historical "
            "telemetry and finalized settlement archives available through that operating timestamp.",
            st["body"],
        ),
        Paragraph("1.3 Governing Accuracy Criterion", st["h2"]),
        Paragraph(
            "Where alternative statistical estimators can be formulated for an unobserved forward risk quantity, "
            "governance approval requires the estimator whose structural assumptions are corroborated by the empirical "
            "diagnostics, likelihood comparisons, and out-of-regime consistency properties of the underlying operating "
            "archive. Specifications whose diagnostic residuals or sub-sample invariance properties contradict the "
            "observed data are rejected in favour of empirically consistent specifications.",
            st["body"],
        ),
        Paragraph("2. Operational Archive Authority and Settlement Rules", st["h1"]),
        Paragraph("2.1 Six-Hourly Platform Surge Telemetry", st["h2"]),
        Paragraph(
            "Short-horizon surge assessments span the complete four-year operating archive from January 1, 2023 "
            "00:00 UTC through December 31, 2026 18:00 UTC (5,844 consecutive six-hour operating windows). Prior "
            "telemetry tables archived under legacy milli-index scaling are conformed to base index points in "
            "accordance with the platform engineering release changelog (release v4.1.0 effective January 1, 2025 "
            "00:00 UTC) and ordered chronologically by operating window.",
            st["body"],
        ),
        Paragraph("2.2 Cross-Sectional Sub-Model Calibration Archive", st["h2"]),
        Paragraph(
            "Cross-sectional common-mode calibration evaluations span all 595 active forecasting sub-models listed in "
            "the 2026 sub-model registry across finalized calibration runs. Provisional extraction records emitted "
            "prior to overnight verification are superseded by finalized settlement records bearing the same calibration "
            "run identifier, yielding 700 finalized calibration windows for valuation.",
            st["body"],
        ),
        Paragraph("2.3 Longitudinal Workload Stream Baseline Drift Archive", st["h2"]),
        Paragraph(
            "Multi-horizon baseline drift evaluations span all 120 active workload streams over their complete "
            "180-operating-day archives. For any stream and operating day carrying a restated settlement vintage "
            "following upstream feed reconciliation, the restated settlement supersedes the preliminary vintage, "
            "yielding 21,600 finalized stream-day baseline forecast error observations measured in Deviation Units (DU).",
            st["body"],
        ),
        PageBreak(),
        Paragraph("3. Predictive Stress Envelope Components and Override Rule", st["h1"]),
        Paragraph("3.1 Near-Term 72-Hour Conditional Surge Tail Risk (Q95_72h and P_esc)", st["h2"]),
        Paragraph(
            "Conditional on the platform surge state realized at December 31, 2026 18:00 UTC, <b>Q95_72h</b> is defined "
            "as the 95th percentile of the maximum six-hourly surge index attained over the subsequent <b>12 consecutive "
            "six-hour windows (72 hours)</b>, expressed in base index points. The conditional escalation probability "
            "<b>P_esc</b> is defined as the percentage probability that this 72-hour maximum surge index strictly "
            "exceeds the platform escalation trigger threshold of <b>12.5 index points</b>.",
            st["body"],
        ),
        Paragraph("3.2 Population Common-Mode Factor Variance (lam1_pop and Lambda3_pop)", st["h2"]),
        Paragraph(
            "Across the 595 active AtlasForecast 4 sub-models, daily calibration deviations reflect shared cross-sectional "
            "common-mode factors plus idiosyncratic sub-model noise. For the 595-by-595 population error covariance "
            "Sigma of daily sub-model calibration deviations, <b>lam1_pop</b> is defined as the largest eigenvalue of "
            "the total population covariance Sigma (that is, total population error variance along the leading "
            "common-mode principal axis, inclusive of the idiosyncratic diagonal noise variance along that axis, in "
            "DU^2). <b>Lambda3_pop</b> is defined as the sum of the <b>top 3</b> largest eigenvalues of the total "
            "population covariance Sigma (in DU^2).",
            st["body"],
        ),
        Paragraph("3.3 Multi-Horizon Cumulative Baseline Drift Volatility (sigma_cum(H))", st["h2"]),
        Paragraph(
            "For any checkpoint evaluation horizon of <b>H</b> consecutive operating days (180, 365, 545, or 730 "
            "operating days), <b>sigma_cum(H)</b> is defined as the standard deviation (in Deviation Units, DU) of the "
            "cumulative sum of daily baseline forecast errors over H consecutive operating days for a representative "
            "active workload stream. Governance reporting tracks the 12-month (365 operating days) and 24-month "
            "(730 operating days) cumulative drift volatilities explicitly alongside all four checkpoint horizons.",
            st["body"],
        ),
        Paragraph("3.4 Checkpoint Predictive Stress Envelope and Override Determination", st["h2"]),
        Paragraph(
            "For each semi-annual review checkpoint h in the December 2026 board-ratified horizon exposure schedule "
            "(H1_2027, H2_2027, H1_2028, H2_2028), the Predictive Stress Envelope E_h (expressed in Standardized Reserve "
            "Units, SRU) combines the three independent risk components non-additively as:",
            st["body"],
        ),
        Paragraph(
            "E_h = (1 + delta_h * (Q95_72h / 10)) * sqrt((w_h^2) * Lambda3_pop + (s_h * sigma_cum(H_h))^2)",
            st["formula"],
        ),
        Paragraph(
            "Here delta_h denotes the checkpoint near-term surge coupling weight, w_h denotes the cross-sectional "
            "common-mode concurrency weight, s_h denotes the longitudinal baseline drift scaling factor, and H_h denotes "
            "the checkpoint cumulative drift horizon in operating days. Authoritative schedule parameters and reserve "
            "ceilings are governed solely by the December 16, 2026 board-ratified schedule (Board_Ratified_Dec2026), "
            "which supersedes the September 2026 provisional planning draft.",
            st["body"],
        ),
        Paragraph(
            "<b>Override Classification Rule:</b> A checkpoint requires an <b>SLA Reserve Override (OVERRIDE)</b> "
            "whenever its evaluated Predictive Stress Envelope satisfies <b>E_h >= C_h</b>, where C_h is the ratified "
            "SLA Reserve Governance Ceiling for that checkpoint. Any checkpoint satisfying <b>E_h < C_h</b> remains "
            "under <b>Standard Automated Operation (STANDARD)</b>.",
            st["body"],
        ),
        KeepTogether([
            Paragraph("Table 1. Ratified 2027-2028 Semi-Annual SLA Reserve Governance Ceilings (PRG-2027)", st["h2"]),
            Table(
                [
                    [Paragraph("<b>Checkpoint</b>", st["cell_b"]), Paragraph("<b>Horizon H_h (Days)</b>", st["cell_b"]),
                     Paragraph("<b>Surge Coupling (delta_h)</b>", st["cell_b"]), Paragraph("<b>Common-Mode Weight (w_h)</b>", st["cell_b"]),
                     Paragraph("<b>Drift Scale (s_h)</b>", st["cell_b"]), Paragraph("<b>Ceiling C_h (SRU)</b>", st["cell_b"])],
                    ["H1_2027", "180", "1.35", "8.0", "0.45", "195.0"],
                    ["H2_2027", "365", "0.45", "36.0", "0.70", "418.0"],
                    ["H1_2028", "545", "0.45", "28.0", "0.75", "470.0"],
                    ["H2_2028", "730", "0.10", "6.0", "1.05", "300.0"],
                ],
                colWidths=[76, 80, 92, 92, 72, 76],
            ),
        ]),
        PageBreak(),
        Paragraph("4. Auditability, Rounding Conventions, and Deliverable Expectations", st["h1"]),
        Paragraph("4.1 Component Separation and Audit Trail", st["h2"]),
        Paragraph(
            "To preserve independent audit verification across risk domains, the three component valuations "
            "(72-hour conditional surge tail, 595-sub-model population common-mode variance, and multi-horizon "
            "cumulative baseline drift volatility) are estimated independently from their respective operational "
            "archives and assembled only at the final checkpoint envelope evaluation stage. Any stochastic simulation "
            "step employed for predictive tail quantiles discloses its reproducible simulation settings and demonstrates "
            "stability across independent simulation draws.",
            st["body"],
        ),
        Paragraph("4.2 Presentation Precision", st["h2"]),
        Paragraph(
            "Envelope evaluations are computed from unrounded component estimates before comparing E_h against C_h. "
            "Governance reporting presents surge index quantiles to two decimal places, escalation probabilities to "
            "two decimal places (percentage points), common-mode factor variances to two decimal places (DU^2), "
            "cumulative drift standard deviations to one decimal place (DU), and checkpoint envelopes to one decimal "
            "place (SRU).",
            st["body"],
        ),
        Paragraph("4.3 Governance Sign-Off and Deliverables", st["h2"]),
        Paragraph(
            "Year-end reserve override determinations are delivered to Platform Reliability Engineering and Quantitative "
            "Operations as a concise executive slide deck opening on the recommended override schedule, supported by an "
            "auditable backing workbook containing every component estimate, diagnostic check, and checkpoint envelope "
            "calculation.",
            st["body"],
        ),
        Spacer(1, 14),
        Paragraph(
            "Approved by: Janice Bailey, Chief Statistician, Aldercrest Statistical Systems Inc.<br/>"
            "Ratified by the Quantitative Risk Committee on December 16, 2026; published December 18, 2026.",
            st["sig"],
        ),
    ]

    out_path = os.path.join(out_dir, "predictive_risk_governance_standard_PRG-2027.pdf")
    officepdf.build(
        out_path,
        story,
        title="Predictive Risk Governance Standard PRG-2027",
        author="Janice Bailey",
        subject="AtlasForecast 4 SLA Reserve Governance Standard",
        footer="Aldercrest Statistical Systems Inc. | PRG-2027 (Effective 2026-12-18)",
        created=PRG_CREATED,
        modified=PRG_MODIFIED,
        producer=PRODUCER,
        font="Liberation Sans",
        header="ALDERCREST STATISTICAL SYSTEMS INC. | PRG-2027",
        page_of=True,
    )
    return out_path


def _build_prior_review_2025(out_dir, pack_stats):
    st = _styles()
    ss = pack_stats["surge"]
    cs = pack_stats["calib"]
    ds = pack_stats["drift"]

    story = [
        Paragraph("ALDERCREST STATISTICAL SYSTEMS INC. | QUANTITATIVE METHODOLOGY GROUP", st["kicker"]),
        Paragraph("AtlasForecast 4 Prior-Cycle Operating Review: FY2025", st["title"]),
        Paragraph(
            "<b>Document ID:</b> QMG-REV-2025-04 &nbsp;&nbsp;|&nbsp;&nbsp; <b>Issue Date:</b> February 12, 2026 "
            "&nbsp;&nbsp;|&nbsp;&nbsp; <b>Author:</b> Charles Anderson, Principal Forecasting Methodologist<br/>"
            "<b>Review Window:</b> January 1, 2025 through December 31, 2025 (Historical Retrospective Only)",
            st["meta"],
        ),
        Paragraph("1. FY2025 Platform Architecture Transition", st["h1"]),
        Paragraph(
            "Calendar year 2025 marked the first full operating year of AtlasForecast 4 following the January 1, 2025 "
            "telemetry storage transition implemented under release v4.1.0. Across the 12-month review window, "
            "production telemetry operated continuously across five Canadian ingestion clusters (Toronto A/B, Montreal, "
            "Calgary, and Vancouver) without unplanned logging interruptions.",
            st["body"],
        ),
        Paragraph(
            "This retrospective review documents realized FY2025 telemetry volumes, cross-sectional calibration activity, "
            "and baseline settlement behavior for internal record-keeping. Forward reserve ceilings and future "
            "semi-annual override determinations are outside the scope of this historical review and are governed "
            "separately by the annual Predictive Risk Governance Standard issued each December.",
            st["body"],
        ),
        Paragraph("2. Realized FY2025 Telemetry and Calibration Summary", st["h1"]),
        Paragraph(
            "Table 1 compiles realized FY2025 operating metrics directly from the post-cutover surge archive, the "
            "finalized calibration calendar, and settled FY2025 baseline drift ledger entries. All figures reflect "
            "historical FY2025 realizations only.",
            st["body"],
        ),
        KeepTogether([
            Paragraph("Table 1. Realized FY2025 Operating Metrics (AtlasForecast 4 Production Archives)", st["h2"]),
            Table(
                [
                    [Paragraph("<b>Operational Metric</b>", st["cell_b"]), Paragraph("<b>Archive Scope</b>", st["cell_b"]),
                     Paragraph("<b>FY2025 Realized Value</b>", st["cell_b"]), Paragraph("<b>Unit</b>", st["cell_b"])],
                    ["Six-hourly surge telemetry windows logged", "Post-cutover 2025 archive", f"{ss['fy2025_windows']:,}", "windows"],
                    ["Realized FY2025 mean surge index", "Post-cutover 2025 archive", f"{ss['fy2025_mean_surge']:.2f}", "index pts"],
                    ["Realized FY2025 95th percentile surge index", "Post-cutover 2025 archive", f"{ss['fy2025_p95_surge']:.2f}", "index pts"],
                    ["Realized FY2025 peak six-hourly surge index", "Post-cutover 2025 archive", f"{ss['fy2025_max_surge']:.2f}", "index pts"],
                    ["Windows exceeding 12.5 index points in FY2025", "Post-cutover 2025 archive", f"{ss['fy2025_exceed_12_5_count']:,}", "windows"],
                    ["Finalized sub-model calibration runs in FY2025", "595 active sub-models", f"{cs['fy2025_calib_runs']:,}", "runs"],
                    ["FY2025 cross-sectional mean absolute deviation", "595 active sub-models", f"{cs['fy2025_mean_abs_du']:.3f}", "DU"],
                    ["FY2025 cross-sectional root-mean-square error", "595 active sub-models", f"{cs['fy2025_rms_du']:.3f}", "DU"],
                    ["Settled FY2025 daily baseline drift observations", "Active workload streams", f"{ds['fy2025_drift_obs']:,}", "stream-days"],
                    ["Realized FY2025 single-day drift dispersion", "Settled 2025 entries", f"{ds['fy2025_drift_sd']:.3f}", "DU"],
                ],
                colWidths=[195, 118, 92, 80],
            ),
        ]),
        PageBreak(),
        Paragraph("3. Operational Governance Observations from FY2025", st["h1"]),
        Paragraph("3.1 Surge Episodes and Compute Provisioning", st["h2"]),
        Paragraph(
            "During FY2025, AtlasForecast 4 recorded transient multi-window surge excursions above 12.5 index points "
            "across both winter demand spikes and autumn batch-recalibration cycles. Platform Reliability Engineering "
            "confirmed that pre-authorized reserve compute pools absorbed elevated inference queues without SLA "
            "penalties whenever override staffing was scheduled ahead of high-exposure review periods.",
            st["body"],
        ),
        Paragraph("3.2 Ensemble Scale and Sub-Model Diversity", st["h2"]),
        Paragraph(
            "By year-end 2025, production coverage expanded across six statistical forecasting families (StateSpace-Kalman, "
            "GradientBoost-Quantile, Spline-Additive, Dynamic-Factor, Copula-Margin, and Bayesian-Regime). Because "
            "sub-models share macroeconomic calendar inputs and regional compute schedules, governance monitoring "
            "tracks cross-sectional common-mode calibration variance across the 595-sub-model error covariance "
            "alongside routine single-model dispersion summaries.",
            st["body"],
        ),
        Paragraph("3.3 Settlement Vintage Restatements", st["h2"]),
        Paragraph(
            "Following the October 2025 deployment of release v4.2.3, delayed client actuals trigger restated ledger "
            "entries alongside original preliminary settlements. Operational reconciliations confirmed that restated "
            "vintages close within five business days of upstream feed delivery and maintain clean auditability across "
            "all five client verticals.",
            st["body"],
        ),
        Spacer(1, 14),
        Paragraph(
            "Prepared by: Charles Anderson, Principal Forecasting Methodologist, Aldercrest Statistical Systems Inc.<br/>"
            "Distribution: Quantitative Risk Committee, Platform Reliability Engineering (February 12, 2026).",
            st["sig"],
        ),
    ]

    out_path = os.path.join(out_dir, "prior_cycle_model_review_2025.pdf")
    officepdf.build(
        out_path,
        story,
        title="AtlasForecast 4 Prior-Cycle Operating Review FY2025",
        author="Charles Anderson",
        subject="Historical FY2025 AtlasForecast 4 Platform Review",
        footer="Aldercrest Statistical Systems Inc. | FY2025 Operating Review (2026-02-12)",
        created=REV_CREATED,
        modified=REV_MODIFIED,
        producer=PRODUCER,
        font="Liberation Sans",
        header="ALDERCREST STATISTICAL SYSTEMS INC. | QMG-REV-2025-04",
        page_of=True,
    )
    return out_path


def build_docs(out_dir, pack_stats):
    p1 = _build_prg_2027(out_dir)
    p2 = _build_prior_review_2025(out_dir, pack_stats)
    return [p1, p2]


if __name__ == "__main__":
    import pack
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.abspath(os.path.join(here, "..", "target"))
    st = pack.build_pack(out)
    paths = build_docs(out, st)
    print("docs.py built:", paths)
