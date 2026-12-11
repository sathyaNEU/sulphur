#!/usr/bin/env python3
"""task22/generator/deliver.py (Architecture 7): Emit all three golden deliverables under
task22/golden/ strictly from task22/generator/figures.json:
  1. red_austral_2027_standby_reserve.csv
  2. red_austral_2027_reliability_conformation.xlsx (live formulas, postprocess normalized)
  3. red_austral_2027_committee_briefing.pptx     (6-slide committee deck, native vector charts, postprocess normalized)
"""
import csv
import datetime as dt
import json
import os
import sys

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(
    os.path.dirname(TASK_DIR),
    ".claude", "skills", "reduce-house-fixes", "scripts", "writers",
)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import postprocess  # noqa: E402
import world as WD  # noqa: E402

ZONES = WD.ZONES
FIG_PATH = os.path.join(HERE, "figures.json")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")


def _write_golden_csv(fig, golden_dir):
    Z = fig["zones"]
    out_path = os.path.join(golden_dir, WD.GOLDEN_CSV)
    header = [
        "zone",
        "substation_bay_outage_mwh",
        "corridor_outage_mwh",
        "ffr_firming_relief_mwh",
        "net_eue_mwh",
        "statutory_ceiling_mwh",
        "certification_status",
        "mandatory_standby_reserve_mwh",
    ]
    rows = []
    for z in ZONES:
        d = Z[z]
        rows.append([
            z,
            f"{d['s1_golden']:.2f}",
            f"{d['s2_golden']:.2f}",
            f"{d['s3_golden']:.2f}",
            f"{d['net_eue_exact']:.2f}",
            f"{d['ceiling_mwh']:.2f}",
            d["status"],
            d["contracted_standby_mwh"],
        ])
    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    ts = dt.datetime.fromisoformat(WD.GOLDEN_CSV_MTIME).replace(tzinfo=dt.timezone.utc).timestamp()
    os.utime(out_path, (ts, ts))
    return out_path


def _style_table_block(ws, hdr_row, last_row, max_col, col_widths, num_fmts, total_row=None):
    navy = PatternFill("solid", fgColor="102A43")
    zebra = PatternFill("solid", fgColor="F5F8FB")
    tot_fill = PatternFill("solid", fgColor="E6EEF5")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1B2430")
    tot_font = Font(name="Calibri", size=10, bold=True, color="102A43")
    thin = Side(style="thin", color="C5D1DE")
    med_top = Side(style="medium", color="102A43")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    tot_border = Border(left=thin, right=thin, top=med_top, bottom=med_top)

    ws.views.sheetView[0].showGridLines = True
    for ci, w in enumerate(col_widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(ci)].width = w
    for ci in range(1, max_col + 1):
        c = ws.cell(row=hdr_row, column=ci)
        c.fill = navy
        c.font = hdr_font
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = border
    ws.row_dimensions[hdr_row].height = 24
    for ri in range(hdr_row + 1, last_row + 1):
        is_tot = (total_row is not None and ri == total_row)
        for ci in range(1, max_col + 1):
            c = ws.cell(row=ri, column=ci)
            c.font = tot_font if is_tot else body_font
            if is_tot:
                c.fill = tot_fill
                c.border = tot_border
            else:
                if (ri - hdr_row) % 2 == 0:
                    c.fill = zebra
                c.border = border
            if ci in num_fmts:
                c.number_format = num_fmts[ci]
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")


