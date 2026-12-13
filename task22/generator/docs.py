#!/usr/bin/env python3
"""
task22/generator/docs.py -- Architecture 12
Writes the governing standard PDF (STNB-OPS-2028-MA via LibreOffice Writer officepdf.py),
the 2025 IT systems changeover bulletin TXT, the 4-sheet 2028 operating-plan XLSX,
and the two domain-native unlabelled distractors (EAG PV feed-in tariff settlements XLSX
and 110 kV transformer dissolved-gas chromatography lab assays JSON).
"""
import datetime as dt
import json
import os
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
WRITERS = os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
for p in (HERE, WRITERS):
    if p not in sys.path:
        sys.path.insert(0, p)

import core  # noqa: E402
import officepdf  # noqa: E402
import postprocess  # noqa: E402

ORG = "Steiermark Netzbetrieb GmbH"

STYRIAN_BEZIRKE = [
    "Bezirk Graz",
    "Bezirk Graz-Umgebung",
    "Bezirk Bruck-Muerzzuschlag",
    "Bezirk Deutschlandsberg",
    "Bezirk Hartberg-Fuerstenfeld",
    "Bezirk Leibnitz",
    "Bezirk Leoben",
    "Bezirk Liezen",
    "Bezirk Murau",
    "Bezirk Murtal",
    "Bezirk Suedoststeiermark",
    "Bezirk Voitsberg",
    "Bezirk Weiz",
]

DGA_ANALYSTS = ["Ajna Grassl", "Amelie Boeck", "Lilli Heindl"]


def _style_sheet(ws, col_widths, num_formats=None):
    header_fill = PatternFill("solid", fgColor="1E3A5F")
    header_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1F2937")
    thin = Side(style="thin", color="D1D5DB")
    border = Border(bottom=thin)

    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[1].height = 24
    ws.freeze_panes = "A2"

    for r in range(2, ws.max_row + 1):
        for c in range(1, ws.max_column + 1):
            cell = ws.cell(row=r, column=c)
            cell.font = body_font
            cell.border = border
            if num_formats and c in num_formats:
                cell.number_format = num_formats[c]

    for idx, w in enumerate(col_widths, start=1):
        col_letter = openpyxl.utils.get_column_letter(idx)
        ws.column_dimensions[col_letter].width = w


