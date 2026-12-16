#!/usr/bin/env python3
"""
docs.py -- Generates all governing documents, track registers, operational notes,
and unlabelled document/workbook distractors for task4 (Architecture 18:
Yarra Predictive Systems Pty Ltd, MERIDIAN-9 / SAP-2027).

CRITICAL DESIGN RULE:
  SAP-2027_statistical_assurance_policy.pdf contains ZERO textbook estimand
  equations and ZERO "do not use X" method caveats. It pins operational WHAT
  definitions, archive eligibility, combination rule, and ratified track lines.
"""
import datetime as dt
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, Spacer, Table, TableStyle

import officepdf
import postprocess
from pack import PACK_TIMESTAMPS


def _styles():
    navy = colors.HexColor("#1B365D")
    slate = colors.HexColor("#334155")
    body = ParagraphStyle("Body", fontName="Helvetica", fontSize=9.3, leading=13.0, textColor=colors.HexColor("#1E293B"), spaceAfter=5)
    h1 = ParagraphStyle("H1", fontName="Helvetica-Bold", fontSize=14.5, leading=18.0, textColor=navy, spaceAfter=4)
    h2 = ParagraphStyle("H2", fontName="Helvetica-Bold", fontSize=10.8, leading=14.0, textColor=navy, spaceBefore=8, spaceAfter=3)
    sub = ParagraphStyle("Sub", fontName="Helvetica", fontSize=8.6, leading=11.5, textColor=slate, spaceAfter=7)
    tbl_h = ParagraphStyle("TH", fontName="Helvetica-Bold", fontSize=8.5, leading=10.5, textColor=navy)
    tbl_c = ParagraphStyle("TC", fontName="Helvetica", fontSize=8.4, leading=10.5, textColor=colors.HexColor("#1E293B"))
    return {"body": body, "h1": h1, "h2": h2, "sub": sub, "th": tbl_h, "tc": tbl_c, "navy": navy}


