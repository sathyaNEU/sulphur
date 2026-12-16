#!/usr/bin/env python3
"""
docs.py -- Generates all governing documents, track registers, operational notes,
and unlabelled document/workbook distractors for task4 (Architecture 19:
Yarra Predictive Systems Pty Ltd, MERIDIAN-9 / SAP-2027).

CRITICAL DESIGN RULE:
  SAP-2027_statistical_assurance_policy.pdf contains ZERO textbook estimand
  equations and ZERO "do not use X" method caveats. It pins operational WHAT
  definitions, archive eligibility, combination rule, and ratified track lines.
"""
import datetime as dt
from pathlib import Path

import openpyxl
from openpyxl.styles import Border, Font, PatternFill, Side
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
            "1.3 Track Schedule Authority. Rollout posture boundaries, SLA reserve funding tiers, annual window counts, "
            "and unit SLA penalty rates are governed exclusively by the Ratified_Nov2026 worksheet of "
            "deployment_tracks_2027.xlsx (ratified 18 November 2026). The archived Provisional_Aug2026 worksheet is "
            "superseded and carries no authority.",
            st["body"],
        ),
        Paragraph("<b>2. Eligible 2026 Archives and Conformation Rules</b>", st["h2"]),
        Paragraph(
            "2.1 Pipeline Execution Archive. Compute telemetry in pipeline_cycle_profiles_2026.csv is matched to "
            "pipeline_registry_2026.tsv by run identifier and revision number. Only runs marked COMPLETED at their highest "
            "recorded revision are eligible; ABORTED partial runs and SUPERSEDED earlier revisions are excluded prior to estimation.",
            st["body"],
        ),
        Paragraph(
            "2.2 Adaptive Risk Telemetry Archive. Continuous-time risk readings in adaptive_risk_monitor_2026.csv are "
            "matched to clearing_stream_registry_2026.json by clearing stream identifier. Only streams with status "
            "ACTIVE_PRODUCTION across their full 160-hour monitoring windows are eligible; TEST_SHADOW and DECOMMISSIONED "
            "streams are excluded. Duplicate retransmitted packets sharing the same stream and packet sequence number are "
            "resolved by retaining strictly the latest ingestion timestamp.",
            st["body"],
        ),
        Paragraph(
            "2.3 Buffered Clearing Load Archive. Consecutive 15-minute clearing-load observations in "
            "buffered_settlement_load_2026.csv are filtered to PRODUCTION channel records (excluding SHADOW_REPLAY rows) "
            "and converted to uniform native Compute Units (CU) across 2026 telemetry releases. For any interval restated "
            "in clearing_buffer_audit_2026.sqlite (table interval_load_restatements), the latest FINALIZED revision "
            "supersedes the raw CSV reading; SUPERSEDED_PRELIM records are excluded.",
            st["body"],
        ),
        Paragraph("<b>3. Operational 2027 Forecast Targets</b>", st["h2"]),
        Paragraph(
            "3.1 Synchronized Peak Compute Load (P_sync) and Compute Peak Factor (kappa_sync). Each cycle step's active "
            "pipeline load is measured net of cluster standby daemon overhead (recorded total compute draw minus the run's "
            "cluster standby allocation from pipeline_registry_2026.tsv, retained signed without zero-clipping). Under 2027 "
            "unified production scheduling, pipeline executions run on a single synchronized cycle clock rather than "
            "experiencing run-specific cycle-timing shifts. Forecast P_sync (in Compute Units, CU): the maximum over the "
            "normalized cycle clock of the population-mean underlying active compute profile under synchronized scheduling, "
            "net of transient step-level measurement noise. Report the Compute Peak Factor kappa_sync = P_sync / P_bar_hist, "
            "where P_bar_hist is the grand mean active compute load across all completed 2026 observations.",
            st["body"],
        ),
        Paragraph(
            "3.2 Stationary Fixed-Clock Risk Exceedance (P_stat) and Expected Excess Risk (E_stat_excess). During 2026 "
            "shadow operations, adaptive_risk_monitor_2026.csv logged each clearing stream's continuous-time risk index "
            "using an adaptive event-driven telemetry collector over its 160-hour monitoring window. Under 2027 continuous "
            "production compliance monitoring, every active clearing stream is evaluated on a uniform fixed calendar clock "
            "against the ratified risk exceedance threshold c_risk = 1.40. From the conformed 2026 adaptive risk telemetry "
            "archive and active stream roster, forecast the stationary fixed-clock probability P_stat that an active "
            "stream's risk index exceeds 1.40 at an arbitrary calendar instant, and the stationary expected excess risk "
            "E_stat_excess = E[max(0, X - 1.40)] at an arbitrary calendar instant.",
            st["body"],
        ),
        Paragraph(
            "3.3 Unbuffered Streaming Burst Breach Probability (P_burst) and Expected Excess Burst Load (E_burst_excess). "
            "During 2026 operations, incoming 15-minute settlement clearing bursts passed through a legacy short-horizon "
            "load-conserving release buffer before metering in buffered_settlement_load_2026.csv (preserving mean "
            "throughput across consecutive 15-minute intervals without modifying total load). In January 2027, MERIDIAN-9 "
            "switches to direct unbuffered 15-minute streaming settlement with an SLA burst ceiling of 405.0 CU. From the "
            "conformed 20,000 consecutive 15-minute 2026 buffered load observations, forecast the per-interval probability "
            "P_burst that unbuffered 15-minute clearing demand exceeds 405.0 CU, and the expected per-interval excess "
            "unbuffered demand above the ceiling E_burst_excess = E[max(0, X - 405.0)] (in CU).",
            st["body"],
        ),
        Paragraph(
            "3.4 Empirical Consistency Requirement. Every statistical specification adopted for Sections 3.1 through 3.3 "
            "must be checked for empirical consistency against the settled 2026 archives.",
            st["body"],
        ),
        Paragraph("<b>4. Rollout Authorization, Operating Axes, and Deliverables</b>", st["h2"]),
        Paragraph(
            "4.1 Compute Posture Determination. Compute_Peak_Factor (= kappa_sync) is evaluated unrounded against the "
            "Ratified_Nov2026 boundaries with inclusive lower bounds: strictly below 2.00 selects Standard Compute; "
            "at least 2.00 and strictly below 2.95 selects Burst-Elastic Compute; 2.95 or above selects Dedicated-Peak Compute.",
            st["body"],
        ),
        Paragraph(
            "4.2 Annual SLA Loss Exposure and Reserve Tier. Unmitigated annual SLA loss exposure is computed from "
            "unrounded Section 3.2 and Section 3.3 point estimates as Annual_SLA_Exposure_M = 20,000 * P_stat * "
            "E_burst_excess * AUD 0.0089M = 178.0 * P_stat * E_burst_excess, where 20,000 is the ratified annual count "
            "of peak 15-minute clearing windows and AUD 0.0089M (AUD 8,900) is the ratified SLA penalty per excess "
            "CU-window during coincident hub risk exceedance. Evaluated unrounded with inclusive lower bounds: strictly "
            "below AUD 5.40M selects Tier-1 Standard Reserve (AUD 5.0M funded); at least AUD 5.40M and strictly below "
            "AUD 7.75M selects Tier-2 Elevated SLA Reserve (AUD 7.5M funded); AUD 7.75M or above triggers Tier-3 "
            "Containment / Hold.",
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
        ("Annual peak 15-minute clearing windows", 20000, "Windows per year", "SAP-2027 Section 4.2"),
        ("Unmitigated SLA excess unit penalty rate", 0.0089, "AUD Millions per excess CU-window (AUD 8,900)", "SAP-2027 Section 4.2"),
        ("Combined annual exposure multiplier", 178.0, "AUD Millions per (P_stat * E_burst_excess)", "SAP-2027 Section 4.2"),
        ("Stationary risk exceedance threshold c_risk", 1.40, "Risk index points", "SAP-2027 Section 3.2"),
        ("Unbuffered streaming SLA burst ceiling c_burst", 405.0, "Compute Units (CU) per 15-min interval", "SAP-2027 Section 3.3"),
    ]
    for r_i, row in enumerate(p_rows, 20):
        for c_i, val in enumerate(row, 1):
            cell = ws.cell(r_i, c_i, val)
            cell.font = reg_font
            cell.border = bdr
            if c_i == 2:
                if val == 0.0089:
                    cell.number_format = "0.0000"
                elif isinstance(val, float):
                    cell.number_format = "0.00"
                else:
                    cell.number_format = "#,##0"

    for col, w in [("A", 42), ("B", 28), ("C", 24), ("D", 22), ("E", 48), ("F", 24)]:
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "A6"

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
        ("Annual_SLA_Exposure_M", 4.20, 6.10, 0.0078, "August working reserve boundaries and AUD 7,800 excess CU-window rate"),
    ]
    for r_i, row in enumerate(d_rows, 6):
        for c_i, val in enumerate(row, 1):
            cell = ws2.cell(r_i, c_i, val)
            cell.font = reg_font
            cell.border = bdr
            if c_i in (2, 3) and val is not None:
                cell.number_format = "0.00"
            elif c_i == 4 and val is not None:
                cell.number_format = "0.0000"
    for col, w in [("A", 28), ("B", 16), ("C", 16), ("D", 24), ("E", 54)]:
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
- Adaptive risk collector assigns monotonic event_seq per stream_id; network retries re-emit the same (stream_id, event_seq) with a newer ingest_utc superseding earlier packets.
- Clearing buffer daemon emits buffered_load on the legacy deci-CU scale (10x native CU) matching legacy SCADA fixed-decimal telemetry bus scaling, and interval_load_restatements tracks append-only audit_version (SUPERSEDED_PRELIM and FINALIZED) in SQLite.

v9.1.4 (2026-02-18)
- Tuned collector retry backoff window for mid-cycle telemetry timeouts on regional clusters. No schema change.

v9.2.0 (2026-04-01)
- Added SHADOW_REPLAY channel tagging on buffered_settlement_load_2026.csv for isolated staging replay diagnostics alongside PRODUCTION rows.

v9.2.3 (2026-08-01)
- Migrated buffered clearing load telemetry in buffered_settlement_load_2026.csv from legacy deci-CU (10x CU) to native Compute Units (CU) effective 2026-08-01 00:00 UTC.
- Historical pre-cutover rows prior to 2026-08-01 00:00 UTC remain stored in deci-CU; SQLite restatements in clearing_buffer_audit_2026.sqlite are always stored in native CU.

v9.3.1 (2026-10-12)
- Reduced clearing-window audit finalization latency for late counterparty meter reconciliations. No change to audit_version semantics.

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
as an archived audit record of the August working draft; none of the August cutoffs or the draft AUD 7,800 unit rate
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