def write_governing_pdf(out_path):
    """Write 1-page governing operational standard STNB-OPS-2028-MA via LibreOffice Writer."""
    base = getSampleStyleSheet()
    title_s = ParagraphStyle("STTitle", parent=base["Normal"], fontName="Helvetica", fontSize=12.5, leading=15, spaceAfter=3, textColor=colors.HexColor("#102A43"))
    sub_s = ParagraphStyle("STSub", parent=base["Normal"], fontName="Helvetica", fontSize=8.5, leading=11, spaceAfter=6, textColor=colors.HexColor("#486581"))
    h_s = ParagraphStyle("STHead", parent=base["Normal"], fontName="Helvetica", fontSize=9.5, leading=12, spaceBefore=5, spaceAfter=2, textColor=colors.HexColor("#1E3A5F"))
    b_s = ParagraphStyle("STBody", parent=base["Normal"], fontName="Helvetica", fontSize=8.4, leading=10.8, spaceAfter=3, textColor=colors.HexColor("#1F2937"))

    story = [
        Paragraph("<b>STEIERMARK NETZBETRIEB GMBH | OPERATING STANDARD STNB-OPS-2028-MA</b>", title_s),
        Paragraph("2028 Mutual-Aid Emergency Restoration Crew Mobilization Trigger | Issued: 10 June 2027 | Effective: 18 June 2027 | Owner: Eda Steinlechner, Director of Grid Operations", sub_s),
        Paragraph("<b>1. Scope, Evaluation Cutoff, and Mobilization Trigger</b>", h_s),
        Paragraph(
            "This standard governs Steiermark Netzbetrieb GmbH's annual 2028 mutual-aid crew mobilization schedule across all 32 operated 110/20 kV substations and 16 field depots in Styria. "
            "All evaluations are performed as of 18 June 2027 strictly from closed operational records spanning 1 January 2022 through 31 December 2026 together with the filed 2028 network and roster plan. "
            "For each 2028 calendar month m (2028-01 through 2028-12), expected monthly emergency restoration load share U(m) is defined as: "
            "U(m) = [sum_c Lambda_c(m) * D_c] / Cap_avail(m) * 100, summed across the three feeder classes c in {ALPINE_OVERHEAD, VALLEY_OVERHEAD, URBAN_CABLE}. "
            "Any 2028 calendar month with U(m) >= 85.0% requires mutual-aid crew activation (MOBILIZE_MUTUAL_AID); months strictly below 85.0% remain on internal staffing (BASELINE_CREWS_ONLY). "
            "The operational call names the first calendar month breaching 85.0% and the complete set of 2028 breaching months. "
            "Commercial energy-settlement records and preventive asset-condition laboratory logs outside emergency network fault restoration are excluded.",
            b_s,
        ),
        Paragraph("<b>2. Monthly Projected Fault Arrivals by Feeder Class: Lambda_c(m)</b>", h_s),
        Paragraph(
            "Lambda_c(m) is the expected number of all physical sustained 110/20 kV faults occurring in calendar month m of 2028 on feeder class c across the planned 2028 network (30,800 circuit-km: 10,800 km Alpine Overhead, 10,400 km Valley Overhead, 9,600 km Urban Cable). "
            "Sustained faults exclude momentary auto-reclose breaker operations that clear without field dispatch.",
            b_s,
        ),
        Paragraph("<b>3. Mandatory 2028 Post-Rollout Restoration Duration: D_c</b>", h_s),
        Paragraph(
            "Effective 1 January 2028, portable radio-frequency fault-location kits (RFI-Kits) enter mandatory 100% field deployment on all overhead feeders (ALPINE_OVERHEAD and VALLEY_OVERHEAD) across all 16 depots. "
            "D_c is the expected field restoration crew-hours per sustained fault in 2028 under mandatory 100% overhead deployment for ALPINE_OVERHEAD and VALLEY_OVERHEAD. "
            "Underground cables (URBAN_CABLE) are physically ineligible for overhead RFI-Kit line-patrol equipment and retain their baseline underground restoration duration.",
            b_s,
        ),
        Paragraph("<b>4. Net Available Emergency Restoration Crew-Hours: Cap_avail(m)</b>", h_s),
        Paragraph(
            "Cap_avail(m) is the expected system-wide monthly net available emergency fault-restoration crew-hours in 2028 across all 16 Styrian depots under the filed 2028 monthly roster plan. "
            "Available emergency hours represent net dispatchable emergency restoration crew-hours after all non-emergency commitments.",
            b_s,
        ),
        Paragraph("<b>5. Empirical Consistency and Required Deliverables</b>", h_s),
        Paragraph(
            "Each component estimate must reconcile empirically with the closed 2022-2026 operational archives. "
            "Deliverables comprise: (a) a 12-row 2028 monthly schedule CSV ordered 2028-01 through 2028-12 carrying each month's mobilization disposition, capacity load share, threshold margin, required crew-hours, available crew-hours, and class fault arrivals; and "
            "(b) a formula-linked Excel workbook opening directly on the 2028 mobilization call and full 12-month schedule, with unrounded live formulas connecting every component to the monthly decision.",
            b_s,
        ),
        Spacer(1, 3),
    ]

    tbl_data = [
        ["Parameter", "2028 Standard Definition", "Binding Value / Scope"],
        ["Mobilization Ceiling", "Monthly load share U(m) >= threshold", "85.0% (MOBILIZE_MUTUAL_AID)"],
        ["Planned Network Basis", "32 Styrian 110/20 kV substations (2028)", "30,800 km (10,800 / 10,400 / 9,600)"],
        ["RFI-Kit Rollout Policy", "Overhead feeders only (16 depots)", "100% mandatory from 2028-01-01"],
        ["Closed Archive Window", "Closed records as of 2027-06-18", "2022-01-01 through 2026-12-31"],
    ]
    tbl = Table(tbl_data, colWidths=[112, 192, 186])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A5F")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 7.8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(tbl)

    created = dt.datetime(2027, 6, 10, 9, 14, 0, tzinfo=dt.timezone.utc)
    modified = dt.datetime(2027, 6, 10, 14, 38, 0, tzinfo=dt.timezone.utc)
    officepdf.build(
        out_path,
        story,
        title="STNB-OPS-2028-MA: 2028 Mutual-Aid Emergency Restoration Crew Mobilization Standard",
        author="Eda Steinlechner",
        subject="2028 Mutual-Aid Emergency Restoration Capacity Standard",
        footer="Steiermark Netzbetrieb GmbH | STNB-OPS-2028-MA | Graz, Austria",
        created=created,
        modified=modified,
        margin_mm=15,
        top_mm=14,
        bottom_mm=14,
        body_pt=8.4,
    )