def _write_golden_xlsx(fig, golden_dir):
    Z = fig["zones"]
    B = fig["bands"]
    C = fig["cleaning"]
    M = fig["models"]
    FAL = fig["falsification"]
    RT = fig["routes"]

    wb = openpyxl.Workbook()
    title_font = Font(name="Calibri", size=13, bold=True, color="102A43")
    sub_font = Font(name="Calibri", size=10, italic=True, color="334E68")
    sec_font = Font(name="Calibri", size=11, bold=True, color="102A43")

    # Sheet 1: Standby_Reserve_Schedule (opens on the call sentence & live Excel formulas)
    ws1 = wb.active
    ws1.title = "Standby_Reserve_Schedule"
    ws1["A1"] = "Red Austral de Transmision S.A. - 2027 RS-2027 Standby Reserve Certification"
    ws1["A1"].font = title_font
    ws1["A2"] = (
        "Recommendation: Contract 1,390 MWh of 2027 mandatory N-1 standby reserve across Biobio (480 MWh), "
        "Los Lagos (370 MWh), and Valparaiso (540 MWh); Atacama, Coquimbo, and Maule pass certification (0 MWh), "
        "rejecting the inverted 860 MWh call implied by standard unadjusted models."
    )
    ws1["A2"].font = sub_font
    ws1["A3"] = f"As-of date: {fig['as_of']} | Standard: RS-2027 (40.0 MWh/TWh statutory EUE ceiling)"
    ws1["A3"].font = Font(name="Calibri", size=9, color="4B5A6B")

    ws1.append([])
    ws1.append([
        "Zone",
        "Filed 2027 Demand (TWh)",
        "Step 1: Substation Bays (MWh)",
        "Step 2: Corridors (MWh)",
        "Step 3: FFR Firming Relief (MWh)",
        "Net EUE = E1 + E2 - E3 (MWh)",
        "Statutory Ceiling L_z (MWh)",
        "Margin vs Ceiling (MWh)",
        "Certification Status",
        "Filed Standby Block B_z (MWh)",
        "Contracted Standby Reserve (MWh)",
    ])
    for i, z in enumerate(ZONES):
        r = 6 + i
        s_row = 5 + i
        ws1.append([
            z,
            Z[z]["load_twh_2027"],
            f"=Step1_Substation_Bays!D{s_row}",
            f"=Step2_Corridor_Outages!E{s_row}",
            f"=Step3_FFR_Firming!E{s_row}",
            f"=C{r}+D{r}-E{r}",
            f"=B{r}*40",
            f"=F{r}-G{r}",
            f'=IF(F{r}>=G{r},"BREACH","COMPLIANT")',
            Z[z]["standby_block_mwh"],
            f'=IF(I{r}="BREACH",J{r},0)',
        ])
    ws1.append([
        "Red Austral Total",
        "=SUM(B6:B11)",
        "=SUM(C6:C11)",
        "=SUM(D6:D11)",
        "=SUM(E6:E11)",
        "=SUM(F6:F11)",
        "=SUM(G6:G11)",
        "=F12-G12",
        '=COUNTIF(I6:I11,"BREACH")&" Breaching"',
        "=SUM(J6:J11)",
        "=SUM(K6:K11)",
    ])
    _style_table_block(
        ws1, 5, 12, 11,
        [18, 16, 20, 18, 20, 20, 18, 18, 16, 18, 20],
        {2: "0.0", 3: "#,##0.00", 4: "#,##0.00", 5: "#,##0.00", 6: "#,##0.00", 7: "#,##0", 8: "+#,##0.00;-#,##0.00;0.00", 10: "#,##0", 11: "#,##0"},
        total_row=12,
    )
    ws1.freeze_panes = "A6"
    ws1["A14"] = "Notes: Net EUE = E1 + E2 - E3 is a Combine quantity feeding the RS-2027 certification trigger (Net EUE >= L_z)."
    ws1["A14"].font = Font(name="Calibri", size=9, italic=True, color="4B5A6B")

    # Sheet 2: Step1_Substation_Bays
    ws2 = wb.create_sheet("Step1_Substation_Bays")
    ws2["A1"] = "Independent Step 1: 2027 HV Substation Condition-Watch Bay Forced-Outage MWh (Day-1 ACPU)"
    ws2["A1"].font = title_font
    ws2["A2"] = (
        f"Clean spells: {C['s1_spells_clean_rows']:,} ({C['s1_legacy_bridged']:,} legacy bay IDs bridged, "
        f"{C['s1_comm_clean_rows']:,} ACPU commissionings, {C['s1_fleet_total']:,} Dec 2026 active watch bays)."
    )
    ws2["A2"].font = sub_font
    ws2.append([])
    ws2.append([
        "Zone", "Dec 2026 Watch Bays", "Fitted ACPU Trip Log-Odds",
        "Golden E1 (MWh)", "Band Low (MWh)", "Band High (MWh)",
        "Direct Raw (MWh)", "Static T-Learner (MWh)", "Post-Comm Const Rate (MWh)", "Over-Corrected (MWh)",
    ])
    for z in ZONES:
        ws2.append([
            z, C["s1_fleet_by_zone"][z], M["s1_acpu_log_odds_by_zone"][z],
            Z[z]["s1_golden"], B["step1"][z][0], B["step1"][z][1],
            Z[z]["s1_direct"], Z[z]["s1_rigorous"], Z[z]["s1_onefact"], Z[z]["s1_over"],
        ])
    ws2.append([
        "Total / Mean", "=SUM(B5:B10)", "=AVERAGE(C5:C10)",
        "=SUM(D5:D10)", "=SUM(E5:E10)", "=SUM(F5:F10)",
        "=SUM(G5:G10)", "=SUM(H5:H10)", "=SUM(I5:I10)", "=SUM(J5:J10)",
    ])
    _style_table_block(
        ws2, 4, 11, 10,
        [16, 16, 18, 16, 15, 15, 16, 18, 20, 17],
        {2: "#,##0", 3: "+0.000;-0.000;0.000", 4: "#,##0.00", 5: "#,##0.00", 6: "#,##0.00", 7: "#,##0.00", 8: "#,##0.00", 9: "#,##0.00", 10: "#,##0.00"},
        total_row=11,
    )
    ws2.freeze_panes = "A5"

    # Sheet 3: Step2_Corridor_Outages
    ws3 = wb.create_sheet("Step2_Corridor_Outages")
    ws3["A1"] = "Independent Step 2: 2027 HV Transmission Corridor Forced-Outage MWh (2027 Transfer Plan)"
    ws3["A1"].font = title_font
    ws3["A2"] = (
        f"Clean panel: {C['s2_panel_clean_rows']:,} corridor-years across {C['s2_corridors_total']:,} corridors "
        f"({C['s2_bus_flow_rows']:,} quarterly bus-flow rows); fitted signed-flow slope kappa = {M['s2_kappa_hat']:.3f} "
        f"(smearing = {M['s2_smear']:.4f})."
    )
    ws3["A2"].font = sub_font
    ws3.append([])
    ws3.append([
        "Zone", "Corridors", "Importing / Exporting", "2021-26 Uncond. Mean (MWh/yr)",
        "Golden E2 (MWh)", "Band Low (MWh)", "Band High (MWh)",
        "2026-Only Bus Flow (MWh)", "Direct Flat (MWh)", "Zone/Yr FE No Bus Flow (MWh)", "Per-Zone No Bus Flow (MWh)",
    ])
    for z in ZONES:
        ws3.append([
            z, C["s2_corridors_by_zone"][z],
            f"{C['s2_importing_by_zone'][z]} / {C['s2_exporting_by_zone'][z]}",
            C["s2_uncond_mean_by_zone"][z],
            Z[z]["s2_golden"], B["step2"][z][0], B["step2"][z][1],
            Z[z]["s2_r2026"], Z[z]["s2_direct"], Z[z]["s2_rigorous"], Z[z]["s2_per_zone_no_r"],
        ])
    ws3.append([
        "Total / Mean", "=SUM(B5:B10)", "491 / 491", "=AVERAGE(D5:D10)",
        "=SUM(E5:E10)", "=SUM(F5:F10)", "=SUM(G5:G10)",
        "=SUM(H5:H10)", "=SUM(I5:I10)", "=SUM(J5:J10)", "=SUM(K5:K10)",
    ])
    _style_table_block(
        ws3, 4, 11, 11,
        [15, 11, 18, 22, 16, 15, 15, 18, 16, 22, 20],
        {2: "#,##0", 4: "0.000", 5: "#,##0.00", 6: "#,##0.00", 7: "#,##0.00", 8: "#,##0.00", 9: "#,##0.00", 10: "#,##0.00", 11: "#,##0.00"},
        total_row=11,
    )
    ws3.freeze_panes = "A5"

    # Sheet 4: Step3_FFR_Firming
    ws4 = wb.create_sheet("Step3_FFR_Firming")
    ws4["A1"] = "Independent Step 3: 2027 Deliverable Industrial FFR Firming Relief MWh (Dec 2026 Active Roster)"
    ws4["A1"].font = title_font
    ws4["A2"] = (
        f"Enrolled 2021-2026: {C['s3_enrolled_total']:,} ({C['s3_exited_early_total']:,} early exits, "
        f"{C['s3_roster_total']:,} active Dec 2026 with 2027 coverage); clean telemetry: {C['s3_tel_clean_rows']:,} rows; "
        f"cloglog log-tenure slope = {M['s3_tenure_log_slope']:.3f}; filed 2027 N-1 hours = {C['s3_peak_hours_total']:.2f} h/yr."
    )
    ws4["A2"].font = sub_font
    ws4.append([])
    ws4.append([
        "Zone", "Dec 2026 Active Facilities", "Dec 2026 Active MW", "12m Base Monthly Exit Rate",
        "Golden E3 (MWh)", "Band Low (MWh)", "Band High (MWh)",
        "Direct Raw Active (MWh)", "Zero-Attrition WLS (MWh)", "Pooled Const. Rate (MWh)", "Hedge 10% Cut (MWh)",
    ])
    for z in ZONES:
        ws4.append([
            z, C["s3_roster_by_zone"][z], C["s3_roster_mw_by_zone"][z], M["s3_zone_base_haz_12m"][z],
            Z[z]["s3_golden"], B["step3"][z][0], B["step3"][z][1],
            Z[z]["s3_direct"], Z[z]["s3_rigorous"], Z[z]["s3_onefact"], Z[z]["s3_hedge"],
        ])
    ws4.append([
        "Total / Mean", "=SUM(B5:B10)", "=SUM(C5:C10)", "=AVERAGE(D5:D10)",
        "=SUM(E5:E10)", "=SUM(F5:F10)", "=SUM(G5:G10)",
        "=SUM(H5:H10)", "=SUM(I5:I10)", "=SUM(J5:J10)", "=SUM(K5:K10)",
    ])
    _style_table_block(
        ws4, 4, 11, 11,
        [15, 20, 16, 20, 16, 15, 15, 18, 20, 18, 17],
        {2: "#,##0", 3: "#,##0.00", 4: "0.00%", 5: "#,##0.00", 6: "#,##0.00", 7: "#,##0.00", 8: "#,##0.00", 9: "#,##0.00", 10: "#,##0.00", 11: "#,##0.00"},
        total_row=11,
    )
    ws4.freeze_panes = "A5"

    # Sheet 5: Falsification_Checks
    ws5 = wb.create_sheet("Falsification_Checks")
    ws5["A1"] = "Historical Cross-Axis Validation Checks (100% Historical 2021-2026 Observables, Zero 2027 Data)"
    ws5["A1"].font = title_font
    ws5.append([])
    ws5.append(["Step", "Historical Check", "Observed", "Golden Model", "Primary Rival", "Rival Model Description"])
    ws5.append([
        "Step 1", "2021-2025 months 1-4 forced-trip rate gap (Group B minus Group A)",
        FAL["s1_obs_grpB_minus_A"], FAL["s1_golden_grpB_minus_A"], FAL["s1_static_grpB_minus_A"],
        f"Static ever-commissioned T-learner (MAE {FAL['s1_static_mae']:.4f} vs golden {FAL['s1_tv_mae']:.4f})",
    ])
    ws5.append([
        "Step 2", "2025-2026 out-of-time log-outage gap (stressing vs relieving high shifts, fit 2021-2024)",
        FAL["s2_obs_gap"], FAL["s2_golden_gap"], FAL["s2_rigorous_gap"],
        f"Zone/Year FE quadratic shift panel without bus flow (pooled delta t-stat = {FAL['s2_pooled_delta_t']:+.2f})",
    ])
    ws5.append([
        "Step 3", "2026 realized MW-month retention share on Dec 2025 active FFR roster (Biobio, Los Lagos, Valparaiso)",
        FAL["s3_obs_ret_hi"], FAL["s3_golden_ret_hi"], FAL["s3_zero_ret_hi"],
        f"Zero-attrition live-roster WLS (all-zone MAE {FAL['s3_zero_mae']:.4f} vs golden {FAL['s3_gold_mae']:.4f}; pooled const = {FAL['s3_pooled_ret_hi']:.4f})",
    ])
    _style_table_block(ws5, 3, 6, 6, [10, 56, 12, 14, 14, 58], {3: "+0.0000;-0.0000;0.0000", 4: "+0.0000;-0.0000;0.0000", 5: "+0.0000;-0.0000;0.0000"})

    # Sheet 6: Variant_Battery
    ws6 = wb.create_sheet("Variant_Battery")
    ws6["A1"] = f"Variant Battery Summary ({fig['cartesian_combos']:,} Cartesian Combinations, {fig['cartesian_flips']} Call Flips)"
    ws6["A1"].font = title_font
    ws6["A2"] = f"Worst Cartesian boundary margin: {fig['worst_cartesian_margin_mwh']:.1f} MWh on {fig['worst_cartesian_zone']} | Min golden margin-to-spread: {fig['min_margin_to_spread']:.2f}x"
    ws6["A2"].font = sub_font
    ws6.append([])
    ws6.append(["Step", "Variant", "Atacama", "Biobio", "Coquimbo", "Los Lagos", "Maule", "Valparaiso"])
    for label, vmap in (("Step 1", fig["variants_s1"]), ("Step 2", fig["variants_s2"]), ("Step 3", fig["variants_s3"])):
        for vk, vdict in vmap.items():
            ws6.append([label, vk] + [vdict[z] for z in ZONES])
    _style_table_block(
        ws6, 4, ws6.max_row, 8,
        [10, 22, 13, 13, 13, 13, 13, 13],
        {c: "#,##0.00" for c in range(3, 9)},
    )
    ws6.freeze_panes = "A5"

    # Sheet 7: Alternative_Routes
    ws7 = wb.create_sheet("Alternative_Routes")
    ws7["A1"] = "Comparison of Golden Call vs Shortcuts, Single-Step Drops, and Run Routes"
    ws7["A1"].font = title_font
    ws7.append([])
    ws7.append(["Route", "Atacama Net EUE", "Biobio Net EUE", "Coquimbo Net EUE", "Los Lagos Net EUE", "Maule Net EUE", "Valparaiso Net EUE", "Contracted Standby (MWh)", "Breaching Zones"])
    route_order = [
        ("golden", "Golden (conformed RS-2027)"),
        ("direct", "Direct raw historical averages"),
        ("rigorous", "Strongest standard unadjusted route"),
        ("drop_s1", "Drop Step 1 only (static T-learner)"),
        ("drop_s2", "Drop Step 2 only (no bus-flow regime)"),
        ("drop_s3", "Drop Step 3 only (zero ongoing attrition)"),
        ("drop_s1_s2", "Drop Steps 1 and 2"),
        ("drop_s1_s3", "Drop Steps 1 and 3"),
        ("drop_s2_s3", "Drop Steps 2 and 3"),
        ("cutoff", "Cutoff run route (all three)"),
        ("generous", "Generous over-corrected route"),
        ("hedge", "Hedge sensitivity-only route"),
    ]
    for rk, rlabel in route_order:
        rd = RT[rk]
        bz = ", ".join(rd["breach_zones"]) if rd["breach_zones"] else "None"
        ws7.append([rlabel] + [rd["net_eue"][z] for z in ZONES] + [rd["total_standby_mwh"], bz])
    _style_table_block(
        ws7, 3, ws7.max_row, 9,
        [36, 16, 16, 16, 16, 16, 17, 22, 34],
        {c: "#,##0.0" for c in range(2, 8)} | {8: "#,##0"},
    )
    ws7.freeze_panes = "A4"

    # Sheet 8: Notes_and_Definitions
    ws8 = wb.create_sheet("Notes_and_Definitions")
    ws8["A1"] = "RS-2027 Definitions, Conformation Notes, and Scope Exclusions"
    ws8["A1"].font = title_font
    ws8.append([])
    ws8.append(["Topic", "RS-2027 Specification"])
    notes = [
        ("Reporting entity and as-of date", f"{WD.ORG}; historical archives closed 31 December 2026; filing as-of {fig['as_of']}."),
        ("Combine identity", "Net EUE(z) = E1(z) + E2(z) - E3(z) in expected annual 2027 MWh (RS-2027 Section 2.1)."),
        ("Statutory certification trigger", "Ceiling L_z = 40.0 MWh/TWh x filed 2027 TWh demand; Net EUE >= L_z contracts full 4-hour N-1 block B_z, else 0 MWh (Section 2.2)."),
        ("Step 1 conformation", f"Bridged {C['s1_legacy_bridged']:,} pre-2024 legacy bay IDs via crosswalk, removed {C['s1_spells_dups_dropped']:,} re-export duplicates and {C['s1_spells_test_dropped']:,} cancelled test rows; evaluated 2,530 Dec 2026 active watch bays under Day-1 ACPU."),
        ("Step 2 conformation", f"Merged 982 corridors to {C['s2_bus_flow_rows']:,} quarterly bus-flow rows and {C['s2_panel_clean_rows']:,} clean historical corridor-years; evaluated on 2027 transfer plan at age_2027 = age_2026 + 1."),
        ("Step 3 conformation", f"Reconciled 10,800 permanent enrollments against {C['s3_tel_clean_rows']:,} clean monthly active telemetry rows; evaluated {C['s3_roster_total']:,} Dec 2026 active facilities through contractual maturities and 4.00 h/yr filed N-1 contingency hours."),
        ("Excluded files", "Operational overtime expenses, transformer oil invoices, and SCADA comms uptime logs lie outside RS-2027 streams and were excluded."),
        ("Reproducibility", "All three golden estimators and all 42 step variants are deterministic convex optimization or regression fits with zero Monte Carlo variance."),
    ]
    for topic, desc in notes:
        ws8.append([topic, desc])
    _style_table_block(ws8, 3, ws8.max_row, 2, [30, 108], {})
    for ri in range(4, ws8.max_row + 1):
        ws8.cell(row=ri, column=2).alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
        ws8.row_dimensions[ri].height = 28

    fn, creator, last_by, created_z, modified_z = WD.CONTAINER_STAMPS["golden_xlsx"]
    out_path = os.path.join(golden_dir, fn)
    wb.save(out_path)
    postprocess.normalize_ooxml(
        out_path, creator=creator, last_by=last_by,
        created=created_z, modified=modified_z,
        title="Red Austral 2027 RS-2027 Reliability Conformation and Standby Reserve Workbook",
        excel=True, company=WD.ORG,
    )
    return out_path