def write_sap2027_pdf(out_dir):
    st = _styles()
    story = [
        Paragraph("<b>YARRA PREDICTIVE SYSTEMS PTY LTD</b>", st["sub"]),
        Paragraph("<b>Statistical Assurance Policy SAP-2027</b>", st["h1"]),
        Paragraph(
            "MERIDIAN-9 Automated Settlement Screening Rollout Governance | Policy Ref: SAP-2027-R1 | "
            "Issued: 20 November 2026 | Effective: 1 January 2027 | Valuation As-Of: 31 December 2026 | "
            "Owner: Cynthia Roth, Chief Risk and Statistical Assurance Officer (Melbourne, VIC)",
            st["sub"],
        ),
        Paragraph("<b>1. Purpose, Valuation Date, and Governing Authority</b>", st["h2"]),
        Paragraph(
            "1.1 Scope and Valuation Date. This policy governs the pre-launch statistical assurance review for the "
            "January 2027 production rollout of MERIDIAN-9 across Yarra Predictive Systems' four Australian clearing hubs "
            "(MEL-01, SYD-02, BNE-03, PER-04). All forecasts, archive conformations, and rollout determinations are "
            "evaluated as of 31 December 2026 in Australian Dollars (AUD) for submission to External Risk Assurance.",
            st["body"],
        ),
        Paragraph(
            "1.2 Calibration Authority and Excluded Records. Only settled 2026 MERIDIAN-9 operating archives listed in "
            "Section 2 carry calibration authority under SAP-2027. Prior-generation platform reviews, commercial "
            "procurement schedules, and general operational support logs are background context only and must not enter "
            "2027 forecasts.",
            st["body"],
        ),
        Paragraph(
            "1.3 Track Schedule Authority. Rollout posture boundaries, SLA reserve funding tiers, and unit breach "
            "penalties are governed exclusively by the Ratified_Nov2026 worksheet of deployment_tracks_2027.xlsx "
            "(ratified 18 November 2026). The archived Provisional_Aug2026 worksheet is superseded and carries no authority.",
            st["body"],
        ),
        Paragraph("<b>2. Eligible 2026 Archives and Conformation Rules</b>", st["h2"]),
        Paragraph(
            "2.1 Pipeline Execution Archive. Compute telemetry in pipeline_cycle_profiles_2026.csv is matched to "
            "pipeline_registry_2026.tsv on (run_id, run_revision). Only runs with run_status = COMPLETED at their highest "
            "recorded run_revision are eligible; ABORTED partial runs and SUPERSEDED revisions are excluded prior to estimation.",
            st["body"],
        ),
        Paragraph(
            "2.2 Shadow Screening Archive. All settled 2026 rotating 3-model shadow evaluations in "
            "shadow_triple_scores_2026.csv covering the nine active models in model_calibration_registry_2026.json are "
            "eligible once expressed on a uniform [0, 1] probability scale across 2026 scoring-service releases.",
            st["body"],
        ),
        Paragraph(
            "2.3 Batch Settlement Archive and 2027 Stress Roster. Historical transaction covariates in "
            "batch_transaction_features_2026.csv are linked to batch_settlement_audits_2026.sqlite (table "
            "batch_audit_totals) on batch_id, retaining strictly the latest audit_version (audit_status = FINALIZED) per "
            "batch and excluding SUPERSEDED_PRELIM preliminary records. Forward 2027 breach forecasts are evaluated across "
            "all scheduled stress batches in scheduled_2027_stress_batches.csv.",
            st["body"],
        ),
        Paragraph("<b>3. Operational 2027 Forecast Targets</b>", st["h2"]),
        Paragraph(
            "3.1 Synchronized Peak Compute Load (P_sync) and Compute Peak Factor (kappa_sync). Each cycle step's active "
            "pipeline load is measured net of cluster standby daemon overhead (active_cu = total_cu minus the run's "
            "standby_cu from pipeline_registry_2026.tsv, retained signed without zero-clipping). Under 2027 unified "
            "production scheduling, pipeline executions run on a single synchronized cycle clock rather than experiencing "
            "run-specific cycle-timing shifts. Forecast P_sync (in Compute Units, CU): the maximum over the normalized "
            "cycle clock of the population-mean underlying active compute profile under synchronized scheduling, net of "
            "transient step-level measurement noise. Report the Compute Peak Factor kappa_sync = P_sync / P_bar_hist, "
            "where P_bar_hist is the grand mean active compute load across all completed 2026 observations.",
            st["body"],
        ),
        Paragraph(
            "3.2 Unified 9-Model Anomaly Capture (C_9) and Brier Skill Score (BSS_9). Whereas 2026 shadow runs logged "
            "only rotating 3-model subsets per transaction, 2027 production executes all nine calibrated MERIDIAN-9 "
            "models (M01 through M09) concurrently on every transaction. Forecast the population out-of-sample Top-10% "
            "Capture Rate C_9, the share of all true settlement anomalies captured within the highest-risk 10% of "
            "transactions ranked by the optimal unified 9-model combined probability, and the corresponding Brier Skill "
            "Score BSS_9 evaluated against the unconditional 10% target base rate (reference Brier score 0.09).",
            st["body"],
        ),
        Paragraph(
            "3.3 Expected 2027 Stress-Batch SLA Breaches (E[N_breach]) and Expected Excess Exceptions (E[Excess]). Each "
            "scheduled 2027 stress batch contains 60 settlement transactions. A stress batch breaches its clearing SLA if "
            "45 or more transactions (at least 75%) incur a settlement exception; excess exceptions for batch b equal "
            "max(0, K_b - 44). From the settled 2026 transaction covariates and finalized batch exception totals, forecast "
            "the total expected number of breaching batches E[N_breach] across the 200 scheduled 2027 stress batches and "
            "the total expected excess exceptions E[Excess] across those 200 batches.",
            st["body"],
        ),
        Paragraph(
            "3.4 Empirical Consistency Requirement. Every statistical specification adopted for Sections 3.1 through 3.3 "
            "must be checked for empirical consistency against the settled 2026 archives.",
            st["body"],
        ),
        PageBreak(),
        Paragraph("<b>4. Rollout Authorization, Operating Axes, and Deliverables</b>", st["h2"]),
        Paragraph(
            "4.1 Compute Posture Determination. Compute_Peak_Factor (= kappa_sync) is evaluated unrounded against the "
            "Ratified_Nov2026 boundaries with inclusive lower bounds: strictly below 2.00 selects Standard Compute; "
            "at least 2.00 and strictly below 2.95 selects Burst-Elastic Compute; 2.95 or above selects Dedicated-Peak Compute.",
            st["body"],
        ),
        Paragraph(
            "4.2 Annual SLA Loss Exposure and Reserve Tier. Unmitigated annual SLA loss exposure is computed from "
            "unrounded Section 3.2 and Section 3.3 point estimates as Annual_SLA_Exposure_M = (1 - C_9) * E[N_breach] * "
            "AUD 0.25M, where AUD 0.25M (AUD 250,000) is the ratified SLA penalty per unmitigated breaching stress batch. "
            "Evaluated unrounded with inclusive lower bounds: strictly below AUD 5.40M selects Tier-1 Standard Reserve "
            "(AUD 5.0M funded); at least AUD 5.40M and strictly below AUD 7.75M selects Tier-2 Elevated SLA Reserve "
            "(AUD 7.5M funded); AUD 7.75M or above triggers Tier-3 Containment / Hold.",
            st["body"],
        ),
    ]

    tbl_data = [
        [Paragraph("<b>Operating Axis</b>", st["th"]), Paragraph("<b>Band 0</b>", st["th"]), Paragraph("<b>Band 1</b>", st["th"]), Paragraph("<b>Band 2</b>", st["th"])],
        [
            Paragraph("Compute Posture<br/>(kappa_sync)", st["tc"]),
            Paragraph("&lt; 2.00<br/>Standard Compute", st["tc"]),
            Paragraph("2.00 to &lt; 2.95<br/>Burst-Elastic Compute", st["tc"]),
            Paragraph("&gt;= 2.95<br/>Dedicated-Peak Compute", st["tc"]),
        ],
        [
            Paragraph("Annual SLA Exposure<br/>(AUD M)", st["tc"]),
            Paragraph("&lt; AUD 5.40M<br/>Tier-1 Standard Reserve (AUD 5.0M)", st["tc"]),
            Paragraph("AUD 5.40M to &lt; AUD 7.75M<br/>Tier-2 Elevated SLA Reserve (AUD 7.5M)", st["tc"]),
            Paragraph("&gt;= AUD 7.75M<br/>Tier-3 Containment / Hold", st["tc"]),
        ],
    ]
    tbl = Table(tbl_data, colWidths=[115, 120, 130, 125])
    tbl.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(KeepTogether([Spacer(1, 4), tbl, Spacer(1, 6)]))
    story.append(Paragraph(
        "4.3 Rollout Authorization Rule. The January 2027 MERIDIAN-9 rollout is AUTHORIZED if and only if "
        "Annual_SLA_Exposure_M is strictly below AUD 7.75M (Tier-1 or Tier-2), paired with the Section 4.1 compute "
        "posture. If Annual_SLA_Exposure_M reaches or exceeds AUD 7.75M, rollout is HELD IN CONTAINMENT regardless "
        "of compute posture.",
        st["body"],
    ))
    story.append(Paragraph(
        "4.4 Required Assurance Deliverables. Submit (a) a machine-readable JSON configuration file carrying the "
        "rollout determination, compute posture, SLA reserve tier, operating-axis figures, and all six Section 3 "
        "statistical forecasts, and (b) an Excel audit workbook opening on the executive mandate summary with live "
        "formulas reconciling every reported estimate to the conformed 2026 archives.",
        st["body"],
    ))

    out_path = Path(out_dir) / "SAP-2027_statistical_assurance_policy.pdf"
    ts = PACK_TIMESTAMPS["SAP-2027_statistical_assurance_policy.pdf"]
    officepdf.build(
        str(out_path),
        story,
        title="Statistical Assurance Policy SAP-2027",
        author="Cynthia Roth",
        subject="MERIDIAN-9 2027 Statistical Assurance Governance",
        footer="Yarra Predictive Systems Pty Ltd | Policy SAP-2027-R1",
        created=ts - dt.timedelta(hours=3, minutes=17),
        modified=ts,
        page_of=True,
    )