def write_cutover_notes(out_path):
    """Write authentic 2025 Graz IT/OT changeover bulletin (interleaved with real OT maintenance items, zero method cues)."""
    text = (
        "STEIERMARK NETZBETRIEB GMBH - IT & TELECONTROL SYSTEMS CHANGEOVER BULLETIN\n"
        "Reference: STNB-IT-OPS-2025-07\n"
        "Issued: 14 February 2025\n"
        "Author: Michaela Hagen (Grid Systems & Telecontrol Architecture, Graz)\n"
        "Distribution: Grid Control Room, Regional Dispatch Supervisors, Payroll & GIS Operations\n\n"
        "Summary of completed 2024-2025 operational IT/OT platform changeovers for internal reference:\n\n"
        "1. Outage Ticketing Cutover from Legacy OMS to ADMS v4 (1 July 2024)\n"
        "   At 00:00 CET on 1 July 2024, Graz control-room ticketing transitioned from the legacy OMS\n"
        "   application to ADMS v4 inside the operational grid database. Legacy entries recorded before\n"
        "   1 July 2024 store Austrian local timestamps and outage durations in minutes; ADMS v4\n"
        "   entries recorded from 1 July 2024 onward store UTC ISO-8601 timestamps and durations in\n"
        "   seconds.\n\n"
        "2. IEC 60870-5-104 Telecontrol TLS Certificate Rotation (19 October 2024)\n"
        "   Client certificates on all 32 substation RTU gateways were rotated from SHA-256 2048-bit\n"
        "   keys to 4096-bit keys under internal CA profile STNB-OT-CA-2024. Failover testing on the\n"
        "   backup link at Leoben completed within the planned 20-minute maintenance window.\n\n"
        "3. Append-Only Dispatch Revision Journal (effective 1 January 2024)\n"
        "   Starting 1 January 2024, field work-order closures moved from annual flat CSV archives to\n"
        "   an append-only JSON-lines journal. Whenever a depot supervisor updates an open estimate\n"
        "   after dispatch, a new line is appended under the same order identifier with the next\n"
        "   sequential revision number. Closed operational accounting uses the final settled revision\n"
        "   for each work order.\n\n"
        "4. GIS Asset Coordinate Datum Sync to MGI / Austria GK East (11 November 2024)\n"
        "   Medium-voltage pole and cable-joint geometry layers in the Graz GIS repository were\n"
        "   re-indexed to EPSG:31256 (MGI / Austria GK East) to align with Land Steiermark cadastral\n"
        "   exports. Route length totals in substation inventory extracts were unaffected.\n\n"
        "5. Hourly Feeder Load Telemetry Unit Changeover (1 January 2025)\n"
        "   Regional meteorological and feeder-load historian exports reported apparent power in kVA\n"
        "   alongside hourly power factor through 31 December 2024, switching to real power in MW\n"
        "   from 1 January 2025 onward.\n\n"
        "6. TETRA Field VHF Dispatch Radio Firmware v4.8 Rollout (20 January 2025)\n"
        "   Vehicle-mounted mobile terminals across all 16 field depots were upgraded to TETRA\n"
        "   firmware v4.8 during scheduled winter fleet inspections to improve repeater handoff along\n"
        "   the Ennstal and Murau corridors.\n\n"
        "7. Field Shift Code Relabelling and Payroll Restatements (1 January 2025)\n"
        "   Depot shift rosters were relabelled on 1 January 2025 from TAG_A, NACHT_B, and\n"
        "   BEREITSCHAFT_W to S1_DAY, S2_NIGHT, and S3_ONCALL. Retroactive payroll adjustments\n"
        "   append a newer revision under the same timesheet identifier; finalized depot balances\n"
        "   retain the latest revision for each entry.\n"
    )
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def write_operating_plan_xlsx(out_path, world_data):
    """Write 4-sheet 2028 network & roster operating plan workbook (normalized OOXML)."""
    wb = openpyxl.Workbook()

    ws1 = wb.active
    ws1.title = "2028 Substation Circuit Plan"
    ws1.append(["substation_name", "municipality_district", "alpine_overhead_km", "valley_overhead_km", "urban_cable_km", "total_circuit_km"])
    for r in world_data["plan_sub_rows"]:
        ws1.append([
            r["substation_name"], r["municipality_district"],
            r["alpine_overhead_km"], r["valley_overhead_km"], r["urban_cable_km"], r["total_circuit_km"],
        ])
    _style_sheet(ws1, [20, 24, 20, 20, 18, 18], {3: "#,##0.000", 4: "#,##0.000", 5: "#,##0.000", 6: "#,##0.000"})

    ws2 = wb.create_sheet("2028 Monthly Roster Plan")
    ws2.append(["year_month", "planned_fte", "planned_external_hires", "planned_external_departures", "plan_note"])
    for r in world_data["plan_roster_rows"]:
        ws2.append([
            r["year_month"], r["planned_fte"], r["planned_external_hires"],
            r["planned_external_departures"], r["plan_note"],
        ])
    _style_sheet(ws2, [14, 15, 22, 26, 58], {2: "#,##0", 3: "#,##0", 4: "#,##0"})

    ws3 = wb.create_sheet("Depot Procurement Waves")
    ws3.append(["depot_name", "hub_district", "procurement_lot", "lot_delivery_date", "allocation_basis", "mandatory_full_rollout_date", "eligible_classes"])
    for r in world_data["plan_wave_rows"]:
        ws3.append([
            r["depot_name"], r["hub_district"], r["procurement_lot"],
            r["lot_delivery_date"], r["allocation_basis"],
            r["mandatory_full_rollout_date"], r["eligible_classes"],
        ])
    _style_sheet(ws3, [24, 22, 16, 18, 48, 25, 34])

    ws4 = wb.create_sheet("Threshold Schedule")
    ws4.append(["schedule_item", "binding_value", "unit_or_label", "authority_reference"])
    ws4.append(["Mutual-Aid Mobilization Ceiling", 85.0, "% monthly load share", "STNB-OPS-2028-MA Sec 1"])
    ws4.append(["Above-Ceiling Disposition (>= 85.0%)", "MOBILIZE_MUTUAL_AID", "Disposition label", "STNB-OPS-2028-MA Sec 1"])
    ws4.append(["Below-Ceiling Disposition (< 85.0%)", "BASELINE_CREWS_ONLY", "Disposition label", "STNB-OPS-2028-MA Sec 1"])
    ws4.append(["Mutual-Aid Advance Call-Out Lead", 30, "calendar days", "Austrian DSO Inter-Utility Compact"])
    ws4.append(["Evaluation Cutoff Date", "2027-06-18", "ISO date", "STNB-OPS-2028-MA Sec 1"])
    _style_sheet(ws4, [36, 24, 24, 34])

    wb.save(out_path)
    postprocess.normalize_ooxml(
        out_path,
        creator="Marc Martin",
        last_by="Marc Martin",
        created="2027-05-19T08:22:00Z",
        modified="2027-05-21T16:45:00Z",
        title="Steiermark Netzbetrieb 2028 Network and Roster Operating Plan",
        excel=True,
        company=ORG,
    )


