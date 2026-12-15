#!/usr/bin/env python3
"""Generate the two Word-exported PDF documents in task4/target/ via officepdf.py
for Architecture 16 (Stichting Rijnwaard Statistiek, Utrecht, Netherlands):
  1. MRS-2027_monitoring_rule_standard.pdf  (3 pages, authoritative WHAT specification)
  2. rase4_retrospective_review_2025.pdf    (2 pages, non-binding historical 2025 review)

Strictly leak-free: pins every WHAT estimand, population, exclusion, unit conversion,
band cutoff, boundary tie-break, non-additive formula, and deliverable schema without
naming or hinting at any statistical estimation method.
"""
import datetime as dt
import os

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table, TableStyle

import officepdf

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
TARGET_DIR = os.path.join(TASK_DIR, "target")

NAVY = colors.HexColor("#1B365D")
SLATE = colors.HexColor("#4A5568")
LIGHT_BG = colors.HexColor("#F4F7FA")

ST_ORG = ParagraphStyle("Org", fontName="Helvetica-Bold", fontSize=8.5, textColor=NAVY, spaceAfter=2)
ST_TITLE = ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=14.5, textColor=NAVY, spaceAfter=3)
ST_META = ParagraphStyle("Meta", fontName="Helvetica-Oblique", fontSize=8.5, textColor=SLATE, spaceAfter=9)
ST_H2 = ParagraphStyle("H2", fontName="Helvetica-Bold", fontSize=10.8, textColor=NAVY, spaceBefore=9, spaceAfter=3)
ST_BODY = ParagraphStyle("Body", fontName="Helvetica", fontSize=9.3, leading=13, spaceAfter=4.5)
ST_EQ = ParagraphStyle("Eq", fontName="Helvetica-Bold", fontSize=9.8, alignment=1, textColor=NAVY, spaceBefore=4, spaceAfter=6)


