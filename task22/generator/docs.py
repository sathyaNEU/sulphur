#!/usr/bin/env python3
"""task22/generator/docs.py -- Architecture 18 governing documents and parameter plan.

Writes the three governance / OT / parameter pack files into task22/target/:
  1. wcgl_amp_fy2029_capital_standard.pdf  (strictly WHAT-only, LibreOffice Writer via officepdf.py)
  2. scada_cutover_notice_fy2024.txt       (14 March 2024 SCADA migration release memo)
  3. wcgl_fy2029_workstream_parameters.xlsx (3-sheet governance/levers/tariffs workbook)

Strict Econometrician Blind-Read Gate enforced: zero hints on simultaneity,
reverse causality, kurtosis, cumulants, FastICA, heterogeneous persistence rho_i,
unit-indexed slopes beta_i, ARDL, Mean Group, conditional vs unconditional quantiles,
variance compression sigma(X), RIF, or distribution regression.
"""
import datetime as dt
import sys
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Spacer, Table

GEN_DIR = Path(__file__).resolve().parent
TASK_DIR = GEN_DIR.parent
REPO_ROOT = TASK_DIR.parent
WRITERS_DIR = REPO_ROOT / ".claude" / "skills" / "reduce-house-fixes" / "scripts" / "writers"

sys.path.insert(0, str(GEN_DIR))
sys.path.insert(0, str(WRITERS_DIR))

import core  # noqa: E402
import officepdf  # noqa: E402
import postprocess  # noqa: E402


def _write_cutover_notice(target_dir):
    txt = """WAITAKI-CANTERBURY GRID LINES LTD
OPERATIONAL TECHNOLOGY ENGINEERING CHANGE NOTICE
Notice ID: CHG-2024-0401-GCNZ
Date: 14 March 2024
From: Graham Waters, SCADA and Telemetry Migration Lead
To: Network Planning, Asset Management, and Control Room Operations
Subject: FY2024/25 Cutover from CanterGrid v2 to GridCore-NZ SCADA (Effective 1 April 2024)

Effective 00:00 NZDT on 1 April 2024 (start of FY2024/25), Waitaki-Canterbury Grid Lines Ltd
transitions all 11 kV feeder historians, 33/11 kV zone-substation thermal telemetry, load
settlement journals, and regional restoration dispatch logging from CanterGrid v2 to the
GridCore-NZ enterprise platform. Analysts querying multi-year operational extracts spanning
pre-cutover and post-cutover financial years must apply the following conformation rules:

1. Engineering Measurement Units
   - Energy: CanterGrid v2 exports prior to 1 April 2024 report feeder and zone-substation
     unplanned outage energy in kilowatt-hours (energy_unit = kWh). Divide kWh values by
     1,000 to express megawatt-hours (MWh) on the GridCore-NZ scale.
   - Power: CanterGrid v2 exports prior to 1 April 2024 report feeder transfer load and
     substation base load in kilowatts (load_unit = kW). Divide kW values by 1,000 to
     express megawatts (MW) on the GridCore-NZ scale.
   - Duration: CanterGrid v2 restoration tickets dated prior to 1 April 2024 record
     restoration_duration in seconds (duration_unit = seconds). Divide seconds by 60 to
     express minutes on the GridCore-NZ scale.

2. Asset Identifier Crosswalk
   - Pre-cutover feeder and zone-substation records carry legacy historian identifiers
     (CG2-F* and CG2-S*). Map every pre-cutover asset_code to its canonical GridCore-NZ
     feeder_id or substation_id using wcgl_network_assets.sqlite before combining records
     across the 1 April 2024 boundary.

3. Semi-Monthly Telemetry Aggregation
   - Zone-substation thermal outage telemetry is archived in two semi-monthly settlement
     windows per calendar month (H1 starting YYYY-MM-01 and H2 starting YYYY-MM-16).
     Monthly substation outage energy equals the sum of H1 and H2 energy within each
     (substation_id, fy_month) after unit conversion.

4. Append-Only Load Settlement Revisions
   - Monthly zone-substation base-load settlement journals are append-only JSON-lines
     feeds. Preliminary readings (revision_no = 1, PROVISIONAL) may be superseded by
     restated final readings (revision_no = 2, SETTLED). Closed operational accounting
     uses strictly the highest revision_no entry per (substation_id, fy_month).

Signed,
Graham Waters
SCADA and Telemetry Migration Lead
Waitaki-Canterbury Grid Lines Ltd
"""
    out_path = target_dir / "scada_cutover_notice_fy2024.txt"
    out_path.write_text(txt, encoding="utf-8")