def write_deployment_tracks_xlsx(out_dir):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Ratified_Nov2026"

    navy_fill = PatternFill("solid", fgColor="1B365D")
    sub_fill = PatternFill("solid", fgColor="E2E8F0")
    white_bold = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    hdr_font = Font(name="Calibri", size=12, bold=True, color="1B365D")
    bold_font = Font(name="Calibri", size=10, bold=True, color="1E293B")
    reg_font = Font(name="Calibri", size=10, color="1E293B")
    thin = Side(style="thin", color="CBD5E1")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    ws["A1"] = "MERIDIAN-9 2027 Deployment Tracks and Reserve Schedule (Ratified 18 November 2026)"
    ws["A1"].font = hdr_font
    ws["A2"] = "Governing Schedule under SAP-2027 Section 1.3 | Currency: AUD | Effective: 1 January 2027"
    ws["A2"].font = Font(name="Calibri", size=9, italic=True, color="475569")

    ws["A4"] = "Compute Posture Track Boundaries (Compute_Peak_Factor = kappa_sync, inclusive lower bounds)"
    ws["A4"].font = bold_font
    c_hdrs = ["Posture_Code", "Posture_Label", "Lower_Inclusive", "Upper_Exclusive", "Cluster_Provisioning_Mode"]
    for idx, h in enumerate(c_hdrs, 1):
        c = ws.cell(5, idx, h)
        c.fill = navy_fill
        c.font = white_bold
        c.border = bdr
    c_rows = [
        ("CP-0", "Standard Compute", 0.00, 2.00, "Fixed baseline nodes across MEL-01/SYD-02/BNE-03/PER-04"),
        ("CP-1", "Burst-Elastic Compute", 2.00, 2.95, "Baseline pool plus elastic autoscaling burst reserve"),
        ("CP-2", "Dedicated-Peak Compute", 2.95, None, "Pre-allocated dedicated peak capacity across all hubs"),
    ]
    for r_i, row in enumerate(c_rows, 6):
        for c_i, val in enumerate(row, 1):
            cell = ws.cell(r_i, c_i, val)
            cell.font = reg_font
            cell.border = bdr
            if c_i in (3, 4) and val is not None:
                cell.number_format = "0.00"

    ws["A11"] = "Annual SLA Loss Exposure & Reserve Tier Boundaries (AUD Millions, inclusive lower bounds)"
    ws["A11"].font = bold_font
    r_hdrs = ["Reserve_Code", "Reserve_Tier_Label", "Exposure_Lower_AUD_M", "Exposure_Upper_AUD_M", "Funded_Reserve_AUD_M", "Rollout_Status"]
    for idx, h in enumerate(r_hdrs, 1):
        c = ws.cell(12, idx, h)
        c.fill = navy_fill
        c.font = white_bold
        c.border = bdr
    r_rows = [
        ("RT-1", "Tier-1 Standard Reserve", 0.00, 5.40, 5.00, "AUTHORIZED"),
        ("RT-2", "Tier-2 Elevated SLA Reserve", 5.40, 7.75, 7.50, "AUTHORIZED"),
        ("RT-3", "Tier-3 Containment / Hold", 7.75, None, 0.00, "HELD_IN_CONTAINMENT"),
    ]
    for r_i, row in enumerate(r_rows, 13):
        for c_i, val in enumerate(row, 1):
            cell = ws.cell(r_i, c_i, val)
            cell.font = reg_font
            cell.border = bdr
            if c_i in (3, 4, 5) and val is not None:
                cell.number_format = "0.00"

    ws["A18"] = "Ratified Policy Parameters"
    ws["A18"].font = bold_font
    p_hdrs = ["Parameter", "Value", "Units", "Authority_Clause"]
    for idx, h in enumerate(p_hdrs, 1):
        c = ws.cell(19, idx, h)
        c.fill = sub_fill
        c.font = bold_font
        c.border = bdr
    p_rows = [
        ("Unmitigated SLA breach unit penalty", 0.25, "AUD Millions per breaching stress batch", "SAP-2027 Section 4.2"),
        ("Top-decile anomaly capture cutoff", 0.10, "Proportion of transactions", "SAP-2027 Section 3.2"),
        ("Reference unconditional anomaly base rate", 0.10, "Proportion of transactions", "SAP-2027 Section 3.2"),
        ("Scheduled 2027 stress batch size", 60, "Transactions per batch", "SAP-2027 Section 3.3"),
        ("Stress batch SLA breach threshold", 45, "Exceptions per batch (75%)", "SAP-2027 Section 3.3"),
    ]
    for r_i, row in enumerate(p_rows, 20):
        for c_i, val in enumerate(row, 1):
            cell = ws.cell(r_i, c_i, val)
            cell.font = reg_font
            cell.border = bdr
            if c_i == 2:
                cell.number_format = "0.00" if isinstance(val, float) else "#,##0"

    for col, w in [("A", 36), ("B", 30), ("C", 22), ("D", 22), ("E", 48), ("F", 24)]:
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "A6"

    # Superseded Provisional_Aug2026 worksheet
    ws2 = wb.create_sheet("Provisional_Aug2026")
    ws2["A1"] = "ARCHIVED DRAFT: MERIDIAN-9 Provisional Tracks (14 August 2026 - Superseded by Ratified_Nov2026)"
    ws2["A1"].font = Font(name="Calibri", size=11, bold=True, color="991B1B")
    ws2["A3"] = "Status: Working draft archived upon November 2026 schedule ratification."
    ws2["A3"].font = Font(name="Calibri", size=9, italic=True, color="64748B")
    for idx, h in enumerate(["Axis", "Band_0_Upper", "Band_1_Upper", "Draft_Unit_Penalty_AUD_M", "Draft_Note"], 1):
        c = ws2.cell(5, idx, h)
        c.fill = sub_fill
        c.font = bold_font
        c.border = bdr
    d_rows = [
        ("Compute_Peak_Factor", 1.80, 2.50, None, "August working cutoffs"),
        ("Annual_SLA_Exposure_M", 4.20, 6.10, 0.22, "August working reserve boundaries and AUD 220k penalty"),
    ]
    for r_i, row in enumerate(d_rows, 6):
        for c_i, val in enumerate(row, 1):
            cell = ws2.cell(r_i, c_i, val)
            cell.font = reg_font
            cell.border = bdr
            if c_i in (2, 3, 4) and val is not None:
                cell.number_format = "0.00"
    for col, w in [("A", 28), ("B", 16), ("C", 16), ("D", 24), ("E", 48)]:
        ws2.column_dimensions[col].width = w

    out_path = Path(out_dir) / "deployment_tracks_2027.xlsx"
    wb.save(str(out_path))
    ts = PACK_TIMESTAMPS["deployment_tracks_2027.xlsx"]
    postprocess.normalize_ooxml(
        str(out_path),
        creator="Cynthia Roth",
        last_by="Cynthia Roth",
        created="2026-08-14T03:12:05Z",
        modified=ts.strftime("%Y-%m-%dT%H:%M:%SZ"),
        title="MERIDIAN-9 2027 Deployment Tracks Register",
        excel=True,
        company="Yarra Predictive Systems Pty Ltd",
    )