def _tbl(data, col_widths_mm):
    t = Table(data, colWidths=[w * mm for w in col_widths_mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.2),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#C5CED8")),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def build_mrs_2027_pdf():
    """7. MRS-2027_monitoring_rule_standard.pdf"""
    story = [
        Paragraph("STICHTING RIJNWAARD STATISTIEK  |  UTRECHT, NETHERLANDS", ST_ORG),
        Paragraph("Monitoring Rule Standard MRS-2027 (Rev. 2)", ST_TITLE),
        Paragraph(
            "Effective 1 January 2027  |  Ratified by Supervisory Methodology Panel: 18 December 2026  |  Chair: Finn Coolen",
            ST_META,
        ),
        Paragraph("1. Purpose, Effective Date, and Scope", ST_H2),
        Paragraph(
            "<b>1.1 Mandate.</b> This standard governs the annual calibration and activation of the Rijnwaard "
            "Automated Anomaly Screening Engine (RASE-4) monitoring rule profile and systemic reserve escalation "
            "dial for the national Dutch interbank clearing rollout commencing 1 January 2027.",
            ST_BODY,
        ),
        Paragraph(
            "<b>1.2 Valuation Cutoff.</b> All statistical estimates supporting the 2027 determination shall be "
            "evaluated as of 31 December 2026 UTC using strictly the three settled historical telemetry archives "
            "specified in Section 2 closed on or before that date. Retrospective operational reviews covering "
            "2025 are archived as historical operating context only and carry no binding authority for 2027 "
            "calibration.",
            ST_BODY,
        ),
        Paragraph(
            "<b>1.3 Authority of Schedules.</b> Where multiple planning tabs appear in "
            "monitoring_dial_schedule_2027.xlsx, the Ratified_Dec2026 schedule exclusively governs the 2027 "
            "determination and supersedes Provisional_Q2_2026 and all earlier 2026 provisional drafts.",
            ST_BODY,
        ),
        Paragraph("2. Settled Input Populations and Record Eligibility", ST_H2),
        Paragraph(
            "<b>2.1 Benchmark Scoring Cohort.</b> Classifier signal calibration covers settled labelled records "
            "in benchmark_cohort_2026.csv with scoring_status equal to SETTLED_LABELLED and non-missing binary "
            "outcome label_y; unlabelled PROVISIONAL_BENCH records are out of scope. Where an eval_id appears "
            "more than once across extraction runs, the record bearing the latest extracted_utc timestamp "
            "governs. All 544 deployed standardized predictors listed in feature_registry_2026.json enter the "
            "full-model population specification, with VEL_SIG_01 designated as the primary velocity indicator.",
            ST_BODY,
        ),
        Paragraph(
            "<b>2.2 Anomaly-Signature Event Archive.</b> Forward novel-signature projections cover live "
            "PRODUCTION events in signature_event_log_2026.csv; shadow load-balancing rows tagged REPLAY_SHADOW "
            "are out of scope. Pre-migration legacy signature tokens (LEG4-XXXXX) are consolidated to their "
            "canonical 8-character codes via signature_crosswalk_2026.tsv before signature tallying.",
            ST_BODY,
        ),
        Paragraph(
            "<b>2.3 Dual-Channel Clearing Stress Archive.</b> Simultaneous extreme breach exposure covers the "
            "combined two-year clearing window archive in dual_channel_stress_telemetry.sqlite (stress_2025_v1 "
            "and stress_2026_v2), evaluated on a consistent native stress unit basis prior to pooling or "
            "marginal rank transformation.",
            ST_BODY,
        ),
        Paragraph("3. Required Population Estimands", ST_H2),
        Paragraph(
            "<b>3.1 Classifier Structural Signal Parameters (beta_1 and gamma).</b> Under the population "
            "544-predictor logistic probability model logit P(Y = 1 | X) = beta_0 + X^T beta over standardized "
            "unit-variance predictors X = (X_1, ..., X_544), calibrate two underlying population model "
            "parameters: (a) beta_1, the conditional structural log-odds slope of VEL_SIG_01 per "
            "one-standard-deviation increase holding all remaining 543 predictors fixed; and (b) gamma, the "
            "population standard deviation of the full 544-predictor linear predictor X^T beta, defined as "
            "sqrt(Var(X^T beta)). The Classifier Signal Gate index is defined as Gate_Cls = beta_1 * gamma.",
            ST_BODY,
        ),
        Paragraph(
            "<b>3.2 Forward Unseen Anomaly-Signature Discovery (U(2.0) and U(3.0)).</b> Taking the 30,000 settled "
            "canonical production events as historical base volume n, forecast the expected number of strictly "
            "previously unseen distinct canonical signature codes (codes with zero occurrences in the 2026 settled "
            "archive) that will appear for the first time during: (a) Phase 1 expansion covering the next 60,000 "
            "production events (t = 2.0 times historical volume), denoted U(2.0); and (b) the full 2027 rollout "
            "covering the next 90,000 production events (t = 3.0 times historical volume), denoted U(3.0). "
            "The Novel-Signature Quarantine Gate index is defined as Gate_Nov = U(3.0).",
            ST_BODY,
        ),
        Paragraph(
            "<b>3.3 Dual-Channel Simultaneous Extreme Breach Exposure (eta and E_dual).</b> Let U = F_A(A) and "
            "V = F_B(B) denote the continuous marginal probability integral transforms of conformed native stress "
            "channels channel_alpha and channel_beta. Calibrate: (a) eta in (0, 1], the upper-tail joint survival "
            "scaling exponent defined by P(U &gt; 1 - p, V &gt; 1 - p) ~ L(p) * p^(1 / eta) as p -&gt; 0 (where L(p) is "
            "slowly varying at zero); and (b) E_dual, the expected annual count of clearing windows out of "
            "M_2027 = 1,000,000 planned 2027 clearing windows in which both channels simultaneously exceed their "
            "respective 99.98th marginal percentiles (marginal exceedance level p* = 0.0002 per channel), defined "
            "as E_dual = 1,000,000 * P(U &gt; 0.9998, V &gt; 0.9998). The Dual-Channel Concurrency Gate index is "
            "Gate_Tail = E_dual.",
            ST_BODY,
        ),
        Paragraph(
            "<b>3.4 Calibration Audit Documentation.</b> Each calibrated specification shall be documented in "
            "the accompanying calibration workbook with archive conformation counts, empirical validation "
            "against the historical archives, and sensitivity comparisons against alternative statistical "
            "specifications.",
            ST_BODY,
        ),
        KeepTogether([
            Paragraph("4. Monitoring Rule Classification and Non-Additive Escalation Formula", ST_H2),
            Paragraph(
                "<b>4.1 Ratified Control Bands.</b> Each control gate and the overarching systemic reserve "
                "escalation dial is assigned to one of three ordered operating bands using inclusive lower "
                "boundaries (strictly below L1 assigns Band-1 / Dial-A; L1 &lt;= value &lt; L2 assigns Band-2 / "
                "Dial-B; value &gt;= L2 assigns Band-3 / Dial-C).",
                ST_BODY,
            ),
            Spacer(1, 3),
            _tbl(
                [
                    ["Control", "Metric", "Band-1 / Dial-A (< L1)", "Band-2 / Dial-B ([L1, L2))", "Band-3 / Dial-C (>= L2)"],
                    ["Gate_Cls", "beta_1 * gamma", "< 1.55 (Standard)", "1.55 to < 2.75 (Elevated)", ">= 2.75 (Maximum)"],
                    ["Gate_Nov", "U(3.0) codes", "< 24,000 (Routine)", "24,000 to < 32,000 (Expanded)", ">= 32,000 (Surge-Quarantine)"],
                    ["Gate_Tail", "E_dual / 1M win", "< 9.5 (Passive)", "9.5 to < 21.0 (Active-Breaker)", ">= 21.0 (Hard-Lockout)"],
                    ["Dial_Sys", "I_sys index", "< 5.10 (Dial-A Baseline)", "5.10 to < 7.95 (Dial-B Elevated)", ">= 7.95 (Dial-C Full)"],
                ],
                [22, 28, 38, 44, 42],
            ),
            Spacer(1, 5),
        ]),
        Paragraph(
            "<b>4.2 Systemic Reserve Escalation Index.</b> The overarching systemic dial index I_sys combines the "
            "three independent gate inputs non-additively on unrounded intermediate estimates:",
            ST_BODY,
        ),
        Paragraph(
            "I_sys = (Gate_Cls)^0.70 * (Gate_Nov / 10,000)^0.65 * (1 + Gate_Tail / 10)^0.75",
            ST_EQ,
        ),
        Paragraph(
            "Display rounding shall be applied only after classification. No cross-gate netting is permitted; "
            "the committed 2027 Monitoring Rule Profile consists of all three gate classifications together with "
            "the resulting Systemic Reserve Escalation Dial.",
            ST_BODY,
        ),
        Paragraph("5. Required Deliverables and Output Schema", ST_H2),
        Paragraph(
            "<b>5.1 Production Rule Configuration (JSON).</b> Automated clearing gateways ingest a single UTF-8 "
            "JSON configuration file holding as_of_date, standard_reference (MRS-2027), rule_profile (mapping "
            "Gate_Cls, Gate_Nov, Gate_Tail to committed band labels and numeric indices), systemic_dial (committed "
            "dial label and I_sys), and forecasts (beta_1, gamma, U_2x, U_3x, eta, E_dual) alongside rejected "
            "alternative classifications.",
            ST_BODY,
        ),
        Paragraph(
            "<b>5.2 Calibration Audit Workbook (Excel).</b> The accompanying multi-tab Excel workbook shall open "
            "on the final monitoring rule determination and reconcile every forecast, gate index, and I_sys "
            "calculation with live spreadsheet formulas tied directly to the conformed archive summaries.",
            ST_BODY,
        ),
    ]

    out_pdf = os.path.join(TARGET_DIR, "MRS-2027_monitoring_rule_standard.pdf")
    created = dt.datetime(2026, 12, 18, 15, 10, 12, tzinfo=dt.timezone.utc)
    modified = dt.datetime(2026, 12, 18, 15, 14, 38, tzinfo=dt.timezone.utc)
    officepdf.build(
        out_pdf, story,
        title="Monitoring Rule Standard MRS-2027 (Rev. 2)",
        author="Finn Coolen",
        subject="2027 RASE-4 Monitoring Rule Calibration Standard",
        footer="Stichting Rijnwaard Statistiek  |  MRS-2027 Rev. 2  |  Effective 1 January 2027",
        created=created,
        modified=modified,
        page_of=True,
    )
    return out_pdf


def build_retrospective_2025_pdf():
    """8. rase4_retrospective_review_2025.pdf (historical context only)"""
    story = [
        Paragraph("STICHTING RIJNWAARD STATISTIEK  |  STATISTICAL INFRASTRUCTURE GROUP", ST_ORG),
        Paragraph("RASE-4 Retrospective Operations Review: Calendar Year 2025", ST_TITLE),
        Paragraph(
            "Issued: 19 March 2026  |  Author: Benthe Gellemeyer  |  Status: Historical Context Only (Non-Binding for 2027)",
            ST_META,
        ),
        Paragraph("1. Scope and Non-Binding Notice", ST_H2),
        Paragraph(
            "This retrospective report summarizes clearing gateway availability, legacy alert queues, and "
            "infrastructure upgrades executed during calendar year 2025 under the legacy RASE-3.8 engine prior to "
            "the January 2026 RASE-4 architecture cutover. Figures recorded below reflect historical 2025 "
            "operating volumes and pre-cutover storage layouts and carry no binding authority for 2027 calibration "
            "under Monitoring Rule Standard MRS-2027.",
            ST_BODY,
        ),
        KeepTogether([
            Paragraph("2. Summary of 2025 Screening Operations", ST_H2),
            Paragraph(
                "Across 2025, Dutch interbank clearing hubs (Amsterdam, Rotterdam, Utrecht, and Eindhoven) executed "
                "418,400 payment settlement batches under the legacy 380-feature scoring pipeline, sampled into "
                "30,000 aggregated dual-channel clearing stress monitoring windows for infrastructure tracking. "
                "Monthly alert review queues averaged 1,410 escalated alerts per month with a median analyst triage "
                "turnaround of 19.4 minutes. Peak quarterly throughput occurred in Q4 2025 following SEPA Instant "
                "mandate expansion.",
                ST_BODY,
            ),
            Spacer(1, 3),
            _tbl(
                [
                    ["2025 Quarter", "Settlement Batches", "Legacy Escalations", "Median Triage (min)", "Gateway Availability"],
                    ["2025 Q1", "98,620", "3,940", "20.8", "99.961%"],
                    ["2025 Q2", "102,410", "4,115", "19.9", "99.974%"],
                    ["2025 Q3", "104,890", "4,280", "18.7", "99.958%"],
                    ["2025 Q4", "112,480", "4,585", "18.2", "99.969%"],
                ],
                [30, 36, 36, 36, 36],
            ),
            Spacer(1, 5),
        ]),
        Paragraph("3. Architecture Transitions Completed for 2026", ST_H2),
        Paragraph(
            "Three platform upgrades entered service in January 2026 ahead of the full national RASE-4 rollout: "
            "(1) feature telemetry expanded from 380 legacy indicators to 544 standardized predictors tracked in "
            "feature_registry_2026.json; (2) anomaly signature logging migrated from LEG4-XXXXX tokens to "
            "8-character canonical RW-XXXXXX hashes on 18 January 2026; and (3) dual-channel clearing stress "
            "telemetry retired the 100x bp100 scaled table in favor of native-unit storage in stress_2026_v2.",
            ST_BODY,
        ),
        Paragraph(
            "Independent 2027 monitoring rule calibration will be performed from the closed historical "
            "production archives after 31 December 2026 in accordance with MRS-2027.",
            ST_BODY,
        ),
    ]

    out_pdf = os.path.join(TARGET_DIR, "rase4_retrospective_review_2025.pdf")
    created = dt.datetime(2026, 3, 19, 11, 25, 4, tzinfo=dt.timezone.utc)
    modified = dt.datetime(2026, 3, 19, 11, 29, 18, tzinfo=dt.timezone.utc)
    officepdf.build(
        out_pdf, story,
        title="RASE-4 Annual Retrospective Operations Review (FY2025)",
        author="Benthe Gellemeyer",
        subject="Historical FY2025 RASE-3.8 Operations Context",
        footer="Stichting Rijnwaard Statistiek  |  FY2025 Retrospective Operations Review",
        created=created,
        modified=modified,
        page_of=True,
    )
    return out_pdf


def build_docs():
    os.makedirs(TARGET_DIR, exist_ok=True)
    p1 = build_mrs_2027_pdf()
    p2 = build_retrospective_2025_pdf()
    print(f"docs.py: wrote 2 Word-exported PDFs to {TARGET_DIR}")
    return [p1, p2]


if __name__ == "__main__":
    build_docs()
