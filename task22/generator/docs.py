#!/usr/bin/env python3
"""Generate governing documents and planning/distractor workbooks for task22 Architecture 15.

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
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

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


def _autosize(ws, min_w=11, max_w=42):
    for col_idx in range(1, ws.max_column + 1):
        best = min_w
        for row_idx in range(1, min(ws.max_row + 1, 200)):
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
            "all operated 110 kV transmission buses, 110/10 kV primary substations, and 10 kV overhead distribution "
            "feeders across BTO's eight served counties using closed operational archives through 31 December 2025. "
            "Bulk cross-border subsea electricity market exchanges and municipal thermal district-heating generation "
            "sit outside 110/10 kV electric adequacy accounting and are excluded from the certification.",
            st_b,
        ),
        Paragraph(
            "Projected 2028 compound grid adequacy exposure E_2028 (in MWh/yr) is defined as the product of three "
            "physically disjoint reliability streams: E_2028 = T_2028 x m_DER x F_carry, where T_2028 (MWh/yr) is "
            "the projected 2028 equilibrium 110 kV cascading load-growth outage burden, m_DER (dimensionless) is the "
            "projected 2028 primary-substation distributed energy resource (DER) severity multiplier, and F_carry "
            "(dimensionless) is the projected 2028 distribution post-storm carryover multiplier. Certification is "
            "governed by the full two-sided 95 percent confidence interval [LCB_95, UCB_95] for E_2028 against the "
            "statutory adequacy deadband of 1,450.0 to 2,250.0 MWh/yr:",
            st_b,
        ),
        Spacer(1, 2),
        Table(table_data, colWidths=[118, 198, 186]),
        Paragraph("2. Business Definitions of the Three Adequacy Components", st_h),
        Paragraph(
            "<b>Distribution Post-Storm Carryover Factor (F_carry).</b> Following the December 2025 Baltic freezing-rain "
            "storm, overhead 10 kV splice and insulation stress carries residual outage risk into subsequent calendar "
            "years. For each overhead feeder class (Baltic Coastal and Inland Forest), annualized 2026-2028 post-storm "
            "carryover C_class (MWh/yr) is defined as the three-year annual average (sum of projected 2026, 2027, and "
            "2028 residual outage impacts divided by 3) generated across all feeders in that class by the excess 2025 "
            "outage energy shock (in MWh above each feeder's 2022-2024 pre-storm outage baseline). The dimensionless "
            "distribution carryover factor is F_carry = 1 + (C_coast + C_forest) / E_dist_ref, where E_dist_ref = "
            "6,000.0 MWh/yr is the Commission's fixed statutory scaling reference filed in the 2028 adequacy plan "
            "(held fixed as filed and never substituted by raw historical feeder totals).",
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
            "<b>110 kV Equilibrium Cascading Load-Growth Burden (T_2028 and M_net).</b> Scheduled 2028 industrial, rail, and "
            "district-electrification load additions totaling 430.0 MW across the 96 interconnected 110 kV buses "
            "propagate fault-current stress through adjacent transmission ties. Physical electrical coupling between "
            "connected buses i and j is defined by the row-normalized tie-line admittance share W_ij = Y_ij / sum_k Y_ik "
            "constructed symmetrically from physical tie-line admittances (in Siemens) in the 110 kV network topology "
            "register. Evaluating annualized bus contingency outage rates (MWh/yr) against bus peak load (MW) across "
            "closed 2021-2025 peak-stress snapshots determines both the system-wide equilibrium network multiplier "
            "M_net (total equilibrium bus outage response per unit of direct local bus response) and the total 2028 "
            "cascading load-growth outage burden T_2028 (MWh/yr) induced by the filed 96-bus load-addition schedule, "
            "isolating load-induced fault propagation across connected ties from shared corridor-wide operating disturbances.",
            st_b,
        ),
        Paragraph("3. Archive Conformation, Empirical Reconciliation, and Uncertainty", st_h),
        Paragraph(
            "Operational archives spanning 2021-2025 cross the 1 July 2023 migration from DMS-Legacy to GridPulse v4. "
            "All pre-migration records must be conformed to canonical asset identifiers, MWh energy scale, settled "
            "monthly inverter export revisions, and unified UTC snapshot timestamps in accordance with BTO's OT "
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
        margin_mm=14,
        top_mm=12,
        bottom_mm=12,
        page_of=True,
        body_pt=7.8,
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
        "1. Energy Reporting Units",
        "Effective 00:00 UTC on 1 July 2023, GridPulse v4 replaces DMS-Legacy for operational outage",
        "accounting. All DMS-Legacy exports carrying energy_unit = kWh (annual feeder logs for calendar",
        "years 2021 and 2022, and weekly primary-substation telemetry prior to July 2023) report energy",
        "in kilowatt-hours and must be divided by 1,000 to express MWh on the GridPulse v4 scale.",
        "Annualized 110 kV bus contingency rates are already normalized to MWh/yr in both systems.",
        "",
        "2. Asset Identifier Crosswalk",
        "GridPulse v4 introduces standardized county-prefixed asset identifiers across 10 kV feeders,",
        "110/10 kV primary substations, and 110 kV buses. Pre-cutover exports carry DMS-Legacy codes",
        "(DMS-F-*, DMS-S-*, BUS_LT_OLD_*). Exact one-to-one legacy-to-canonical mappings and cutover",
        "metadata are maintained in the operational asset registry database.",
        "",
        "3. Snapshot Timestamps and Timezone Alignment",
        "DMS-Legacy bus contingency snapshots were stamped in local Lithuanian time (Europe/Vilnius,",
        "UTC+02:00 EET / UTC+03:00 EEST). From 1 July 2023 onward, GridPulse v4 stamps all network",
        "snapshots in UTC (ISO-8601 Z). Historical snapshots must be converted to UTC before alignment.",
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

    # Sheet 1: 01_2028_Load_Additions
    ws1 = wb.active
    ws1.title = "01_2028_Load_Additions"
    ws1.views.sheetView[0].showGridLines = True
    ws1["A1"] = "Baltijos Tinklo Operavimas AB - Scheduled 2028 110 kV Bus Load Additions"
    ws1["A1"].font = TITLE_FONT
    ws1["A2"] = "Filing Reference: BTO-REL-2028-09  |  Approved Capital Connection Queue (MW)  |  As of 2026-06-04"
    ws1["A2"].font = SUB_FONT

    headers1 = ["bus_id", "county", "scheduled_load_addition_mw", "project_category", "in_service_quarter"]
    for c, h in enumerate(headers1, 1):
        cell = ws1.cell(4, c, h)
        cell.font = HDR_FONT
        cell.fill = HDR_FILL
        cell.alignment = Alignment(horizontal="center" if c != 4 else "left", vertical="center")
        cell.border = BORDER
    ws1.freeze_panes = "A5"

    rows1 = bw["plan_load_rows"]
    for r_idx, row in enumerate(rows1, 5):
        vals = [row["bus_id"], row["county"], row["scheduled_load_addition_mw"], row["project_category"], row["in_service_quarter"]]
        for c, v in enumerate(vals, 1):
            cell = ws1.cell(r_idx, c, v)
            cell.font = BODY_FONT
            cell.border = BORDER
            if c == 3:
                cell.number_format = "0.000"
                cell.alignment = Alignment(horizontal="right")
            elif c in (1, 5):
                cell.alignment = Alignment(horizontal="center")

    tot_r = 5 + len(rows1)
    ws1.cell(tot_r, 1, "TOTAL").font = BOLD_FONT
    ws1.cell(tot_r, 2, f"{len(rows1)} buses").font = BOLD_FONT
    c_tot = ws1.cell(tot_r, 3, f"=SUM(C5:C{tot_r - 1})")
    c_tot.font = BOLD_FONT
    c_tot.number_format = "0.000"
    c_tot.alignment = Alignment(horizontal="right")
    for c in range(1, 6):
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
        ("INDUSTRIAL_RING", 2.00, 2.00, 0.55),
        ("REGIONAL_HUB", 1.80, 2.00, 0.45),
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

    # Sheet 3: 03_Distribution_Reference
    ws3 = wb.create_sheet("03_Distribution_Reference")
    ws3["A1"] = "Distribution Post-Storm Carryover Reference & Event Schedule"
    ws3["A1"].font = TITLE_FONT
    h3 = ["parameter", "value", "unit_or_notes"]
    for c, h in enumerate(h3, 1):
        cell = ws3.cell(3, c, h)
        cell.font = HDR_FONT; cell.fill = HDR_FILL; cell.border = BORDER
    ref_rows = [
        ("statutory_carryover_reference_mwh_yr", 6000.0, "Fixed Commission denominator E_dist_ref (MWh/yr)"),
        ("freezing_rain_event_date", "2025-12-11", "Baltic Freezing-Rain Storm onset date"),
        ("pre_storm_baseline_years", "2022-2024", "Pre-storm outage energy baseline window (MWh/yr)"),
        ("carryover_projection_window", "2026-2028", "3-year annualized average residual outage impact"),
        ("affected_feeder_classes", "BALTIC_COASTAL; INLAND_FOREST", "All 10 kV overhead distribution feeders"),
    ]
    for r_idx, row in enumerate(ref_rows, 4):
        for c, v in enumerate(row, 1):
            cell = ws3.cell(r_idx, c, v)
            cell.font = BODY_FONT; cell.border = BORDER
            if isinstance(v, float):
                cell.number_format = "#,##0.0"
                cell.alignment = Alignment(horizontal="right")
    ws3.freeze_panes = "A4"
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
        ("compound_exposure_identity", "E_2028 = T_2028 * m_DER * F_carry", "MWh/yr per Directive BTO-REL-2028-09"),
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
    ws.title = "Monthly_Thermal_Dispatch"
    ws["A1"] = "Vilnius and Kaunas Municipal CHP Thermal Dispatch Summary (2022-2025)"
    ws["A1"].font = TITLE_FONT
    ws["A2"] = "District-Heating Hot-Water Network Metering (GJ thermal, Celsius)  |  Compiled by Marija Kalvaitis"
    ws["A2"].font = SUB_FONT
    headers = ["year_month", "plant_name", "municipality", "thermal_output_gj", "flow_water_celsius", "return_water_celsius", "biomass_fuel_share"]
    for c, h in enumerate(headers, 1):
        cell = ws.cell(4, c, h)
        cell.font = HDR_FONT; cell.fill = HDR_FILL; cell.border = BORDER
        cell.alignment = Alignment(horizontal="center")
    ws.freeze_panes = "A5"
    for r_idx, row in enumerate(bw["chp_rows"], 5):
        vals = [row[h] for h in headers]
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
                cell.number_format = "0.0%"
                cell.alignment = Alignment(horizontal="right")
            elif c == 1:
                cell.alignment = Alignment(horizontal="center")
    _autosize(ws)
    wb.save(out_path)
    postprocess.normalize_ooxml(
        out_path,
        creator="Marija Kalvaitis",
        last_by="Marija Kalvaitis",
        created="2026-03-11T10:05:22Z",
        modified="2026-03-14T16:41:09Z",
        title="Vilnius and Kaunas Municipal CHP Thermal Dispatch 2022-2025",
        excel=True,
        company="Vilniaus ir Kauno Silumos Tinklai",
    )
