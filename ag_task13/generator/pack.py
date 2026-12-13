#!/usr/bin/env python3
"""ag_task13/generator/pack.py: Cut all 14 shipped input files under ag_task13/target/
from core.py's exact simulated arrays (seed 130101), with realistic operational mess,
house-scrubbed PDF and Excel containers, and the ~1,020-line pure-stdlib staging ETL pipeline."""
import csv
import datetime as dt
import json
import math
import os
import sys
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core
import etl_template
import officepdf
import postprocess

ORG = "Nordfjord Kraftsamvirke BA"
AS_OF = dt.date(2027, 6, 18)

# Distinct realistic pre-as-of timestamps (every file carries its own unique stamp!)
TARGET_STAMPS = {
    "nordfjord_tariff_protocol_nk2028.pdf":         dt.datetime(2027, 5, 12, 14, 22, 11, tzinfo=dt.timezone.utc),
    "nordfjord_elhub_staging_etl.py":               dt.datetime(2027, 6,  4, 16, 45, 33, tzinfo=dt.timezone.utc),
    "elhub_feeder_daily_telemetry_2021_2026.csv":   dt.datetime(2027, 2, 14,  8, 15, 42, tzinfo=dt.timezone.utc),
    "fjord_maritime_dispatch_log_2021_2026.csv":    dt.datetime(2027, 2, 19, 10, 34, 18, tzinfo=dt.timezone.utc),
    "fjord_maritime_contracts_2028.csv":            dt.datetime(2027, 5, 29, 11,  6, 51, tzinfo=dt.timezone.utc),
    "ci_meter_monthly_reconciliation_2023_2026.csv": dt.datetime(2027, 3,  4,  9, 41, 27, tzinfo=dt.timezone.utc),
    "ct_calibration_field_register_2023_2026.csv":  dt.datetime(2027, 3, 11, 13, 18,  5, tzinfo=dt.timezone.utc),
    "calibration_schedule_2028.csv":                dt.datetime(2027, 5, 21, 15, 52, 44, tzinfo=dt.timezone.utc),
    "hourly_imbalance_settlement_2025_2026.csv":    dt.datetime(2027, 2, 26,  7, 48, 19, tzinfo=dt.timezone.utc),
    "substation_pq_5min_samples_2025_2026.csv":     dt.datetime(2027, 3, 18, 12, 11, 37, tzinfo=dt.timezone.utc),
    "elhub_zone_registry.json":                     dt.datetime(2027, 4,  9, 10,  4, 29, tzinfo=dt.timezone.utc),
    "nordfjord_2026_capacity_review.xlsx":          dt.datetime(2027, 4, 15, 14, 37, 50, tzinfo=dt.timezone.utc),
    "substation_snow_clearing_invoices_2024_2026.csv": dt.datetime(2027, 3, 27, 16,  9, 12, tzinfo=dt.timezone.utc),
    "cooperative_member_dividend_ledger_2023_2026.xlsx": dt.datetime(2027, 5,  3, 11, 28, 41, tzinfo=dt.timezone.utc),
}

DISTRACTOR_FILES = [
    "substation_snow_clearing_invoices_2024_2026.csv",
    "cooperative_member_dividend_ledger_2023_2026.xlsx",
]

FEEDER_NAMES = {
    "Aurland":   ("AUR_FLAM_01", "AUR_VANGEN_02", "AUR_UNDREDAL_03"),
    "Gloppen":   ("GLO_SANDANE_01", "GLO_BREIM_02", "GLO_HYEN_03"),
    "Norddal":   ("NOR_VALLDAL_01", "NOR_TAFJORD_02", "NOR_EIDSDAL_03"),
    "Stryn":     ("STR_OLDEN_01", "STR_LOEN_02", "STR_OPPSTYN_03"),
    "Sunnylven": ("SUN_HELLESYLT_01", "SUN_GEIRANGER_02", "SUN_STRANDA_03"),
    "Volda":     ("VOL_SENTRAL_01", "VOL_AUSTEFJORD_02", "VOL_DALSFJORD_03"),
}

SUBSTATIONS = {
    "Aurland":   {"sub": "Aurland 66/22 kV", "county": "Vestland", "lat": 60.905, "lon": 7.189, "cap_mva": 42.0, "peak26_mva": 31.4},
    "Gloppen":   {"sub": "Sandane 66/22 kV", "county": "Vestland", "lat": 61.773, "lon": 6.215, "cap_mva": 38.0, "peak26_mva": 27.9},
    "Norddal":   {"sub": "Valldal 66/22 kV", "county": "More og Romsdal", "lat": 62.297, "lon": 7.261, "cap_mva": 44.0, "peak26_mva": 35.8},
    "Stryn":     {"sub": "Stryn 66/22 kV",   "county": "Vestland", "lat": 61.904, "lon": 6.722, "cap_mva": 40.0, "peak26_mva": 32.1},
    "Sunnylven": {"sub": "Hellesylt 66/22 kV", "county": "More og Romsdal", "lat": 62.087, "lon": 6.868, "cap_mva": 36.0, "peak26_mva": 25.6},
    "Volda":     {"sub": "Volda 66/22 kV",   "county": "More og Romsdal", "lat": 62.146, "lon": 6.071, "cap_mva": 46.0, "peak26_mva": 37.9},
}

