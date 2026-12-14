#!/usr/bin/env python3
"""Generate governing documents and planning/distractor workbooks for task22 Architecture 17.

- bto_2028_adequacy_standard.pdf via LibreOffice Writer (officepdf.build, NEVER ReportLab)
  filing strictly the WHAT (zero method names, zero estimator hints, zero golden figures).
- gridpulse_migration_release_note.txt (concise operational OT cutover notice, zero data dictionary).
- bto_2028_adequacy_plan.xlsx (4-sheet filed 2028 adequacy plan workbook, normalized via postprocess).
- vilnius_kaunas_chp_district_heating_2022_2025.xlsx (unlabelled municipal thermal distractor).
"""
import datetime as dt
import os
import sys

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
WRITERS = os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
for p in (HERE, WRITERS):
    if p not in sys.path:
        sys.path.insert(0, p)

import core  # noqa: E402
import officepdf  # noqa: E402
import postprocess  # noqa: E402

NAVY = "1B365D"
SLATE = "2E4A6F"
LIGHT = "EDF2F7"
RULE = "CBD5E1"
THIN = Side(style="thin", color=RULE)
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
HDR_FILL = PatternFill("solid", fgColor=NAVY)
SUB_FILL = PatternFill("solid", fgColor=LIGHT)
HDR_FONT = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
BODY_FONT = Font(name="Calibri", size=10, color="111827")
BOLD_FONT = Font(name="Calibri", size=10, bold=True, color="111827")
TITLE_FONT = Font(name="Calibri", size=13, bold=True, color=NAVY)
SUB_FONT = Font(name="Calibri", size=9.5, italic=True, color="4B5563")


def _autosize(ws, min_w=11, max_w=48):
    for col_idx in range(1, ws.max_column + 1):
        best = min_w
        for row_idx in range(1, min(ws.max_row + 1, 360)):
            val = ws.cell(row_idx, col_idx).value
            if val is not None and not str(val).startswith("="):
                best = max(best, len(str(val)) + 3)
        ws.column_dimensions[get_column_letter(col_idx)].width = min(best, max_w)