def _add_slide_chrome(slide, prs, title_text, subtitle_text, slide_num, source_text):
    NAVY = RGBColor(0x10, 0x2A, 0x43)
    TEAL = RGBColor(0x1E, 0x60, 0x91)
    MUTED = RGBColor(0x52, 0x60, 0x6D)
    LINE_CLR = RGBColor(0xD9, 0xE2, 0xEC)

    # Top accent bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), prs.slide_width, Inches(0.10))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    # Title (single-line crisp finding header)
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.20), Inches(12.23), Inches(0.54))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.name = "Calibri"
    p.font.size = Pt(17.5)
    p.font.bold = True
    p.font.color.rgb = NAVY

    # Subtitle
    stb = slide.shapes.add_textbox(Inches(0.55), Inches(0.76), Inches(12.23), Inches(0.36))
    stf = stb.text_frame
    stf.word_wrap = True
    sp = stf.paragraphs[0]
    sp.text = subtitle_text
    sp.font.name = "Calibri"
    sp.font.size = Pt(11.0)
    sp.font.color.rgb = TEAL

    # Footer divider + source strip + slide number
    fline = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(7.00), Inches(12.23), Inches(0.015))
    fline.fill.solid()
    fline.fill.fore_color.rgb = LINE_CLR
    fline.line.fill.background()

    ftb = slide.shapes.add_textbox(Inches(0.55), Inches(7.06), Inches(11.0), Inches(0.32))
    fp = ftb.text_frame.paragraphs[0]
    fp.text = f"Source: {source_text} | Red Austral de Transmision S.A. | As-of {WD.AS_OF}"
    fp.font.name = "Calibri"
    fp.font.size = Pt(8.5)
    fp.font.color.rgb = MUTED

    ntb = slide.shapes.add_textbox(Inches(11.8), Inches(7.06), Inches(0.95), Inches(0.32))
    np_ = ntb.text_frame.paragraphs[0]
    np_.text = f"{slide_num} / 6"
    np_.alignment = PP_ALIGN.RIGHT
    np_.font.name = "Calibri"
    np_.font.size = Pt(9)
    np_.font.bold = True
    np_.font.color.rgb = NAVY