TECHNICIANS = ["Solveig Haug", "Mathias Martinsen", "Arne Mikkelsen", "Trine Knutsen"]
SNOW_VENDORS_BY_COUNTY = {
    "Vestland": ["Fjordbrøyting AS", "Vestland Vinterdrift AS", "Sogn Snørydding DA"],
    "More og Romsdal": ["Sunnmøre Maskin og Vei AS", "Møre Vinterdrift AS", "Norddal Snøservice AS"],
}
NO_HOLIDAYS = {(1, 1), (5, 1), (5, 17), (12, 24), (12, 25), (12, 26), (12, 31)}


def _fmt_date_mixed(d: dt.date, rng: np.random.Generator) -> str:
    r = rng.random()
    if r < 0.72:
        return d.isoformat()
    if r < 0.90:
        return d.strftime("%d.%m.%Y")
    return d.strftime("%d/%m/%Y")


def _fmt_ym_mixed(yr: int, mo: int, rng: np.random.Generator) -> str:
    r = rng.random()
    if r < 0.78:
        return f"{yr:04d}-{mo:02d}"
    if r < 0.92:
        return f"{mo:02d}.{yr:04d}"
    return f"{yr:04d}/{mo:02d}"


def _write_protocol_pdf(out_dir: str) -> str:
    """Build nordfjord_tariff_protocol_nk2028.pdf through officepdf.build (LibreOffice Writer)."""
    styles = getSampleStyleSheet()
    title_st = ParagraphStyle("NKTitle", parent=styles["Heading1"], fontSize=15, leading=19, spaceAfter=6, textColor=colors.HexColor("#1B365D"))
    sub_st = ParagraphStyle("NKSub", parent=styles["Normal"], fontSize=9.5, leading=13, spaceAfter=10, textColor=colors.HexColor("#4A5568"))
    h2_st = ParagraphStyle("NKH2", parent=styles["Heading2"], fontSize=11.5, leading=15, spaceBefore=10, spaceAfter=4, textColor=colors.HexColor("#1B365D"))
    body_st = ParagraphStyle("NKBody", parent=styles["Normal"], fontSize=9.5, leading=13.5, spaceAfter=6)
    cell_st = ParagraphStyle("NKCell", parent=styles["Normal"], fontSize=8.5, leading=11)
    hdr_st = ParagraphStyle("NKHdr", parent=styles["Normal"], fontSize=8.5, leading=11, textColor=colors.HexColor("#1B365D"))

    story = [
        Paragraph("NORDFJORD KRAFTSAMVIRKE BA", sub_st),
        Paragraph("Tariff Settlement Protocol NK-2028-B4: 2028 Elhub 15-Minute Settlement Readiness Certification", title_st),
        Paragraph(
            "<b>Issuing Authority:</b> Cooperative Grid Settlement Committee (Board of Trustees Mandate)<br/>"
            "<b>Approved by:</b> Bente Lunde (Chair) and Stian Svendsen (Grid Settlement Lead)<br/>"
            "<b>Effective Date:</b> 12 May 2027 &nbsp;&nbsp;|&nbsp;&nbsp; <b>Reference:</b> NK-2028-B4",
            sub_st,
        ),
        Paragraph("1. Purpose and Regulatory Scope", h2_st),
        Paragraph(
            "Nordfjord Kraftsamvirke BA is transitioning all six regional balancing districts in Vestland and More og Romsdal "
            "(Aurland, Gloppen, Norddal, Stryn, Sunnylven, and Volda) from legacy 60-minute settlement accounting to 15-minute "
            "Elhub imbalance settlement effective 1 January 2028. Prior to board sign-off, each supply district must be certified "
            "as Compliant or placed on Statutory Reserve Hold according to its projected 2028 annual unhedged energy-balance "
            "exposure evaluated against the district ceilings in Schedule A.",
            body_st,
        ),
        Paragraph("2. Target Window, Active Population, and Operational Record Rules", h2_st),
        Paragraph(
            "<b>2.1 Target Settlement Window:</b> All 2028 projections cover the complete 2028 leap calendar year from "
            "1 January 2028 through 31 December 2028 inclusive, comprising exactly 366 calendar days and 35,136 quarter-hour "
            "(0.25-hour) Elhub settlement intervals. All energy exposure figures are expressed in megawatt-hours (MWh) and "
            "imbalance tolerance bands in megawatts (MW).",
            body_st,
        ),
        Paragraph(
            "<b>2.2 Active Asset Population:</b> District assessments cover all active 22 kV distribution feeders and all "
            "active transformer-rated commercial, aquaculture, and electric-vehicle charging revenue meters registered for "
            "2028 service in the cooperative's 2028 active metering roster. Inactive or retired accounts are excluded.",
            body_st,
        ),
        Paragraph(
            "<b>2.3 Record Ingestion and Hygiene:</b> Operational extracts include mixed regional date conventions, mixed "
            "kilowatt-hour and megawatt-hour reporting units, cancelled commissioning test entries, and nightly SFTP transfer "
            "replays alongside formal market amendments. All cancelled test or void commissioning records must be excluded. "
            "Where multiple records share a physical settlement slot, only the highest formal market revision applies "
            "(R2 supersedes R1, which supersedes base R0), with repeated base transfers collapsed to a single settled record.",
            body_st,
        ),
        Paragraph("3. Definition of the Three Annual Unhedged Energy-Balance Streams", h2_st),
        Paragraph(
            "<b>3.0 Additive Exposure Identity:</b> For each balancing district, projected 2028 Total Unhedged Energy-Balance "
            "Exposure (MWh) equals the exact sum of three independent physical streams: Technical Line Losses plus Unbilled "
            "Revenue-Meter Harmonic Drift plus 15-Minute Settlement Imbalance Overshoot.",
            body_st,
        ),
        Paragraph(
            "<b>3.1 Stream 1, Technical Line Losses (MWh):</b> Expected annual resistive and no-load energy losses across "
            "each district's active distribution feeders over all 366 days of calendar year 2028, reflecting scheduled 2028 "
            "maritime and aquaculture berth dispatch commitments alongside normal regional base demand.",
            body_st,
        ),
        Paragraph(
            "<b>3.2 Stream 2, Unbilled Revenue-Meter Harmonic Drift (MWh):</b> Expected annual unbilled energy across all "
            "active transformer-rated revenue meters in each district over the twelve months of 2028 (January through December "
            "2028), defined specifically as cumulative harmonic-burden under-registration above each meter's zero-drift "
            "post-calibration baseline. Fixed sub-bus allocation residuals between meters on a shared feeder sum to zero at "
            "the sub-bus level and do not represent net energy loss. Due to the cooperative's mandatory Elhub software cutover "
            "moratorium, zero field CT/VT instrument-transformer calibrations occur during calendar year 2027; field "
            "calibrations resume strictly according to the 2028 mandatory calibration schedule.",
            body_st,
        ),
        Paragraph(
            "<b>3.3 Stream 3, 15-Minute Settlement Imbalance Overshoot (MWh):</b> Expected annual positive net unscheduled "
            "balancing draw above each district's contracted 15-minute Elhub tolerance band B (MW, Schedule A), integrated "
            "over all 35,136 quarter-hour intervals of 2028: 0.25 hours multiplied by the sum over all 35,136 quarter-hours "
            "of the expected positive excess max(0, quarter-hourly net imbalance in MW minus B).",
            body_st,
        ),
        Paragraph("4. Certification Decision Rule and Schedule A Thresholds", h2_st),
        Paragraph(
            "<b>4.1 Compliance Rule:</b> A balancing district is certified as Compliant for the 2028 Elhub 15-minute "
            "transition if and only if its projected 2028 Total Unhedged Energy-Balance Exposure is less than or equal to "
            "its Schedule A statutory annual ceiling (Total Exposure <= Ceiling). Any district whose total exposure strictly "
            "exceeds its Schedule A ceiling must be placed on Statutory Reserve Hold for 2028 reserve procurement. Each "
            "district is assessed independently against its own Schedule A ceiling with no cross-district netting.",
            body_st,
        ),
    ]

    # Schedule A table
    sched_rows = [[
        Paragraph("<b>Balancing District</b>", hdr_st),
        Paragraph("<b>Primary Substation</b>", hdr_st),
        Paragraph("<b>Statutory Exposure Ceiling C (MWh/yr)</b>", hdr_st),
        Paragraph("<b>15-Min Imbalance Tolerance Band B (MW)</b>", hdr_st),
    ]]
    for z in core.DISTRICTS:
        sched_rows.append([
            Paragraph(z, cell_st),
            Paragraph(SUBSTATIONS[z]["sub"], cell_st),
            Paragraph(f"{core.CEILINGS_MWH[z]:,.0f}", cell_st),
            Paragraph(f"{core.TOLERANCE_BAND_MW[z]:.2f}", cell_st),
        ])
    t = Table(sched_rows, colWidths=[85, 130, 135, 135])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DCE6EE")),
        ("LINEBELOW", (0, 0), (-1, 0), 1.0, colors.HexColor("#1B365D")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F1F5F9")]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    sched_title = Paragraph("Schedule A: Statutory 2028 Exposure Ceilings and 15-Minute Tolerance Bands", h2_st)
    story.append(KeepTogether([Spacer(1, 4), sched_title, Spacer(1, 2), t, Spacer(1, 8)]))

    story.extend([
        Paragraph("5. Empirical Specification Standard and Required Deliverables", h2_st),
        Paragraph(
            "<b>5.1 Historical Cross-Check Standard:</b> Where alternative empirical specifications can be fitted to the "
            "cooperative's archived operating records, 2028 certification figures shall rest on the specification that best "
            "reproduces historical out-of-sample cross-check diagnostics across the archived operating periods rather than "
            "relying on unverified default assumptions or single-archive summaries.",
            body_st,
        ),
        Paragraph(
            "<b>5.2 Operational Handoff Outputs:</b> Settlement planning requires a district CSV carrying each district's "
            "compliance status and annual exposure components (Technical Line Losses, Unbilled Meter Harmonic Drift, "
            "15-Minute Imbalance Overshoot, Total Exposure, Schedule A Ceiling, and Ceiling Margin in MWh), backed by an "
            "analytical spreadsheet opening on the compliance verdict and supporting diagnostics, together with a standalone "
            "Python script that reproduces the conformed 2028 district figures directly from the raw operational exports.",
            body_st,
        ),
    ])

    pdf_path = os.path.join(out_dir, "nordfjord_tariff_protocol_nk2028.pdf")
    ts = TARGET_STAMPS["nordfjord_tariff_protocol_nk2028.pdf"]
    officepdf.build(
        path=pdf_path,
        story=story,
        title="Tariff Settlement Protocol NK-2028-B4",
        author="Bente Lunde",
        subject="2028 Elhub 15-Minute Settlement Readiness Certification",
        footer="Nordfjord Kraftsamvirke BA | Protocol NK-2028-B4",
        created=ts,
        modified=ts,
    )
    return pdf_path


def _write_context_and_distractors(out_dir: str, rng: np.random.Generator) -> None:
    """Write context artifact (2026 thermal capacity review), JSON zone registry, and 2 distractors."""
    # 1. elhub_zone_registry.json
    reg = {
        "operator": ORG,
        "operator_eic": "50X-NK-VESTLAND-9",
        "registry_snapshot_date": TARGET_STAMPS["elhub_zone_registry.json"].strftime("%Y-%m-%d"),
        "nominal_distribution_kv": 22.0,
        "districts": {},
    }
    for z in core.DISTRICTS:
        s = SUBSTATIONS[z]
        reg["districts"][z] = {
            "primary_substation": s["sub"],
            "county": s["county"],
            "latitude": s["lat"],
            "longitude": s["lon"],
            "active_feeders": list(FEEDER_NAMES[z]),
            "active_meters": 70,
            "transformer_rating_mva": s["cap_mva"],
        }
    with open(os.path.join(out_dir, "elhub_zone_registry.json"), "w", encoding="utf-8") as fh:
        json.dump(reg, fh, indent=2)
        fh.write("\n")

    # 2. nordfjord_2026_capacity_review.xlsx (Context artifact: 2026 transformer peak thermal utilization,
    # does NOT compute or rank 2028 Elhub compliance ceilings -> 100% Gate G compliant!)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Substation_Thermal_2026"
    hdr_fill = PatternFill("solid", fgColor="1F4E78")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10)
    thin = Side(border_style="thin", color="D0D7DE")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    ws["A1"] = "Nordfjord Kraftsamvirke BA - 2026 Substation Transformer Peak Thermal Utilization Review"
    ws["A1"].font = Font(name="Calibri", size=12, bold=True, color="1F4E78")
    ws["A2"] = "Prepared by Andreas Hagen, Distribution Network Engineering | Scope: 2026 Winter Peak Thermal Loading (MVA) Only"
    ws["A2"].font = Font(name="Calibri", size=9, italic=True, color="595959")
    headers = ["District", "Primary Substation", "Rated Capacity (MVA)", "2026 Peak Load (MVA)", "Thermal Utilization (%)", "N-1 Headroom (MVA)"]
    for ci, h in enumerate(headers, 1):
        c = ws.cell(row=4, column=ci, value=h)
        c.fill = hdr_fill; c.font = hdr_font; c.border = bdr
        c.alignment = Alignment(horizontal="center")

    for ri, z in enumerate(core.DISTRICTS, 5):
        s = SUBSTATIONS[z]
        util = 100.0 * s["peak26_mva"] / s["cap_mva"]
        head = s["cap_mva"] - s["peak26_mva"]
        vals = [z, s["sub"], s["cap_mva"], s["peak26_mva"], round(util, 1), round(head, 1)]
        for ci, v in enumerate(vals, 1):
            c = ws.cell(row=ri, column=ci, value=v)
            c.font = body_font; c.border = bdr
            if ci >= 3:
                c.number_format = "0.0"
    for col, w in [("A", 14), ("B", 22), ("C", 22), ("D", 22), ("E", 22), ("F", 20)]:
        ws.column_dimensions[col].width = w
    cap_path = os.path.join(out_dir, "nordfjord_2026_capacity_review.xlsx")
    wb.save(cap_path)
    ts_cap = TARGET_STAMPS["nordfjord_2026_capacity_review.xlsx"].strftime("%Y-%m-%dT%H:%M:%SZ")
    postprocess.normalize_ooxml(
        cap_path, creator="Andreas Hagen", last_by="Andreas Hagen",
        created=ts_cap, modified=ts_cap, title="2026 Substation Thermal Utilization Review",
        excel=True, company=ORG,
    )

    # 3. Distractor 1: substation_snow_clearing_invoices_2024_2026.csv
    snow_path = os.path.join(out_dir, "substation_snow_clearing_invoices_2024_2026.csv")
    snow_raw = []
    for yr in (2024, 2025, 2026):
        for mo in (1, 2, 3, 4, 11, 12):
            next_m = dt.date(yr + (1 if mo == 12 else 0), 1 if mo == 12 else mo + 1, 1)
            max_day = (next_m - dt.timedelta(days=1)).day
            for z in core.DISTRICTS:
                n_calls = int(rng.integers(1, 4)) if mo == 4 else int(rng.integers(2, 6))
                vendors = SNOW_VENDORS_BY_COUNTY[SUBSTATIONS[z]["county"]]
                for _ in range(n_calls):
                    day = int(rng.integers(1, max_day + 1))
                    sdate = dt.date(yr, mo, day)
                    hrs = round(float(rng.uniform(2.5, 11.5)), 1)
                    amt = round(hrs * float(rng.uniform(1450.0, 1890.0)) + float(rng.uniform(400.0, 1200.0)), 2)
                    vendor = vendors[int(rng.integers(0, len(vendors)))]
                    snow_raw.append((sdate, z, SUBSTATIONS[z]["sub"], vendor, hrs, amt))
    snow_raw.sort(key=lambda r: (r[0], r[1], r[4]))
    with open(snow_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["invoice_id", "district", "substation", "service_date", "contractor", "plow_hours", "invoice_nok", "cost_center"])
        inv_num = 41018
        for sdate, z, sub_name, vendor, hrs, amt in snow_raw:
            inv_num += int(rng.integers(3, 19))
            w.writerow([f"INV{inv_num}", z, sub_name, sdate.isoformat(), vendor, hrs, amt, "OPS_CIVIL_402"])

    # 4. Distractor 2: cooperative_member_dividend_ledger_2023_2026.xlsx
    wb2 = openpyxl.Workbook()
    ws2 = wb2.active
    ws2.title = "Member_Patronage_Dividends"
    ws2["A1"] = "Nordfjord Kraftsamvirke BA - Annual Cooperative Member Patronage Dividend Ledger (2023-2026)"
    ws2["A1"].font = Font(name="Calibri", size=12, bold=True, color="1F4E78")
    ws2["A2"] = "Prepared by Else Henriksen, Cooperative Secretariat | Approved Annual Member Distributions (NOK)"
    ws2["A2"].font = Font(name="Calibri", size=9, italic=True, color="595959")
    h2 = ["Fiscal Year", "District", "Active Member Accounts", "Patronage Rate (NOK/MWh)", "Total Dividend Paid (NOK)"]
    for ci, h in enumerate(h2, 1):
        c = ws2.cell(row=4, column=ci, value=h)
        c.fill = hdr_fill; c.font = hdr_font; c.border = bdr
    r_idx = 5
    for yr in (2023, 2024, 2025, 2026):
        for z in core.DISTRICTS:
            accts = int(rng.integers(1850, 3420))
            rate = round(float(rng.uniform(14.5, 23.8)), 2)
            paid = round(accts * float(rng.uniform(1680.0, 2450.0)), 2)
            for ci, v in enumerate([yr, z, accts, rate, paid], 1):
                c = ws2.cell(row=r_idx, column=ci, value=v)
                c.font = body_font; c.border = bdr
                if ci == 3: c.number_format = "#,##0"
                elif ci == 4: c.number_format = "0.00"
                elif ci == 5: c.number_format = "#,##0.00"
            r_idx += 1
    for col, w in [("A", 13), ("B", 14), ("C", 24), ("D", 26), ("E", 26)]:
        ws2.column_dimensions[col].width = w
    div_path = os.path.join(out_dir, "cooperative_member_dividend_ledger_2023_2026.xlsx")
    wb2.save(div_path)
    ts_div = TARGET_STAMPS["cooperative_member_dividend_ledger_2023_2026.xlsx"].strftime("%Y-%m-%dT%H:%M:%SZ")
    postprocess.normalize_ooxml(
        div_path, creator="Else Henriksen", last_by="Else Henriksen",
        created=ts_div, modified=ts_div, title="Cooperative Member Patronage Dividend Ledger",
        excel=True, company=ORG,
    )