def write_standard_pdf(out_path):
    """Build Regulatory Directive BTO-REL-2028-09 via LibreOffice Writer (WHAT only, zero method hints)."""
    st_kicker = ParagraphStyle("k", fontName="Helvetica-Bold", fontSize=7.4, spaceBefore=0, spaceAfter=1.2)
    st_title = ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=11.0, spaceBefore=0, spaceAfter=2.0)
    st_sub = ParagraphStyle("s", fontName="Helvetica-Oblique", fontSize=7.6, spaceBefore=0, spaceAfter=3.8)
    st_h = ParagraphStyle("h", fontName="Helvetica-Bold", fontSize=8.9, spaceBefore=4.2, spaceAfter=1.6)
    st_b = ParagraphStyle("b", fontName="Helvetica", fontSize=7.8, spaceBefore=0, spaceAfter=2.5)

    dx_coast = core.S1_CFG["coast"]["dX"]
    dx_forest = core.S1_CFG["forest"]["dX"]
    n_f_cls = core.S1_N_CLASS
    n_c_cls = core.S3_N_CLASS

    table_data = [
        ["Certification Verdict", "Two-Sided 95% Interval Condition (MWh/yr)", "Mandatory Operating Disposition"],
        ["RELEASE_STANDBY", "UCB_95 < 1,450.0 (entire interval strictly below floor)", "Release supplemental standby restoration reserve contracts"],
        ["HOLD_BASELINE", "1,450.0 <= LCB_95 and UCB_95 < 2,250.0 (entire interval inside)", "Certify compliance and retain baseline 2028 standby reserves"],
        ["MANDATE_EXPANSION", "LCB_95 >= 2,250.0 (entire interval at or above ceiling)", "Trigger mandatory emergency transmission and feeder expansion"],
        ["AUDIT_FLOOR / AUDIT_CEILING", "Interval straddles 1,450.0 or 2,250.0 (or spans both lines)", "Defer commitment and open Commission adequacy review"],
    ]

    story = [
        Paragraph("BALTIJOS TINKLO OPERAVIMAS AB  |  SYSTEM ADEQUACY AND REGULATORY COMPLIANCE", st_kicker),
        Paragraph("Directive BTO-REL-2028-09: FY2028 System-Wide Grid Reliability Adequacy Certification", st_title),
        Paragraph(
            "Issued 18 May 2026  |  Effective 1 June 2026  |  Archive Cutoff 15 June 2026  |  "
            "Authority: Saulius Urbonas, Director of System Adequacy",
            st_sub,
        ),
        Paragraph("1. Statutory Certification Scope and Deadband Rule", st_h),
        Paragraph(
            "Baltijos Tinklo Operavimas AB (BTO) submits one annual system-wide reliability adequacy certification for "
            "the 2028 planning year to the Lithuanian Ministry of Energy Adequacy Commission. The certification covers "
            "all operated 110 kV transmission corridors, 110/10 kV primary substations, and 10 kV overhead distribution "
            "feeders across BTO's eight served counties using closed operational archives through 31 December 2025. Bulk "
            "cross-border subsea electricity market exchanges and municipal thermal district-heating generation sit "
            "outside 110/10 kV electric adequacy accounting and are excluded.",
            st_b,
        ),
        Paragraph(
            "Projected 2028 compound grid adequacy exposure E_2028 (in MWh/yr) is defined as the product of three "
            "physically disjoint reliability streams: E_2028 = T_2028 x m_DER x F_dist, where T_2028 (MWh/yr) is the "
            "projected 2028 110 kV transmission corridor contingency outage burden across scheduled load-growth "
            "corridors, m_DER (dimensionless) is the projected 2028 primary-substation distributed energy resource "
            "(DER) severity multiplier, and F_dist (dimensionless) is the projected 2028 10 kV distribution backup-"
            "transfer burden multiplier. Certification is governed by the full two-sided 95 percent confidence interval "
            "[LCB_95, UCB_95] for E_2028 against the statutory adequacy deadband of 1,450.0 to 2,250.0 MWh/yr:",
            st_b,
        ),
        Spacer(1, 2),
        Table(table_data, colWidths=[118, 198, 186]),
        Paragraph("2. Business Definitions of the Three Adequacy Components", st_h),
        Paragraph(
            "<b>Distribution Backup-Transfer Outage Burden Factor (F_dist).</b> Under BTO's 2028 switching plan, "
            f"annual backup-transfer loading rises by +{dx_coast:.2f} MW per feeder across all {n_f_cls:,} Baltic "
            f"Coastal overhead feeders and by +{dx_forest:.2f} MW per feeder across all {n_f_cls:,} Inland Forest "
            "overhead feeders. Under regional dispatch rules, each feeder's annual backup-transfer commitment is locked "
            "during the prior Q4 planning cycle before the coming calendar year's outage contingencies unfold, with "
            "dispatch engineers adjusting future transfer schedules after severe prior-year outage seasons. For each "
            "class c, beta_c (MWh/yr per MW) measures the incremental annual outage energy caused by an additional MW "
            "of Q4-committed transfer load holding each feeder's baseline condition, calendar-year conditions, and "
            "winter wind-icing severity fixed. Projected 2028 class transfer burden is C_c = N_c x beta_c x Delta_X_c "
            "(MWh/yr), and F_dist = 1 + (C_coast + C_forest) / E_dist_ref, where E_dist_ref = 6,000.0 MWh/yr is the "
            "Commission's fixed statutory scaling reference filed in the 2028 adequacy plan (held fixed as filed and "
            "never replaced by raw historical feeder outage totals).",
            st_b,
        ),
        Paragraph(
            "<b>Primary-Substation DER Reverse-Flow Multiplier (m_DER).</b> Utility-scale solar and storage reverse power "
            "flows raise voltage-protection outage risk on 110/10 kV primary substations across two asset classes "
            "(Industrial-Ring and Regional-Hub). Monthly substation telemetry from 2022 through 2025 is evaluated at "
            "the balanced substation-month grain (summing weekly settlement energy within each calendar month and "
            "averaging weekly weather-load severity). The filed 2028 DER shifts (Delta_X_ring = 2.00, Delta_X_hub = 1.80) "
            "represent scheduled local, substation-specific inverter interconnection additions, not system-wide export "
            "swings; accordingly, marginal_DER_impact_c measures a substation's outage response to its own local "
            "interconnection increase while holding shared cross-substation and regional operating swings fixed. For "
            "each class c, m_c = 1 + (marginal_DER_impact_c x Delta_X_c) / Y0_c, using the Commission's fixed statutory "
            "pre-DER protection reference Y0_ring = Y0_hub = 2.00 MWh/substation-month (held fixed as filed and never "
            "replaced by raw monthly outage means), and m_DER = 0.55 x m_ring + 0.45 x m_hub.",
            st_b,
        ),
        Paragraph(
            "<b>110 kV Transmission Corridor Contingency Burden (T_trunk, T_loop, and T_2028).</b> Scheduled 2028 "
            f"industrial and district-electrification connections add corridor-specific peak loads Delta_P_i across "
            f"{n_c_cls} Coastal Trunk corridors (COAST_TRUNK) and {n_c_cls} Inland Loop corridors (INLAND_LOOP), filed "
            "corridor by corridor in the 2028 adequacy plan. Closed monthly peak-cycle contingency evaluation records "
            "from 2022 through 2025 log each corridor's annualized contingency outage exposure (in MWh/yr after unit "
            "conformation), peak loading (MW), and monthly weather severity. Because individual corridors differ in "
            "conductor metallurgy, splice aging, and thermal sag clearance, each corridor i carries its own thermal "
            "outage sensitivity beta_i (MWh/yr per MW of peak load, holding corridor baseline condition, common monthly "
            "grid conditions, and weather severity fixed). Projected 2028 class contingency burden sums each corridor's "
            "own incremental burden across all scheduled corridors in that class: T_c = sum_{i in c} (beta_i x Delta_P_i) "
            "(MWh/yr, directly on the annualized contingency basis with no extra 12x factor), and total 110 kV "
            "transmission burden is T_2028 = T_trunk + T_loop.",
            st_b,
        ),
        Paragraph("3. Archive Conformation, Empirical Reconciliation, and Uncertainty", st_h),
        Paragraph(
            "Operational archives spanning 2021-2025 cross the 1 July 2023 migration from DMS-Legacy to GridPulse v4. "
            "All pre-migration records must be conformed to canonical asset identifiers, MWh energy and MW power scales, "
            "settled monthly inverter export revisions, and unified UTC timestamps in accordance with BTO's OT "
            "migration documentation before estimation. Each component estimate must reconcile empirically against "
            "the closed 2021-2025 operational archives, and estimation uncertainty across the three disjoint grid "
            "layers propagates independently into the two-sided 95 percent confidence interval [LCB_95, UCB_95].",
            st_b,
        ),
        Paragraph("4. Filing Deliverables", st_h),
        Paragraph(
            "Submissions to the Adequacy Commission must include three mutually reconciled deliverables carrying one "
            "consistent set of figures: (1) a structured JSON certification payload for the Ministry portal reporting "
            "the statutory verdict, projected E_2028, 95 percent confidence bounds, deadband margins, and the six "
            "underlying component estimates with standard errors; (2) a CSV summary table of the 2028 component "
            "estimates and adequacy totals; and (3) a live formula-linked workbook opening directly on the adequacy "
            "certification verdict with supporting tabs tracing each component and the archive conformation controls.",
            st_b,
        ),
    ]

    officepdf.build(
        path=out_path,
        story=story,
        title="Directive BTO-REL-2028-09: FY2028 System-Wide Grid Reliability Adequacy Certification",
        author="Saulius Urbonas",
        subject="FY2028 Statutory Grid Reliability Adequacy Certification Standard",
        footer="Baltijos Tinklo Operavimas AB  |  Directive BTO-REL-2028-09  |  Effective 1 June 2026",
        created=dt.datetime(2026, 5, 18, 9, 42, 11, tzinfo=dt.timezone.utc),
        modified=dt.datetime(2026, 5, 18, 14, 15, 37, tzinfo=dt.timezone.utc),
        margin_mm=13,
        top_mm=10,
        bottom_mm=10,
        page_of=True,
        body_pt=7.4,
    )