def write_distractor_pv_xlsx(out_path, seed):
    """Unlabelled distractor #1: 2026 EAG/OeMAG residential PV feed-in tariff settlements (XLSX)."""
    rng = np.random.default_rng(seed + 8101)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "EAG 2026 Feed-In Settlements"
    ws.append([
        "settlement_batch_id", "year_month", "political_district", "prosumer_installations",
        "exported_kwh", "eag_tariff_eur_per_kwh", "payout_eur", "clearing_counterparty",
    ])
    # Realistic monotonically growing installation base per Styrian political district
    inst_base = {d: int(rng.integers(320, 1450)) for d in STYRIAN_BEZIRKE}
    batch_num = 4100
    for mo in range(1, 13):
        season = 0.36 + 0.64 * max(0.0, np.sin(np.pi * (mo - 2) / 10.0))
        tariff = round(float([0.0785, 0.0785, 0.0785, 0.0762, 0.0762, 0.0762, 0.0741, 0.0741, 0.0741, 0.0728, 0.0728, 0.0728][mo - 1]), 4)
        for dist in STYRIAN_BEZIRKE:
            batch_num += int(rng.integers(3, 11))
            if mo > 1:
                inst_base[dist] += int(rng.integers(4, 22))
            n_inst = inst_base[dist]
            kwh = round(float(n_inst * season * rng.uniform(310.0, 460.0)), 1)
            payout = round(kwh * tariff, 2)
            ws.append([
                f"EAG-ST-2026-{batch_num:05d}",
                f"2026-{mo:02d}",
                dist,
                n_inst,
                kwh,
                tariff,
                payout,
                "OeMAG Abwicklungsstelle",
            ])
    _style_sheet(ws, [22, 12, 26, 22, 16, 22, 16, 26], {4: "#,##0", 5: "#,##0.0", 6: "0.0000", 7: "#,##0.00"})
    wb.save(out_path)
    postprocess.normalize_ooxml(
        out_path,
        creator="Carlo Reichmann",
        last_by="Carlo Reichmann",
        created="2027-03-18T10:05:00Z",
        modified="2027-03-19T11:40:00Z",
        title="Styria 2026 EAG Residential PV Feed-In Tariff Settlements",
        excel=True,
        company=ORG,
    )