def write_text_notes(out_dir):
    release_notes = """YARRA PREDICTIVE SYSTEMS PTY LTD
MERIDIAN-9 Platform Engineering Changelog (2026)
Maintainer: Joshua Nguyen, Lead Clearing Systems Engineer (Melbourne)
Last Updated: 2026-12-09

v9.1.2 (2026-01-02)
- Initial production shadow deployment across MEL-01, SYD-02, BNE-03, and PER-04.
- Pipeline lifecycle tracking logs run_revision and run_status (COMPLETED, SUPERSEDED, ABORTED) for all collector runs.
- Shadow scoring service emits model anomaly probabilities on the legacy 0 to 100 percentage scale.
- Settlement audit store initializes append-only audit_version tracking (SUPERSEDED_PRELIM and FINALIZED) for post-close restatements.

v9.1.4 (2026-02-18)
- Tuned collector retry backoff window for mid-cycle telemetry timeouts on regional clusters. No schema change.

v9.2.0 (2026-04-01)
- Standardized shadow scoring service output from percentage points (0 to 100) to native decimal probabilities [0, 1] effective 2026-04-01 00:00 UTC.
- Historical pre-cutover shadow records remain stored in their original percentage units.

v9.2.3 (2026-07-15)
- Improved telemetry heartbeat reliability across Brisbane and Perth clearing nodes. No schema change.

v9.3.1 (2026-10-12)
- Reduced clearing-window audit finalization latency for late counterparty confirmations. No change to audit_version semantics.

v9.3.4 (2026-12-09)
- Froze 2026 production export schemas ahead of year-end close.
"""
    (Path(out_dir) / "meridian9_changelog_2026.txt").write_text(release_notes, encoding="utf-8")

    correspondence = """From: Cynthia Roth <c.roth@yarrapredictive.com.au>
To: Teresa Foster <t.foster@yarrapredictive.com.au>
Cc: Patrick Tate <p.tate@externalassurance.com.au>
Date: 2026-11-19 14:22 AEDT
Subject: Ratification of November 2026 MERIDIAN-9 Schedule

Teresa,

Following yesterday's Risk Governance sign-off, the Ratified_Nov2026 schedule in deployment_tracks_2027.xlsx is now
binding for the January 2027 MERIDIAN-9 rollout determination. Please keep Provisional_Aug2026 in the workbook only
as an archived audit record of the August working draft; none of the August cutoffs or the draft AUD 220k penalty
apply.

Policy SAP-2027-R1 will be published tomorrow to lock the review scope ahead of Patrick Tate's external assurance
sign-off in early January.

Regards,
Cynthia Roth
Chief Risk and Statistical Assurance Officer

------------------------------------------------------------------------

From: Teresa Foster <t.foster@yarrapredictive.com.au>
To: Cynthia Roth <c.roth@yarrapredictive.com.au>
Cc: Patrick Tate <p.tate@externalassurance.com.au>
Date: 2026-11-20 16:08 AEDT
Subject: Re: Ratification of November 2026 MERIDIAN-9 Schedule

Understood, Cynthia. Risk Finance has updated the 2027 reserve budget templates to match Ratified_Nov2026, and we
will hold binding January cluster commitments until External Risk Assurance receives the final rollout configuration
and backing audit workbook after year-end close.

Teresa Foster
Head of Quantitative Risk Finance
"""
    (Path(out_dir) / "governance_correspondence_nov2026.txt").write_text(correspondence, encoding="utf-8")