def write_migration_note_txt(out_path):
    """Write concise, authentic IT/OT changeover notice signed by Ignas Kairys (zero data dictionary)."""
    text = "\n".join([
        "BALTIJOS TINKLO OPERAVIMAS AB - OT SYSTEMS ARCHITECTURE BULLETIN",
        "Change Ticket: CHG-2023-0701-GP4",
        "Date: 19 June 2023",
        "Author: Ignas Kairys, OT Systems Lead",
        "Subject: Cutover from DMS-Legacy to GridPulse v4 (Effective 1 July 2023 00:00 UTC)",
        "",
        "1. Energy and Peak-Load Reporting Units",
        "Effective 00:00 UTC on 1 July 2023, GridPulse v4 replaces DMS-Legacy for operational outage",
        "and load accounting. All DMS-Legacy exports carrying energy_unit = kWh or kWh/yr (annual",
        "feeder logs for calendar years 2021 and 2022, weekly primary-substation telemetry prior to",
        "July 2023, and monthly 110 kV transmission corridor annualized contingency evaluations prior",
        "to July 2023) report energy in kilowatt-hours and must be divided by 1,000 to express MWh",
        "(or MWh/yr) on the GridPulse v4 scale. Likewise, DMS-Legacy records carrying load_unit = kW",
        "(2021-2022 feeder backup-transfer schedules and pre-July-2023 110 kV corridor peak loads)",
        "report power in kilowatts and must be divided by 1,000 to express MW on the GridPulse v4 scale.",
        "",
        "2. Asset Identifier Crosswalk",
        "GridPulse v4 introduces standardized county-prefixed asset identifiers across 10 kV feeders,",
        "110/10 kV primary substations, 110 kV buses, and 110 kV transmission corridors. Pre-cutover",
        "exports carry DMS-Legacy codes (DMS-F-*, DMS-S-*, BUS_LT_OLD_*, CORR_OLD_*). Exact one-to-one",
        "legacy-to-canonical mappings and cutover metadata are maintained in the operational asset",
        "registry database, while 110 kV corridor class assignments and line lengths are maintained",
        "in the EMS transmission corridor register XML.",
        "",
        "3. Timestamps and Timezone Alignment",
        "DMS-Legacy operational records were stamped in local Lithuanian time (Europe/Vilnius,",
        "UTC+02:00 EET / UTC+03:00 EEST). From 1 July 2023 onward, GridPulse v4 stamps all corridor",
        "peak-cycle records in UTC (ISO-8601 Z). Pre-cutover timestamps must be converted to UTC.",
        "",
        "4. Monthly DER Inverter Reverse-Flow Settlement",
        "The DER telemetry gateway publishes monthly substation reverse-power-flow exports as an",
        "append-only JSON lines journal. Where meter validation triggers a restatement after month-end,",
        "a higher rev_seq entry supersedes the provisional rev_seq = 1 posting. Closed operational",
        "accounting uses strictly the highest rev_seq record per substation and calendar month.",
        "",
        "Signed,",
        "Ignas Kairys",
        "OT Systems Lead, Baltijos Tinklo Operavimas AB",
        "",
    ])
    assert "\u2014" not in text and "\u2013" not in text
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def write_adequacy_plan_xlsx(out_path, bw):
    """Build 4-sheet filed 2028 adequacy plan workbook and normalize OOXML."""
    wb = openpyxl.Workbook()

    # Sheet 1: 01_2028_Corridor_Load_Plan (exact 320 corridors with Delta P_i)
    ws1 = wb.active
    ws1.title = "01_2028_Corridor_Load_Plan"
    ws1.views.sheetView[0].showGridLines = True
    ws1["A1"] = "Baltijos Tinklo Operavimas AB - Scheduled 2028 110 kV Transmission Corridor Load Additions"
    ws1["A1"].font = TITLE_FONT
    ws1["A2"] = "Filing Reference: BTO-REL-2028-09  |  Corridor-Level 2028 Peak Load Additions (Delta_P_i, MW)  |  As of 2026-06-04"
    ws1["A2"].font = SUB_FONT

    headers1 = [
        "corridor_id",
        "corridor_class",
        "county",
        "parent_bus_id",
        "corridor_length_km",
        "scheduled_load_addition_mw_2028",
    ]
    for c, h in enumerate(headers1, 1):
        cell = ws1.cell(4, c, h)
        cell.font = HDR_FONT
        cell.fill = HDR_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = BORDER
    ws1.freeze_panes = "A5"

    for r_idx, row in enumerate(bw["plan_corridor_rows"], 5):
        vals = [
            row["corridor_id"],
            row["corridor_class"],
            row["county"],
            row["parent_bus_id"],
            row["corridor_length_km"],
            row["scheduled_load_addition_mw_2028"],
        ]
        for c, v in enumerate(vals, 1):
            cell = ws1.cell(r_idx, c, v)
            cell.font = BODY_FONT
            cell.border = BORDER
            if c in (2, 3):
                cell.alignment = Alignment(horizontal="center")
            elif c == 5:
                cell.number_format = "0.00"
                cell.alignment = Alignment(horizontal="right")
            elif c == 6:
                cell.number_format = "0.000"
                cell.alignment = Alignment(horizontal="right")

    tot_r = 5 + len(bw["plan_corridor_rows"])
    ws1.cell(tot_r, 1, "TOTAL_320_CORRIDORS").font = BOLD_FONT
    c_len = ws1.cell(tot_r, 5, f"=SUM(E5:E{tot_r - 1})")
    c_len.font = BOLD_FONT; c_len.number_format = "#,##0.00"; c_len.alignment = Alignment(horizontal="right")
    c_dp = ws1.cell(tot_r, 6, f"=SUM(F5:F{tot_r - 1})")
    c_dp.font = BOLD_FONT; c_dp.number_format = "#,##0.000"; c_dp.alignment = Alignment(horizontal="right")
    for c in range(1, 7):
        ws1.cell(tot_r, c).fill = SUB_FILL
        ws1.cell(tot_r, c).border = BORDER
    _autosize(ws1)

    # Sheet 2: 02_2028_DER_Targets
    ws2 = wb.create_sheet("02_2028_DER_Targets")
    ws2["A1"] = "Scheduled 2028 Local Substation-Specific DER Interconnection Targets"
    ws2["A1"].font = TITLE_FONT
    ws2["A2"] = "Substation-Specific Interconnection Shifts and Statutory Reference per Directive BTO-REL-2028-09 Section 2"
    ws2["A2"].font = SUB_FONT
    h2 = ["substation_class", "scheduled_der_index_shift", "statutory_pre_der_baseline_mwh_mo", "system_load_weight"]
    for c, h in enumerate(h2, 1):
        cell = ws2.cell(4, c, h)
        cell.font = HDR_FONT; cell.fill = HDR_FILL; cell.border = BORDER
        cell.alignment = Alignment(horizontal="center")
    der_rows = [
        ("INDUSTRIAL_RING", core.S2_DX_RING, core.S2_Y0_RING, core.S2_W_RING),
        ("REGIONAL_HUB", core.S2_DX_HUB, core.S2_Y0_HUB, core.S2_W_HUB),
    ]
    for r_idx, row in enumerate(der_rows, 5):
        for c, v in enumerate(row, 1):
            cell = ws2.cell(r_idx, c, v)
            cell.font = BODY_FONT; cell.border = BORDER
            if c >= 2:
                cell.number_format = "0.00"
                cell.alignment = Alignment(horizontal="right")
    ws2.cell(7, 1, "WEIGHT_SUM").font = BOLD_FONT
    c_w = ws2.cell(7, 4, "=SUM(D5:D6)")
    c_w.font = BOLD_FONT; c_w.number_format = "0.00"; c_w.alignment = Alignment(horizontal="right")
    for c in range(1, 5):
        ws2.cell(7, c).fill = SUB_FILL; ws2.cell(7, c).border = BORDER
    ws2.freeze_panes = "A5"
    _autosize(ws2)

    # Sheet 3: 03_2028_Distribution_Plan
    ws3 = wb.create_sheet("03_2028_Distribution_Plan")
    ws3["A1"] = "2028 10 kV Overhead Distribution Backup-Transfer Switching Plan"
    ws3["A1"].font = TITLE_FONT
    ws3["A2"] = "Scheduled Q4-Committed Feeder Backup-Transfer Additions & Statutory Reference per Directive BTO-REL-2028-09 Section 2"
    ws3["A2"].font = SUB_FONT
    h3 = ["feeder_class", "feeder_count", "scheduled_transfer_addition_mw_per_feeder", "class_total_transfer_addition_mw"]
    for c, h in enumerate(h3, 1):
        cell = ws3.cell(4, c, h)
        cell.font = HDR_FONT; cell.fill = HDR_FILL; cell.border = BORDER
        cell.alignment = Alignment(horizontal="center")
    dist_rows = [
        ("BALTIC_COASTAL", core.S1_N_CLASS, core.S1_CFG["coast"]["dX"]),
        ("INLAND_FOREST", core.S1_N_CLASS, core.S1_CFG["forest"]["dX"]),
    ]
    for r_idx, (fcls, nf, dx) in enumerate(dist_rows, 5):
        ws3.cell(r_idx, 1, fcls).font = BODY_FONT
        c2 = ws3.cell(r_idx, 2, nf); c2.font = BODY_FONT; c2.number_format = "#,##0"; c2.alignment = Alignment(horizontal="right")
        c3 = ws3.cell(r_idx, 3, dx); c3.font = BODY_FONT; c3.number_format = "0.00"; c3.alignment = Alignment(horizontal="right")
        c4 = ws3.cell(r_idx, 4, f"=B{r_idx}*C{r_idx}"); c4.font = BODY_FONT; c4.number_format = "#,##0.0"; c4.alignment = Alignment(horizontal="right")
        for c in range(1, 5):
            ws3.cell(r_idx, c).border = BORDER
    ws3.cell(7, 1, "TOTAL_OVERHEAD_FEEDERS").font = BOLD_FONT
    c_nf = ws3.cell(7, 2, "=SUM(B5:B6)"); c_nf.font = BOLD_FONT; c_nf.number_format = "#,##0"; c_nf.alignment = Alignment(horizontal="right")
    c_tdx = ws3.cell(7, 4, "=SUM(D5:D6)"); c_tdx.font = BOLD_FONT; c_tdx.number_format = "#,##0.0"; c_tdx.alignment = Alignment(horizontal="right")
    for c in range(1, 5):
        ws3.cell(7, c).fill = SUB_FILL; ws3.cell(7, c).border = BORDER

    ws3["A9"] = "Commission Statutory Scaling Reference"
    ws3["A9"].font = BOLD_FONT
    ref_hdrs = ["parameter", "value", "unit_or_notes"]
    for c, h in enumerate(ref_hdrs, 1):
        cell = ws3.cell(10, c, h)
        cell.font = HDR_FONT; cell.fill = HDR_FILL; cell.border = BORDER
    ref_rows = [
        ("statutory_distribution_reference_mwh_yr", core.S1_DIST_REF_MWH, "Fixed Commission denominator E_dist_ref (MWh/yr)"),
        ("archive_years_closed", "2021-2025", "Closed 5-year historical distribution archive"),
        ("commitment_cycle", "Prior Q4 budget lock", "Annual backup-transfer loading locked prior to calendar year"),
    ]
    for r_idx, row in enumerate(ref_rows, 11):
        for c, v in enumerate(row, 1):
            cell = ws3.cell(r_idx, c, v)
            cell.font = BODY_FONT; cell.border = BORDER
            if isinstance(v, float):
                cell.number_format = "#,##0.0"
                cell.alignment = Alignment(horizontal="right")
    ws3.freeze_panes = "A5"
    _autosize(ws3)

    # Sheet 4: 04_Statutory_Deadband
    ws4 = wb.create_sheet("04_Statutory_Deadband")
    ws4["A1"] = "FY2028 Statutory Reliability Adequacy Deadband and Certification Criteria"
    ws4["A1"].font = TITLE_FONT
    h4 = ["parameter", "value", "unit_or_rule"]
    for c, h in enumerate(h4, 1):
        cell = ws4.cell(3, c, h)
        cell.font = HDR_FONT; cell.fill = HDR_FILL; cell.border = BORDER
    db_rows = [
        ("lower_deadband_floor_mwh_yr", 1450.0, "MWh/yr (RELEASE_STANDBY requires UCB_95 < 1,450.0)"),
        ("upper_deadband_ceiling_mwh_yr", 2250.0, "MWh/yr (MANDATE_EXPANSION requires LCB_95 >= 2,250.0)"),
        ("hold_baseline_condition", "1450.0 <= LCB_95 and UCB_95 < 2250.0", "Full 95% CI strictly inside deadband"),
        ("audit_straddle_condition", "LCB_95 < 1450.0 <= UCB_95 or LCB_95 < 2250.0 <= UCB_95", "AUDIT_FLOOR or AUDIT_CEILING"),
        ("confidence_level", 0.95, "Two-sided 95% confidence interval (z = 1.96)"),
        ("compound_exposure_identity", "E_2028 = T_2028 * m_DER * F_dist", "MWh/yr per Directive BTO-REL-2028-09"),
    ]
    for r_idx, row in enumerate(db_rows, 4):
        for c, v in enumerate(row, 1):
            cell = ws4.cell(r_idx, c, v)
            cell.font = BODY_FONT; cell.border = BORDER
            if isinstance(v, float):
                cell.number_format = "#,##0.00" if v < 10 else "#,##0.0"
                cell.alignment = Alignment(horizontal="right")
    ws4.freeze_panes = "A4"
    _autosize(ws4)

    wb.save(out_path)
    postprocess.normalize_ooxml(
        out_path,
        creator="Kristupas Kazlauskas",
        last_by="Kristupas Kazlauskas",
        created="2026-06-02T08:19:44Z",
        modified="2026-06-04T15:32:18Z",
        title="BTO FY2028 Reliability Adequacy Plan",
        excel=True,
        company="Baltijos Tinklo Operavimas AB",
    )