def write_distractor_dga_json(out_path, seed):
    """Unlabelled distractor #2: 2026 biennial 110 kV transformer dissolved-gas oil lab assays (JSON)."""
    rng = np.random.default_rng(seed + 8202)
    raw_records = []
    for sub in core.SUBSTATIONS:
        for bay in ("TR-110-A", "TR-110-B"):
            mo = int(rng.integers(2, 12))
            day = int(rng.integers(1, 28))
            h2 = round(float(rng.lognormal(2.8, 0.45)), 1)
            ch4 = round(float(rng.lognormal(2.2, 0.40)), 1)
            c2h4 = round(float(rng.lognormal(1.9, 0.50)), 1)
            c2h2 = round(float(np.clip(rng.exponential(0.45), 0.0, 4.8)), 2)
            co = round(float(rng.normal(245.0, 55.0)), 1)
            status = "NORMAL_IEC60599" if (h2 < 100 and c2h2 < 2.0) else "MONITOR_RETEST_12M"
            raw_records.append({
                "substation_name": sub,
                "transformer_bay": bay,
                "sample_date": f"2026-{mo:02d}-{day:02d}",
                "oil_temperature_c": round(float(rng.uniform(34.0, 58.0)), 1),
                "h2_ppm": h2,
                "ch4_ppm": ch4,
                "c2h4_ppm": c2h4,
                "c2h2_ppm": c2h2,
                "co_ppm": max(40.0, co),
                "iec_60599_condition": status,
            })
    # Sort chronologically by sample_date, then assign monotonic assay_id across rotating chemists
    raw_records.sort(key=lambda r: (r["sample_date"], r["substation_name"], r["transformer_bay"]))
    assays = []
    sample_id = 7021
    for idx, r in enumerate(raw_records):
        sample_id += int(rng.integers(4, 15))
        rec = {"assay_id": f"DGA-2026-{sample_id:05d}"}
        rec.update(r)
        rec["lab_analyst"] = DGA_ANALYSTS[idx % len(DGA_ANALYSTS)]
        assays.append(rec)

    payload = {
        "program": "Steiermark Netzbetrieb 110 kV Transformer Oil DGA Biennial Lab Campaign",
        "reporting_year": 2026,
        "issued_date": "2027-04-08",
        "laboratory": "Graz High-Voltage Insulating Fluids Lab",
        "standard": "IEC 60599 / OEVE EN 60422",
        "assays": assays,
    }
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, indent=2)
        f.write("\n")