def _write_capital_standard_pdf(target_dir):
    h_brand = ParagraphStyle(
        "Brand", fontName="Helvetica-Bold", fontSize=12.5, leading=15,
        textColor=colors.HexColor("#103B4A"), spaceAfter=1,
    )
    h_sub = ParagraphStyle(
        "Sub", fontName="Helvetica", fontSize=8.0, leading=10,
        textColor=colors.HexColor("#4B5563"), spaceAfter=6,
    )
    h_sec = ParagraphStyle(
        "Sec", fontName="Helvetica-Bold", fontSize=9.2, leading=11.5,
        textColor=colors.HexColor("#103B4A"), spaceBefore=5, spaceAfter=2,
    )
    body = ParagraphStyle(
        "Body", fontName="Helvetica", fontSize=8.1, leading=10.6,
        textColor=colors.HexColor("#111827"), spaceAfter=3,
    )
    th = ParagraphStyle(
        "TH", fontName="Helvetica-Bold", fontSize=7.7, leading=9.5,
        textColor=colors.HexColor("#103B4A"),
    )
    td = ParagraphStyle(
        "TD", fontName="Helvetica", fontSize=7.7, leading=9.5,
        textColor=colors.HexColor("#111827"),
    )

    story = [
        Paragraph("WAITAKI-CANTERBURY GRID LINES LTD", h_brand),
        Paragraph(
            "<b>AMP Governance Standard WCGL-AMP-2028-04</b> | Issued: 18 May 2026 | Effective: 1 June 2026 | "
            "Closed Archive Cutoff: 30 June 2026 | Author: Nicholas Smith, DPP4 Regulatory Affairs Lead",
            h_sub,
        ),
        Paragraph("1. Scope, Reporting Calendar, and Exclusions", h_sec),
        Paragraph(
            "This standard governs Waitaki-Canterbury Grid Lines Ltd's (WCGL) FY2028/29 reliability capital "
            "budget allocation (1 April 2028 to 31 March 2029) under New Zealand Commerce Commission Default "
            "Price-Quality Path (DPP4) oversight. All reporting years follow the New Zealand financial year "
            "(1 April to 31 March). Scope covers WCGL's 240 operated 11 kV distribution feeders (120 Plains "
            "Rural, 120 Coastal Mixed; closed archive FY2021/22 to FY2025/26, 60 months), 240 operated "
            "33/11 kV zone substations (120 Industrial Baseload, 120 Suburban Mixed; closed archive FY2018/19 "
            "to FY2025/26, 96 months), and unplanned contingency restoration across WCGL's 160 regional "
            "66 kV/11 kV circuits (80 Canterbury Plains, 80 Foothills and Coastal; closed archive FY2022/23 "
            "to FY2025/26). Scheduled planned-maintenance tickets (PLANNED_MAINTENANCE) are excluded from "
            "unplanned P90 restoration accounting per DPP4 quality-path rules. Bulk wholesale Grid Exit Point "
            "(GXP) electricity market spot prices and upstream South Island hydro-catchment storage sit "
            "outside WCGL's 66/33/11 kV distribution reliability accounting and are excluded. All pre-1 April "
            "2024 CanterGrid v2 records must be conformed to canonical asset identifiers, MWh, MW, minutes, "
            "monthly outage sums, and latest settled load revisions per Change Notice CHG-2024-0401-GCNZ.",
            body,
        ),
        Paragraph("2. Workstream Reliability Targets and Benefit Valuation", h_sec),
        Paragraph(
            "All three workstreams are evaluated against the uniform FY2028/29 operating levers and statutory "
            "DPP4 valuation tariffs filed in wcgl_fy2029_workstream_parameters.xlsx (VoLL = NZD 24,000 per "
            "MWh, or NZD 0.024M/MWh; annualized DPP4 capital charge = NZD 1.20M/yr per NZD 8.0M Base Tranche, "
            "representing a 15.0% capital recovery factor):",
            body,
        ),
        Paragraph(
            "<b>Workstream 1 (W1_Feeder, 11 kV Feeder Load-Transfer Hardening):</b> Uniform FY2028/29 "
            "sustained feeder load-transfer relief is 0.19 MW per Plains Rural feeder (120 feeders) and "
            "0.18 MW per Coastal Mixed feeder (120 feeders). For each feeder class, avoided annual unplanned "
            "outage energy (MWh/yr) measures the expected annual reduction in unplanned outage energy across "
            "all 120 feeders (12 months/yr) resulting from that sustained transfer-duty reduction, holding "
            "feeder baseline conditions, calendar period, and regional wind severity fixed. Annualized benefit "
            "and BCR: Benefit_1 = (Avoided_MWh_Plains + Avoided_MWh_Coastal) x 0.024 (NZD M/yr); "
            "BCR_1 = Benefit_1 / 1.20.",
            body,
        ),
        Paragraph(
            "<b>Workstream 2 (W2_Substation, 33/11 kV Zone-Substation Thermal Capacity Upgrade):</b> Uniform "
            "FY2028/29 permanent base-load relief is 0.090 MW per Industrial Baseload substation (120 "
            "substations) and 0.099 MW per Suburban Mixed substation (120 substations). Semi-monthly thermal "
            "outage logs are summed to balanced monthly totals (MWh/month) and paired with latest settled "
            "monthly base load (MW) and monthly regional wind severity. For each class, avoided annual "
            "unplanned thermal outage energy (MWh/yr) measures the permanent steady-state annual reduction "
            "across all 120 substations (12 months/yr) after monthly load adjustments have fully run through "
            "the fleet, holding substation baseline conditions and wind severity fixed. Annualized benefit and "
            "BCR: Benefit_2 = (Avoided_MWh_Industrial + Avoided_MWh_Suburban) x 0.024 (NZD M/yr); "
            "BCR_2 = Benefit_2 / 1.20.",
            body,
        ),
        Paragraph(
            "<b>Workstream 3 (W3_Automation, 66 kV Subtransmission and Regional Fault-Isolation Rollout):</b> "
            "Uniform FY2028/29 automated fault-isolation coverage increases by +0.55 index points across "
            "active unplanned contingency restoration events in Canterbury Plains and Foothills and Coastal "
            "zones. Under DPP4 quality incentives, each zone's reliability gain is the reduction in the "
            "zone-wide system-level 90th-percentile (P90) unplanned restoration duration (minutes saved, "
            "Q_0.90 baseline minus Q_0.90 post-rollout across the full regional distribution of unplanned "
            "events, holding baseline circuit overhead exposure and storm gust severity distribution fixed). "
            "DPP4 P90 valuation tariffs are NZD 88,000/yr per P90-minute saved in Canterbury Plains and "
            "NZD 80,000/yr per P90-minute saved in Foothills and Coastal. Annualized benefit and BCR: "
            "Benefit_3 = (Saved_Min_Plains x 0.088 + Saved_Min_Foothills x 0.080) (NZD M/yr); "
            "BCR_3 = Benefit_3 / 1.20.",
            body,
        ),
        Paragraph("3. Capital Tranche Allocation Rules (Binding Cap: NZD 32.0M)", h_sec),
        Paragraph(
            "WCGL's FY2028/29 reliability capital budget is capped at NZD 32.0M, deployed strictly in integer "
            "NZD 8.0M tranches (maximum four tranches total). Each workstream qualifies for tranches based on "
            "its Base Tranche BCR_k as defined below; eligible tranches are funded in descending order of "
            "marginal BCR until the NZD 32.0M cap is reached, and any unallocated balance remains in "
            "Contingency Reserve:",
            body,
        ),
    ]

    tier_rows = [
        [
            Paragraph("Funding Tier", th),
            Paragraph("Workstream BCR_k Condition", th),
            Paragraph("Tranches / Capex", th),
            Paragraph("Marginal Tranche BCR & Disposition", th),
        ],
        [
            Paragraph("<b>DEFER</b>", td),
            Paragraph("BCR_k &lt; 1.25", td),
            Paragraph("0 tranches (NZD 0.0M)", td),
            Paragraph("Below hurdle; defer workstream to next AMP cycle", td),
        ],
        [
            Paragraph("<b>BASE TRANCHE</b>", td),
            Paragraph("1.25 &lt;= BCR_k &lt; 2.25", td),
            Paragraph("1 tranche (NZD 8.0M)", td),
            Paragraph("Base marginal BCR = BCR_k; fund core reliability tranche", td),
        ],
        [
            Paragraph("<b>FULL EXPANSION</b>", td),
            Paragraph("BCR_k &gt;= 2.25", td),
            Paragraph("2 tranches (NZD 16.0M)", td),
            Paragraph("Base BCR_k + Expansion tranche (55.56% productivity, marginal BCR = BCR_k x 1.25/2.25 &gt;= 1.25)", td),
        ],
    ]
    tbl = Table(tier_rows, colWidths=[85, 95, 95, 225])
    story.append(tbl)
    story.append(Spacer(1, 5))
    story.append(Paragraph("4. Required Filing Deliverables", h_sec))
    story.append(Paragraph(
        "(1) A structured JSON capital allocation schedule for the Commerce Commission AMP register reporting "
        "each workstream's committed NZD tranche, Contingency Reserve, Base BCR, and six sub-class reliability "
        "estimates; (2) a live formula-linked Excel working model backing the six sub-class estimates, BCRs, "
        "and tranche schedule, opening on the executive allocation summary; and (3) a concise board slide deck "
        "opening directly on Slide 1 with the recommended FY2028/29 capital split.",
        body,
    ))

    pdf_path = target_dir / "wcgl_amp_fy2029_capital_standard.pdf"
    officepdf.build(
        str(pdf_path),
        story=story,
        title="WCGL-AMP-2028-04 FY2028/29 Reliability Capital Allocation Standard",
        author="Nicholas Smith",
        subject="FY2028/29 DPP4 Reliability Capital Governance Standard",
        footer="Waitaki-Canterbury Grid Lines Ltd | WCGL-AMP-2028-04 | Effective 1 June 2026",
        created=dt.datetime(2026, 5, 18, 2, 14, 11, tzinfo=dt.timezone.utc),
        modified=dt.datetime(2026, 5, 19, 4, 28, 42, tzinfo=dt.timezone.utc),
        margin_mm=15,
        top_mm=13,
        bottom_mm=13,
        body_pt=8.1,
    )