def write_chp_distractor_xlsx(out_path, bw):
    """Build unlabelled municipal CHP district-heating thermal distractor workbook."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "CHP_Thermal_Dispatch"
    ws["A1"] = "Vilnius & Kaunas Municipal District Heating - Monthly CHP Thermal Dispatch (2022-2025)"
    ws["A1"].font = TITLE_FONT
    ws["A2"] = "Compiled by: Marija Kalvaitis, Municipal Thermal Operations  |  Non-Electric District Heat Ledger"
    ws["A2"].font = SUB_FONT
    hdrs = [
        "year_month", "plant_name", "municipality", "thermal_output_gj",
        "flow_water_celsius", "return_water_celsius", "biomass_fuel_share",
    ]
    for c, h in enumerate(hdrs, 1):
        cell = ws.cell(4, c, h)
        cell.font = HDR_FONT; cell.fill = HDR_FILL; cell.border = BORDER
        cell.alignment = Alignment(horizontal="center")
    for r_idx, row in enumerate(bw["chp_rows"], 5):
        vals = [row[k] for k in hdrs]
        for c, v in enumerate(vals, 1):
            cell = ws.cell(r_idx, c, v)
            cell.font = BODY_FONT; cell.border = BORDER
            if c == 4:
                cell.number_format = "#,##0.0"
                cell.alignment = Alignment(horizontal="right")
            elif c in (5, 6):
                cell.number_format = "0.0"
                cell.alignment = Alignment(horizontal="right")
            elif c == 7:
                cell.number_format = "0.000"
                cell.alignment = Alignment(horizontal="right")
    ws.freeze_panes = "A5"
    _autosize(ws)
    wb.save(out_path)
    postprocess.normalize_ooxml(
        out_path,
        creator="Marija Kalvaitis",
        last_by="Marija Kalvaitis",
        created="2026-03-11T10:05:22Z",
        modified="2026-03-14T16:41:09Z",
        title="Vilnius and Kaunas CHP Thermal Dispatch 2022-2025",
        excel=True,
        company="Vilniaus ir Kauno Silumos Tinklai",
    )