def _add_styled_table(slide, rows, left, top, width, height, col_widths, right_cols=()):
    NAVY = RGBColor(0x10, 0x2A, 0x43)
    ZEBRA = RGBColor(0xF4, 0xF7, 0xFA)
    WHITE = RGBColor(0xFF, 0xFF, 0xFF)
    TEXT = RGBColor(0x1B, 0x24, 0x30)

    tbl_shape = slide.shapes.add_table(len(rows), len(rows[0]), left, top, width, height)
    tbl = tbl_shape.table
    for ci, w in enumerate(col_widths):
        tbl.columns[ci].width = w
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = tbl.cell(ri, ci)
            cell.text = str(val)
            cell.fill.solid()
            if ri == 0:
                cell.fill.fore_color.rgb = NAVY
            elif ri % 2 == 0:
                cell.fill.fore_color.rgb = ZEBRA
            else:
                cell.fill.fore_color.rgb = WHITE
            p = cell.text_frame.paragraphs[0]
            p.font.name = "Calibri"
            p.font.size = Pt(9.0 if ri == 0 else 8.8)
            p.font.bold = (ri == 0 or ci == 0)
            p.font.color.rgb = WHITE if ri == 0 else TEXT
            p.alignment = PP_ALIGN.RIGHT if (ci in right_cols and ri > 0) else (PP_ALIGN.CENTER if ri == 0 else PP_ALIGN.LEFT)
    return tbl_shape