def write_distractor_docs(out_dir):
    """Write unlabelled distractors: meridian8_2025_postmortem.pdf and compute_vendor_tariffs_2026.xlsx."""
    st = _styles()
    story = [
        Paragraph("<b>YARRA PREDICTIVE SYSTEMS PTY LTD</b>", st["sub"]),
        Paragraph("<b>MERIDIAN-8 Legacy Platform 2025 Annual Postmortem</b>", st["h1"]),
        Paragraph(
            "Document Ref: OPS-PM-2025-09 | Prepared: 19 February 2026 | Author: Edgar Clark, Principal Systems Architect | "
            "2025 Operations Retrospective",
            st["sub"],
        ),
        Paragraph("<b>1. 2025 Legacy Capacity Summary</b>", st["h2"]),
        Paragraph(
            "During calendar year 2025, legacy MERIDIAN-8 processed routine settlement queues on four regional clusters "
            "using a single-stage batch scheduler and a four-model legacy rule engine. Average utilization across Melbourne "
            "and Sydney peaked at 164 CU during EOFY reconciliation in June 2025, with three short maintenance failover events "
            "attributed to legacy message-broker memory pressure.",
            st["body"],
        ),
        Paragraph("<b>2. Incident Review and Platform Decommissioning</b>", st["h2"]),
        Paragraph(
            "Incident INC-2025-041 (14 May 2025, MEL-01): a stale cache invalidation delayed evening batch clearing by 22 "
            "minutes without triggering counterparty SLA penalties. Incident INC-2025-088 (29 September 2025, BNE-03): "
            "network transit rerouting elevated queue latency during a regional link cutover. All MERIDIAN-8 scheduler "
            "and scoring nodes were retired upon the January 2026 cutover to MERIDIAN-9 shadow operations.",
            st["body"],
        ),
        Paragraph("<b>3. Decommissioning Sign-Off and Archive Retention</b>", st["h2"]),
        Paragraph(
            "Final reconciliation of 2025 MERIDIAN-8 settlement ledgers closed on 28 January 2026 across all four "
            "regional clearing hubs with zero unresolved counterparty disputes. Legacy rule-engine snapshots, message-queue "
            "configs, and EOFY capacity logs were moved to cold compliance storage under seven-year statutory retention. "
            "Platform Engineering handed over the retired cluster rack inventory to Melbourne Infrastructure Operations "
            "on 12 February 2026 for hardware repurposing prior to next-year production capacity provisioning.",
            st["body"],
        ),
    ]
    pdf_path = Path(out_dir) / "meridian8_2025_postmortem.pdf"
    ts_pdf = PACK_TIMESTAMPS["meridian8_2025_postmortem.pdf"]
    officepdf.build(
        str(pdf_path),
        story,
        title="MERIDIAN-8 2025 Annual Postmortem",
        author="Edgar Clark",
        subject="Legacy Platform Retrospective",
        footer="Yarra Predictive Systems Pty Ltd | OPS-PM-2025-09",
        created=ts_pdf - dt.timedelta(days=2, hours=1),
        modified=ts_pdf,
        page_of=True,
    )

    # Distractor #2: compute_vendor_tariffs_2026.xlsx
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Cloud_Tariff_Quotes_2026"
    navy_fill = PatternFill("solid", fgColor="1E3A5F")
    white_bold = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    reg_font = Font(name="Calibri", size=10, color="1E293B")
    thin = Side(style="thin", color="CBD5E1")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    ws["A1"] = "Australian Cloud Infrastructure Vendor Tariff Quotes (November 2026 Procurement Review)"
    ws["A1"].font = Font(name="Calibri", size=12, bold=True, color="1E3A5F")
    ws["A2"] = "Compiled by Peggy Martin, Cloud Procurement (Melbourne) | FY2027 Infrastructure Rate Card Quotes"
    ws["A2"].font = Font(name="Calibri", size=9, italic=True, color="64748B")

    hdrs = ["Vendor", "Region", "Instance_Class", "Capacity_CU", "OnDemand_AUD_Hr", "Reserved_1Yr_AUD_Hr", "Burst_Surcharge_Pct"]
    for idx, h in enumerate(hdrs, 1):
        c = ws.cell(4, idx, h)
        c.fill = navy_fill
        c.font = white_bold
        c.border = bdr
    rows = [
        ("SouthernCross Cloud", "ap-southeast-2 (SYD)", "c7m-16xlarge", 64, 4.85, 3.12, 0.18),
        ("SouthernCross Cloud", "ap-southeast-4 (MEL)", "c7m-16xlarge", 64, 4.92, 3.18, 0.18),
        ("SouthernCross Cloud", "ap-southeast-4 (MEL)", "c7m-32xlarge", 128, 9.70, 6.24, 0.15),
        ("Tasman Compute Pty", "au-east-syd", "hc-compute-64", 64, 4.68, 2.98, 0.22),
        ("Tasman Compute Pty", "au-south-mel", "hc-compute-128", 128, 9.25, 5.95, 0.20),
        ("Kangaroo Grid Services", "au-west-per", "std-node-48", 48, 3.80, 2.55, 0.25),
        ("Kangaroo Grid Services", "au-north-bne", "std-node-96", 96, 7.45, 4.92, 0.21),
    ]
    for r_i, row in enumerate(rows, 5):
        for c_i, val in enumerate(row, 1):
            cell = ws.cell(r_i, c_i, val)
            cell.font = reg_font
            cell.border = bdr
            if c_i in (5, 6):
                cell.number_format = "$#,##0.00"
            elif c_i == 7:
                cell.number_format = "0.0%"
    for col, w in [("A", 24), ("B", 24), ("C", 18), ("D", 14), ("E", 18), ("F", 20), ("G", 20)]:
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "A5"

    xlsx_path = Path(out_dir) / "compute_vendor_tariffs_2026.xlsx"
    wb.save(str(xlsx_path))
    ts_x = PACK_TIMESTAMPS["compute_vendor_tariffs_2026.xlsx"]
    postprocess.normalize_ooxml(
        str(xlsx_path),
        creator="Peggy Martin",
        last_by="Peggy Martin",
        created=(ts_x - dt.timedelta(days=3, hours=2)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        modified=ts_x.strftime("%Y-%m-%dT%H:%M:%SZ"),
        title="2026 Cloud Compute Vendor Tariff Schedule",
        excel=True,
        company="Yarra Predictive Systems Pty Ltd",
    )


def build_docs(out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    write_sap2027_pdf(out_dir)
    write_deployment_tracks_xlsx(out_dir)
    write_text_notes(out_dir)
    write_distractor_docs(out_dir)


if __name__ == "__main__":
    build_docs(Path(__file__).resolve().parent.parent / "target")
    print("Built all docs and distractors under target/")