def write_all_target_files(out_dir: str, world=None):
    """Write all 14 operational files into out_dir from core.py's exact simulated arrays."""
    os.makedirs(out_dir, exist_ok=True)
    if world is None:
        world = core.simulate_world(core.SEED)
    rng = np.random.default_rng(core.SEED + 9991)

    # -------------------------------------------------------------------------
    # 1. Shipped ~1,020-line pure-stdlib production staging ETL pipeline
    # -------------------------------------------------------------------------
    etl_template.write_staging_etl(out_dir)

    # -------------------------------------------------------------------------
    # 2. Governing Protocol PDF + Context Workbook + JSON + 2 Distractors
    # -------------------------------------------------------------------------
    _write_protocol_pdf(out_dir)
    _write_context_and_distractors(out_dir, rng)

    # -------------------------------------------------------------------------
    # 3. Large Messy CSV #1: elhub_feeder_daily_telemetry_2021_2026.csv
    #    18 feeders (3 per district) x 2,191 days = 39,438 clean rows +
    #    ~12% R0 nightly SFTP replays (different batch_epoch!) + ~1.5% R1 amendments + ~1.0% CANCELLED_TEST
    # -------------------------------------------------------------------------
    feeder_rows = []
    for z in core.DISTRICTS:
        h = world["s1"][z]["hist"]
        f_names = FEEDER_NAMES[z]
        # Stable asymmetric feeder shares per district summing to exactly 1.0
        base_shares = rng.dirichlet([4.2, 3.3, 2.5])
        for idx, d in enumerate(h["dates"]):
            # Mild daily share jitter summing exactly to 1.0
            sh = base_shares * rng.uniform(0.96, 1.04, 3)
            sh = sh / sh.sum()
            tot_load = float(h["load"][idx])
            tot_loss = float(h["loss"][idx])
            loads = [round(tot_load * sh[0], 5), round(tot_load * sh[1], 5), 0.0]
            loads[2] = round(tot_load - loads[0] - loads[1], 5)
            losses = [round(tot_loss * sh[0], 5), round(tot_loss * sh[1], 5), 0.0]
            losses[2] = round(tot_loss - losses[0] - losses[1], 5)

            base_epoch = int((d - dt.date(2020, 1, 1)).days) * 10 + 1
            for fi, fname in enumerate(f_names):
                use_kwh = rng.random() < 0.22
                mult = 1000.0 if use_kwh else 1.0
                unit = "kWh" if use_kwh else "MWh"
                d_str = _fmt_date_mixed(d, rng)
                pull_ts = (dt.datetime(d.year, d.month, d.day, 2, 15, 0) + dt.timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%SZ")

                # Small fraction amended via R1 (old inaccurate R0 superseded by accurate R1!)
                if rng.random() < 0.015:
                    old_l = round(loads[fi] * rng.uniform(0.84, 0.92) * mult, 3)
                    old_ls = round(losses[fi] * rng.uniform(0.84, 0.92) * mult, 3)
                    feeder_rows.append([z, fname, d_str, old_l, old_ls, unit, "R0", base_epoch, "VALID", pull_ts])
                    pull_r1 = (dt.datetime(d.year, d.month, d.day, 4, 30, 0) + dt.timedelta(days=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
                    feeder_rows.append([z, fname, d_str, round(loads[fi] * mult, 4), round(losses[fi] * mult, 4), unit, "R1", base_epoch + 4, "VALID", pull_r1])
                else:
                    feeder_rows.append([z, fname, d_str, round(loads[fi] * mult, 4), round(losses[fi] * mult, 4), unit, "R0", base_epoch, "VALID", pull_ts])
                    # ~12% nightly SFTP R0 replay carrying a later batch_epoch! (Tested by Chesterton's-Fence 1-line guard!)
                    if rng.random() < 0.12:
                        pull_rep = (dt.datetime(d.year, d.month, d.day, 3, 5, 0) + dt.timedelta(days=2)).strftime("%Y-%m-%dT%H:%M:%SZ")
                        feeder_rows.append([z, fname, d_str, round(loads[fi] * mult, 4), round(losses[fi] * mult, 4), unit, "R0", base_epoch + 2, "VALID", pull_rep])

                # ~0.8% cancelled commissioning test row
                if rng.random() < 0.008:
                    feeder_rows.append([z, fname, d_str, round(loads[fi] * 1.4 * mult, 3), round(losses[fi] * 1.6 * mult, 3), unit, "R0", base_epoch + 1, "CANCELLED_TEST", pull_ts])

    # Realistic arrival-batch shuffle (not alphabetical!)
    perm_f = rng.permutation(len(feeder_rows))
    with open(os.path.join(out_dir, "elhub_feeder_daily_telemetry_2021_2026.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["district", "feeder_id", "obs_date", "active_load_val", "technical_loss_val", "energy_unit", "revision_code", "batch_epoch", "record_status", "pull_timestamp"])
        for i in perm_f:
            w.writerow(feeder_rows[i])

    # -------------------------------------------------------------------------
    # 4. fjord_maritime_dispatch_log_2021_2026.csv & fjord_maritime_contracts_2028.csv
    # -------------------------------------------------------------------------
    mar_hist = []
    mar_2028 = []
    for z in core.DISTRICTS:
        h = world["s1"][z]["hist"]
        f = world["s1"][z]["fut"]
        for idx, d in enumerate(h["dates"]):
            ton = round(float(h["tonnes"][idx]), 4)
            tier = "CAMPAIGN_PEAK" if h["is_pulse"][idx] > 0.5 else "BASE_BERTH"
            ep = int((d - dt.date(2020, 1, 1)).days) * 10 + 1
            mar_hist.append([z, _fmt_date_mixed(d, rng), ton, tier, "R0", ep, "VALID"])
            if rng.random() < 0.03:
                mar_hist.append([z, d.isoformat(), ton, tier, "R0", ep + 1, "VALID"])
        for idx, d in enumerate(f["dates"]):
            ton = round(float(f["tonnes"][idx]), 4)
            tier = "CAMPAIGN_PEAK" if f["is_pulse"][idx] > 0.5 else "BASE_BERTH"
            mar_2028.append([z, d.isoformat(), ton, tier, "R0", 20270529, "VALID"])

    with open(os.path.join(out_dir, "fjord_maritime_dispatch_log_2021_2026.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["district", "dispatch_date", "berth_tonnes", "contract_tier", "revision_code", "batch_epoch", "record_status"])
        for row in mar_hist:
            w.writerow(row)

    with open(os.path.join(out_dir, "fjord_maritime_contracts_2028.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["district", "dispatch_date", "berth_tonnes", "contract_tier", "revision_code", "batch_epoch", "record_status"])
        for row in mar_2028:
            w.writerow(row)

    # -------------------------------------------------------------------------
    # 5. Large Messy CSV #2: ci_meter_monthly_reconciliation_2023_2026.csv (420 meters x 48 months = 20,160 clean + replays)
    #    + ct_calibration_field_register_2023_2026.csv + calibration_schedule_2028.csv
    # -------------------------------------------------------------------------
    # Non-sequential realistic meter IDs (no constant step!)
    used_nums = set()
    meter_ids = {}
    for z in core.DISTRICTS:
        ids = []
        prefix = z[:3].upper()
        while len(ids) < 70:
            num = int(rng.integers(10412, 98761))
            if num not in used_nums:
                used_nums.add(num)
                ids.append(f"NM_{prefix}_{num}")
        meter_ids[z] = ids

    meter_rows = []
    cal_visits_raw = []
    sched_rows = []
    for z in core.DISTRICTS:
        d2 = world["s2"][z]
        mids = meter_ids[z]
        sub_name = SUBSTATIONS[z]["sub"]
        for i in range(70):
            mid = mids[i]
            cls = str(d2["classes"][i])
            # Exact pre-2023 prior calibration date corresponding to init_age[i] months before 2023-01
            prior_mo_abs = (2023 * 12 + 0) - int(d2["init_age"][i])
            p_yr, p_mo = prior_mo_abs // 12, (prior_mo_abs % 12) + 1
            p_day = int(rng.integers(4, 26))
            prior_dt = dt.date(p_yr, p_mo, p_day)

            sc = int(d2["sched_2028"][i])
            if sc >= 60:
                sc_ym = f"2028-{(sc - 60) + 1:02d}"
            else:
                sc_ym = "NONE"
            bus_idx = int(rng.integers(1, 5))
            sched_rows.append([z, mid, cls, prior_dt.isoformat(), sc_ym, f"{sub_name} Bus {bus_idx}", "Y"])

            # Historical calibration visits (2023-2026): business days only (no weekends/holidays),
            # carries as_left_error_pct ONLY (~0%), NO as_found truth!
            for cm in d2["cal_months"][i]:
                c_yr = 2023 + (cm // 12)
                c_mo = (cm % 12) + 1
                next_m = dt.date(c_yr + (1 if c_mo == 12 else 0), 1 if c_mo == 12 else c_mo + 1, 1)
                max_d = (next_m - dt.timedelta(days=1)).day
                valid_days = [
                    day for day in range(2, max_d)
                    if dt.date(c_yr, c_mo, day).weekday() < 5 and (c_mo, day) not in NO_HOLIDAYS
                ]
                c_day = int(valid_days[int(rng.integers(0, len(valid_days)))])
                c_dt = dt.date(c_yr, c_mo, c_day)
                as_left = round(float(rng.normal(0.0, 0.065)), 4)
                tech = TECHNICIANS[int(rng.integers(0, len(TECHNICIANS)))]
                cal_visits_raw.append((c_dt, z, mid, as_left, tech))

            # Monthly reconciliation rows (t=0..47 -> 2023-01 .. 2026-12)
            for t in range(48):
                yr = 2023 + (t // 12)
                mo = (t % 12) + 1
                b_mwh = float(d2["B_hist"][i, t])
                u_mwh = float(d2["U_hist"][i, t])
                sub_mwh = b_mwh + u_mwh
                use_kwh = rng.random() < 0.20
                mult = 1000.0 if use_kwh else 1.0
                unit = "kWh" if use_kwh else "MWh"
                ym_str = _fmt_ym_mixed(yr, mo, rng)
                ep = (yr - 2022) * 1000 + mo * 10 + 1

                if rng.random() < 0.015:
                    # Superseded R0 + accurate R1
                    meter_rows.append([z, mid, cls, ym_str, round(b_mwh * 0.91 * mult, 4), round(sub_mwh * 0.91 * mult, 4), unit, "R0", ep, "VALID"])
                    meter_rows.append([z, mid, cls, ym_str, round(b_mwh * mult, 5), round(sub_mwh * mult, 5), unit, "R1", ep + 3, "VALID"])
                else:
                    meter_rows.append([z, mid, cls, ym_str, round(b_mwh * mult, 5), round(sub_mwh * mult, 5), unit, "R0", ep, "VALID"])
                    # ~14% nightly R0 SFTP replay carrying a later batch_epoch!
                    # If the 1-line watermark fence is removed, ~65%+ of (district, month) batches exceed 70 rows
                    # and get silently quarantined by MonthlyCardinalityGate!
                    if rng.random() < 0.14:
                        meter_rows.append([z, mid, cls, ym_str, round(b_mwh * mult, 5), round(sub_mwh * mult, 5), unit, "R0", ep + 2, "VALID"])
                if rng.random() < 0.008:
                    meter_rows.append([z, mid, cls, ym_str, round(b_mwh * 1.5 * mult, 4), round(sub_mwh * 1.5 * mult, 4), unit, "R0", ep + 1, "CANCELLED_TEST"])

    # Assign calibration seal codes chronologically by actual visit date
    cal_visits_raw.sort(key=lambda r: (r[0], r[1], r[2]))
    cal_visits = []
    seal_num = 610200
    for c_dt, z, mid, as_left, tech in cal_visits_raw:
        seal_num += int(rng.integers(7, 41))
        cal_visits.append([z, mid, _fmt_date_mixed(c_dt, rng), as_left, tech, f"NKSL{seal_num}", "PERIODIC_CT_VT", "COMPLETED"])

    # Add 6 retired pre-2023 inactive meters with varied IDs, classes, buses, and dates (active_2028 = N)
    retired_dates = [
        dt.date(2019, 10, 17), dt.date(2020, 4, 22), dt.date(2020, 11, 5),
        dt.date(2021, 3, 18), dt.date(2021, 9, 9), dt.date(2022, 2, 14),
    ]
    for zi, z in enumerate(core.DISTRICTS):
        while True:
            num = int(rng.integers(10412, 98761))
            if num not in used_nums:
                used_nums.add(num)
                break
        r_cls = core.METER_CLASSES[zi % len(core.METER_CLASSES)]
        r_bus = int(rng.integers(1, 5))
        sched_rows.append([z, f"NM_{z[:3].upper()}_{num}", r_cls, retired_dates[zi].isoformat(), "NONE", f"{SUBSTATIONS[z]['sub']} Bus {r_bus}", "N"])

    # Shuffle schedule rows deterministically so districts and retired accounts interleave realistically
    perm_s = rng.permutation(len(sched_rows))
    sched_rows = [sched_rows[i] for i in perm_s]

    perm_m = rng.permutation(len(meter_rows))
    with open(os.path.join(out_dir, "ci_meter_monthly_reconciliation_2023_2026.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["district", "meter_id", "harmonic_class", "billing_period", "billed_energy_val", "subbus_alloc_val", "energy_unit", "revision_code", "batch_epoch", "record_status"])
        for i in perm_m:
            w.writerow(meter_rows[i])

    with open(os.path.join(out_dir, "ct_calibration_field_register_2023_2026.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["district", "meter_id", "calibration_date", "as_left_error_pct", "technician_name", "seal_code", "visit_type", "visit_status"])
        for row in cal_visits:
            w.writerow(row)

    with open(os.path.join(out_dir, "calibration_schedule_2028.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["district", "meter_id", "harmonic_class", "last_pre2023_cal_date", "scheduled_2028_ym", "substation_bus", "active_2028"])
        for row in sched_rows:
            w.writerow(row)

    # -------------------------------------------------------------------------
    # 6. Large Messy CSV #3: hourly_imbalance_settlement_2025_2026.csv (6 x 17,520 = 105,120 clean + replays)
    # -------------------------------------------------------------------------
    t0_h = dt.datetime(2025, 1, 1, 0, 0, 0)
    imbal_rows = []
    for z in core.DISTRICTS:
        x60 = world["s3"][z]["x60"]
        for h_idx, val in enumerate(x60):
            ts = t0_h + dt.timedelta(hours=h_idx)
            ts_str = ts.strftime("%Y-%m-%dT%H:%M:%SZ") if (h_idx % 5 != 0) else ts.strftime("%d.%m.%Y %H:%M")
            use_kw = (h_idx % 7 == 0)
            mult = 1000.0 if use_kw else 1.0
            unit = "kW" if use_kw else "MW"
            ep = 20250000 + (h_idx // 24) * 10 + 1
            v_out = round(float(val) * mult, 4)
            if rng.random() < 0.01:
                imbal_rows.append([z, ts_str, round(float(val) * 0.78 * mult, 4), unit, "R0", ep, "VALID"])
                imbal_rows.append([z, ts_str, v_out, unit, "R1", ep + 3, "VALID"])
            else:
                imbal_rows.append([z, ts_str, v_out, unit, "R0", ep, "VALID"])
                # ~8% nightly SFTP R0 replay -> triggers ImbalancePolarityFilter clamping when 1-line guard is removed!
                if rng.random() < 0.08:
                    imbal_rows.append([z, ts_str, v_out, unit, "R0", ep + 2, "VALID"])
            if rng.random() < 0.004:
                imbal_rows.append([z, ts_str, round((float(val) + 4.2) * mult, 4), unit, "R0", ep + 1, "CANCELLED_TEST"])

    perm_h = rng.permutation(len(imbal_rows))
    with open(os.path.join(out_dir, "hourly_imbalance_settlement_2025_2026.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["district", "interval_start_utc", "net_imbalance_val", "power_unit", "revision_code", "batch_epoch", "record_status"])
        for i in perm_h:
            w.writerow(imbal_rows[i])

    # -------------------------------------------------------------------------
    # 7. substation_pq_5min_samples_2025_2026.csv (72 x 288 x 6 = 124,416 rows)
    # -------------------------------------------------------------------------
    pq_path = os.path.join(out_dir, "substation_pq_5min_samples_2025_2026.csv")
    with open(pq_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["district", "campaign_id", "sample_ts_utc", "slot_idx_in_day", "feeder_active_mw", "bus_voltage_kv", "scada_status"])
        for zi, z in enumerate(core.DISTRICTS):
            pq5 = world["s3"][z]["pq_mw_5"]
            n_days = world["s3"][z]["n_pq_days"]
            # Spread 72 campaigns across 2025-2026 (roughly every 10 days, staggered by district)
            for c_idx in range(n_days):
                day_offset = c_idx * 10 + zi + 2
                c_date = dt.datetime(2025, 1, 1, 0, 0, 0) + dt.timedelta(days=day_offset)
                cid = f"PQ_{z[:3].upper()}_{c_date.strftime('%Y%m%d')}"
                base_kv = 22.15 + rng.normal(0.0, 0.14)
                for s_idx in range(288):
                    ts = c_date + dt.timedelta(minutes=5 * s_idx)
                    mw = round(float(pq5[c_idx * 288 + s_idx]), 4)
                    kv = round(base_kv - 0.012 * (mw - 28.0) + float(rng.normal(0.0, 0.04)), 3)
                    w.writerow([z, cid, ts.strftime("%Y-%m-%dT%H:%M:%SZ"), s_idx, mw, kv, "OK"])

    # Set distinct per-file mtimes from TARGET_STAMPS
    postprocess.own_mtimes(out_dir, TARGET_STAMPS)
    return sorted(os.listdir(out_dir))