def _add_bar_chart(slide, cats, series_list, left, top, width, height, title_str, colors_rgb):
    cdata = CategoryChartData()
    cdata.categories = cats
    for name, vals in series_list:
        cdata.add_series(name, vals)
    chart_shape = slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, left, top, width, height, cdata)
    chart = chart_shape.chart
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.BOTTOM
    chart.legend.include_in_layout = False
    chart.legend.font.name = "Calibri"
    chart.legend.font.size = Pt(9)
    chart.has_title = True
    chart.chart_title.text_frame.text = title_str
    chart.chart_title.text_frame.paragraphs[0].font.name = "Calibri"
    chart.chart_title.text_frame.paragraphs[0].font.size = Pt(11)
    chart.chart_title.text_frame.paragraphs[0].font.bold = True
    chart.chart_title.text_frame.paragraphs[0].font.color.rgb = RGBColor(0x10, 0x2A, 0x43)

    for si, rgb in enumerate(colors_rgb):
        s = chart.series[si]
        s.format.fill.solid()
        s.format.fill.fore_color.rgb = rgb
    chart.value_axis.tick_labels.font.name = "Calibri"
    chart.value_axis.tick_labels.font.size = Pt(8.5)
    chart.category_axis.tick_labels.font.name = "Calibri"
    chart.category_axis.tick_labels.font.size = Pt(8.5)
    return chart_shape