def _write_parameters_xlsx(target_dir):
    wb = openpyxl.Workbook()
    teal = PatternFill("solid", fgColor="103B4A")
    sub_fill = PatternFill("solid", fgColor="E8F1F5")
    zebra = PatternFill("solid", fgColor="F7FAFC")
    h_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    t_font = Font(name="Calibri", size=12, bold=True, color="103B4A")
    b_font = Font(name="Calibri", size=10, color="111827")
    bold_font = Font(name="Calibri", size=10, bold=True, color="111827")
    thin = Side(style="thin", color="CBD5E1")
    bdr = Border(bottom=thin)

    # Sheet 1: Budget Governance
    ws1 = wb.active
    ws1.title = "Budget Governance"
    ws1["A1"] = "Waitaki-Canterbury Grid Lines Ltd - FY2028/29 Reliability Capital Governance"
    ws1["A1"].font = t_font
    ws1["A2"] = "Standard Reference: WCGL-AMP-2028-04 | Planning Year: 1 April 2028 to 31 March 2029 | Currency: NZD"
    ws1["A2"].font = Font(name="Calibri", size=9, italic=True, color="4B5563")

    gov_headers = ["Parameter Code", "Governance Parameter", "Filed Value", "Unit", "Statutory Basis"]
    ws1.append([])
    ws1.append(gov_headers)
    for c_i in range(1, 6):
        cell = ws1.cell(4, c_i)
        cell.fill = teal
        cell.font = h_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    ws1.row_dimensions[4].height = 22

    gov_rows = [
        ("BUDGET_CAP_NZDM", "Binding FY2028/29 reliability capital budget cap", core.BUDGET_CAP_NZDM, "NZD million", "WCGL-AMP-2028-04 Sec 3"),
        ("TRANCHE_CAPEX_NZDM", "Standard integer capital tranche size", core.TRANCHE_CAPEX_NZDM, "NZD million", "WCGL-AMP-2028-04 Sec 3"),
        ("MAX_TRANCHES", "Maximum total tranches funded across portfolio", 4, "tranches", "NZD 32.0M / NZD 8.0M"),
        ("ANNUAL_CAPEX_CHARGE_NZDM", "Annualized DPP4 capital recovery charge per Base Tranche (15.0% CRF)", core.ANNUAL_CAPEX_CHARGE_NZDM, "NZD million/yr", "Commerce Commission DPP4"),
        ("BCR_FLOOR", "Minimum Base Tranche Benefit-Cost Ratio hurdle (1 tranche = NZD 8.0M)", core.BCR_FLOOR, "ratio", "WCGL-AMP-2028-04 Sec 3"),
        ("BCR_EXPANSION", "Full Expansion Benefit-Cost Ratio hurdle (2 tranches = NZD 16.0M)", core.BCR_EXPANSION, "ratio", "WCGL-AMP-2028-04 Sec 3"),
        ("EXPANSION_MARGINAL_SHARE", "Secondary Expansion tranche marginal productivity factor (1.25 / 2.25)", round(core.BCR_FLOOR / core.BCR_EXPANSION, 6), "share", "WCGL-AMP-2028-04 Sec 3"),
    ]
    for idx, row in enumerate(gov_rows, 5):
        ws1.append(list(row))
        for c_i in range(1, 6):
            cell = ws1.cell(idx, c_i)
            cell.font = bold_font if c_i == 1 else b_font
            cell.border = bdr
            if idx % 2 == 0:
                cell.fill = zebra
            if c_i == 3:
                cell.alignment = Alignment(horizontal="right", indent=1)
                cell.number_format = "#,##0.000000" if row[0] == "EXPANSION_MARGINAL_SHARE" else ("#,##0" if isinstance(row[2], int) else "#,##0.00")
            else:
                cell.alignment = Alignment(horizontal="left", indent=1)
    for c_i, w in enumerate([28, 56, 16, 18, 28], 1):
        ws1.column_dimensions[get_column_letter(c_i)].width = w
    ws1.freeze_panes = "A5"

    # Sheet 2: Workstream Levers
    ws2 = wb.create_sheet("Workstream Levers")
    ws2["A1"] = "FY2028/29 Uniform Class Workstream Levers (WCGL-AMP-2028-04)"
    ws2["A1"].font = t_font
    ws2["A2"] = "Uniform per-asset or zone-wide intervention shifts evaluated across closed operational asset populations"
    ws2["A2"].font = Font(name="Calibri", size=9, italic=True, color="4B5563")
    ws2.append([])
    lev_headers = [
        "Workstream", "Sub-Class / Zone", "Operated Units", "Annualization Months",
        "Filed Uniform Lever", "Lever Unit", "Archive Window (NZ FY)",
    ]
    ws2.append(lev_headers)
    for c_i in range(1, 8):
        cell = ws2.cell(4, c_i)
        cell.fill = teal
        cell.font = h_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    ws2.row_dimensions[4].height = 22

    lev_rows = [
        ("W1_Feeder", "Plains Rural", core.S1_N_CLASS, 12, core.S1_DX_PLAINS, "MW load-transfer relief / feeder", "FY2021/22 to FY2025/26 (60 mo)"),
        ("W1_Feeder", "Coastal Mixed", core.S1_N_CLASS, 12, core.S1_DX_COASTAL, "MW load-transfer relief / feeder", "FY2021/22 to FY2025/26 (60 mo)"),
        ("W2_Substation", "Industrial Baseload", core.S2_N_CLASS, 12, core.S2_DX_IND, "MW permanent base-load relief / substation", "FY2018/19 to FY2025/26 (96 mo)"),
        ("W2_Substation", "Suburban Mixed", core.S2_N_CLASS, 12, core.S2_DX_SUB, "MW permanent base-load relief / substation", "FY2018/19 to FY2025/26 (96 mo)"),
        ("W3_Automation", "Canterbury Plains", 80, 1, core.S3_DX_PLAINS, "index points automation coverage increase", "FY2022/23 to FY2025/26 (unplanned)"),
        ("W3_Automation", "Foothills and Coastal", 80, 1, core.S3_DX_FOOTHILLS, "index points automation coverage increase", "FY2022/23 to FY2025/26 (unplanned)"),
    ]
    for idx, row in enumerate(lev_rows, 5):
        ws2.append(list(row))
        for c_i in range(1, 8):
            cell = ws2.cell(idx, c_i)
            cell.font = bold_font if c_i == 1 else b_font
            cell.border = bdr
            if idx % 2 == 0:
                cell.fill = zebra
            if c_i in (3, 4):
                cell.alignment = Alignment(horizontal="right", indent=1)
                cell.number_format = "#,##0"
            elif c_i == 5:
                cell.alignment = Alignment(horizontal="right", indent=1)
                cell.number_format = "0.000"
            else:
                cell.alignment = Alignment(horizontal="left", indent=1)
    for c_i, w in enumerate([18, 24, 16, 22, 20, 40, 34], 1):
        ws2.column_dimensions[get_column_letter(c_i)].width = w
    ws2.freeze_panes = "A5"

    # Sheet 3: DPP4 Valuation Rates
    ws3 = wb.create_sheet("DPP4 Valuation Rates")
    ws3["A1"] = "NZ Commerce Commission DPP4 Statutory Reliability Valuation Tariffs"
    ws3["A1"].font = t_font
    ws3["A2"] = "Applicable to FY2028/29 AMP Reliability Capital Business Cases (NZD)"
    ws3["A2"].font = Font(name="Calibri", size=9, italic=True, color="4B5563")
    ws3.append([])
    val_headers = ["Rate Code", "Applicable Workstream / Zone", "Statutory Tariff", "Unit", "NZD Million Equivalent"]
    ws3.append(val_headers)
    for c_i in range(1, 6):
        cell = ws3.cell(4, c_i)
        cell.fill = teal
        cell.font = h_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    ws3.row_dimensions[4].height = 22

    val_rows = [
        ("VOLL_UNPLANNED", "W1_Feeder & W2_Substation (Avoided Unplanned Outage Energy)", 24000.0, "NZD / MWh", core.VOLL_NZDM_PER_MWH),
        ("P90_TARIFF_PLAINS", "W3_Automation - Canterbury Plains (Zone-Wide P90 Saved)", 88000.0, "NZD / yr per P90-min", core.P90_TARIFF_PLAINS_NZDM),
        ("P90_TARIFF_FOOTHILLS", "W3_Automation - Foothills and Coastal (Zone-Wide P90 Saved)", 80000.0, "NZD / yr per P90-min", core.P90_TARIFF_FOOTHILLS_NZDM),
    ]
    for idx, row in enumerate(val_rows, 5):
        ws3.append(list(row))
        for c_i in range(1, 6):
            cell = ws3.cell(idx, c_i)
            cell.font = bold_font if c_i == 1 else b_font
            cell.border = bdr
            if idx % 2 == 0:
                cell.fill = zebra
            if c_i == 3:
                cell.alignment = Alignment(horizontal="right", indent=1)
                cell.number_format = "#,##0"
            elif c_i == 5:
                cell.alignment = Alignment(horizontal="right", indent=1)
                cell.number_format = "0.000"
            else:
                cell.alignment = Alignment(horizontal="left", indent=1)
    for c_i, w in enumerate([24, 58, 18, 24, 24], 1):
        ws3.column_dimensions[get_column_letter(c_i)].width = w
    ws3.freeze_panes = "A5"

    xlsx_path = target_dir / "wcgl_fy2029_workstream_parameters.xlsx"
    wb.save(str(xlsx_path))
    postprocess.normalize_ooxml(
        str(xlsx_path),
        creator="Justin Martin",
        last_by="Justin Martin",
        created="2026-06-09T00:22:14Z",
        modified="2026-06-11T03:47:33Z",
        title="WCGL FY2028/29 Reliability Workstream Governance Parameters",
        excel=True,
        company="Waitaki-Canterbury Grid Lines Ltd",
    )


def build_docs(target_dir):
    target_dir = Path(target_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    _write_cutover_notice(target_dir)
    _write_capital_standard_pdf(target_dir)
    _write_parameters_xlsx(target_dir)
    return 3


if __name__ == "__main__":
    n = build_docs(TASK_DIR / "target")
    print(f"docs.py OK: {n} documents written")