def _write_golden_pptx(fig, golden_dir):
    Z = fig["zones"]
    B = fig["bands"]
    FAL = fig["falsification"]
    RT = fig["routes"]
    NAVY = RGBColor(0x10, 0x2A, 0x43)
    TEAL = RGBColor(0x1E, 0x60, 0x91)
    RED = RGBColor(0xB8, 0x32, 0x27)
    SLATE = RGBColor(0x82, 0x9A, 0xB1)
    GOLD = RGBColor(0xC0, 0x7A, 0x1A)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # Slide 1: Call slide
    s1 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s1, prs,
        "Contract 1,390 MWh of 2027 N-1 standby reserve across Biobio, Los Lagos, and Valparaiso",
        "Atacama, Coquimbo, and Maule clear RS-2027 (0 MWh); standard unadjusted models invert every zone to 860 MWh",
        1, "RS-2027 Certification Conformation (all three reliability streams)",
    )
    rows1 = [["Zone", "E1 Bays", "E2 Corr.", "E3 FFR", "Net EUE", "Ceiling", "Status", "Reserve"]]
    for z in ZONES:
        d = Z[z]
        rows1.append([
            z, f"{d['s1_golden']:,.2f}", f"{d['s2_golden']:,.2f}", f"{d['s3_golden']:,.2f}",
            f"{d['net_eue_mwh']:,.1f}", f"{int(d['ceiling_mwh']):,}",
            "Breach" if d["breach"] else "Pass", f"{d['contracted_standby_mwh']:,} MWh",
        ])
    rows1.append([
        "Total", f"{fig['total_e1_mwh']:,.2f}", f"{fig['total_e2_mwh']:,.2f}", f"{fig['total_e3_mwh']:,.2f}",
        f"{fig['total_net_eue_mwh']:,.1f}", "5,960", "3 Breach", "1,390 MWh",
    ])
    _add_styled_table(
        s1, rows1, Inches(0.55), Inches(1.30), Inches(7.05), Inches(3.75),
        [Inches(1.08), Inches(0.84), Inches(0.86), Inches(0.78), Inches(0.84), Inches(0.75), Inches(0.88), Inches(1.02)],
        right_cols=(1, 2, 3, 4, 5, 7),
    )
    _add_bar_chart(
        s1, ZONES,
        [
            ("Expected 2027 Net EUE (MWh)", [Z[z]["net_eue_mwh"] for z in ZONES]),
            ("RS-2027 Ceiling L_z (MWh)", [Z[z]["ceiling_mwh"] for z in ZONES]),
        ],
        Inches(7.76), Inches(1.28), Inches(5.02), Inches(4.65),
        "2027 Net EUE vs Statutory 40 ppm Ceiling (MWh)",
        [NAVY, RED],
    )
    kbox = s1.shapes.add_textbox(Inches(0.55), Inches(5.28), Inches(7.05), Inches(1.45))
    ktf = kbox.text_frame
    ktf.word_wrap = True
    kp = ktf.paragraphs[0]
    kp.text = (
        f"Decision summary: Biobio ({Z['Biobio']['net_eue_mwh']:,.1f} vs 1,460 MWh ceiling -> 480 MWh), "
        f"Los Lagos ({Z['Los Lagos']['net_eue_mwh']:,.1f} vs 1,380 -> 370 MWh), and "
        f"Valparaiso ({Z['Valparaiso']['net_eue_mwh']:,.1f} vs 1,580 -> 540 MWh) breach RS-2027. "
        f"Atacama ({Z['Atacama']['net_eue_mwh']:,.1f} vs 500), Coquimbo ({Z['Coquimbo']['net_eue_mwh']:,.1f} vs 460), "
        f"and Maule ({Z['Maule']['net_eue_mwh']:,.1f} vs 580) stay {Z['Atacama']['abs_margin_mwh']:.1f} to "
        f"{Z['Coquimbo']['abs_margin_mwh']:.1f} MWh below ceiling and contract 0 MWh."
    )
    kp.font.name = "Calibri"
    kp.font.size = Pt(10.5)
    kp.font.color.rgb = NAVY

    # Slide 2: Independent Step 1
    s2 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s2, prs,
        "Step 1: Time-varying ACPU hazards reverse substation bay outage risk across all six zones",
        "Static ever-commissioned T-learners overstate northern/central zones by +105% to +116% and halve southern/coastal risk",
        2, "Watch spells (2021-2026), ACPU commissioning log, Dec 2026 active watch slate",
    )
    _add_bar_chart(
        s2, ZONES,
        [
            ("Golden Day-1 ACPU (MWh)", [Z[z]["s1_golden"] for z in ZONES]),
            ("Static T-Learner (MWh)", [Z[z]["s1_rigorous"] for z in ZONES]),
        ],
        Inches(0.55), Inches(1.30), Inches(6.55), Inches(4.75),
        "2027 Substation Bay Outage MWh: Time-Varying vs Static T-Learner",
        [NAVY, RED],
    )
    rows2 = [["Zone", "Bays", "Golden E1", "Band (MWh)", "Static T-L."]]
    for z in ZONES:
        rows2.append([
            z, f"{fig['cleaning']['s1_fleet_by_zone'][z]}", f"{Z[z]['s1_golden']:,.2f}",
            f"{B['step1'][z][0]:,.2f}-{B['step1'][z][1]:,.2f}", f"{Z[z]['s1_rigorous']:,.2f}",
        ])
    _add_styled_table(
        s2, rows2, Inches(7.30), Inches(1.32), Inches(5.45), Inches(3.25),
        [Inches(1.10), Inches(0.65), Inches(1.05), Inches(1.65), Inches(1.00)],
        right_cols=(1, 2, 4),
    )
    t2 = s2.shapes.add_textbox(Inches(7.30), Inches(4.78), Inches(5.45), Inches(1.90))
    t2.text_frame.word_wrap = True
    p2 = t2.text_frame.paragraphs[0]
    p2.text = (
        f"Historical check (2021-2025 months 1-4 forced-trip gap, Group B minus Group A): "
        f"observed {FAL['s1_obs_grpB_minus_A']:.4f}, golden time-varying model {FAL['s1_golden_grpB_minus_A']:.4f} "
        f"(MAE {FAL['s1_tv_mae']:.4f}), vs static ever-commissioned T-learner {FAL['s1_static_grpB_minus_A']:.4f} "
        f"(MAE {FAL['s1_static_mae']:.4f}). Commissioning in months 3-9 separates early clearances from early trips."
    )
    p2.font.name = "Calibri"
    p2.font.size = Pt(10.5)
    p2.font.color.rgb = NAVY

    # Slide 3: Independent Step 2
    s3 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s3, prs,
        "Step 2: Conforming sending-bus flows exposes directional shifts hidden by flat zone averages",
        "Balanced 50/50 import/export corridor mixes make historical averages flat (4.74-5.03 MWh/yr) and pooled slope near zero (t = -1.11)",
        3, "Corridor outage panel, asset register, quarterly bus SCADA flows, 2027 transfer plan",
    )
    _add_bar_chart(
        s3, ZONES,
        [
            ("Golden Signed-Flow E2 (MWh)", [Z[z]["s2_golden"] for z in ZONES]),
            ("Zone/Yr FE No Bus Flow (MWh)", [Z[z]["s2_rigorous"] for z in ZONES]),
        ],
        Inches(0.55), Inches(1.30), Inches(6.55), Inches(4.75),
        "2027 Corridor Forced-Outage MWh: Signed Bus Flow vs Unadjusted FE Panel",
        [TEAL, GOLD],
    )
    rows3 = [["Zone", "Corr.", "Golden E2", "Band (MWh)", "No Bus Flow"]]
    for z in ZONES:
        rows3.append([
            z, f"{fig['cleaning']['s2_corridors_by_zone'][z]}", f"{Z[z]['s2_golden']:,.2f}",
            f"{B['step2'][z][0]:,.2f}-{B['step2'][z][1]:,.2f}", f"{Z[z]['s2_rigorous']:,.2f}",
        ])
    _add_styled_table(
        s3, rows3, Inches(7.30), Inches(1.32), Inches(5.45), Inches(3.25),
        [Inches(1.10), Inches(0.65), Inches(1.05), Inches(1.65), Inches(1.00)],
        right_cols=(1, 2, 4),
    )
    t3 = s3.shapes.add_textbox(Inches(7.30), Inches(4.78), Inches(5.45), Inches(1.90))
    t3.text_frame.word_wrap = True
    p3 = t3.text_frame.paragraphs[0]
    p3.text = (
        f"Out-of-time 2025-2026 validation (fitted 2021-2024, |shift| >= 10 pct pts): log-outage gap between high "
        f"stressing and relieving shifts is {FAL['s2_obs_gap']:+.4f} observed and {FAL['s2_golden_gap']:+.4f} under the "
        f"golden signed-flow model (kappa = {fig['models']['s2_kappa_hat']:.3f}), vs {FAL['s2_rigorous_gap']:+.4f} without bus flows."
    )
    p3.font.name = "Calibri"
    p3.font.size = Pt(10.5)
    p3.font.color.rgb = NAVY

    # Slide 4: Independent Step 3
    s4 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s4, prs,
        "Step 3: Ongoing FFR contract exits cut deliverable 2027 relief nearly in half in breach zones",
        "Zero-attrition live-roster WLS projections overstate Biobio, Los Lagos, and Valparaiso relief by 391 to 482 MWh",
        4, "FFR contract register, monthly telemetry, Dec 2026 active roster, 2027 N-1 hours",
    )
    _add_bar_chart(
        s4, ZONES,
        [
            ("Golden Ongoing-Attrition E3 (MWh)", [Z[z]["s3_golden"] for z in ZONES]),
            ("Zero-Attrition Live Roster (MWh)", [Z[z]["s3_rigorous"] for z in ZONES]),
        ],
        Inches(0.55), Inches(1.30), Inches(6.55), Inches(4.75),
        "2027 Industrial FFR Firming Relief MWh: Ongoing Attrition vs Live Roster WLS",
        [NAVY, SLATE],
    )
    rows4 = [["Zone", "Sites", "Golden E3", "Band (MWh)", "Zero-Attr."]]
    for z in ZONES:
        rows4.append([
            z, f"{fig['cleaning']['s3_roster_by_zone'][z]}", f"{Z[z]['s3_golden']:,.2f}",
            f"{B['step3'][z][0]:,.2f}-{B['step3'][z][1]:,.2f}", f"{Z[z]['s3_rigorous']:,.2f}",
        ])
    _add_styled_table(
        s4, rows4, Inches(7.30), Inches(1.32), Inches(5.45), Inches(3.25),
        [Inches(1.10), Inches(0.68), Inches(1.02), Inches(1.65), Inches(1.00)],
        right_cols=(1, 2, 4),
    )
    t4 = s4.shapes.add_textbox(Inches(7.30), Inches(4.78), Inches(5.45), Inches(1.90))
    t4.text_frame.word_wrap = True
    p4 = t4.text_frame.paragraphs[0]
    p4.text = (
        f"Historical retention check on reconstructed Dec 2025 active FFR roster (Biobio, Los Lagos, Valparaiso): "
        f"2026 realized MW-month retention is {FAL['s3_obs_ret_hi']:.4f} observed and {FAL['s3_golden_ret_hi']:.4f} "
        f"predicted (all-zone MAE {FAL['s3_gold_mae']:.4f}), vs {FAL['s3_zero_ret_hi']:.4f} under zero ongoing attrition "
        f"and {FAL['s3_pooled_ret_hi']:.4f} under a pooled national constant rate."
    )
    p4.font.name = "Calibri"
    p4.font.size = Pt(10.5)
    p4.font.color.rgb = NAVY

    # Slide 5: Robustness & Margin to Spread
    s5 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s5, prs,
        "All 3,375 defensible model combinations certify the same 1,390 MWh standby schedule",
        f"All six transmission zones sit {fig['min_margin_to_spread']:.2f}x to {max(Z[z]['margin_to_spread'] for z in ZONES):.2f}x family spreads clear of their statutory 40 ppm ceilings (0 flips)",
        5, "15 x 15 x 15 Cartesian variant battery across link functions, hazard forms, flow transforms, and fit windows",
    )
    rows5 = [["Zone", "Golden Net EUE", "Ceiling L_z", "Margin (MWh)", "Family Spread", "Margin / Spread", "Cartesian Flips"]]
    for z in ZONES:
        d = Z[z]
        rows5.append([
            z, f"{d['net_eue_mwh']:,.1f}", f"{int(d['ceiling_mwh']):,}",
            f"{d['margin_mwh']:+,.1f}", f"{d['family_spread_mwh']:,.1f}", f"{d['margin_to_spread']:.2f}x", "0 / 3,375",
        ])
    _add_styled_table(
        s5, rows5, Inches(0.55), Inches(1.35), Inches(12.20), Inches(3.25),
        [Inches(1.65), Inches(1.75), Inches(1.55), Inches(1.75), Inches(1.75), Inches(1.85), Inches(1.90)],
        right_cols=(1, 2, 3, 4, 5, 6),
    )
    t5 = s5.shapes.add_textbox(Inches(0.55), Inches(5.00), Inches(12.20), Inches(1.75))
    t5.text_frame.word_wrap = True
    p5 = t5.text_frame.paragraphs[0]
    p5.text = (
        f"Variant scope: Step 1 spans 14 time-varying logit/cloglog, piecewise/polynomial baseline, complete-cohort, "
        f"window, year-FE, and severity rebuilds; Step 2 spans 14 WLS, Huber, Ridge, Gamma/Poisson GLM, quadratic/absolute "
        f"utilization, zone-slope, and window rebuilds; Step 3 spans 14 logit/piecewise/polynomial/KM hazard, per-zone "
        f"tenure exponent, MW-weighted, and availability rebuilds. Worst Cartesian corner still clears ceiling by "
        f"{fig['worst_cartesian_margin_mwh']:.1f} MWh on {fig['worst_cartesian_zone']}."
    )
    p5.font.name = "Calibri"
    p5.font.size = Pt(11)
    p5.font.color.rgb = NAVY

    # Slide 6: Alternative Routes
    s6 = prs.slides.add_slide(blank)
    _add_slide_chrome(
        s6, prs,
        "Omitting any single structural correction flips certification and standby reserve",
        "Standard unadjusted models invert all six zones (860 MWh in compliant zones), while omitting attrition drops reserve to 0 MWh",
        6, "RS-2027 route and sensitivity audit",
    )
    rows6 = [["Modeling Route", "Atacama", "Biobio", "Coquimbo", "Los Lagos", "Maule", "Valparaiso", "Standby MWh"]]
    for rk, lbl in (
        ("golden", "Golden RS-2027 Conformed"),
        ("direct", "Direct Historical Averages"),
        ("rigorous", "Standard Unadjusted Pipeline"),
        ("drop_s1", "Miss Step 1 Only (Static T-Learner)"),
        ("drop_s2", "Miss Step 2 Only (No Bus Flows)"),
        ("drop_s3", "Miss Step 3 Only (Zero Attrition)"),
        ("cutoff", "Cutoff Rules Route"),
        ("generous", "Over-Corrected / Generous Route"),
    ):
        rd = RT[rk]
        rows6.append([lbl] + [f"{rd['net_eue'][z]:,.1f}" for z in ZONES] + [f"{rd['total_standby_mwh']:,}"])
    _add_styled_table(
        s6, rows6, Inches(0.55), Inches(1.42), Inches(12.20), Inches(4.25),
        [Inches(3.40), Inches(1.18), Inches(1.18), Inches(1.18), Inches(1.22), Inches(1.18), Inches(1.26), Inches(1.60)],
        right_cols=(1, 2, 3, 4, 5, 6, 7),
    )
    t6 = s6.shapes.add_textbox(Inches(0.55), Inches(5.88), Inches(12.20), Inches(0.95))
    t6.text_frame.word_wrap = True
    p6 = t6.text_frame.paragraphs[0]
    p6.text = (
        "Operational impact: Relying on standard unadjusted fits would waste 860 MWh of standby contracts in three "
        "compliant zones while leaving Biobio, Los Lagos, and Valparaiso exposed to 1,606 to 1,915 MWh of Net EUE."
    )
    p6.font.name = "Calibri"
    p6.font.size = Pt(11)
    p6.font.bold = True
    p6.font.color.rgb = RED

    fn, creator, last_by, created_z, modified_z = WD.CONTAINER_STAMPS["golden_pptx"]
    out_path = os.path.join(golden_dir, fn)
    prs.save(out_path)
    postprocess.normalize_pptx(
        out_path, creator=creator, last_by=last_by,
        created=created_z, modified=modified_z,
        title="Red Austral 2027 RS-2027 Standby Reserve Committee Briefing",
        company=WD.ORG,
        revision=5,
        total_time=74,
    )
    return out_path


def build_goldens():
    os.makedirs(GOLDEN_DIR, exist_ok=True)
    for fn in os.listdir(GOLDEN_DIR):
        fp = os.path.join(GOLDEN_DIR, fn)
        if os.path.isfile(fp):
            os.unlink(fp)
    with open(FIG_PATH, encoding="utf-8") as fh:
        fig = json.load(fh)
    p_csv = _write_golden_csv(fig, GOLDEN_DIR)
    p_xlsx = _write_golden_xlsx(fig, GOLDEN_DIR)
    p_pptx = _write_golden_pptx(fig, GOLDEN_DIR)
    postprocess.own_mtimes(
        GOLDEN_DIR,
        fallback={
            WD.GOLDEN_CSV: dt.datetime.fromisoformat(WD.GOLDEN_CSV_MTIME).replace(tzinfo=dt.timezone.utc),
        },
    )
    return [p_csv, p_xlsx, p_pptx]


if __name__ == "__main__":
    paths = build_goldens()
    for p in paths:
        print(f"Wrote {p} ({os.path.getsize(p):,} bytes)")
