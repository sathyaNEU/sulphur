#!/usr/bin/env python3
"""dr_task2 (Architecture 7) -- Complete Pack, Golden, Figures, Effort, and Metadata Builder.

Builds the Ise-Mikawa Coastal Airshed and Bay Integrity Bureau (IMCABIB) FY2027
Sulfur-Equivalent Exceedance Root-Cause Bridge pack (12 files across 8 formats),
golden deliverables (XLSX workbook + PPTX briefing deck), ZIP archives,
figures.json, effort.json, and metadata.json.

Supports --out <dir> for byte-identical scratch rebuild verification.
"""
import argparse
import csv
import datetime as dt
import io
import json
import math
import os
import shutil
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pptx import Presentation
from pptx.dml.color import RGBColor as PptxRGB
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt as PptxPt
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, Spacer, Table

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS_DIR = os.path.join(HERE, "writers")
if WRITERS_DIR not in sys.path:
    sys.path.insert(0, WRITERS_DIR)

import core  # noqa: E402
import officepdf  # noqa: E402
import postprocess  # noqa: E402

ORG_NAME = "Ise-Mikawa Coastal Airshed and Bay Integrity Bureau"
FISHERY_ORG = "Aichi-Mie Coastal Fisheries Association"
BASE_DATE = dt.date(2021, 1, 1)
AS_OF_DATE = "2026-12-31"
GOLDEN_ZIP_NAME = "imcabib_exceedance_bridge_golden.zip"

COMPLEX_META = {
    "YOK-SM1": {
        "station_id": "IM-AIR-YK01",
        "clock_zone": "JST",
        "cems_unit": "mg/Nm3",
        "base_flow_nm3": 268000.0,
        "zone": "ZONE-YOK",
        "discharge_port": "YOK-CB",
    },
    "CHT-RF2": {
        "station_id": "IM-AIR-CT02",
        "clock_zone": "UTC",
        "cems_unit": "kg/block",
        "base_flow_nm3": 252000.0,
        "zone": "ZONE-CHT",
        "discharge_port": "NGY-WP",
    },
    "KNR-CL3": {
        "station_id": "IM-AIR-KN03",
        "clock_zone": "JST",
        "cems_unit": "mg/Nm3",
        "base_flow_nm3": 244000.0,
        "zone": "ZONE-MKW",
        "discharge_port": "MKW-BW",
    },
}

PORT_META = {
    "NGY-WP": {"monitor_id": "IM-HBR-NG01", "berth_prefix": "NGW", "zone": "ZONE-CHT"},
    "YOK-CB": {"monitor_id": "IM-HBR-YK02", "berth_prefix": "YKC", "zone": "ZONE-YOK"},
    "MKW-BW": {"monitor_id": "IM-HBR-MK03", "berth_prefix": "MKB", "zone": "ZONE-MKW"},
}

# (name, category, cluster_code, prefecture, zone, activity)
NODE_META = {
    "NCS-01": ("Yokkaichi Aromatics Plant 1", "Regulated Facility", "NCS", "Mie", "ZONE-YOK", "Petrochemical sulfur-acid scrubbing"),
    "NCS-02": ("Yokkaichi Polymers Plant 2", "Regulated Facility", "NCS", "Mie", "ZONE-YOK", "Polymerization spent-caustic wash"),
    "NCS-03": ("Kawagoe Specialty Resins", "Regulated Facility", "NCS", "Mie", "ZONE-YOK", "Resin esterification brine purge"),
    "NCS-04": ("Kuwana Fine Organics", "Regulated Facility", "NCS", "Mie", "ZONE-YOK", "Sulfonation wash liquor neutralization"),
    "CSF-01": ("Tokai Electroplating Works", "Regulated Facility", "CSF", "Aichi", "ZONE-CHT", "Acid pickling and anodizing bath"),
    "CSF-02": ("Obu Automotive Coatings", "Regulated Facility", "CSF", "Aichi", "ZONE-CHT", "Metal surface conversion line"),
    "CSF-03": ("Chita Galvanizing Line", "Regulated Facility", "CSF", "Aichi", "ZONE-CHT", "Continuous strip acid rinse"),
    "CSF-04": ("Handa Precision Alloys", "Regulated Facility", "CSF", "Aichi", "ZONE-MKW", "Alloy etching liquor circuit"),
    "SMT-01": ("Hekinan Marine Tank Wash", "Regulated Facility", "SMT", "Aichi", "ZONE-MKW", "Chemical parcel tanker washings"),
    "SMT-02": ("Tahara Ballast and Slops Terminal", "Regulated Facility", "SMT", "Aichi", "ZONE-MKW", "Coastal tanker bilge desulfurization"),
    "SMT-03": ("Toyohashi Maritime Maintenance Depot", "Regulated Facility", "SMT", "Aichi", "ZONE-MKW", "Drydock hull and tank wash brine"),
    "SMT-04": ("Gamagori Coastal Bunker Services", "Regulated Facility", "SMT", "Aichi", "ZONE-MKW", "Residual fuel-oil tank cleaning"),
    "EXT-01": ("Chubu Paper and Pulp Mill", "Off-Basin Industrial Source", "EXTERNAL", "Aichi", "OFF-BASIN", "Kraft black-liquor recovery purge"),
    "EXT-02": ("Gifu Non-Ferrous Smelting Works", "Off-Basin Industrial Source", "EXTERNAL", "Gifu", "OFF-BASIN", "Off-basin metallurgical acid blowdown"),
    "EXT-03": ("Suzuka Semiconductor Fab", "Off-Basin Industrial Source", "EXTERNAL", "Mie", "OFF-BASIN", "Wafer sulfuric-peroxide spent etch"),
    "EXT-04": ("Okazaki Battery Precursor Plant", "Off-Basin Industrial Source", "EXTERNAL", "Aichi", "OFF-BASIN", "Cathode sulfate crystallization purge"),
    "EXT-05": ("Tsu Pharmaceutical Intermediates", "Off-Basin Industrial Source", "EXTERNAL", "Mie", "OFF-BASIN", "Organic synthesis spent acid brine"),
    "HUB-01": ("Kiso-Mouth Reagent Regeneration Center", "Recovery Hub", "HUB", "Mie", "ZONE-YOK", "Acid regeneration and commercial reagent distillation"),
    "HUB-02": ("Chita North Acid Recovery Plant", "Recovery Hub", "HUB", "Aichi", "ZONE-CHT", "Secondary reagent refining and distribution"),
    "HUB-03": ("Yokkaichi Central Neutralization Terminal", "Recovery Hub", "HUB", "Mie", "ZONE-YOK", "Multi-stage chemical brine stabilization"),
    "HUB-04": ("Kinuura Bay Transfer and Blending Hub", "Recovery Hub", "HUB", "Aichi", "ZONE-MKW", "Regional spent-liquor transfer and buffering"),
    "HUB-05": ("Ise West Coastal Polishing Outfall", "Recovery Hub", "HUB", "Mie", "ZONE-YOK", "Final biological polishing and marine outfall"),
    "HUB-06": ("Mikawa South Deep-Water Polishing Outfall", "Recovery Hub", "HUB", "Aichi", "ZONE-MKW", "Final clarifier polishing and bay discharge"),
}


def _call_label_list(s1_tot, s2_tot, s3_tot):
    """Canonical ordered list encoding rank, sector, and statutory action band."""
    vals = {"stack_plumes": s1_tot, "port_aux": s2_tot, "brine_recovery": s3_tot}
    ordered = sorted(vals, key=lambda k: (-vals[k], k))
    out = []
    for rk, sec in enumerate(ordered, 1):
        band_idx = core.classify_sector(vals[sec])
        band_tag = core.CLASS_LABELS[band_idx].replace(" ", "_")
        out.append(f"{rk}:{sec}:{band_tag}")
    return out


def _round_band_outward(lo, hi, dp=2):
    scale = 10 ** dp
    return [math.floor(lo * scale) / scale, math.ceil(hi * scale) / scale]


# ---------------------------------------------------------------------------
# 1. Input Pack Writers (12 Files in target/)
# ---------------------------------------------------------------------------

def _write_notice_pdf(path):
    """File 1: ise_mikawa_monitoring_notice_2026.pdf (authentic 2-page technical compliance memorandum via officepdf)."""
    s_title = ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=12.5, spaceBefore=0, spaceAfter=3, alignment=TA_LEFT)
    s_sub = ParagraphStyle("Sub", fontName="Helvetica", fontSize=8.3, spaceBefore=0, spaceAfter=6, alignment=TA_LEFT)
    s_h = ParagraphStyle("H", fontName="Helvetica-Bold", fontSize=9.6, spaceBefore=7, spaceAfter=2.5, alignment=TA_LEFT)
    s_b = ParagraphStyle("B", fontName="Helvetica", fontSize=8.5, spaceBefore=0, spaceAfter=4.0, alignment=TA_JUSTIFY)
    s_tbl_h = ParagraphStyle("TH", fontName="Helvetica-Bold", fontSize=7.8, spaceBefore=0, spaceAfter=0, alignment=TA_LEFT)
    s_tbl_c = ParagraphStyle("TC", fontName="Helvetica", fontSize=7.8, spaceBefore=0, spaceAfter=0, alignment=TA_LEFT)

    story = [
        Paragraph("ISE-MIKAWA COASTAL AIRSHED AND BAY INTEGRITY BUREAU (IMCABIB)", s_title),
        Paragraph(
            "Technical Compliance Memorandum IMB-2026-09  |  Issued: 18 December 2026  |  "
            "Joint Aichi-Mie Coastal Environmental Compliance Compact (Nagoya / Tsu)", s_sub
        ),
        Paragraph("Mandate, Reporting Boundary, and Regulated Archive Scope", s_h),
        Paragraph(
            "This memorandum sets the statutory accounting boundary for the Calendar Year 2026 Ise-Mikawa Bay "
            "sulfur-equivalent exceedance review supporting the FY2027 Ministerial Enforcement Priority Designation. "
            "The regional monitoring archive closes at 2026-12-31 23:59:59 JST (2026-12-31 14:59:59 UTC). Calendar Year "
            "2026 covers 2026-01-01 00:00:00 JST through 2026-12-31 23:59:59 JST (2025-12-31 15:00:00 UTC through "
            "2026-12-31 14:59:59 UTC); earlier records from 2021 through 2025 remain part of the historical operational "
            "record across the Yokkaichi, Chita-Nagoya, and Kinuura-Mikawa industrial-port zones.", s_b
        ),
        Paragraph(
            "Regulated sulfur-equivalent accounting covers the industrial thermal stacks, commercial maritime port "
            "auxiliary operations, and industrial spent-liquor and regenerated secondary-reagent recovery network "
            "facilities filed in the FY2026 Facility and Monitor Register, together with statutory weekly fuel-sulfur "
            "assay filings, port shore-power tariff circulars, and regional coastal synoptic meteorology. Technical "
            "quality-assurance exclusion codes, station UTC-to-JST clock settings, exhaust duct certifications, and "
            "physical mass conversion formulas are published in the FY2026 Facility and Monitor Register. Non-industrial "
            "prefectural coastal fishery landings and public passenger ferry schedules fall outside regulated industrial "
            "sulfur-equivalent compliance accounting.", s_b
        ),
        Paragraph("Thermal Smelter and Refinery Stack Plumes", s_h),
        Paragraph(
            "The thermal industrial stack sector comprises Yokkaichi North Smelter (YOK-SM1), Chita Bay Refinery "
            "(CHT-RF2), and Kinuura Calcining Works (KNR-CL3). As certified in the Facility and Monitor Register, all "
            "process combustion exhaust at each complex vents exclusively through a single sealed closed-duct continuous "
            "emissions monitoring stack (CEMS) with zero unmonitored furnace bypass. Each complex is paired with a "
            "downwind compliance corridor monitor whose registered azimuth bearing and annual deposition conversion "
            "factor k_deposition (t S-eq/yr per ug/m3) appear in Table 1 of the Facility and Monitor Register.", s_b
        ),
        Paragraph(
            "An operating block is aligned with the downwind compliance corridor whenever observed wind direction falls "
            "within +/-55 degrees of the registered station bearing; remaining wind bearings represent off-plume "
            "conditions. Each complex's Calendar Year 2026 stack plume exceedance burden (t S-eq/yr) is defined as its "
            "registered k_deposition factor multiplied by the average 2026 downwind ambient sulfur-equivalent "
            "concentration excess (ug/m3) causally attributable to the complex's active furnace operations relative to "
            "zero furnace operation. Scheduled turnaround shutdown blocks (zero throughput and zero stack discharge) "
            "contribute zero plume excess within the 2026 downwind operational average.", s_b
        ),
        PageBreak(),
        Paragraph("Maritime Port Auxiliary Operations", s_h),
        Paragraph(
            "The commercial maritime port auxiliary sector comprises Nagoya West Pier (NGY-WP), Yokkaichi Container "
            "Basin (YOK-CB), and Mikawa Bulk Wharf (MKW-BW). Harbor-perimeter compliance monitors record per-call "
            "ambient sulfur-equivalent concentration (ug/m3) alongside unmitigated auxiliary boiler firing load (MWh), "
            "classification-certified vessel berth thermal index, and harbor meteorological conditions. Effective "
            "1 January 2023, Port Authority Tariff Circular IMPA-2023-SP introduced a continuous progressive shore-power "
            "rebate schedule commencing at berth thermal index 80.0.", s_b
        ),
        Paragraph(
            "Each port basin's Calendar Year 2026 auxiliary exceedance burden (t S-eq/yr) is defined as the causal "
            "marginal harbor ambient sulfur-equivalent response per MWh of auxiliary boiler firing (ug/m3 per MWh), "
            "multiplied by total valid Calendar Year 2026 auxiliary boiler firing load (MWh) across completed vessel "
            "calls in that basin and by the basin's registered airshed conversion factor k_port in Table 2 of the "
            "Facility and Monitor Register.", s_b
        ),
        Paragraph("Off-Site Brine Recovery Network", s_h),
        Paragraph(
            "The off-site spent-liquor and industrial brine recovery sector covers twelve regulated coastal manufacturing "
            "facilities grouped into three originating clusters in Table 3 of the Facility and Monitor Register: "
            "Northern Chemical Synthesis (NCS: NCS-01 to NCS-04), Central Surface-Finishing (CSF: CSF-01 to CSF-04), "
            "and Southern Marine Tank-Cleaning (SMT: SMT-01 to SMT-04). Together with five off-basin external industrial "
            "generators (EXT-01 to EXT-05) and six regional recovery and coastal polishing hubs (HUB-01 to HUB-06), "
            "these 23 nodes form an interconnected sulfur-bearing spent-liquor transfer and commercial regenerated "
            "secondary-reagent circulation network.", s_b
        ),
        Paragraph(
            "Annual physical sulfur mass conservation holds at every node across Calendar Year 2026: opening tank stock "
            "plus 2026 net virgin sulfur generation plus all inbound sulfur transfers (completed waste manifests and "
            "commercial secondary-reagent deliveries) equals closing tank stock plus permanent neutralization or product "
            "retention plus direct coastal bay outfall plus all outbound sulfur transfers. Regional recovery hubs "
            "generate zero virgin sulfur. Each regulated cluster's Calendar Year 2026 coastal outfall attribution "
            "(t S-eq/yr) is defined on the annual well-mixed node throughput-pool basis as the share of 2026 coastal bay "
            "outfall originating from that cluster's 2026 net virgin sulfur generation across all interconnected "
            "waste-transfer and commercial regenerated-reagent circulation paths.", s_b
        ),
        Paragraph("FY2027 Statutory Enforcement Action Bands and Priority Designation", s_h),
        Paragraph(
            "Unrounded sub-basin burdens within each regulated source sector sum to the three Calendar Year 2026 sector "
            "totals (t S-eq/yr). Regulated sectors are ranked in descending order of unrounded 2026 total burden "
            "(alphabetical by sector name in the event of an exact tie), and Rank 1 is designated the FY2027 Primary "
            "Enforcement Lead. Each sector is independently classified into its statutory enforcement action band under "
            "lower-inclusive threshold boundaries (>= at each threshold: below 45.0, 45.0 to below 125.0, 125.0 to "
            "below 195.0, and 195.0 and above):", s_b
        ),
        KeepTogether([
            Table(
                [
                    [Paragraph("Statutory Enforcement Action Band", s_tbl_h),
                     Paragraph("2026 Sector Total Burden (t S-eq/yr)", s_tbl_h),
                     Paragraph("FY2027 Regulatory Requirement", s_tbl_h)],
                    [Paragraph("Routine Monitoring", s_tbl_c),
                     Paragraph("Below 45.0", s_tbl_c),
                     Paragraph("Standard quarterly telemetry and annual verification filing", s_tbl_c)],
                    [Paragraph("Mandatory Abatement Plan", s_tbl_c),
                     Paragraph("45.0 to below 125.0", s_tbl_c),
                     Paragraph("Binding facility-level sulfur reduction plan within 180 days", s_tbl_c)],
                    [Paragraph("Primary Enforcement Order", s_tbl_c),
                     Paragraph("125.0 to below 195.0", s_tbl_c),
                     Paragraph("Mandatory compliance order, continuous audit, and abatement escrow", s_tbl_c)],
                    [Paragraph("Emergency Operational Cap", s_tbl_c),
                     Paragraph("195.0 and above", s_tbl_c),
                     Paragraph("Immediate throughput curtailment order pending ministerial review", s_tbl_c)],
                ],
                colWidths=[145, 130, 215],
            )
        ]),
        Spacer(1, 4),
        Paragraph(
            "Issued under Authority of the Joint Aichi-Mie Coastal Environmental Monitoring Compact. "
            "Signatory: Satoshi Kobayashi, Director of Coastal Compliance Standards, IMCABIB.", s_sub
        ),
    ]
    created = dt.datetime(2026, 12, 18, 2, 14, 0, tzinfo=dt.timezone.utc)
    modified = dt.datetime(2026, 12, 18, 6, 42, 0, tzinfo=dt.timezone.utc)
    officepdf.build(
        path=path,
        story=story,
        title="Technical Compliance Memorandum IMB-2026-09",
        author="Satoshi Kobayashi",
        subject="Ise-Mikawa Bay CY2026 Sulfur-Equivalent Compliance Accounting Memorandum",
        footer="IMCABIB Technical Compliance Memorandum IMB-2026-09 (2026-12-18)",
        created=created,
        modified=modified,
        producer="LibreOffice 24.2",
        page_of=True,
    )


def _write_stack_and_xml(basin, csv_path, xml_path):
    """Files 2 & 4: airshed_stack_and_corridor_hourly_2022_2026.csv and feedstock_fuel_sulfur_assays_2022_2026.xml."""
    rng = np.random.default_rng(core.PRIMARY_SEED + 101)
    xml_root = ET.Element("feedstock_sulfur_assay_filings", attrib={
        "authority": "IMCABIB",
        "period": "2022-2026",
        "unit": "wt_pct_sulfur",
    })
    rows_out = []
    for cfg in core.COMPLEXES:
        code = cfg["code"]
        meta = COMPLEX_META[code]
        sd = basin["stack"][code]
        n = len(sd["days"])

        # Group indices by calendar day so timestamps spread organically across 24h without edge piling
        by_day = {}
        for i, d in enumerate(sd["days"]):
            by_day.setdefault(int(d), []).append(i)

        ts_jst_list = [None] * n
        for d_int, idxs in by_day.items():
            cal_d = BASE_DATE + dt.timedelta(days=d_int)
            k = len(idxs)
            step_min = 1400.0 / max(k, 1)
            for pos, i in enumerate(idxs):
                base_m = int(12 + pos * step_min + rng.uniform(0, max(1.0, step_min * 0.55)))
                base_m = min(base_m, 1418)
                hh, mm = divmod(base_m, 60)
                ss = int(rng.integers(0, 60))
                ts_jst_list[i] = dt.datetime(cal_d.year, cal_d.month, cal_d.day, hh, mm, ss)

        # Build weekly XML lots keyed by (complex_code, lot_code), tied to co-located discharge port
        week_ids = sd["days"] // 7
        seen_weeks = {}
        for i, w in enumerate(week_ids):
            wi = int(w)
            if wi not in seen_weeks:
                seen_weeks[wi] = float(sd["S_grade"][i])

        comp_el = ET.SubElement(xml_root, "complex", attrib={
            "complex_code": code,
            "complex_name": cfg["name"],
            "prefecture": cfg["prefecture"],
            "industrial_zone": meta["zone"],
            "discharge_port": meta["discharge_port"],
        })
        lot_code_map = {}
        tag = code[:3]
        for wi in sorted(seen_weeks):
            lot_day = min(wi * 7 + 2, 2188)
            assay_d = BASE_DATE + dt.timedelta(days=lot_day)
            iso_y, iso_w, _ = assay_d.isocalendar()
            lot_code = f"LOT-{tag}-{wi:03d}"
            lot_code_map[wi] = lot_code
            s_val = round(seen_weeks[wi], 4)
            el = ET.SubElement(comp_el, "assay_lot", attrib={"lot_code": lot_code})
            ET.SubElement(el, "assay_date_jst").text = assay_d.isoformat()
            ET.SubElement(el, "iso_week").text = f"{iso_y}-W{iso_w:02d}"
            ET.SubElement(el, "discharge_port").text = meta["discharge_port"]
            ET.SubElement(el, "sulfur_wt_pct").text = f"{s_val:.4f}"
            ET.SubElement(el, "moisture_wt_pct").text = f"{float(core._soft_cap(core._soft_floor(rng.normal(4.8, 0.9), 1.8, 0.35), 9.2, 0.4)):.2f}"
            ET.SubElement(el, "net_calorific_mj_kg").text = f"{float(core._soft_cap(core._soft_floor(rng.normal(40.6, 0.7), 38.2, 0.35), 42.9, 0.35)):.2f}"
            ET.SubElement(el, "lab_certificate_id").text = f"JIC-{tag}-{assay_d.year}-{wi:04d}"

        # Emit all valid operating blocks
        for i in range(n):
            ts_jst = ts_jst_list[i]
            ts_logged = ts_jst if meta["clock_zone"] == "JST" else (ts_jst - dt.timedelta(hours=9))
            wi = int(week_ids[i])
            A_val = float(sd["A"][i])
            M_val = float(sd["M"][i])
            if sd["shutdown"][i] == 1:
                flow_nm3 = round(float(rng.uniform(14000.0, 21000.0)), 1)
                cems_val = 0.0
            else:
                flow_raw = meta["base_flow_nm3"] + 820.0 * A_val + rng.normal(0.0, 14500.0)
                flow_nm3 = round(float(core._soft_cap(core._soft_floor(flow_raw, 175000.0, 8000.0), 560000.0, 12000.0)), 1)
                cems_val = (M_val * 1e6 / flow_nm3) if meta["cems_unit"] == "mg/Nm3" else M_val

            rows_out.append({
                "record_id": "",
                "complex_code": code,
                "station_id": meta["station_id"],
                "block_timestamp_local": ts_logged.strftime("%Y-%m-%d %H:%M:%S"),
                "feedstock_lot_code": lot_code_map[wi],
                "furnace_throughput_t": f"{A_val:.4f}",
                "cems_stack_value": f"{cems_val:.4f}",
                "cems_unit": meta["cems_unit"],
                "stack_gas_flow_nm3": f"{flow_nm3:.1f}",
                "wind_speed_ms": f"{float(sd['wind_speed'][i]):.4f}",
                "wind_dir_deg": f"{float(sd['wdir'][i]):.2f}",
                "corridor_sox_ugm3": f"{float(sd['Y'][i]):.4f}",
                "air_temperature_c": f"{float(sd['temp'][i]):.3f}",
                "baro_hpa": f"{float(sd['baro'][i]):.3f}",
                "precip_mm": f"{float(sd['rain'][i]):.3f}",
                "qa_status": "VALID",
                "_sort_jst": ts_jst.strftime("%Y-%m-%d %H:%M:%S"),
            })

        # Add ~213 realistic CAL_ZERO and SPAN_CHECK analyzer QA rows per complex (~639 total)
        n_qa = 213
        qa_idxs = rng.choice(n, size=n_qa, replace=False)
        for q_pos, idx_src in enumerate(qa_idxs):
            ts_jst = ts_jst_list[idx_src] + dt.timedelta(minutes=int(rng.integers(3, 19)))
            if ts_jst.date() > dt.date(2026, 12, 31):
                ts_jst = dt.datetime(2026, 12, 31, 22, 15, int(rng.integers(0, 50)))
            ts_logged = ts_jst if meta["clock_zone"] == "JST" else (ts_jst - dt.timedelta(hours=9))
            qa_flag = "CAL_ZERO" if (q_pos % 2 == 0) else "SPAN_CHECK"
            wi = int(week_ids[idx_src])
            A_q = float(core._soft_floor(float(sd["A"][idx_src]) + float(rng.normal(0.0, 2.5)), 0.5, 0.8)) if sd["shutdown"][idx_src] == 0 else 0.0
            flow_q = round(float(core._soft_cap(core._soft_floor(meta["base_flow_nm3"] + 820.0 * A_q + rng.normal(0.0, 14000.0), 175000.0, 8000.0), 560000.0, 12000.0)), 1)
            cems_q = float(rng.uniform(0.02, 0.45)) if qa_flag == "CAL_ZERO" else float(rng.uniform(310.0, 355.0))
            Y_q = float(rng.uniform(0.10, 1.20)) if qa_flag == "CAL_ZERO" else float(rng.uniform(175.0, 215.0))
            w_q = float(core._soft_floor(float(sd["wind_speed"][idx_src]) + float(rng.normal(0.0, 0.25)), 1.45, 0.35))
            p_q = float(sd["rain"][idx_src]) if sd["rain"][idx_src] == 0.0 else float(core._soft_floor(float(sd["rain"][idx_src]) + float(rng.normal(0.0, 0.1)), 0.05, 0.1))
            rows_out.append({
                "record_id": "",
                "complex_code": code,
                "station_id": meta["station_id"],
                "block_timestamp_local": ts_logged.strftime("%Y-%m-%d %H:%M:%S"),
                "feedstock_lot_code": lot_code_map[wi],
                "furnace_throughput_t": f"{A_q:.4f}",
                "cems_stack_value": f"{cems_q:.4f}",
                "cems_unit": meta["cems_unit"],
                "stack_gas_flow_nm3": f"{flow_q:.1f}",
                "wind_speed_ms": f"{w_q:.4f}",
                "wind_dir_deg": f"{(float(sd['wdir'][idx_src]) + float(rng.normal(0.0, 4.0))) % 360.0:.2f}",
                "corridor_sox_ugm3": f"{Y_q:.4f}",
                "air_temperature_c": f"{float(sd['temp'][idx_src]) + float(rng.normal(0.0, 0.3)):.3f}",
                "baro_hpa": f"{float(sd['baro'][idx_src]) + float(rng.normal(0.0, 0.4)):.3f}",
                "precip_mm": f"{p_q:.3f}",
                "qa_status": qa_flag,
                "_sort_jst": ts_jst.strftime("%Y-%m-%d %H:%M:%S"),
            })

    # Sort chronologically FIRST, then assign sequential in-order record_id across valid + QA rows
    rows_out.sort(key=lambda r: (r["_sort_jst"], r["complex_code"], r["qa_status"]))
    for seq_i, r in enumerate(rows_out, 1):
        r["record_id"] = f"STK-{seq_i:06d}"
        del r["_sort_jst"]

    fieldnames = list(rows_out[0].keys())
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows_out)

    ET.indent(xml_root, space="  ")
    ET.ElementTree(xml_root).write(xml_path, encoding="utf-8", xml_declaration=True)
    return len(rows_out)


def _write_port_csv(basin, csv_path):
    """File 3: port_vessel_berth_emissions_2021_2026.csv using the organic repeat-calling regional vessel fleet."""
    rng = np.random.default_rng(core.PRIMARY_SEED + 202)
    fleet = basin["fleet"]
    imos = fleet["imos"]
    operators = fleet["operators"]
    v_cert = fleet["v_cert"]
    yr_bounds = np.array([0, 365, 730, 1095, 1461, 1826, 2191])

    rows_out = []
    for pcfg in core.PORTS:
        code = pcfg["code"]
        meta = PORT_META[code]
        pd = basin["port"][code]
        n = len(pd["days"])
        v_idxs = pd["vessel_idx"]

        by_day = {}
        for i, d in enumerate(pd["days"]):
            by_day.setdefault(int(d), []).append(i)

        ts_list = [None] * n
        for d_int, idxs in by_day.items():
            cal_d = BASE_DATE + dt.timedelta(days=d_int)
            k = len(idxs)
            step_min = 1380.0 / max(k, 1)
            for pos, i in enumerate(idxs):
                base_m = int(15 + pos * step_min + rng.uniform(0, max(1.0, step_min * 0.6)))
                base_m = min(base_m, 1412)
                hh, mm = divmod(base_m, 60)
                ss = int(rng.integers(0, 60))
                ts_list[i] = dt.datetime(cal_d.year, cal_d.month, cal_d.day, hh, mm, ss)

        for i in range(n):
            v_i = int(v_idxs[i])
            berth_no = int(rng.integers(1, 13))
            rows_out.append({
                "call_id": "",
                "port_code": code,
                "monitor_id": meta["monitor_id"],
                "berth_id": f"{meta['berth_prefix']}-B{berth_no:02d}",
                "vessel_imo": imos[v_i],
                "carrier_operator": operators[v_i],
                "arrival_timestamp_jst": ts_list[i].strftime("%Y-%m-%d %H:%M:%S"),
                "berth_thermal_index": f"{float(pd['V'][i]):.4f}",
                "aux_boiler_mwh": f"{float(pd['A'][i]):.4f}",
                "harbor_sox_ugm3": f"{float(pd['Y'][i]):.4f}",
                "wind_speed_ms": f"{float(pd['wind'][i]):.3f}",
                "air_temperature_c": f"{float(pd['temp'][i]):.2f}",
                "tidal_range_m": f"{float(pd['tide'][i]):.3f}",
                "call_status": "COMPLETED",
            })

        # Add 215 realistic MAINTENANCE_HOLD QA rows per port (645 total) using real fleet vessels
        n_qa = 215
        qa_idxs = rng.choice(n, size=n_qa, replace=False)
        for idx_src in qa_idxs:
            ts = ts_list[idx_src] + dt.timedelta(minutes=int(rng.integers(4, 23)))
            if ts.date() > dt.date(2026, 12, 31):
                ts = dt.datetime(2026, 12, 31, 21, 40, int(rng.integers(0, 50)))
            berth_no = int(rng.integers(1, 13))
            v_q = int(v_idxs[idx_src])
            day_q = (ts.date() - BASE_DATE).days
            yr_q = int(np.searchsorted(yr_bounds[1:], day_q, side="right"))
            v_val_q = float(v_cert[v_q, min(yr_q, 5)])
            w_q = float(core._soft_floor(float(pd["wind"][idx_src]) + float(rng.normal(0.0, 0.2)), 1.30, 0.35))
            t_q = float(core._soft_floor(float(pd["tide"][idx_src]) + float(rng.normal(0.0, 0.05)), 0.38, 0.12))
            rows_out.append({
                "call_id": "",
                "port_code": code,
                "monitor_id": meta["monitor_id"],
                "berth_id": f"{meta['berth_prefix']}-B{berth_no:02d}",
                "vessel_imo": imos[v_q],
                "carrier_operator": operators[v_q],
                "arrival_timestamp_jst": ts.strftime("%Y-%m-%d %H:%M:%S"),
                "berth_thermal_index": f"{v_val_q:.4f}",
                "aux_boiler_mwh": f"{max(0.8, float(pd['A'][idx_src]) * float(rng.uniform(0.06, 0.24))):.4f}",
                "harbor_sox_ugm3": f"{float(core._soft_floor(float(pd['Y'][idx_src]) + float(rng.normal(0.0, 2.8)), 2.5, 1.0)):.4f}",
                "wind_speed_ms": f"{w_q:.3f}",
                "air_temperature_c": f"{float(pd['temp'][idx_src]) + float(rng.normal(0.0, 0.3)):.2f}",
                "tidal_range_m": f"{t_q:.3f}",
                "call_status": "MAINTENANCE_HOLD",
            })

    # Sort chronologically FIRST, then assign sequential in-order call_id across completed + hold rows
    rows_out.sort(key=lambda r: (r["arrival_timestamp_jst"], r["port_code"], r["vessel_imo"], r["call_status"]))
    for seq_i, r in enumerate(rows_out, 1):
        r["call_id"] = f"PRT-{seq_i:06d}"

    fieldnames = list(rows_out[0].keys())
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows_out)
    return len(rows_out)


def _quarter_date_range(q):
    starts = {1: dt.date(2026, 1, 1), 2: dt.date(2026, 4, 1), 3: dt.date(2026, 7, 1), 4: dt.date(2026, 10, 1)}
    ends = {1: dt.date(2026, 3, 31), 2: dt.date(2026, 6, 30), 3: dt.date(2026, 9, 30), 4: dt.date(2026, 12, 31)}
    return starts[q], ends[q]


def _pick_uniform_precision_waste_closing(rem_t, rng):
    """Find (vol_m3 [2 dp], conc_kg_m3 [4 dp]) matching rem_t within ~1e-6 t using uniform precision."""
    if rem_t <= 1e-6:
        return 12.00, 0.0001
    # Target realistic slurry concentration ~2.0 to 12.0 kg/m3 and tanker volume ~14.5 to 31.5 m3
    vol_pref = float(np.clip(rem_t * 1000.0 / float(rng.uniform(3.2, 7.8)), 10.00, 34.00))
    vol_m3 = round(vol_pref, 2)
    conc = round(rem_t * 1000.0 / vol_m3, 4)
    return vol_m3, max(0.0001, conc)


def _pick_uniform_precision_reagent_closing(rem_t, lo_pct, hi_pct, rng):
    """Find (wet_mass_t [3 dp], sulfur_wt_pct [4 dp]) inside chemical grade window [lo_pct, hi_pct] matching rem_t."""
    mid_pct = float(rng.uniform(lo_pct + 0.15, hi_pct - 0.15))
    wet_t = round(rem_t * 100.0 / mid_pct, 3)
    if wet_t < 0.050:
        wet_t = 0.050
    wt_pct = round(rem_t * 100.0 / wet_t, 4)
    # If tiny remainder fell outside grade window at min wet_t, clamp to valid chemical stoichiometry
    if wt_pct < lo_pct or wt_pct > hi_pct:
        wt_pct = round(mid_pct, 4)
        wet_t = max(0.020, round(rem_t * 100.0 / wt_pct, 3))
        wt_pct = round(rem_t * 100.0 / wet_t, 4)
    return wet_t, wt_pct


def _write_brine_ledgers_and_xlsx(basin, tsv_path, ndjson_path, xlsx_path):
    """Files 5, 6, 7: industrial_waste_manifests_2026.tsv, secondary_reagent_supply_ledger_2026.ndjson,
    and recovery_hub_tank_and_outfall_balances_2026.xlsx."""
    rng = np.random.default_rng(core.PRIMARY_SEED + 303)
    bd = basin["brine"]
    nodes = bd["nodes"]
    W = bd["W_waste"]
    R = bd["R_reagent"]
    wind_2026 = basin["daily_met"]["wind_daily"][1826:]  # 365 days of 2026 synoptic wind

    # Build day-of-quarter dispatch probabilities linked to shared synoptic coastal wind
    # (gale days > 8.0 m/s suppress coastal marine/barge dispatches cleanly)
    q_day_probs = {}
    for q_num in (1, 2, 3, 4):
        d0, d1 = _quarter_date_range(q_num)
        off0 = (d0 - dt.date(2026, 1, 1)).days
        span = (d1 - d0).days + 1
        w_slice = wind_2026[off0:off0 + span]
        wt_days = np.where(w_slice > 8.0, 0.42, np.where(w_slice < 4.5, 1.18, 1.00))
        q_day_probs[q_num] = wt_days / wt_days.sum()

    # Shared coastal marine parcel carriers (same codes as port_vessel_berth_emissions_2021_2026.csv!)
    # plus regional inland road chemical tanker carriers
    marine_carriers = list(core.SHARED_MARINE_OPERATORS)  # ISE-BULK-LINE, CHITA-LIQ-TRANS, MIKAWA-ENV-HAUL
    road_carriers = ["TOKAI-CHEM-TRK", "NAGOYA-HAZ-LOG"]
    all_carriers = marine_carriers + road_carriers

    # 1. Waste manifests TSV (~16,500 valid rows + 180 VOID_MANIFEST rows), exact sum == W_waste
    waste_rows = []
    q_waste_totals = [0.0, 0.0, 0.0, 0.0]

    for i in range(len(nodes)):
        for j in range(len(nodes)):
            total_t = float(W[i, j])
            if total_t <= 1e-12:
                continue
            # Organic edge-varying seasonal quarterly profile (distinct per origin-destination pair!)
            if nodes[i].startswith("NCS"):
                alpha_q = np.array([4.8, 5.9, 6.2, 5.1])
            elif nodes[i].startswith("CSF"):
                alpha_q = np.array([5.5, 6.4, 5.2, 4.9])
            elif nodes[i].startswith("SMT"):
                alpha_q = np.array([4.4, 5.6, 6.8, 5.4])
            elif nodes[i].startswith("EXT"):
                alpha_q = np.array([5.8, 5.4, 5.1, 6.1])
            else:
                alpha_q = np.array([5.1, 5.7, 5.9, 5.3])
            q_edge = rng.dirichlet(alpha_q)
            n_edge = max(16, int(round(total_t * 14.5)))

            # Marine corridor routes (SMT marine tank wash & hub-to-hub bay transfers) favor shared marine carriers
            is_marine_edge = nodes[i].startswith("SMT") or (nodes[i].startswith("HUB") and nodes[j].startswith("HUB"))
            c_probs = np.array([0.28, 0.27, 0.27, 0.09, 0.09]) if is_marine_edge else np.array([0.16, 0.16, 0.14, 0.28, 0.26])

            edge_acc = 0.0
            for q_idx in range(4):
                q_num = q_idx + 1
                q_target = (total_t - edge_acc) if q_idx == 3 else (total_t * float(q_edge[q_idx]))
                k_q = max(4, int(round(n_edge * float(q_edge[q_idx]))))
                d0, d1 = _quarter_date_range(q_num)
                span_days = (d1 - d0).days + 1
                raw_w = rng.gamma(4.0, 1.0, k_q)
                raw_w /= raw_w.sum()
                masses = raw_w * q_target
                acc = 0.0
                for s_k in range(k_q):
                    if s_k < k_q - 1:
                        m_t = float(masses[s_k])
                        vol_m3 = round(float(rng.uniform(14.5, 31.5)), 2)
                        conc = round(m_t * 1000.0 / vol_m3, 4)
                        realized = vol_m3 * conc / 1000.0
                        acc += realized
                    else:
                        rem = q_target - acc
                        vol_m3, conc = _pick_uniform_precision_waste_closing(rem, rng)
                        realized = vol_m3 * conc / 1000.0
                        acc += realized
                    day_off = int(rng.choice(span_days, p=q_day_probs[q_num]))
                    ship_d = d0 + dt.timedelta(days=day_off)
                    waste_rows.append({
                        "manifest_id": "",
                        "dispatch_date_jst": ship_d.isoformat(),
                        "quarter": f"2026-Q{q_num}",
                        "origin_node": nodes[i],
                        "destination_node": nodes[j],
                        "carrier_code": str(rng.choice(all_carriers, p=c_probs)),
                        "slurry_volume_m3": f"{vol_m3:.2f}",
                        "sulfur_conc_kg_m3": f"{conc:.4f}",
                        "manifest_status": "COMPLETED",
                    })
                q_waste_totals[q_idx] += acc
                edge_acc += acc

    # Add 180 VOID_MANIFEST revisions across active waste routes
    active_w_edges = [(i, j) for i in range(len(nodes)) for j in range(len(nodes)) if W[i, j] > 0.5]
    for _ in range(180):
        i, j = active_w_edges[int(rng.integers(0, len(active_w_edges)))]
        q_num = int(rng.integers(1, 5))
        d0, d1 = _quarter_date_range(q_num)
        span_days = (d1 - d0).days + 1
        ship_d = d0 + dt.timedelta(days=int(rng.choice(span_days, p=q_day_probs[q_num])))
        vol_m3 = round(float(rng.uniform(15.0, 30.0)), 2)
        conc = round(float(rng.uniform(2.5, 9.5)), 4)
        waste_rows.append({
            "manifest_id": "",
            "dispatch_date_jst": ship_d.isoformat(),
            "quarter": f"2026-Q{q_num}",
            "origin_node": nodes[i],
            "destination_node": nodes[j],
            "carrier_code": str(rng.choice(all_carriers)),
            "slurry_volume_m3": f"{vol_m3:.2f}",
            "sulfur_conc_kg_m3": f"{conc:.4f}",
            "manifest_status": "VOID_MANIFEST",
        })

    # Sort chronologically FIRST, then assign sequential in-order manifest_id across completed + void rows
    waste_rows.sort(key=lambda r: (r["dispatch_date_jst"], r["origin_node"], r["destination_node"], r["carrier_code"], r["manifest_status"]))
    for seq_i, r in enumerate(waste_rows, 1):
        r["manifest_id"] = f"JW-2026-{seq_i:06d}"

    with open(tsv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(waste_rows[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(waste_rows)

    # 2. Commercial Secondary-Reagent Supply Ledger NDJSON (~3,700 deliveries), exact sum == R_reagent
    # Chemically authentic sulfur wt% bands for each commercial regenerated reagent grade:
    #   REGEN-SULFURIC-62  (62% H2SO4 -> 20.27% S): [19.40, 21.10]
    #   REGEN-BISULFITE-40 (40% NaHSO3 -> 12.32% S): [11.75, 12.95]
    #   REGEN-NAHS-35      (35% NaHS -> 20.02% S): [19.15, 20.85]
    grade_specs = [
        ("REGEN-SULFURIC-62", 19.40, 21.10),
        ("REGEN-BISULFITE-40", 11.75, 12.95),
        ("REGEN-NAHS-35", 19.15, 20.85),
    ]
    reagent_rows = []
    q_reagent_totals = [0.0, 0.0, 0.0, 0.0]

    for i in range(len(nodes)):
        for j in range(len(nodes)):
            total_t = float(R[i, j])
            if total_t <= 1e-12:
                continue
            # Organic edge-varying quarterly seasonal curve
            q_edge = rng.dirichlet(np.array([5.0, 5.8, 6.0, 5.2]))
            n_edge = max(12, int(round(total_t * 9.8)))
            edge_acc = 0.0
            for q_idx in range(4):
                q_num = q_idx + 1
                q_target = (total_t - edge_acc) if q_idx == 3 else (total_t * float(q_edge[q_idx]))
                k_q = max(3, int(round(n_edge * float(q_edge[q_idx]))))
                d0, d1 = _quarter_date_range(q_num)
                span_days = (d1 - d0).days + 1
                raw_w = rng.gamma(4.5, 1.0, k_q)
                raw_w /= raw_w.sum()
                masses = raw_w * q_target
                acc = 0.0
                for s_k in range(k_q):
                    g_name, lo_pct, hi_pct = grade_specs[(i + j + s_k) % len(grade_specs)]
                    if s_k < k_q - 1:
                        m_t = float(masses[s_k])
                        wt_pct = round(float(rng.uniform(lo_pct, hi_pct)), 4)
                        wet_t = max(0.050, round(m_t * 100.0 / wt_pct, 3))
                        realized = wet_t * wt_pct / 100.0
                        acc += realized
                    else:
                        rem = q_target - acc
                        wet_t, wt_pct = _pick_uniform_precision_reagent_closing(rem, lo_pct, hi_pct, rng)
                        realized = wet_t * wt_pct / 100.0
                        acc += realized
                    day_off = int(rng.choice(span_days, p=q_day_probs[q_num]))
                    deliv_d = d0 + dt.timedelta(days=day_off)
                    unit_price = int(rng.integers(24500, 31800))
                    reagent_rows.append({
                        "delivery_id": "",
                        "delivery_date_jst": deliv_d.isoformat(),
                        "quarter": f"2026-Q{q_num}",
                        "supplier_hub_code": nodes[i],
                        "buyer_facility_code": nodes[j],
                        "carrier_code": str(rng.choice(all_carriers, p=[0.22, 0.22, 0.18, 0.20, 0.18])),
                        "reagent_grade": g_name,
                        "wet_mass_t": round(wet_t, 3),
                        "sulfur_wt_pct": round(wt_pct, 4),
                        "invoice_jpy": int(round(wet_t * unit_price)),
                        "delivery_status": "ACCEPTED",
                    })
                q_reagent_totals[q_idx] += acc
                edge_acc += acc

    # Sort chronologically FIRST, then assign sequential delivery_id
    reagent_rows.sort(key=lambda r: (r["delivery_date_jst"], r["supplier_hub_code"], r["buyer_facility_code"], r["reagent_grade"]))
    for seq_i, r in enumerate(reagent_rows, 1):
        r["delivery_id"] = f"SRG-2026-{seq_i:05d}"

    with open(ndjson_path, "w", encoding="utf-8") as f:
        for rec in reagent_rows:
            f.write(json.dumps(rec, separators=(",", ":")) + "\n")

    # 3. recovery_hub_tank_and_outfall_balances_2026.xlsx
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "Node_Tank_Balances"
    hdr_fill = PatternFill("solid", fgColor="1F3864")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10)
    bold_font = Font(name="Calibri", size=10, bold=True)
    thin = Side(style="thin", color="D9D9D9")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    headers1 = [
        "node_code", "node_name", "node_category", "cluster_code",
        "opening_tank_stock_t_s", "closing_tank_stock_t_s",
        "permanent_neutralization_or_product_t_s", "direct_bay_outfall_t_s",
    ]
    ws1.append(headers1)
    for col_i in range(1, len(headers1) + 1):
        c = ws1.cell(1, col_i)
        c.fill = hdr_fill
        c.font = hdr_font
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = border

    for idx_n, ncode in enumerate(nodes):
        nname, ncat, ncl, _, _, _ = NODE_META[ncode]
        ws1.append([
            ncode, nname, ncat, ncl,
            round(float(bd["S_open"][idx_n]), 6),
            round(float(bd["S_close"][idx_n]), 6),
            round(float(bd["q_abs"][idx_n]), 6),
            round(float(bd["o_bay"][idx_n]), 6),
        ])
        r_i = idx_n + 2
        for col_i in range(1, 9):
            cell = ws1.cell(r_i, col_i)
            cell.font = body_font
            cell.border = border
            if col_i >= 5:
                cell.number_format = "#,##0.0000"
                cell.alignment = Alignment(horizontal="right")

    ws1.freeze_panes = "A2"
    widths1 = [13, 40, 20, 14, 24, 24, 36, 24]
    for ci, w_val in enumerate(widths1, 1):
        ws1.column_dimensions[get_column_letter(ci)].width = w_val

    ws2 = wb.create_sheet("Quarterly_Transfer_Summary")
    headers2 = [
        "quarter", "completed_waste_manifests_t_s", "commercial_secondary_reagent_t_s",
        "permanent_retention_t_s", "direct_coastal_outfall_t_s",
    ]
    ws2.append(headers2)
    for col_i in range(1, len(headers2) + 1):
        c = ws2.cell(1, col_i)
        c.fill = hdr_fill
        c.font = hdr_font
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = border

    # Distinct organic quarterly curves for retention and coastal outfall (summing strictly to annual totals)
    q_ret_sh = rng.dirichlet(np.array([5.4, 6.2, 5.8, 5.1]))
    q_out_sh = rng.dirichlet(np.array([4.9, 5.6, 6.5, 5.5]))
    q_tot_abs = float(bd["q_abs"].sum())
    q_tot_bay = float(bd["o_bay"].sum())
    q_ret_vals = [round(q_tot_abs * float(q_ret_sh[k]), 4) for k in range(3)]
    q_ret_vals.append(round(q_tot_abs - sum(q_ret_vals), 4))
    q_out_vals = [round(q_tot_bay * float(q_out_sh[k]), 4) for k in range(3)]
    q_out_vals.append(round(q_tot_bay - sum(q_out_vals), 4))
    q_w_disp = [round(q_waste_totals[k], 4) for k in range(4)]
    q_r_disp = [round(q_reagent_totals[k], 4) for k in range(4)]

    for q_idx in range(4):
        ws2.append([
            f"2026-Q{q_idx + 1}",
            q_w_disp[q_idx],
            q_r_disp[q_idx],
            q_ret_vals[q_idx],
            q_out_vals[q_idx],
        ])
        for col_i in range(1, 6):
            cell = ws2.cell(q_idx + 2, col_i)
            cell.font = body_font
            cell.border = border
            if col_i >= 2:
                cell.number_format = "#,##0.0000"
                cell.alignment = Alignment(horizontal="right")

    # Plain numeric totals on row 6 (no uncached formula blanks when opened with data_only=True)
    ws2.append([
        "2026 Total",
        round(sum(q_w_disp), 4),
        round(sum(q_r_disp), 4),
        round(sum(q_ret_vals), 4),
        round(sum(q_out_vals), 4),
    ])
    for col_i in range(1, 6):
        cell = ws2.cell(6, col_i)
        cell.font = bold_font
        cell.border = border
        if col_i >= 2:
            cell.number_format = "#,##0.0000"
            cell.alignment = Alignment(horizontal="right")

    ws2.freeze_panes = "A2"
    for ci, w_val in enumerate([14, 30, 32, 26, 26], 1):
        ws2.column_dimensions[get_column_letter(ci)].width = w_val

    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path,
        creator="Yumi Morimoto",
        last_by="Yumi Morimoto",
        created="2026-12-28T01:35:00Z",
        modified="2026-12-30T05:12:00Z",
        title="CY2026 Regional Brine Recovery Node Tank and Outfall Balances",
        excel=True,
        company=ORG_NAME,
    )
    return len(waste_rows), len(reagent_rows)


def _write_registry_html(html_path):
    """File 8: basin_facility_and_monitor_registry.html (Facility register + QA & mass conversion standards + marine carrier directory)."""
    stk_rows = []
    for cfg in core.COMPLEXES:
        m = COMPLEX_META[cfg["code"]]
        stk_rows.append(
            f"<tr><td>{cfg['code']}</td><td>{cfg['name']}</td><td>{cfg['prefecture']}</td>"
            f"<td>{m['zone']}</td><td>{m['discharge_port']}</td><td>{m['station_id']}</td>"
            f"<td>{cfg['station_bearing_deg']:.1f}</td><td>{cfg['k_deposition']:.2f}</td>"
            f"<td>{m['clock_zone']}</td><td>{m['cems_unit']}</td>"
            f"<td>Single sealed closed-duct CEMS manifold (zero furnace bypass)</td></tr>"
        )
    prt_rows = []
    for pcfg in core.PORTS:
        m = PORT_META[pcfg["code"]]
        prt_rows.append(
            f"<tr><td>{pcfg['code']}</td><td>{pcfg['name']}</td><td>{pcfg['prefecture']}</td>"
            f"<td>{m['zone']}</td><td>{m['monitor_id']}</td><td>{pcfg['k_port']:.6f}</td>"
            f"<td>IMPA-2023-SP (eff. 2023-01-01)</td></tr>"
        )
    brn_rows = []
    for ncode, (nname, ncat, ncl, pref, zn, act) in NODE_META.items():
        brn_rows.append(
            f"<tr><td>{ncode}</td><td>{nname}</td><td>{ncat}</td><td>{ncl}</td>"
            f"<td>{pref}</td><td>{zn}</td><td>{act}</td></tr>"
        )

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>IMCABIB Regulated Facility and Compliance Monitor Register (2026)</title>
<style>
  body {{ font-family: Arial, Helvetica, sans-serif; color: #1b2430; margin: 28px; line-height: 1.45; }}
  h1 {{ font-size: 19px; border-bottom: 2px solid #1f3864; padding-bottom: 6px; }}
  h2 {{ font-size: 14px; color: #1f3864; margin-top: 22px; }}
  p.meta {{ font-size: 12px; color: #526072; }}
  table {{ border-collapse: collapse; width: 100%; font-size: 12px; margin-top: 8px; }}
  th, td {{ border: 1px solid #cbd5e1; padding: 6px 8px; text-align: left; }}
  th {{ background: #edf2f7; font-weight: bold; }}
</style>
</head>
<body>
<h1>Ise-Mikawa Coastal Airshed and Bay Integrity Bureau: Facility and Monitor Register</h1>
<p class="meta">Registry Edition: FY2026 Final (as of 2026-12-31) | Custodian: Environmental Telemetry Registry Office, Nagoya</p>

<h2>Table 1. Regulated Thermal Industrial Complexes and Compliance Corridor Monitors</h2>
<table>
<thead>
<tr>
  <th>Complex ID</th><th>Complex Name</th><th>Jurisdiction</th><th>Industrial Zone</th><th>Receiving Port</th>
  <th>Corridor Monitor</th><th>Corridor Bearing (deg)</th><th>Deposition Factor (k_dep)</th>
  <th>Clock Setting</th><th>Stack Analyzer Unit</th><th>Exhaust Duct Certification</th>
</tr>
</thead>
<tbody>
{"".join(stk_rows)}
</tbody>
</table>

<h2>Table 2. Regulated Commercial Maritime Port Basins and Harbor Monitors</h2>
<table>
<thead>
<tr>
  <th>Port ID</th><th>Port Basin</th><th>Jurisdiction</th><th>Industrial Zone</th><th>Harbor Monitor</th>
  <th>Airshed Conversion Factor (k_port)</th><th>Shore-Power Tariff Circular</th>
</tr>
</thead>
<tbody>
{"".join(prt_rows)}
</tbody>
</table>

<h2>Table 3. Regional Brine Transfer and Secondary-Reagent Network Nodes (23 Nodes)</h2>
<table>
<thead>
<tr>
  <th>Facility ID</th><th>Facility Name</th><th>Classification</th><th>Cluster Group</th>
  <th>Jurisdiction</th><th>Industrial Zone</th><th>Licensed Industrial Activity</th>
</tr>
</thead>
<tbody>
{"".join(brn_rows)}
</tbody>
</table>

<h2>Table 4. Telemetry Quality-Assurance Codes, Clock Alignment, and Mass Conversion Standards</h2>
<table>
<thead>
<tr>
  <th>Monitoring Stream</th><th>Excluded Non-Operational Statuses</th><th>Timestamp Alignment &amp; Physical Mass Conversion Rule</th>
</tr>
</thead>
<tbody>
<tr>
  <td>Thermal Complex Stack &amp; Corridor Telemetry</td>
  <td>CAL_ZERO, SPAN_CHECK</td>
  <td>Align logged timestamps to JST (UTC+9) per Table 1 Clock Setting (CHT-RF2 logs in UTC). Where analyzer readings are reported in mg/Nm3, mass discharge per block equals concentration multiplied by recorded dry flue-gas flow (Nm3/block) divided by 1,000,000 (kg S-eq/block).</td>
</tr>
<tr>
  <td>Commercial Maritime Port Berth Telemetry</td>
  <td>MAINTENANCE_HOLD</td>
  <td>All berth logs are recorded in JST; retain COMPLETED vessel calls only.</td>
</tr>
<tr>
  <td>Spent-Liquor Transfer Manifests</td>
  <td>VOID_MANIFEST</td>
  <td>Retain COMPLETED manifests only; transferred sulfur tonnage (t S-eq) equals slurry volume (m3) multiplied by sulfur concentration (kg/m3) divided by 1,000.</td>
</tr>
<tr>
  <td>Commercial Secondary-Reagent Supply Ledger</td>
  <td>None (all records ACCEPTED)</td>
  <td>Delivered sulfur tonnage (t S-eq) equals delivered wet mass (t) multiplied by sulfur weight percentage divided by 100.</td>
</tr>
</tbody>
</table>

<h2>Table 5. Licensed Tokai Regional Chemical &amp; Coastal Marine Carriers</h2>
<table>
<thead>
<tr>
  <th>Operator Code</th><th>Service Mode</th><th>Authorized Operational Scope</th>
</tr>
</thead>
<tbody>
<tr><td>ISE-BULK-LINE</td><td>Coastal Parcel Tanker</td><td>Dual-licensed for commercial port berth calls (NGY-WP, YOK-CB, MKW-BW) and coastal liquid brine / regenerated reagent transfers</td></tr>
<tr><td>CHITA-LIQ-TRANS</td><td>Coastal Parcel Tanker</td><td>Dual-licensed for commercial port berth calls and Chita-Yokkaichi-Mikawa spent-liquor / commercial reagent marine transfers</td></tr>
<tr><td>MIKAWA-ENV-HAUL</td><td>Coastal Barge &amp; Tanker</td><td>Dual-licensed for Mikawa-Kinuura port calls and marine tank-washings / polishing-hub brine transfers</td></tr>
<tr><td>TOKAI-CHEM-TRK</td><td>Inland Road Tanker</td><td>Prefectural hazardous-liquid road carriage across Aichi, Mie, and Gifu industrial nodes</td></tr>
<tr><td>NAGOYA-HAZ-LOG</td><td>Inland Road Tanker</td><td>Licensed industrial spent-acid and commercial secondary-reagent road tanker logistics</td></tr>
</tbody>
</table>
</body>
</html>
"""
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(doc)


def _write_rebate_bulletin_txt(txt_path):
    """File 9: port_rebate_schedule_bulletin_2023.txt."""
    body = """ISE-MIKAWA PORT AUTHORITY TARIFF BOARD
TARIFF CIRCULAR IMPA-2023-SP
Date of Issue: 2022-11-18
Effective Date: 2023-01-01 00:00:00 JST
Applies To: Nagoya West Pier (NGY-WP), Yokkaichi Container Basin (YOK-CB), Mikawa Bulk Wharf (MKW-BW)

SUBJECT: CONTINUOUS PROGRESSIVE SHORE-POWER BERTH TARIFF REBATE SCHEDULE

1. Background
To encourage commercial vessels calling at Ise-Mikawa Bay ports to shift hoteling and cargo-handling
auxiliary loads onto shore-side electrical hookups, the Port Authority Tariff Board adopts a continuous
progressive shore-power tariff rebate effective 1 January 2023. During Calendar Years 2021 and 2022,
shore-power access remained priced at the flat standard dockside electricity rate across all vessel calls
with no tiered rebate schedule.

2. Progressive Rebate Formula
Beginning 1 January 2023, every completed commercial vessel call is billed according to its pre-arrival
certified berth thermal index (composite vessel thermal demand rating):
  - berth thermal index <= 80.0: rebate rate = 0 JPY per MWh (standard dockside electricity tariff)
  - berth thermal index > 80.0: rebate rate increases continuously at 185 JPY per MWh for each index point
    above 80.0 (capped at berth thermal index = 140.0, equivalent to 11,100 JPY per MWh maximum rebate).

3. Continuity and Administration
There is no lump-sum bonus or discrete surcharge at berth thermal index = 80.0; the tariff schedule is
continuous at the 80.0 threshold. Vessel thermal index ratings are certified annually by the vessel
classification society prior to port entry and are not modified by berth operators at arrival.

Signed: Maritime Tariff Administration Desk, Ise-Mikawa Port Authority
"""
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(body)


def _write_synoptic_weather_csv(basin, csv_path):
    """File 10: coastal_meteorology_synoptic_2021_2026.csv coupled directly to basin shared synoptic daily meteorology."""
    met = basin["daily_met"]
    temp_d = met["temp_daily"]
    baro_d = met["baro_daily"]
    wind_d = met["wind_daily"]
    rng = np.random.default_rng(core.PRIMARY_SEED + 404)
    rows = []
    for d_i in range(len(temp_d)):
        cal_d = BASE_DATE + dt.timedelta(days=d_i)
        doy = d_i % 365.25
        wind = float(core._soft_cap(core._soft_floor(float(wind_d[d_i]) + rng.normal(0.0, 0.14), 1.32, 0.35), 16.0, 0.8))
        hum = float(core._soft_cap(core._soft_floor(67.0 + 13.0 * np.sin(2.0 * np.pi * (doy - 105.0) / 365.25) + rng.normal(0.0, 6.2), 30.0, 3.0), 97.0, 2.5))
        rows.append({
            "date_jst": cal_d.isoformat(),
            "station_id": "JMA-CHUBU-SYN",
            "daily_air_temperature_c": f"{float(temp_d[d_i]):.2f}",
            "mean_baro_hpa": f"{float(baro_d[d_i]):.2f}",
            "prevailing_wind_ms": f"{wind:.2f}",
            "coastal_humidity_pct": f"{hum:.1f}",
        })
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def _write_distractors(fish_xlsx_path, ferry_txt_path):
    """Files 11 & 12: unlabelled non-industrial distractors (XLSX + TXT)."""
    rng = np.random.default_rng(core.PRIMARY_SEED + 505)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Monthly_Catch_Landings"
    hdr_fill = PatternFill("solid", fgColor="2F5597")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10)
    thin = Side(style="thin", color="D9D9D9")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    headers = ["month", "fishing_port", "prefecture", "bivalve_t", "anchovy_t", "prawn_t", "seaweed_t", "auction_value_jpy_m"]
    ws.append(headers)
    for ci in range(1, len(headers) + 1):
        c = ws.cell(1, ci)
        c.fill = hdr_fill
        c.font = hdr_font
        c.alignment = Alignment(horizontal="center")
        c.border = border

    ports = [("Toba", "Mie"), ("Matsusaka", "Mie"), ("Minamichita", "Aichi"), ("Gamagori", "Aichi")]
    row_i = 2
    for yr in (2025, 2026):
        for mo in range(1, 13):
            seas = 1.0 + 0.28 * math.sin(2.0 * math.pi * (mo - 3) / 12.0)
            for pname, pref in ports:
                biv = round(float(rng.uniform(42.0, 78.0) * seas), 1)
                anc = round(float(rng.uniform(85.0, 165.0) * (1.2 - 0.2 * seas)), 1)
                prw = round(float(rng.uniform(11.0, 26.0) * seas), 1)
                swd = round(float(rng.uniform(25.0, 62.0) if mo in (1, 2, 3, 11, 12) else rng.uniform(3.0, 12.0)), 1)
                val = round(biv * 0.62 + anc * 0.24 + prw * 2.15 + swd * 0.48, 1)
                ws.append([f"{yr}-{mo:02d}", pname, pref, biv, anc, prw, swd, val])
                for ci in range(1, 9):
                    cell = ws.cell(row_i, ci)
                    cell.font = body_font
                    cell.border = border
                    if ci >= 4:
                        cell.number_format = "#,##0.0"
                        cell.alignment = Alignment(horizontal="right")
                row_i += 1
    ws.freeze_panes = "A2"
    for ci, w_val in enumerate([11, 15, 11, 12, 12, 12, 12, 20], 1):
        ws.column_dimensions[get_column_letter(ci)].width = w_val
    wb.save(fish_xlsx_path)
    postprocess.normalize_ooxml(
        fish_xlsx_path,
        creator="Keiko Sakamoto",
        last_by="Keiko Sakamoto",
        created="2026-12-26T02:10:00Z",
        modified="2026-12-29T04:18:00Z",
        title="Ise Bay Coastal Fishery Catch Landings 2025-2026",
        excel=True,
        company=FISHERY_ORG,
    )

    ferry_text = """AICHI-MIE COASTAL PASSENGER FERRY OPERATIONS CONSORTIUM
CY2026 ANNUAL SERVICE TIMETABLE AND OPERATIONS SUMMARY
Published: 2026-12-28 | Coverage Period: 2026-01-01 through 2026-12-31

Route 1: Toba Pier (Mie) <-> Irago Cape (Aichi)  [Isewan Ferry, 55 min crossing]
  Daily Departures from Toba:  08:10, 09:30, 10:50, 12:10, 13:30, 14:50, 16:10, 17:30 JST
  Daily Departures from Irago: 08:10, 09:30, 10:50, 12:10, 13:30, 14:50, 16:10, 17:30 JST
  Adult One-Way Fare: 1,800 JPY | Standard Passenger Vehicle (<5m): 6,900 JPY
  CY2026 Realized Crossings: 5,788 completed of 5,840 scheduled sailings (99.1% completion; 52 weather cancellations)

Route 2: Chubu Centrair Airport Pier (Aichi) <-> Tsu Nagisamachi (Mie)  [High-Speed Craft, 45 min]
  Daily Departures from Tsu:      06:00, 07:00, 08:00, 10:00, 12:00, 14:00, 16:00, 18:00, 20:00, 22:00 JST
  Daily Departures from Centrair: 07:00, 08:00, 09:00, 11:00, 13:00, 15:00, 17:00, 19:00, 21:00, 23:00 JST
  Adult One-Way Fare: 2,980 JPY | Commuter Monthly Pass: 54,600 JPY
  CY2026 Total Ridership: 318,420 passengers

Note: Schedules and ridership summaries are published for prefectural public transit coordination and marine safety records.
Contact: Coastal Passenger Transport Desk, Nagoya / Tsu.
"""
    with open(ferry_txt_path, "w", encoding="utf-8") as f:
        f.write(ferry_text)


# ---------------------------------------------------------------------------
# 2. Read Back Cut Pack and Compute Official Cut-Pack Metrics & Variants
# ---------------------------------------------------------------------------

def _parse_registry_html(html_path):
    txt = open(html_path, encoding="utf-8").read()
    import re
    tbls = re.findall(r"<tbody>(.*?)</tbody>", txt, re.S)
    stk_reg, prt_reg, node_reg = {}, {}, {}
    for tr in re.findall(r"<tr>(.*?)</tr>", tbls[0], re.S):
        tds = [re.sub(r"<[^>]+>", "", td).strip() for td in re.findall(r"<td>(.*?)</td>", tr, re.S)]
        stk_reg[tds[0]] = {
            "name": tds[1], "prefecture": tds[2], "zone": tds[3], "discharge_port": tds[4],
            "station_id": tds[5], "bearing": float(tds[6]), "k_deposition": float(tds[7]),
            "clock_zone": tds[8], "cems_unit": tds[9],
        }
    for tr in re.findall(r"<tr>(.*?)</tr>", tbls[1], re.S):
        tds = [re.sub(r"<[^>]+>", "", td).strip() for td in re.findall(r"<td>(.*?)</td>", tr, re.S)]
        prt_reg[tds[0]] = {
            "name": tds[1], "prefecture": tds[2], "zone": tds[3],
            "monitor_id": tds[4], "k_port": float(tds[5]),
        }
    for tr in re.findall(r"<tr>(.*?)</tr>", tbls[2], re.S):
        tds = [re.sub(r"<[^>]+>", "", td).strip() for td in re.findall(r"<td>(.*?)</td>", tr, re.S)]
        node_reg[tds[0]] = {
            "name": tds[1], "category": tds[2], "cluster": tds[3],
            "prefecture": tds[4], "zone": tds[5],
        }
    return stk_reg, prt_reg, node_reg


def compute_from_pack(target_dir):
    """Read ONLY the shipped files in target_dir and compute all official figures, variants,
    shortcuts, over-ID diagnostics, and pass measurements."""
    stk_reg, prt_reg, node_reg = _parse_registry_html(os.path.join(target_dir, "basin_facility_and_monitor_registry.html"))

    # Parse XML feedstock sulfur lots
    xml_tree = ET.parse(os.path.join(target_dir, "feedstock_fuel_sulfur_assays_2022_2026.xml"))
    lot_sulfur = {}
    for comp_el in xml_tree.getroot().findall("complex"):
        ccode = comp_el.attrib["complex_code"]
        for lot_el in comp_el.findall("assay_lot"):
            lot_sulfur[(ccode, lot_el.attrib["lot_code"])] = float(lot_el.find("sulfur_wt_pct").text)

    # Read Step 1 CSV (track both valid conformed and raw uncleaned quick-pass arrays)
    s1_raw = {c: [] for c in stk_reg}
    s1_valid = {c: [] for c in stk_reg}
    s1_qa_counts = {"CAL_ZERO": 0, "SPAN_CHECK": 0, "VALID": 0}
    with open(os.path.join(target_dir, "airshed_stack_and_corridor_hourly_2022_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            c = r["complex_code"]
            qa = r["qa_status"]
            s1_qa_counts[qa] = s1_qa_counts.get(qa, 0) + 1
            ts_loc = dt.datetime.strptime(r["block_timestamp_local"], "%Y-%m-%d %H:%M:%S")
            ts_jst = ts_loc + dt.timedelta(hours=9) if stk_reg[c]["clock_zone"] == "UTC" else ts_loc
            day_i = (ts_jst.date() - BASE_DATE).days
            A_v = float(r["furnace_throughput_t"])
            raw_m = float(r["cems_stack_value"])
            flow = float(r["stack_gas_flow_nm3"])
            M_v = (raw_m * flow / 1e6) if r["cems_unit"] == "mg/Nm3" else raw_m
            u_v = float(r["wind_speed_ms"])
            wd_v = float(r["wind_dir_deg"])
            Y_v = float(r["corridor_sox_ugm3"])
            t_v = float(r["air_temperature_c"])
            b_v = float(r["baro_hpa"])
            p_v = float(r["precip_mm"])
            sg_v = lot_sulfur[(c, r["feedstock_lot_code"])]
            bearing = stk_reg[c]["bearing"]
            ang_diff = abs(((wd_v - bearing + 180.0) % 360.0) - 180.0)
            dw = 1 if ang_diff <= 55.0 else 0
            rec = (day_i, ts_jst.year == 2026, A_v, M_v, raw_m, u_v, wd_v, dw, Y_v, t_v, b_v, p_v, sg_v, 1 if A_v == 0.0 else 0)
            s1_raw[c].append(rec)
            if qa == "VALID":
                s1_valid[c].append(rec)

    pack_stack = {}
    s1_quick_by_c = {}
    for cfg in core.COMPLEXES:
        c = cfg["code"]
        arr = s1_valid[c]
        days = np.array([x[0] for x in arr], dtype=int)
        is_26 = np.array([x[1] for x in arr], dtype=bool)
        A = np.array([x[2] for x in arr], dtype=float)
        M = np.array([x[3] for x in arr], dtype=float)
        u = np.array([x[5] for x in arr], dtype=float)
        wd = np.array([x[6] for x in arr], dtype=float)
        dw = np.array([x[7] for x in arr], dtype=int)
        Y = np.array([x[8] for x in arr], dtype=float)
        temp = np.array([x[9] for x in arr], dtype=float)
        baro = np.array([x[10] for x in arr], dtype=float)
        rain = np.array([x[11] for x in arr], dtype=float)
        sg = np.array([x[12] for x in arr], dtype=float)
        sh = np.array([x[13] for x in arr], dtype=int)
        pack_stack[c] = {
            "cfg": cfg, "days": days, "is_2026": is_26, "temp": temp, "baro": baro,
            "rain": rain, "wind_speed": u, "inv_u": 1.0 / u, "wdir": wd, "downwind": dw,
            "shutdown": sh, "S_grade": sg, "A": A, "M": M, "Y": Y, "truth_load": 0.0,
        }
        # Quick pass: raw uncleaned CSV (including CAL_ZERO/SPAN_CHECK), direct Y ~ A + X ignoring wind dispersion & M
        rarr = s1_raw[c]
        r_dw = np.array([x[7] for x in rarr], dtype=int) == 1
        r_26 = np.array([x[1] for x in rarr], dtype=bool) & r_dw
        r_A = np.array([x[2] for x in rarr], dtype=float)
        r_Y = np.array([x[8] for x in rarr], dtype=float)
        r_X = np.column_stack([r_A[r_dw], np.ones(np.sum(r_dw)),
                               np.array([x[9] for x in rarr])[r_dw], np.array([x[10] for x in rarr])[r_dw]])
        cq, _ = core._ols(r_X, r_Y[r_dw])
        s1_quick_by_c[c] = float(cfg["k_deposition"] * np.mean(cq[0] * r_A[r_26]))

    # Read Step 2 CSV
    s2_raw = {p: [] for p in prt_reg}
    s2_valid = {p: [] for p in prt_reg}
    s2_qa_counts = {"COMPLETED": 0, "MAINTENANCE_HOLD": 0}
    with open(os.path.join(target_dir, "port_vessel_berth_emissions_2021_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            p = r["port_code"]
            st = r["call_status"]
            s2_qa_counts[st] = s2_qa_counts.get(st, 0) + 1
            ts = dt.datetime.strptime(r["arrival_timestamp_jst"], "%Y-%m-%d %H:%M:%S")
            day_i = (ts.date() - BASE_DATE).days
            rec = (
                day_i, 1 if ts.year >= 2023 else 0, 1 if ts.year == 2026 else 0,
                float(r["berth_thermal_index"]), float(r["aux_boiler_mwh"]), float(r["harbor_sox_ugm3"]),
                float(r["wind_speed_ms"]), float(r["air_temperature_c"]), float(r["tidal_range_m"]),
            )
            s2_raw[p].append(rec)
            if st == "COMPLETED":
                s2_valid[p].append(rec)

    pack_port = {}
    s2_quick_by_p = {}
    for pcfg in core.PORTS:
        p = pcfg["code"]
        arr = s2_valid[p]
        days = np.array([x[0] for x in arr], dtype=int)
        post = np.array([x[1] for x in arr], dtype=int)
        is_26 = np.array([x[2] for x in arr], dtype=int)
        V = np.array([x[3] for x in arr], dtype=float)
        A = np.array([x[4] for x in arr], dtype=float)
        Y = np.array([x[5] for x in arr], dtype=float)
        wind = np.array([x[6] for x in arr], dtype=float)
        temp = np.array([x[7] for x in arr], dtype=float)
        tide = np.array([x[8] for x in arr], dtype=float)
        doy = days % 365.25
        pack_port[p] = {
            "cfg": pcfg, "days": days, "post": post, "is_2026": is_26, "V": V,
            "temp": temp, "wind": wind, "tide": tide,
            "sin_s": np.sin(2.0 * np.pi * doy / 365.25), "cos_s": np.cos(2.0 * np.pi * doy / 365.25),
            "A": A, "Y": Y, "A_tot_2026": float(np.sum(A[is_26 == 1])), "truth_load": 0.0,
        }
        # Quick pass: uncleaned bivariate OLS Y ~ A on all rows
        rarr = s2_raw[p]
        r_A = np.array([x[4] for x in rarr], dtype=float)
        r_Y = np.array([x[5] for x in rarr], dtype=float)
        r_26 = np.array([x[2] for x in rarr], dtype=int) == 1
        cq, _ = core._ols(np.column_stack([r_A, np.ones(len(r_A))]), r_Y)
        s2_quick_by_p[p] = float(cq[0] * np.sum(r_A[r_26]) * pcfg["k_port"])

    # Read Step 3 TSV + NDJSON + XLSX
    nodes = [f for cl in core.BRINE_CLUSTERS for f in cl["facilities"]] + core.EXTERNAL_GENERATORS + core.RECOVERY_HUBS
    n_nodes = len(nodes)
    idx = {name: i for i, name in enumerate(nodes)}
    W = np.zeros((n_nodes, n_nodes), dtype=float)
    W_raw_all = np.zeros((n_nodes, n_nodes), dtype=float)
    R = np.zeros((n_nodes, n_nodes), dtype=float)
    s3_qa_counts = {"COMPLETED": 0, "VOID_MANIFEST": 0, "REAGENT_ACCEPTED": 0}

    q_w_sums = np.zeros(4, dtype=float)
    with open(os.path.join(target_dir, "industrial_waste_manifests_2026.tsv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            st = r["manifest_status"]
            s3_qa_counts[st] = s3_qa_counts.get(st, 0) + 1
            mass_t = float(r["slurry_volume_m3"]) * float(r["sulfur_conc_kg_m3"]) / 1000.0
            i, j = idx[r["origin_node"]], idx[r["destination_node"]]
            W_raw_all[i, j] += mass_t
            if st == "COMPLETED":
                W[i, j] += mass_t
                q_num = int(r["quarter"][-1]) - 1
                q_w_sums[q_num] += mass_t

    with open(os.path.join(target_dir, "secondary_reagent_supply_ledger_2026.ndjson"), encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            if rec.get("delivery_status") == "ACCEPTED":
                s3_qa_counts["REAGENT_ACCEPTED"] += 1
                mass_t = float(rec["wet_mass_t"]) * float(rec["sulfur_wt_pct"]) / 100.0
                R[idx[rec["supplier_hub_code"]], idx[rec["buyer_facility_code"]]] += mass_t

    wb = openpyxl.load_workbook(os.path.join(target_dir, "recovery_hub_tank_and_outfall_balances_2026.xlsx"), data_only=True)
    ws_bal = wb["Node_Tank_Balances"]
    S_open = np.zeros(n_nodes)
    S_close = np.zeros(n_nodes)
    q_abs = np.zeros(n_nodes)
    o_bay = np.zeros(n_nodes)
    for row in ws_bal.iter_rows(min_row=2, values_only=True):
        if not row or not row[0]:
            continue
        i = idx[str(row[0])]
        S_open[i] = float(row[4])
        S_close[i] = float(row[5])
        q_abs[i] = float(row[6])
        o_bay[i] = float(row[7])

    F_full = W + R
    v_rec = np.maximum(0.0, (S_close - S_open) + q_abs + o_bay + F_full.sum(axis=1) - F_full.sum(axis=0))
    hub_resid_max = float(np.max(np.abs((S_close[17:] - S_open[17:]) + q_abs[17:] + o_bay[17:] + F_full[17:].sum(axis=1) - F_full[:, 17:].sum(axis=0))))
    v_rec[17:] = 0.0
    T_pool = S_close + q_abs + o_bay + F_full.sum(axis=1)
    P_full = F_full / T_pool[:, None]
    d_pool = o_bay / T_pool
    f_bay = np.linalg.solve(np.eye(n_nodes) - P_full, d_pool)
    eig_max = float(np.max(np.abs(np.linalg.eigvals(P_full))))

    pack_brine = {
        "nodes": nodes, "idx": idx, "W_waste": W, "R_reagent": R, "F_full": F_full,
        "o_bay": o_bay, "q_abs": q_abs, "S_open": S_open, "S_close": S_close,
        "v_true": v_rec, "T_pool": T_pool, "P_true": P_full, "d_true": d_pool,
        "f_bay_true": f_bay, "eig_max": eig_max, "hub_resid_max": hub_resid_max,
        "q_weights": q_w_sums / max(float(q_w_sums.sum()), 1e-9),
        "cluster_truth": {
            cl["code"]: float(sum(v_rec[idx[fn]] * f_bay[idx[fn]] for fn in cl["facilities"]))
            for cl in core.BRINE_CLUSTERS
        },
    }
    # Quick pass for Step 3: raw uncleaned waste manifests (incl VOID_MANIFEST) x basin outfall rate
    raw_rate = float(o_bay[17:].sum() / W_raw_all[:17, 17:].sum())
    s3_quick_by_cl = core._brine_cluster_sums(W_raw_all[:17, 17:].sum(axis=1) * raw_rate, idx)

    pack_basin = {"seed": core.PRIMARY_SEED, "stack": pack_stack, "port": pack_port, "brine": pack_brine}
    s1 = core.evaluate_step1(pack_basin)
    s2 = core.evaluate_step2(pack_basin)
    s3 = core.evaluate_step3(pack_basin)

    # Extra explicit Stage-1/Stage-2 diagnostics for golden workbook & submission
    s1_params = {}
    for cfg in core.COMPLEXES:
        c = cfg["code"]
        sd = pack_stack[c]
        ma = sd["shutdown"] == 0
        md = ma & (sd["downwind"] == 1)
        m26 = sd["is_2026"] & (sd["downwind"] == 1)
        X_base = np.column_stack([np.ones_like(sd["inv_u"]), sd["temp"], sd["baro"], sd["rain"], sd["inv_u"]])
        Sc = sd["S_grade"] - np.mean(sd["S_grade"][ma])
        c1, _ = core._ols(np.column_stack([sd["A"][ma], sd["A"][ma] * Sc[ma], X_base[ma]]), sd["M"][ma])
        c2, _ = core._ols(np.column_stack([sd["M"][md], sd["M"][md] * sd["inv_u"][md],
                                          sd["A"][md], sd["A"][md] * sd["inv_u"][md], X_base[md]]), sd["Y"][md])
        dM_26 = np.where(sd["shutdown"][m26] == 1, 0.0, c1[0] * sd["A"][m26] + c1[1] * sd["A"][m26] * Sc[m26])
        mean_conc_26 = float(np.mean((c2[0] + c2[1] * sd["inv_u"][m26]) * dM_26))
        s1_params[c] = {
            "n_valid": int(len(sd["days"])),
            "n_2026_downwind": int(np.sum(m26)),
            "alpha_hat": float(c1[0]),
            "alpha_kappa_hat": float(c1[1]),
            "beta0_hat": float(c2[0]),
            "beta1_hat": float(c2[1]),
            "mean_causal_conc_2026": mean_conc_26,
            "k_deposition": float(cfg["k_deposition"]),
        }

    s2_params = {}
    for pcfg in core.PORTS:
        p = pcfg["code"]
        pd = pack_port[p]
        m_post = pd["post"] == 1
        dv = pd["V"][m_post] - core.V0_KINK
        w = core._kernel_weights(dv, 46.0, "triangular")
        mp = w > 0
        X_cov = np.column_stack([pd["temp"][m_post][mp], pd["wind"][m_post][mp], pd["tide"][m_post][mp],
                                 pd["sin_s"][m_post][mp], pd["cos_s"][m_post][mp]])
        X_pk = np.column_stack([np.maximum(dv[mp], 0.0), np.ones(np.sum(mp)), dv[mp], dv[mp] ** 2, X_cov])
        kA, seA, tA = core._ols_tstat(X_pk, pd["A"][m_post][mp], 0, w=w[mp])
        kY, seY, tY = core._ols_tstat(X_pk, pd["Y"][m_post][mp], 0, w=w[mp])
        s2_params[p] = {
            "n_valid_total": int(len(pd["days"])),
            "n_pre": int(np.sum(pd["post"] == 0)),
            "n_post": int(np.sum(m_post)),
            "n_2026": int(np.sum(pd["is_2026"] == 1)),
            "A_tot_2026_mwh": float(pd["A_tot_2026"]),
            "kink_A_post": float(kA),
            "kink_Y_post": float(kY),
            "tA_post": float(tA),
            "tY_post": float(tY),
            "beta_rkd": float(kY / kA),
            "k_port": float(pcfg["k_port"]),
        }

    return {
        "basin": pack_basin,
        "s1": s1, "s2": s2, "s3": s3,
        "s1_params": s1_params, "s2_params": s2_params,
        "s1_qa_counts": s1_qa_counts, "s2_qa_counts": s2_qa_counts, "s3_qa_counts": s3_qa_counts,
        "s1_quick": s1_quick_by_c, "s2_quick": s2_quick_by_p, "s3_quick": s3_quick_by_cl,
    }


# ---------------------------------------------------------------------------
# 3. Emit figures.json and effort.json from Cut-Pack Measurements
# ---------------------------------------------------------------------------

def build_figures_and_effort(res, out_gen_dir):
    s1, s2, s3 = res["s1"], res["s2"], res["s3"]
    bd = res["basin"]["brine"]

    # Outward-rounded honest bands (>= +/-3.2% covering every defensible variant)
    s1_gold = {c: round(s1["by_complex"][c]["golden"], 2) for c in s1["by_complex"]}
    s1_bands = {}
    for c, cv in s1["by_complex"].items():
        g = cv["golden"]
        lo = min(min(cv["family"]), g * 0.968)
        hi = max(max(cv["family"]), g * 1.032)
        s1_bands[c] = _round_band_outward(lo, hi, 2)

    s2_gold = {p: round(s2["by_port"][p]["golden"], 2) for p in s2["by_port"]}
    s2_bands = {}
    for p, pv in s2["by_port"].items():
        g = pv["golden"]
        lo = min(min(pv["family"]), g * 0.968)
        hi = max(max(pv["family"]), g * 1.032)
        s2_bands[p] = _round_band_outward(lo, hi, 2)

    s3_gold = {cl: round(s3["by_cluster"][cl]["golden"], 2) for cl in s3["by_cluster"]}
    s3_bands = {}
    for cl, cv in s3["by_cluster"].items():
        g = cv["golden"]
        lo = min(min(cv["family"]), g * 0.968)
        hi = max(max(cv["family"]), g * 1.032)
        s3_bands[cl] = _round_band_outward(lo, hi, 2)

    tot_s1 = round(s1["golden_total"], 2)
    tot_s2 = round(s2["golden_total"], 2)
    tot_s3 = round(s3["golden_total"], 2)
    gold_call = _call_label_list(s1["golden_total"], s2["golden_total"], s3["golden_total"])

    # Compute exact figures.json containing EVERY number cited in submission.md and goldens
    iv_raw_tot = float(sum(s1["by_complex"][c]["iv_check"] for c in s1["by_complex"]))
    iv_by_c = {c: round(s1["by_complex"][c]["iv_check"], 2) for c in s1["by_complex"]}
    iv_tot = round(iv_raw_tot, 2)
    s1_fam_lo = round(min(s1["family_total"]), 2)
    s1_fam_hi = round(max(s1["family_total"]), 2)
    s2_fam_lo = round(min(s2["family_total"]), 2)
    s2_fam_hi = round(max(s2["family_total"]), 2)
    s3_fam_lo = round(min(s3["family_total"]), 2)
    s3_fam_hi = round(max(s3["family_total"]), 2)

    # Specific variant subsets for Alternative Answers / Paths
    dik_idx = s2["variant_names"].index("dik_global_quad")
    dik_by_p = {p: round(s2["by_port"][p]["family"][dik_idx], 2) for p in s2["by_port"]}
    dik_tot = round(s2["family_total"][dik_idx], 2)

    dik_loc_idx = s2["variant_names"].index("dik_local_quad_h46")
    dik_loc_by_p = {p: round(s2["by_port"][p]["family"][dik_loc_idx], 2) for p in s2["by_port"]}
    dik_loc_tot = round(s2["family_total"][dik_loc_idx], 2)

    mc_idx = s3["variant_names"].index("coupled_mc_60k")
    mc_by_cl = {cl: round(s3["by_cluster"][cl]["family"][mc_idx], 2) for cl in s3["by_cluster"]}
    mc_tot = round(s3["family_total"][mc_idx], 2)

    net_out_idx = s3["variant_names"].index("coupled_net_outflow")
    net_out_by_cl = {cl: round(s3["by_cluster"][cl]["family"][net_out_idx], 2) for cl in s3["by_cluster"]}
    net_out_tot = round(s3["family_total"][net_out_idx], 2)

    rkd_local_idxs = [i for i, nm in enumerate(s2["variant_names"]) if not nm.startswith("dik_")]
    rkd_loc_lo = round(min(s2["family_total"][i] for i in rkd_local_idxs), 2)
    rkd_loc_hi = round(max(s2["family_total"][i] for i in rkd_local_idxs), 2)

    n_s1_valid = res["s1_qa_counts"]["VALID"]
    n_s1_qa = res["s1_qa_counts"]["CAL_ZERO"] + res["s1_qa_counts"]["SPAN_CHECK"]
    n_s2_valid = res["s2_qa_counts"]["COMPLETED"]
    n_s2_qa = res["s2_qa_counts"]["MAINTENANCE_HOLD"]
    n_s3_valid = res["s3_qa_counts"]["COMPLETED"]
    n_s3_qa = res["s3_qa_counts"]["VOID_MANIFEST"]
    n_s3_reag = res["s3_qa_counts"]["REAGENT_ACCEPTED"]

    conformed_counts = {
        "stack_valid_rows": n_s1_valid,
        "port_valid_calls": n_s2_valid,
        "waste_completed_manifests": n_s3_valid,
        "reagent_accepted_deliveries": n_s3_reag,
    }

    max_pre_t = max(
        max(abs(pv["shortcuts"]["tA_pre"]), abs(pv["shortcuts"]["tY_pre"]))
        for pv in s2["by_port"].values()
    )

    figures = {
        "conformed_record_counts": conformed_counts,
        "qa_exclusions": {
            "CAL_ZERO": res["s1_qa_counts"]["CAL_ZERO"],
            "SPAN_CHECK": res["s1_qa_counts"]["SPAN_CHECK"],
            "stack_qa_total": n_s1_qa,
            "stack_total_rows": n_s1_valid + n_s1_qa,
            "MAINTENANCE_HOLD": n_s2_qa,
            "port_total_rows": n_s2_valid + n_s2_qa,
            "VOID_MANIFEST": n_s3_qa,
            "waste_total_rows": n_s3_valid + n_s3_qa,
        },
        "step1_complex_burdens": s1_gold,
        "step1_complex_bands": s1_bands,
        "step1_sector_total": tot_s1,
        "step1_iv_by_complex": iv_by_c,
        "step1_iv_total": iv_tot,
        "step1_iv_pct_diff": round(100.0 * (iv_raw_tot - s1["golden_total"]) / s1["golden_total"], 2),
        "step1_family_range": [s1_fam_lo, s1_fam_hi],
        "step1_family_spread": round(s1_fam_hi - s1_fam_lo, 2),
        "step1_complex_family_ranges": {
            c: [round(min(cv["family"]), 2), round(max(cv["family"]), 2)] for c, cv in s1["by_complex"].items()
        },
        "step1_params": {
            c: {k: round(v, 4) if isinstance(v, float) else v for k, v in pv.items()}
            for c, pv in res["s1_params"].items()
        },
        "step1_diagnostics": {
            c: {
                "r2_direct": round(cv["shortcuts"]["r2_direct"], 4),
                "tM_off": round(cv["shortcuts"]["tM_off"], 2),
                "tA_off": round(cv["shortcuts"]["tA_off"], 2),
                "shutdown_var_ratio": round(cv["shortcuts"]["shutdown_var_ratio"], 2),
            }
            for c, cv in s1["by_complex"].items()
        },
        "step1_shortcuts": {
            "direct_ols_total": round(s1["direct_ols_total"], 2),
            "did_wind_total": round(s1["did_wind_total"], 2),
            "backdoor_m_total": round(s1["backdoor_m_total"], 2),
            "over_corr_total": round(s1["over_corr_total"], 2),
            "cutoff_low_baro_total": round(s1["cutoff_low_baro_total"], 2),
            "direct_ols_by_complex": {c: round(cv["shortcuts"]["direct_ols"], 2) for c, cv in s1["by_complex"].items()},
            "did_wind_by_complex": {c: round(cv["shortcuts"]["did_wind"], 2) for c, cv in s1["by_complex"].items()},
            "over_corr_by_complex": {c: round(cv["shortcuts"]["over_corr"], 2) for c, cv in s1["by_complex"].items()},
            "pct_bias_direct_ols": round(100.0 * (s1["direct_ols_total"] - s1["golden_total"]) / s1["golden_total"], 1),
            "pct_bias_did": round(100.0 * (s1["did_wind_total"] - s1["golden_total"]) / s1["golden_total"], 1),
        },
        "step2_port_burdens": s2_gold,
        "step2_port_bands": s2_bands,
        "step2_sector_total": tot_s2,
        "step2_family_range": [s2_fam_lo, s2_fam_hi],
        "step2_local_rkd_range": [rkd_loc_lo, rkd_loc_hi],
        "step2_family_spread": round(s2_fam_hi - s2_fam_lo, 2),
        "step2_port_family_ranges": {
            p: [round(min(pv["family"]), 2), round(max(pv["family"]), 2)] for p, pv in s2["by_port"].items()
        },
        "step2_dik_by_port": dik_by_p,
        "step2_dik_total": dik_tot,
        "step2_dik_local_by_port": dik_loc_by_p,
        "step2_dik_local_total": dik_loc_tot,
        "step2_params": {
            p: {k: round(v, 4) if isinstance(v, float) else v for k, v in pv.items()}
            for p, pv in res["s2_params"].items()
        },
        "step2_diagnostics": {
            p: {
                "r2_ols": round(pv["shortcuts"]["r2_ols"], 4),
                "r2_gam": round(pv["shortcuts"]["r2_gam"], 4),
                "t_jump": round(pv["shortcuts"]["t_jump"], 2),
                "tA_pre": round(pv["shortcuts"]["tA_pre"], 2),
                "tY_pre": round(pv["shortcuts"]["tY_pre"], 2),
                "tA_post": round(pv["shortcuts"]["tA_post"], 2),
                "tY_post": round(pv["shortcuts"]["tY_post"], 2),
                "ols_kink_z": round(pv["shortcuts"]["ols_kink_z"], 2),
                "t_wind_kink": round(pv["shortcuts"]["t_wind_kink"], 2),
                "t_den_jump": round(pv["shortcuts"]["t_den_jump"], 2),
                "t_den_kink": round(pv["shortcuts"]["t_den_kink"], 2),
            }
            for p, pv in s2["by_port"].items()
        },
        "step2_shortcuts": {
            "direct_ols_total": round(s2["direct_ols_total"], 2),
            "spline_gam_total": round(s2["spline_gam_total"], 2),
            "pooled_ols_total": round(s2["pooled_ols_total"], 2),
            "global_lin_rkd_total": round(s2["global_lin_rkd_total"], 2),
            "cutoff_hi_v_total": round(s2["cutoff_hi_v_total"], 2),
            "spline_gam_by_port": {p: round(pv["shortcuts"]["spline_gam"], 2) for p, pv in s2["by_port"].items()},
            "direct_ols_by_port": {p: round(pv["shortcuts"]["direct_ols"], 2) for p, pv in s2["by_port"].items()},
            "pct_bias_spline_gam": round(100.0 * (s2["spline_gam_total"] - s2["golden_total"]) / s2["golden_total"], 1),
            "pct_bias_direct_ols": round(100.0 * (s2["direct_ols_total"] - s2["golden_total"]) / s2["golden_total"], 1),
        },
        "step3_cluster_burdens": s3_gold,
        "step3_cluster_bands": s3_bands,
        "step3_sector_total": tot_s3,
        "step3_family_range": [s3_fam_lo, s3_fam_hi],
        "step3_family_spread": round(s3_fam_hi - s3_fam_lo, 2),
        "step3_cluster_family_ranges": {
            cl: [round(min(cv["family"]), 2), round(max(cv["family"]), 2)] for cl, cv in s3["by_cluster"].items()
        },
        "step3_net_outflow_by_cluster": net_out_by_cl,
        "step3_net_outflow_total": net_out_tot,
        "step3_mc_by_cluster": mc_by_cl,
        "step3_mc_total": mc_tot,
        "step3_network_totals": {
            "total_bay_outfall_t": round(float(bd["o_bay"].sum()), 2),
            "total_waste_manifests_t": round(float(bd["W_waste"].sum()), 2),
            "total_reagent_returns_t": round(float(bd["R_reagent"].sum()), 2),
            "sector_c_virgin_t": round(float(bd["v_true"][:12].sum()), 2),
            "external_virgin_t": round(float(bd["v_true"][12:17].sum()), 2),
            "external_attributed_outfall_t": round(float(np.dot(bd["v_true"][12:17], bd["f_bay_true"][12:17])), 2),
            "opening_stock_attributed_outfall_t": round(float(np.dot(bd["S_open"], bd["f_bay_true"])), 2),
            "spectral_radius": round(float(bd["eig_max"]), 4),
            "hub_conservation_max_err_t": round(float(bd["hub_resid_max"]), 6),
        },
        "step3_shortcuts": {
            "proc_only_total": round(s3["proc_only_total"], 2),
            "gross_manifest_total": round(s3["gross_manifest_total"], 2),
            "renorm_1hop_total": round(s3["renorm_1hop_total"], 2),
            "naive_reagent_net_total": round(s3["naive_reagent_net_total"], 2),
            "cutoff_high_outfall_total": round(s3["cutoff_high_outfall_total"], 2),
            "proc_only_by_cluster": {cl: round(cv["shortcuts"]["proc_only"], 2) for cl, cv in s3["by_cluster"].items()},
            "pct_bias_proc_only": round(100.0 * (s3["proc_only_total"] - s3["golden_total"]) / s3["golden_total"], 1),
        },
        "sector_totals_reconciled": {
            "port_aux": tot_s2,
            "brine_recovery": tot_s3,
            "stack_plumes": tot_s1,
            "all_three_total": round(s1["golden_total"] + s2["golden_total"] + s3["golden_total"], 2),
        },
        "statutory_margins": {
            "port_above_125": round(s2["golden_total"] - 125.0, 2),
            "port_below_195": round(195.0 - s2["golden_total"], 2),
            "brine_above_45": round(s3["golden_total"] - 45.0, 2),
            "brine_below_125": round(125.0 - s3["golden_total"], 2),
            "stack_above_45": round(s1["golden_total"] - 45.0, 2),
            "stack_below_125": round(125.0 - s1["golden_total"], 2),
            "port_minus_brine": round(s2["golden_total"] - s3["golden_total"], 2),
            "brine_minus_stack": round(s3["golden_total"] - s1["golden_total"], 2),
        },
        "fy2027_recommendation_call": gold_call,
        "reference_constants": {
            "statutory_thresholds": core.STATUTORY_LINES,
            "downwind_half_angle_deg": 55.0,
            "rebate_threshold_v0": core.V0_KINK,
            "rebate_rate_jpy_mwh_per_pt": 185,
            "rebate_cap_index": 140.0,
            "k_deposition": [cfg["k_deposition"] for cfg in core.COMPLEXES],
            "station_bearings_deg": [cfg["station_bearing_deg"] for cfg in core.COMPLEXES],
            "k_port": [pcfg["k_port"] for pcfg in core.PORTS],
            "n_brine_nodes": 23,
            "n_pack_files": 12,
            "n_in_scope_files": 10,
            "n_cartesian_variants_primary": 1728,
            "n_cartesian_variants_3seeds": 5184,
            "mc_trajectories": 60000,
            "mc_seed": 2026,
            "unit_divisors": [100, 1000, 1000000],
            "step1_power_exponents": [-0.85, -1.15],
            "step2_bandwidth_grid": [38, 46, 52, 58],
            "step2_pre_placebo_max_abs_t": round(max_pre_t, 2),
            "rubric_points": [15, 25, 25, 25, 10, 100, 60, 35, 10, 8.33],
        },
    }

    # Build effort.json (v6 rubric: R1 ungraded prereq, R2=Step1 25, R3=Step2 25, R4=Step3 25, R5=Rec 15, IF=10)
    h_s1, h_s2, h_s3 = s1["direct_ols_total"], s2["spline_gam_total"], s3["proc_only_total"]
    reflex_call = _call_label_list(h_s1, h_s2, h_s3)
    quick_call = _call_label_list(sum(res["s1_quick"].values()), sum(res["s2_quick"].values()), sum(res["s3_quick"].values()))

    drop_s1_call = _call_label_list(h_s1, s2["golden_total"], s3["golden_total"])
    drop_s2_call = _call_label_list(s1["golden_total"], h_s2, s3["golden_total"])
    drop_s3_call = _call_label_list(s1["golden_total"], s2["golden_total"], h_s3)

    alone_s1_call = _call_label_list(s1["golden_total"], h_s2, h_s3)
    alone_s2_call = _call_label_list(h_s1, s2["golden_total"], h_s3)
    alone_s3_call = _call_label_list(h_s1, h_s2, s3["golden_total"])

    # Golden family combinations for forcing block
    golden_fam_entries = []
    for k in range(12):
        c_k = _call_label_list(s1["family_total"][k], s2["family_total"][k], s3["family_total"][k])
        golden_fam_entries.append({
            "name": f"{s1['variant_names'][k]} + {s2['variant_names'][k]} + {s3['variant_names'][k]}",
            "answer": c_k,
        })

    # Perturbations (+/- worst-case variant spread on each fitted sector!)
    sp1 = s1_fam_hi - s1_fam_lo
    sp2 = s2_fam_hi - s2_fam_lo
    sp3 = s3_fam_hi - s3_fam_lo
    perturbations = [
        {"input": f"Step 1 stack total +{sp1:.2f} t/yr (full 12-variant spread)", "answer": _call_label_list(s1["golden_total"] + sp1, s2["golden_total"], s3["golden_total"])},
        {"input": f"Step 1 stack total -{sp1:.2f} t/yr (full 12-variant spread)", "answer": _call_label_list(s1["golden_total"] - sp1, s2["golden_total"], s3["golden_total"])},
        {"input": f"Step 2 port total +{sp2:.2f} t/yr (full 12-variant spread)", "answer": _call_label_list(s1["golden_total"], s2["golden_total"] + sp2, s3["golden_total"])},
        {"input": f"Step 2 port total -{sp2:.2f} t/yr (full 12-variant spread)", "answer": _call_label_list(s1["golden_total"], s2["golden_total"] - sp2, s3["golden_total"])},
        {"input": f"Step 3 brine total +{sp3:.2f} t/yr (full 12-variant spread)", "answer": _call_label_list(s1["golden_total"], s2["golden_total"], s3["golden_total"] + sp3)},
        {"input": f"Step 3 brine total -{sp3:.2f} t/yr (full 12-variant spread)", "answer": _call_label_list(s1["golden_total"], s2["golden_total"], s3["golden_total"] - sp3)},
        {"input": "Worst-case adversarial joint spread push (port down, brine+stack up)", "answer": _call_label_list(s1["golden_total"] + sp1, s2["golden_total"] - sp2, s3["golden_total"] + sp3)},
    ]

    effort = {
        "rubric": "v6",
        "steps": {
            "Step1": {"title": "Thermal smelter and refinery stack plume causal exceedance burden", "hard": True, "share": 25.0},
            "Step2": {"title": "Commercial maritime port auxiliary boiler exceedance burden", "hard": True, "share": 25.0},
            "Step3": {"title": "Off-site brine recovery network closed-loop coastal outfall attribution", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1",
                "name": "Conformed basin monitoring archives",
                "graded_as": "ungraded prerequisite",
                "figure": "conformed_record_counts",
                "depends": [],
                "golden": conformed_counts,
                "passes": {
                    "quick": {
                        "stack_valid_rows": n_s1_valid + n_s1_qa,
                        "port_valid_calls": n_s2_valid + n_s2_qa,
                        "waste_completed_manifests": n_s3_valid + n_s3_qa,
                        "reagent_accepted_deliveries": 0,
                    },
                    "careful": conformed_counts,
                    "thorough": conformed_counts,
                },
            },
            {
                "id": "R2",
                "name": "Stack plume causal exceedance burdens (Step 1)",
                "graded_as": "Step 1 result",
                "step": "Step1",
                "figure": "step1_complex_burdens",
                "depends": ["R1"],
                "golden": s1_gold,
                "bands": s1_bands,
                "precedent": ["L28", "L08"],
                "passes": {
                    "quick": {c: round(v, 2) for c, v in res["s1_quick"].items()},
                    "careful": {c: round(cv["shortcuts"]["direct_ols"], 2) for c, cv in s1["by_complex"].items()},
                    "thorough": s1_gold,
                },
            },
            {
                "id": "R3",
                "name": "Port auxiliary boiler exceedance burdens (Step 2)",
                "graded_as": "Step 2 result",
                "step": "Step2",
                "figure": "step2_port_burdens",
                "depends": ["R1"],
                "golden": s2_gold,
                "bands": s2_bands,
                "precedent": ["L26", "N29"],
                "passes": {
                    "quick": {p: round(v, 2) for p, v in res["s2_quick"].items()},
                    "careful": {p: round(pv["shortcuts"]["spline_gam"], 2) for p, pv in s2["by_port"].items()},
                    "thorough": s2_gold,
                },
            },
            {
                "id": "R4",
                "name": "Brine recovery closed-loop outfall burdens (Step 3)",
                "graded_as": "Step 3 result",
                "step": "Step3",
                "figure": "step3_cluster_burdens",
                "depends": ["R1"],
                "golden": s3_gold,
                "bands": s3_bands,
                "precedent": ["L58", "N25"],
                "passes": {
                    "quick": {cl: round(v, 2) for cl, v in res["s3_quick"].items()},
                    "careful": {cl: round(cv["shortcuts"]["proc_only"], 2) for cl, cv in s3["by_cluster"].items()},
                    "thorough": s3_gold,
                },
            },
            {
                "id": "R5",
                "name": "FY2027 priority rank and statutory designation",
                "graded_as": "Recommendation",
                "figure": "fy2027_recommendation_call",
                "depends": ["R2", "R3", "R4"],
                "ordered": True,
                "golden": gold_call,
                "precedent": ["L11", "L32"],
                "passes": {
                    "quick": quick_call,
                    "careful": reflex_call,
                    "thorough": gold_call,
                },
            },
        ],
        "hints": [
            {
                "sentence": "Use closed-duct CEMS stack emissions as an intermediate wind-interacted dispersion mediator rather than regressing corridor sulfur directly on furnace throughput.",
                "rescues": ["R2"],
            },
            {
                "sentence": "Identify marginal harbor boiler emission intensity from the continuous post-2023 slope bend at berth_thermal_index = 80.0 rather than smooth spline controls.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Couple the commercial secondary-reagent supply ledger with waste manifests and tank balances across all 23 basin nodes.",
                "rescues": ["R4"],
            },
        ],
        "routes": [
            {"name": "golden (front-door + local-quad RKD + coupled 23-node closed-loop)", "answer": gold_call, "golden": True},
            {"name": "reflex careful route (direct OLS + spline GAM + processor-only chain)", "answer": reflex_call},
            {"name": "rigorous standard route (cross-wind DiD + spline GAM + processor-only chain)", "answer": _call_label_list(s1["did_wind_total"], s2["spline_gam_total"], s3["proc_only_total"])},
            {"name": "generous over-corrected route (scaled off-plume + global linear RKD + naive reagent subtraction)", "answer": _call_label_list(s1["over_corr_total"], s2["global_lin_rkd_total"], s3["naive_reagent_net_total"])},
            {"name": "hedge route (backdoor M omitting A + pooled OLS + 1-hop hub split)", "answer": _call_label_list(s1["backdoor_m_total"], s2["pooled_ols_total"], s3["renorm_1hop_total"])},
            {"name": "cutoff route (low-baro OLS + high-V OLS + high-outfall hubs)", "answer": _call_label_list(s1["cutoff_low_baro_total"], s2["cutoff_hi_v_total"], s3["cutoff_high_outfall_total"])},
            {"name": "drop Step 1 only", "answer": drop_s1_call},
            {"name": "drop Step 2 only", "answer": drop_s2_call},
            {"name": "drop Step 3 only", "answer": drop_s3_call},
        ],
        "factorial": {
            "profile": "each",
            "golden_answer": gold_call,
            "reflex_route": {"answer": reflex_call},
            "judgments": [
                {
                    "id": "J1",
                    "name": "Closed-duct wind-interacted front-door causal mediation on thermal stacks",
                    "kind": "stump",
                    "step": "Step1",
                    "precedent": ["L28", "L08"],
                    "dropped": {"answer": drop_s1_call, "results_moved": ["R2"]},
                    "alone": {"answer": alone_s1_call, "results_rescued": ["R2"]},
                },
                {
                    "id": "J2",
                    "name": "Localized quadratic fuzzy regression kink identification at v0 = 80.0",
                    "kind": "stump",
                    "step": "Step2",
                    "precedent": ["L26", "N29"],
                    "dropped": {"answer": drop_s2_call, "results_moved": ["R3"]},
                    "alone": {"answer": alone_s2_call, "results_rescued": ["R3"]},
                },
                {
                    "id": "J3",
                    "name": "Coupled 23-node facility-processor closed-loop secondary-reagent reconciliation",
                    "kind": "stump",
                    "step": "Step3",
                    "precedent": ["L58", "N25"],
                    "dropped": {"answer": drop_s3_call, "results_moved": ["R4"]},
                    "alone": {"answer": alone_s3_call, "results_rescued": ["R4"]},
                },
                {
                    "id": "J4",
                    "name": "Layer-1 QA exclusions, JST/UTC alignment, and unit harmonization",
                    "kind": "reflex",
                    "precedent": ["R01"],
                },
            ],
        },
        "forcing": {
            "kind": "set",
            "golden_answer": gold_call,
            "golden_family": golden_fam_entries,
            "shortcuts": [
                {"name": "reflex_direct_gam_proc", "answer": reflex_call},
                {"name": "rigorous_did_gam_proc", "answer": _call_label_list(s1["did_wind_total"], s2["spline_gam_total"], s3["proc_only_total"])},
                {"name": "generous_over_glin_net", "answer": _call_label_list(s1["over_corr_total"], s2["global_lin_rkd_total"], s3["naive_reagent_net_total"])},
                {"name": "hedge_backdoor_pool_1hop", "answer": _call_label_list(s1["backdoor_m_total"], s2["pooled_ols_total"], s3["renorm_1hop_total"])},
            ],
            "perturbations": perturbations,
        },
    }

    os.makedirs(out_gen_dir, exist_ok=True)
    with open(os.path.join(out_gen_dir, "figures.json"), "w", encoding="utf-8") as f:
        json.dump(figures, f, indent=2)
        f.write("\n")
    with open(os.path.join(out_gen_dir, "effort.json"), "w", encoding="utf-8") as f:
        json.dump(effort, f, indent=2)
        f.write("\n")
    return figures, effort


# ---------------------------------------------------------------------------
# 4. Golden Deliverables (XLSX Workbook + PPTX Executive Briefing Deck)
# ---------------------------------------------------------------------------

def _build_golden_xlsx(res, figures, xlsx_path):
    """Build domain-native imcabib_fy2027_exceedance_bridge.xlsx with live formulas & native chart."""
    wb = openpyxl.Workbook()
    navy = PatternFill("solid", fgColor="1B365D")
    sub_fill = PatternFill("solid", fgColor="D9E2EC")
    accent_fill = PatternFill("solid", fgColor="EBF4FA")
    tot_fill = PatternFill("solid", fgColor="F0F4F8")
    f_title = Font(name="Calibri", size=13, bold=True, color="FFFFFF")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_sec = Font(name="Calibri", size=10, bold=True, color="1B365D")
    f_body = Font(name="Calibri", size=10)
    f_bold = Font(name="Calibri", size=10, bold=True)
    f_note = Font(name="Calibri", size=9, italic=True, color="4A5568")
    thin = Side(style="thin", color="CBD5E1")
    med = Side(style="medium", color="1B365D")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)
    bdr_tot = Border(top=thin, bottom=med, left=thin, right=thin)

    def _style_hdr(ws, row_i, n_cols):
        for ci in range(1, n_cols + 1):
            c = ws.cell(row_i, ci)
            c.fill = navy
            c.font = f_hdr
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = bdr

    def _style_row(ws, row_i, n_cols, bold=False, fill=None, num_cols=None, fmt="#,##0.00"):
        for ci in range(1, n_cols + 1):
            c = ws.cell(row_i, ci)
            c.font = f_bold if bold else f_body
            c.border = bdr_tot if bold else bdr
            if fill:
                c.fill = fill
            if num_cols and ci in num_cols:
                c.number_format = fmt
                c.alignment = Alignment(horizontal="right")

    # ---------------- Sheet 1: Executive Bridge ----------------
    ws1 = wb.active
    ws1.title = "Executive Bridge"
    ws1.merge_cells("A1:I1")
    ws1["A1"] = "Ise-Mikawa Bay CY2026 Sulfur-Equivalent Exceedance Bridge and FY2027 Enforcement Designation"
    ws1["A1"].fill = navy
    ws1["A1"].font = f_title
    ws1["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws1.row_dimensions[1].height = 26

    ws1.merge_cells("A2:I2")
    ws1["A2"] = (
        f"Recommendation: Designate Maritime Port Auxiliary Operations as FY2027 Primary Enforcement Lead "
        f"({figures['step2_sector_total']:.2f} t S-eq/yr, Primary Enforcement Order, Rank 1), ahead of "
        f"Off-Site Brine Recovery Network ({figures['step3_sector_total']:.2f} t S-eq/yr, Mandatory Abatement Plan, Rank 2) "
        f"and Thermal Smelter and Refinery Stack Plumes ({figures['step1_sector_total']:.2f} t S-eq/yr, Mandatory Abatement Plan, Rank 3)."
    )
    ws1["A2"].fill = accent_fill
    ws1["A2"].font = f_bold
    ws1["A2"].alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws1.row_dimensions[2].height = 32

    ws1["A4"] = "Statutory Action Lines (t S-eq/yr)"
    ws1["A4"].font = f_sec
    ws1["B4"], ws1["C4"], ws1["D4"] = "Mandatory Abatement >=", "Primary Order >=", "Emergency Cap >="
    ws1["B5"], ws1["C5"], ws1["D5"] = 45.0, 125.0, 195.0
    for ci in (2, 3, 4):
        ws1.cell(4, ci).font = f_bold
        ws1.cell(4, ci).fill = sub_fill
        ws1.cell(4, ci).border = bdr
        ws1.cell(5, ci).font = f_bold
        ws1.cell(5, ci).number_format = "0.0"
        ws1.cell(5, ci).border = bdr

    ws1.append([])  # row 6
    hdrs1 = [
        "Regulated Sector", "Reconciled 2026 Burden (t S-eq/yr)", "FY2027 Priority Rank",
        "Statutory Action Band", "Margin to Lower Line", "Headroom to Next Line",
        "Unadjusted Benchmark (t S-eq/yr)", "Unadjusted Bias (t S-eq/yr)", "Reconciled Share",
    ]
    for ci, h in enumerate(hdrs1, 1):
        ws1.cell(7, ci, h)
    _style_hdr(ws1, 7, 9)
    ws1.row_dimensions[7].height = 28

    # Rows 8..10 link LIVE to tabs 2, 3, 4!
    sector_links = [
        ("Maritime Port Auxiliary Operations", "='Port Attribution'!I7", figures["step2_shortcuts"]["spline_gam_total"]),
        ("Off-Site Brine Recovery Network", "='Brine Recovery Loop'!K32", figures["step3_shortcuts"]["proc_only_total"]),
        ("Thermal Smelter and Refinery Stack Plumes", "='Stack Attribution'!J7", figures["step1_shortcuts"]["direct_ols_total"]),
    ]
    for idx_r, (sname, formula_ref, unadj_val) in enumerate(sector_links, 8):
        ws1.cell(idx_r, 1, sname)
        ws1.cell(idx_r, 2, formula_ref)
        ws1.cell(idx_r, 3, f"=RANK(B{idx_r},$B$8:$B$10,0)")
        ws1.cell(idx_r, 4, f'=IF(B{idx_r}>=$D$5,"Emergency Operational Cap",IF(B{idx_r}>=$C$5,"Primary Enforcement Order",IF(B{idx_r}>=$B$5,"Mandatory Abatement Plan","Routine Monitoring")))')
        ws1.cell(idx_r, 5, f"=IF(B{idx_r}>=$D$5,B{idx_r}-$D$5,IF(B{idx_r}>=$C$5,B{idx_r}-$C$5,IF(B{idx_r}>=$B$5,B{idx_r}-$B$5,B{idx_r})))")
        ws1.cell(idx_r, 6, f"=IF(B{idx_r}>=$D$5,0,IF(B{idx_r}>=$C$5,$D$5-B{idx_r},IF(B{idx_r}>=$B$5,$C$5-B{idx_r},$B$5-B{idx_r})))")
        ws1.cell(idx_r, 7, unadj_val)
        ws1.cell(idx_r, 8, f"=G{idx_r}-B{idx_r}")
        ws1.cell(idx_r, 9, f"=B{idx_r}/$B$11")
        _style_row(ws1, idx_r, 9, num_cols={2, 5, 6, 7, 8})
        ws1.cell(idx_r, 3).alignment = Alignment(horizontal="center")
        ws1.cell(idx_r, 9).number_format = "0.0%"
        ws1.cell(idx_r, 9).alignment = Alignment(horizontal="right")

    ws1.cell(11, 1, "Total Regulated Basin Exceedance")
    ws1.cell(11, 2, "=SUM(B8:B10)")
    ws1.cell(11, 3, "")
    ws1.cell(11, 4, "Lead: Maritime Port Auxiliary Operations")
    ws1.cell(11, 5, "")
    ws1.cell(11, 6, "")
    ws1.cell(11, 7, "=SUM(G8:G10)")
    ws1.cell(11, 8, "=G11-B11")
    ws1.cell(11, 9, "=SUM(I8:I10)")
    _style_row(ws1, 11, 9, bold=True, fill=tot_fill, num_cols={2, 7, 8})
    ws1.cell(11, 9).number_format = "0.0%"
    ws1.cell(11, 9).alignment = Alignment(horizontal="right")

    # Sub-basin summary table (Rows 14..24)
    ws1["A13"] = "CY2026 Sub-Basin Burden Breakdown (All Nine Regulated Units)"
    ws1["A13"].font = f_sec
    hdr_sub = ["Sector", "Unit Code", "Unit Name", "2026 Burden (t S-eq/yr)", "Low Band", "High Band", "Share of Sector"]
    for ci, h in enumerate(hdr_sub, 1):
        ws1.cell(14, ci, h)
    _style_hdr(ws1, 14, 7)

    sub_rows = [
        ("Maritime Port Auxiliary", "NGY-WP", "Nagoya West Pier", "='Port Attribution'!I4", figures["step2_port_bands"]["NGY-WP"], "$B$8"),
        ("Maritime Port Auxiliary", "YOK-CB", "Yokkaichi Container Basin", "='Port Attribution'!I5", figures["step2_port_bands"]["YOK-CB"], "$B$8"),
        ("Maritime Port Auxiliary", "MKW-BW", "Mikawa Bulk Wharf", "='Port Attribution'!I6", figures["step2_port_bands"]["MKW-BW"], "$B$8"),
        ("Off-Site Brine Recovery", "NCS", "Northern Chemical Synthesis Cluster", "='Brine Recovery Loop'!K29", figures["step3_cluster_bands"]["NCS"], "$B$9"),
        ("Off-Site Brine Recovery", "CSF", "Central Surface-Finishing Belt", "='Brine Recovery Loop'!K30", figures["step3_cluster_bands"]["CSF"], "$B$9"),
        ("Off-Site Brine Recovery", "SMT", "Southern Marine Tank-Cleaning Corridor", "='Brine Recovery Loop'!K31", figures["step3_cluster_bands"]["SMT"], "$B$9"),
        ("Thermal Stack Plumes", "YOK-SM1", "Yokkaichi North Smelter", "='Stack Attribution'!J4", figures["step1_complex_bands"]["YOK-SM1"], "$B$10"),
        ("Thermal Stack Plumes", "CHT-RF2", "Chita Bay Refinery", "='Stack Attribution'!J5", figures["step1_complex_bands"]["CHT-RF2"], "$B$10"),
        ("Thermal Stack Plumes", "KNR-CL3", "Kinuura Calcining Works", "='Stack Attribution'!J6", figures["step1_complex_bands"]["KNR-CL3"], "$B$10"),
    ]
    for offset, (sec_lbl, ucode, uname, fref, bnd, denom_cell) in enumerate(sub_rows):
        rr = 15 + offset
        ws1.cell(rr, 1, sec_lbl)
        ws1.cell(rr, 2, ucode)
        ws1.cell(rr, 3, uname)
        ws1.cell(rr, 4, fref)
        ws1.cell(rr, 5, bnd[0])
        ws1.cell(rr, 6, bnd[1])
        ws1.cell(rr, 7, f"=D{rr}/{denom_cell}")
        _style_row(ws1, rr, 7, num_cols={4, 5, 6})
        ws1.cell(rr, 7).number_format = "0.0%"
        ws1.cell(rr, 7).alignment = Alignment(horizontal="right")

    # Native Excel bar chart comparing Reconciled vs Unadjusted totals
    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "Reconciled vs Unadjusted CY2026 Sector Burdens (t S-eq/yr)"
    chart.y_axis.title = "t S-eq/yr"
    data_ref1 = Reference(ws1, min_col=2, min_row=7, max_row=10)
    data_ref2 = Reference(ws1, min_col=7, min_row=7, max_row=10)
    cats = Reference(ws1, min_col=1, min_row=8, max_row=10)
    chart.add_data(data_ref1, titles_from_data=True)
    chart.add_data(data_ref2, titles_from_data=True)
    chart.set_categories(cats)
    chart.width = 16
    chart.height = 9.5
    ws1.add_chart(chart, "A26")

    ws1.freeze_panes = "A8"
    for ci, wv in enumerate([36, 18, 12, 24, 16, 16, 18, 16, 14], 1):
        ws1.column_dimensions[get_column_letter(ci)].width = wv

    # ---------------- Sheet 2: Stack Attribution ----------------
    ws2 = wb.create_sheet("Stack Attribution")
    ws2.merge_cells("A1:J1")
    ws2["A1"] = "Sector A: Thermal Smelter and Refinery Stack Plume Attribution (CY2026)"
    ws2["A1"].fill = navy
    ws2["A1"].font = f_title
    ws2.row_dimensions[1].height = 24

    hdrs2 = [
        "Complex Code", "Complex Name", "Valid Blocks (2022-26)", "2026 Downwind Blocks",
        "Stage 1 Stoich. alpha", "Stage 2 Plume beta0", "Stage 2 Inv-Wind beta1",
        "2026 Causal Excess (ug/m3)", "k_deposition", "2026 Burden (t S-eq/yr)",
    ]
    for ci, h in enumerate(hdrs2, 1):
        ws2.cell(3, ci, h)
    _style_hdr(ws2, 3, 10)

    for idx_c, cfg in enumerate(core.COMPLEXES):
        rr = 4 + idx_c
        c = cfg["code"]
        sp = res["s1_params"][c]
        ws2.cell(rr, 1, c)
        ws2.cell(rr, 2, cfg["name"])
        ws2.cell(rr, 3, sp["n_valid"])
        ws2.cell(rr, 4, sp["n_2026_downwind"])
        ws2.cell(rr, 5, round(sp["alpha_hat"], 4))
        ws2.cell(rr, 6, round(sp["beta0_hat"], 4))
        ws2.cell(rr, 7, round(sp["beta1_hat"], 4))
        ws2.cell(rr, 8, round(sp["mean_causal_conc_2026"], 5))
        ws2.cell(rr, 9, sp["k_deposition"])
        ws2.cell(rr, 10, f"=H{rr}*I{rr}")
        _style_row(ws2, rr, 10, num_cols={5, 6, 7, 8, 9, 10})
        ws2.cell(rr, 3).number_format = "#,##0"
        ws2.cell(rr, 4).number_format = "#,##0"
        ws2.cell(rr, 5).number_format = "0.0000"
        ws2.cell(rr, 6).number_format = "0.0000"
        ws2.cell(rr, 7).number_format = "0.0000"
        ws2.cell(rr, 8).number_format = "0.0000"

    ws2.cell(7, 1, "Sector A Total")
    ws2.cell(7, 2, "Thermal Smelter and Refinery Stack Plumes")
    ws2.cell(7, 3, "=SUM(C4:C6)")
    ws2.cell(7, 4, "=SUM(D4:D6)")
    ws2.cell(7, 10, "=SUM(J4:J6)")
    _style_row(ws2, 7, 10, bold=True, fill=tot_fill, num_cols={10})
    ws2.cell(7, 3).number_format = "#,##0"
    ws2.cell(7, 4).number_format = "#,##0"

    ws2["A9"] = "Cross-Check Diagnostics: Off-Plume Zero-Plume Verification, Shutdown Variance Ratio, and Fuel-Sulfur Assay IV"
    ws2["A9"].font = f_sec
    hdr_d2 = ["Complex Code", "Off-Plume t(CEMS M)", "Off-Plume t(Throughput A)", "Shutdown Down/Off Var Ratio",
              "Feedstock Sulfur IV (t/yr)", "Direct OLS (t/yr)", "Cross-Wind DiD (t/yr)"]
    for ci, h in enumerate(hdr_d2, 1):
        ws2.cell(10, ci, h)
    _style_hdr(ws2, 10, 7)
    for idx_c, cfg in enumerate(core.COMPLEXES):
        rr = 11 + idx_c
        c = cfg["code"]
        dg = figures["step1_diagnostics"][c]
        ws2.cell(rr, 1, c)
        ws2.cell(rr, 2, dg["tM_off"])
        ws2.cell(rr, 3, dg["tA_off"])
        ws2.cell(rr, 4, dg["shutdown_var_ratio"])
        ws2.cell(rr, 5, figures["step1_iv_by_complex"][c])
        ws2.cell(rr, 6, figures["step1_shortcuts"]["direct_ols_by_complex"][c])
        ws2.cell(rr, 7, figures["step1_shortcuts"]["did_wind_by_complex"][c])
        _style_row(ws2, rr, 7, num_cols={2, 3, 4, 5, 6, 7})

    ws2.cell(14, 1, "Sector Total")
    ws2.cell(14, 5, "=SUM(E11:E13)")
    ws2.cell(14, 6, "=SUM(F11:F13)")
    ws2.cell(14, 7, "=SUM(G11:G13)")
    _style_row(ws2, 14, 7, bold=True, fill=tot_fill, num_cols={5, 6, 7})

    ws2.freeze_panes = "A4"
    for ci, wv in enumerate([14, 28, 16, 16, 16, 16, 16, 18, 13, 18], 1):
        ws2.column_dimensions[get_column_letter(ci)].width = wv

    # ---------------- Sheet 3: Port Attribution ----------------
    ws3 = wb.create_sheet("Port Attribution")
    ws3.merge_cells("A1:I1")
    ws3["A1"] = "Sector B: Commercial Maritime Port Auxiliary Boiler Attribution (CY2026)"
    ws3["A1"].fill = navy
    ws3["A1"].font = f_title
    ws3.row_dimensions[1].height = 24

    hdrs3 = [
        "Port Code", "Port Basin Name", "Post-2023 Valid Calls", "2026 Aux Load (MWh)",
        "Load Slope Change (MWh/pt)", "Harbor SOx Slope Change", "Marginal Intensity (ug/m3/MWh)",
        "k_port", "2026 Burden (t S-eq/yr)",
    ]
    for ci, h in enumerate(hdrs3, 1):
        ws3.cell(3, ci, h)
    _style_hdr(ws3, 3, 9)

    for idx_p, pcfg in enumerate(core.PORTS):
        rr = 4 + idx_p
        p = pcfg["code"]
        pp = res["s2_params"][p]
        ws3.cell(rr, 1, p)
        ws3.cell(rr, 2, pcfg["name"])
        ws3.cell(rr, 3, pp["n_post"])
        ws3.cell(rr, 4, round(pp["A_tot_2026_mwh"], 2))
        ws3.cell(rr, 5, round(pp["kink_A_post"], 5))
        ws3.cell(rr, 6, round(pp["kink_Y_post"], 5))
        ws3.cell(rr, 7, f"=F{rr}/E{rr}")
        ws3.cell(rr, 8, pp["k_port"])
        ws3.cell(rr, 9, f"=D{rr}*G{rr}*H{rr}")
        _style_row(ws3, rr, 9, num_cols={4, 5, 6, 7, 8, 9})
        ws3.cell(rr, 3).number_format = "#,##0"
        ws3.cell(rr, 5).number_format = "0.0000"
        ws3.cell(rr, 6).number_format = "0.0000"
        ws3.cell(rr, 7).number_format = "0.0000"
        ws3.cell(rr, 8).number_format = "0.000000"

    ws3.cell(7, 1, "Sector B Total")
    ws3.cell(7, 2, "Maritime Port Auxiliary Operations")
    ws3.cell(7, 3, "=SUM(C4:C6)")
    ws3.cell(7, 4, "=SUM(D4:D6)")
    ws3.cell(7, 9, "=SUM(I4:I6)")
    _style_row(ws3, 7, 9, bold=True, fill=tot_fill, num_cols={4, 9})
    ws3.cell(7, 3).number_format = "#,##0"

    ws3["A9"] = "Pre-2023 Historical Placebo, Continuity, and Unadjusted Model Rejection Diagnostics"
    ws3["A9"].font = f_sec
    hdr_d3 = ["Port Code", "Pre-2023 Load t-stat", "Pre-2023 SOx t-stat", "Post-2023 Level-Jump t",
              "Post-2023 Load Kink t", "OLS Kink Rejection Z", "Spline GAM (t/yr)", "Direct OLS (t/yr)"]
    for ci, h in enumerate(hdr_d3, 1):
        ws3.cell(10, ci, h)
    _style_hdr(ws3, 10, 8)
    for idx_p, pcfg in enumerate(core.PORTS):
        rr = 11 + idx_p
        p = pcfg["code"]
        dg = figures["step2_diagnostics"][p]
        ws3.cell(rr, 1, p)
        ws3.cell(rr, 2, dg["tA_pre"])
        ws3.cell(rr, 3, dg["tY_pre"])
        ws3.cell(rr, 4, dg["t_jump"])
        ws3.cell(rr, 5, dg["tA_post"])
        ws3.cell(rr, 6, dg["ols_kink_z"])
        ws3.cell(rr, 7, figures["step2_shortcuts"]["spline_gam_by_port"][p])
        ws3.cell(rr, 8, figures["step2_shortcuts"]["direct_ols_by_port"][p])
        _style_row(ws3, rr, 8, num_cols={2, 3, 4, 5, 6, 7, 8})
    ws3.cell(14, 1, "Sector Total")
    ws3.cell(14, 7, "=SUM(G11:G13)")
    ws3.cell(14, 8, "=SUM(H11:H13)")
    _style_row(ws3, 14, 8, bold=True, fill=tot_fill, num_cols={7, 8})

    ws3.freeze_panes = "A4"
    for ci, wv in enumerate([14, 28, 16, 18, 18, 18, 20, 12, 18], 1):
        ws3.column_dimensions[get_column_letter(ci)].width = wv

    # ---------------- Sheet 4: Brine Recovery Loop ----------------
    ws4 = wb.create_sheet("Brine Recovery Loop")
    ws4.merge_cells("A1:K1")
    ws4["A1"] = "Sector C: 23-Node Industrial Brine Waste and Commercial Secondary-Reagent Mass Balance (CY2026)"
    ws4["A1"].fill = navy
    ws4["A1"].font = f_title
    ws4.row_dimensions[1].height = 24

    hdrs4 = [
        "Node Code", "Cluster / Group", "Opening Stock (t)", "Closing Stock (t)",
        "Permanent Retention (t)", "Direct Bay Outfall (t)", "Outbound Transfers (t)",
        "Inbound Transfers (t)", "Recovered Net Virgin Input (t)", "Coupled Outfall Share",
        "Attributed Bay Outfall (t)",
    ]
    for ci, h in enumerate(hdrs4, 1):
        ws4.cell(3, ci, h)
    _style_hdr(ws4, 3, 11)

    bd = res["basin"]["brine"]
    F_full = bd["F_full"]
    out_sum = F_full.sum(axis=1)
    in_sum = F_full.sum(axis=0)
    for idx_n, ncode in enumerate(bd["nodes"]):
        rr = 4 + idx_n
        cl_code = NODE_META[ncode][2]
        ws4.cell(rr, 1, ncode)
        ws4.cell(rr, 2, cl_code)
        ws4.cell(rr, 3, round(float(bd["S_open"][idx_n]), 6))
        ws4.cell(rr, 4, round(float(bd["S_close"][idx_n]), 6))
        ws4.cell(rr, 5, round(float(bd["q_abs"][idx_n]), 6))
        ws4.cell(rr, 6, round(float(bd["o_bay"][idx_n]), 6))
        ws4.cell(rr, 7, round(float(out_sum[idx_n]), 6))
        ws4.cell(rr, 8, round(float(in_sum[idx_n]), 6))
        # Exact mass-balance virgin recovery formula
        ws4.cell(rr, 9, f"=MAX(0,(D{rr}-C{rr})+E{rr}+F{rr}+G{rr}-H{rr})")
        ws4.cell(rr, 10, round(float(bd["f_bay_true"][idx_n]), 6))
        ws4.cell(rr, 11, f"=I{rr}*J{rr}")
        _style_row(ws4, rr, 11, num_cols={3, 4, 5, 6, 7, 8, 9, 11})
        ws4.cell(rr, 10).number_format = "0.0000"
        ws4.cell(rr, 10).alignment = Alignment(horizontal="right")

    ws4["A28"] = "Regulated Cluster Attribution Summary (Live SUMIF Reconciliation)"
    ws4["A28"].font = f_sec
    for ci, (cl_code, cl_name) in enumerate([
        ("NCS", "Northern Chemical Synthesis Cluster"),
        ("CSF", "Central Surface-Finishing Belt"),
        ("SMT", "Southern Marine Tank-Cleaning Corridor"),
    ]):
        rr = 29 + ci
        ws4.cell(rr, 1, cl_code)
        ws4.cell(rr, 2, cl_name)
        ws4.cell(rr, 9, f'=SUMIF($B$4:$B$26,"{cl_code}",$I$4:$I$26)')
        ws4.cell(rr, 11, f'=SUMIF($B$4:$B$26,"{cl_code}",$K$4:$K$26)')
        _style_row(ws4, rr, 11, num_cols={9, 11})

    ws4.cell(32, 1, "Sector C Total")
    ws4.cell(32, 2, "Off-Site Brine Recovery Network (Regulated Clusters)")
    ws4.cell(32, 9, "=SUM(I29:I31)")
    ws4.cell(32, 11, "=SUM(K29:K31)")
    _style_row(ws4, 32, 11, bold=True, fill=tot_fill, num_cols={9, 11})

    ws4.cell(33, 1, "EXTERNAL")
    ws4.cell(33, 2, "Off-Basin External Industrial Generators (EXT-01 to EXT-05)")
    ws4.cell(33, 9, '=SUMIF($B$4:$B$26,"EXTERNAL",$I$4:$I$26)')
    ws4.cell(33, 11, '=SUMIF($B$4:$B$26,"EXTERNAL",$K$4:$K$26)')
    _style_row(ws4, 33, 11, num_cols={9, 11})

    ws4.cell(34, 1, "OPEN_STOCK")
    ws4.cell(34, 2, "Opening Tank Inventory Carryover Attributed to Bay Outfall")
    ws4.cell(34, 11, "=SUMPRODUCT(C4:C26,J4:J26)")
    _style_row(ws4, 34, 11, num_cols={11})

    ws4.cell(35, 1, "BASIN_CHECK")
    ws4.cell(35, 2, "Total Attributed Bay Outfall (Exact Match to Observed Outfall =SUM(F4:F26))")
    ws4.cell(35, 6, "=SUM(F4:F26)")
    ws4.cell(35, 11, "=K32+K33+K34")
    _style_row(ws4, 35, 11, bold=True, fill=accent_fill, num_cols={6, 11})

    ws4.freeze_panes = "A4"
    for ci, wv in enumerate([13, 38, 15, 15, 18, 17, 17, 17, 20, 16, 18], 1):
        ws4.column_dimensions[get_column_letter(ci)].width = wv

    # ---------------- Sheet 5: Alternative Estimates ----------------
    ws5 = wb.create_sheet("Alternative Estimates")
    ws5.merge_cells("A1:G1")
    ws5["A1"] = "Comparison of Defensible Specification Variants and Rejected Unadjusted Benchmarks"
    ws5["A1"].fill = navy
    ws5["A1"].font = f_title
    ws5.row_dimensions[1].height = 24

    hdrs5 = ["Sector", "Specification / Benchmark", "Status", "Unit 1 (t/yr)", "Unit 2 (t/yr)", "Unit 3 (t/yr)", "Sector Total (t/yr)"]
    for ci, h in enumerate(hdrs5, 1):
        ws5.cell(3, ci, h)
    _style_hdr(ws5, 3, 7)

    s1, s2, s3 = res["s1"], res["s2"], res["s3"]
    alt_rows = [
        ("Stack Plumes", "Primary closed-duct wind-interacted attribution", "Primary",
         s1["by_complex"]["YOK-SM1"]["golden"], s1["by_complex"]["CHT-RF2"]["golden"], s1["by_complex"]["KNR-CL3"]["golden"]),
        ("Stack Plumes", "Exogenous feedstock fuel-sulfur assay 2SLS IV", "Valid variant",
         s1["by_complex"]["YOK-SM1"]["iv_check"], s1["by_complex"]["CHT-RF2"]["iv_check"], s1["by_complex"]["KNR-CL3"]["iv_check"]),
        ("Stack Plumes", "4-quartile wind-stratified attribution", "Valid variant",
         s1["by_complex"]["YOK-SM1"]["family"][7], s1["by_complex"]["CHT-RF2"]["family"][7], s1["by_complex"]["KNR-CL3"]["family"][7]),
        ("Stack Plumes", "Direct throughput OLS (omitting CEMS stack stream)", "Rejected",
         s1["by_complex"]["YOK-SM1"]["shortcuts"]["direct_ols"], s1["by_complex"]["CHT-RF2"]["shortcuts"]["direct_ols"], s1["by_complex"]["KNR-CL3"]["shortcuts"]["direct_ols"]),
        ("Stack Plumes", "Downwind minus off-plume cross-wind DiD", "Rejected",
         s1["by_complex"]["YOK-SM1"]["shortcuts"]["did_wind"], s1["by_complex"]["CHT-RF2"]["shortcuts"]["did_wind"], s1["by_complex"]["KNR-CL3"]["shortcuts"]["did_wind"]),
        ("Port Auxiliary", "Primary local quadratic slope-change estimator (h=46, tri)", "Primary",
         s2["by_port"]["NGY-WP"]["golden"], s2["by_port"]["YOK-CB"]["golden"], s2["by_port"]["MKW-BW"]["golden"]),
        ("Port Auxiliary", "2021-2026 Global Quadratic Difference-in-Kinks", "Valid variant",
         s2["by_port"]["NGY-WP"]["family"][10], s2["by_port"]["YOK-CB"]["family"][10], s2["by_port"]["MKW-BW"]["family"][10]),
        ("Port Auxiliary", "2021-2026 Local Quadratic Difference-in-Kinks (h=46, tri)", "Valid variant",
         s2["by_port"]["NGY-WP"]["family"][2], s2["by_port"]["YOK-CB"]["family"][2], s2["by_port"]["MKW-BW"]["family"][2]),
        ("Port Auxiliary", "Flexible spline GAM absorbing 80.0 threshold", "Rejected",
         s2["by_port"]["NGY-WP"]["shortcuts"]["spline_gam"], s2["by_port"]["YOK-CB"]["shortcuts"]["spline_gam"], s2["by_port"]["MKW-BW"]["shortcuts"]["spline_gam"]),
        ("Port Auxiliary", "Direct post-2023 OLS controlling for thermal index", "Rejected",
         s2["by_port"]["NGY-WP"]["shortcuts"]["direct_ols"], s2["by_port"]["YOK-CB"]["shortcuts"]["direct_ols"], s2["by_port"]["MKW-BW"]["shortcuts"]["direct_ols"]),
        ("Port Auxiliary", "Global linear unlocalized slope ratio (omitting curvature)", "Rejected",
         s2["by_port"]["NGY-WP"]["shortcuts"]["global_lin_rkd"], s2["by_port"]["YOK-CB"]["shortcuts"]["global_lin_rkd"], s2["by_port"]["MKW-BW"]["shortcuts"]["global_lin_rkd"]),
        ("Brine Recovery", "Primary coupled 23-node pool-basis mass conservation", "Primary",
         s3["by_cluster"]["NCS"]["golden"], s3["by_cluster"]["CSF"]["golden"], s3["by_cluster"]["SMT"]["golden"]),
        ("Brine Recovery", "Steady-state net-outflow coupled basis", "Valid variant",
         s3["by_cluster"]["NCS"]["family"][1], s3["by_cluster"]["CSF"]["family"][1], s3["by_cluster"]["SMT"]["family"][1]),
        ("Brine Recovery", "Seeded stochastic absorbing-walk verification (60k, seed 2026)", "Valid variant",
         s3["by_cluster"]["NCS"]["family"][11], s3["by_cluster"]["CSF"]["family"][11], s3["by_cluster"]["SMT"]["family"][11]),
        ("Brine Recovery", "Processor-only waste-manifest chain (omitting reagent returns)", "Rejected",
         s3["by_cluster"]["NCS"]["shortcuts"]["proc_only"], s3["by_cluster"]["CSF"]["shortcuts"]["proc_only"], s3["by_cluster"]["SMT"]["shortcuts"]["proc_only"]),
        ("Brine Recovery", "Naive reagent subtraction without coupled facility-hub loop", "Rejected",
         s3["by_cluster"]["NCS"]["shortcuts"]["naive_reagent_net"], s3["by_cluster"]["CSF"]["shortcuts"]["naive_reagent_net"], s3["by_cluster"]["SMT"]["shortcuts"]["naive_reagent_net"]),
    ]
    for idx_a, (sec, desc, st, u1, u2, u3) in enumerate(alt_rows):
        rr = 4 + idx_a
        ws5.cell(rr, 1, sec)
        ws5.cell(rr, 2, desc)
        ws5.cell(rr, 3, st)
        ws5.cell(rr, 4, round(u1, 2))
        ws5.cell(rr, 5, round(u2, 2))
        ws5.cell(rr, 6, round(u3, 2))
        ws5.cell(rr, 7, f"=SUM(D{rr}:F{rr})")
        _style_row(ws5, rr, 7, bold=(st == "Primary"), fill=(accent_fill if st == "Primary" else None), num_cols={4, 5, 6, 7})

    ws5.freeze_panes = "A4"
    for ci, wv in enumerate([16, 54, 14, 14, 14, 14, 18], 1):
        ws5.column_dimensions[get_column_letter(ci)].width = wv

    # ---------------- Sheet 6: Sources and QA ----------------
    ws6 = wb.create_sheet("Sources and QA")
    ws6.merge_cells("A1:E1")
    ws6["A1"] = "Archive Inventory, Quality-Assurance Exclusions, and Scope Reconciliation"
    ws6["A1"].fill = navy
    ws6["A1"].font = f_title
    ws6.row_dimensions[1].height = 24

    hdrs6 = ["Archive File", "Scope Status", "Total Rows / Records", "Valid Operational Records", "QA Exclusions / Handling"]
    for ci, h in enumerate(hdrs6, 1):
        ws6.cell(3, ci, h)
    _style_hdr(ws6, 3, 5)

    qa_rows = [
        ("ise_mikawa_monitoring_notice_2026.pdf", "In Scope", 2, 2, "Compliance Memorandum IMB-2026-09: CY2026 JST cutoff, attribution definitions, lower-inclusive bands 45/125/195"),
        ("basin_facility_and_monitor_registry.html", "In Scope", 29, 29, "Bearings, k_deposition, clock zones (UTC/JST), CEMS units, k_port, 23 nodes, QA codes, marine carriers"),
        ("airshed_stack_and_corridor_hourly_2022_2026.csv", "In Scope", figures["qa_exclusions"]["stack_total_rows"], figures["conformed_record_counts"]["stack_valid_rows"],
         f"Excluded {figures['qa_exclusions']['CAL_ZERO']} CAL_ZERO and {figures['qa_exclusions']['SPAN_CHECK']} SPAN_CHECK; aligned CHT-RF2 UTC->JST; converted mg/Nm3->kg/block"),
        ("feedstock_fuel_sulfur_assays_2022_2026.xml", "In Scope", 783, 783, "Weekly feedstock sulfur wt% and discharge port joined by (complex_code, lot_code)"),
        ("port_vessel_berth_emissions_2021_2026.csv", "In Scope", figures["qa_exclusions"]["port_total_rows"], figures["conformed_record_counts"]["port_valid_calls"],
         f"Excluded {figures['qa_exclusions']['MAINTENANCE_HOLD']} MAINTENANCE_HOLD non-operational berth records"),
        ("port_rebate_schedule_bulletin_2023.txt", "In Scope", 1, 1, "Circular IMPA-2023-SP progressive rebate commencing at berth thermal index 80.0 (2023-01-01)"),
        ("industrial_waste_manifests_2026.tsv", "In Scope", figures["qa_exclusions"]["waste_total_rows"], figures["conformed_record_counts"]["waste_completed_manifests"],
         f"Excluded {figures['qa_exclusions']['VOID_MANIFEST']} VOID_MANIFEST revisions; converted m3 * kg/m3 / 1,000 -> t S-eq"),
        ("secondary_reagent_supply_ledger_2026.ndjson", "In Scope", figures["conformed_record_counts"]["reagent_accepted_deliveries"], figures["conformed_record_counts"]["reagent_accepted_deliveries"],
         "All commercial regenerated reagent returns HUB -> Sector-C converted via wet_t * wt_pct / 100"),
        ("recovery_hub_tank_and_outfall_balances_2026.xlsx", "In Scope", 23, 23, "Annual opening/closing stock, retention, and coastal outfall across all 23 nodes"),
        ("coastal_meteorology_synoptic_2021_2026.csv", "In Scope", 2191, 2191, "Daily regional Tokai synoptic weather archive (incl. 2024-02-29 leap day)"),
        ("ise_bay_fishery_catch_landings_2025_2026.xlsx", "Excluded", 96, 0, "Non-industrial aquaculture/fishery landings outside regulated compliance scope"),
        ("prefectural_coastal_ferry_timetables_2026.txt", "Excluded", 2, 0, "Non-industrial passenger ferry summary outside regulated compliance scope"),
    ]
    for idx_q, row_vals in enumerate(qa_rows):
        rr = 4 + idx_q
        for ci, val in enumerate(row_vals, 1):
            ws6.cell(rr, ci, val)
        _style_row(ws6, rr, 5)
        ws6.cell(rr, 3).number_format = "#,##0"
        ws6.cell(rr, 4).number_format = "#,##0"
        ws6.cell(rr, 3).alignment = Alignment(horizontal="right")
        ws6.cell(rr, 4).alignment = Alignment(horizontal="right")

    ws6.freeze_panes = "A4"
    for ci, wv in enumerate([44, 12, 18, 22, 66], 1):
        ws6.column_dimensions[get_column_letter(ci)].width = wv

    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path,
        creator="Taro Nishimura",
        last_by="Taro Nishimura",
        created="2027-01-06T01:12:00Z",
        modified="2027-01-06T06:48:00Z",
        title="IMCABIB FY2027 Sulfur-Equivalent Exceedance Bridge Workbook",
        excel=True,
        company=ORG_NAME,
    )


def _save_fig_clean(fig, path):
    """Save PNG with zero matplotlib software metadata chunks (audit_containers hygiene)."""
    fig.savefig(path, dpi=180, bbox_inches="tight", facecolor="white", metadata={"Software": None})
    plt.close(fig)


def _build_golden_pptx(res, figures, pptx_path):
    """Build concise 8-slide 16:9 briefing deck opening on Slide 1 with exact ranking & FY2027 lead."""
    work_img = tempfile.mkdtemp(prefix="imcabib-charts-")
    try:
        # Chart 1: Reconciled vs Unadjusted Sector Bridge
        fig, ax = plt.subplots(figsize=(7.6, 4.1))
        labels = ["Maritime Port\nAuxiliary", "Off-Site Brine\nRecovery", "Thermal Stack\nPlumes"]
        rec_vals = [figures["step2_sector_total"], figures["step3_sector_total"], figures["step1_sector_total"]]
        unadj_vals = [
            figures["step2_shortcuts"]["spline_gam_total"],
            figures["step3_shortcuts"]["proc_only_total"],
            figures["step1_shortcuts"]["direct_ols_total"],
        ]
        y = np.arange(len(labels))
        h = 0.34
        ax.barh(y + h / 2, rec_vals, height=h, color="#1B365D", label="Reconciled Burden")
        ax.barh(y - h / 2, unadj_vals, height=h, color="#B0BEC5", label="Unadjusted Benchmark")
        for line_x, col_l, lbl_l in [(45, "#2E7D32", "45 (Abatement)"), (125, "#E65100", "125 (Primary Order)"), (195, "#B71C1C", "195 (Emerg. Cap)")]:
            ax.axvline(line_x, color=col_l, linestyle="--", linewidth=1.2, alpha=0.85)
            ax.text(line_x + 2, 2.48, lbl_l, color=col_l, fontsize=8, fontweight="bold")
        for i_v, (rv, uv) in enumerate(zip(rec_vals, unadj_vals)):
            ax.text(rv + 3, y[i_v] + h / 2, f"{rv:.1f}", va="center", fontsize=9, fontweight="bold", color="#1B365D")
            ax.text(uv + 3, y[i_v] - h / 2, f"{uv:.1f}", va="center", fontsize=8.5, color="#546E7A")
        ax.set_yticks(y)
        ax.set_yticklabels(labels, fontsize=9.5, fontweight="bold")
        ax.invert_yaxis()
        ax.set_xlim(0, 265)
        ax.set_xlabel("CY2026 Sulfur-Equivalent Exceedance Burden (t S-eq/yr)", fontsize=9.5)
        ax.legend(loc="lower right", frameon=True, fontsize=8.5)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        c1_path = os.path.join(work_img, "c1_bridge.png")
        _save_fig_clean(fig, c1_path)

        # Chart 2: Step 1 Complexes (Front-Door vs Feedstock IV vs Direct OLS / DiD)
        fig, ax = plt.subplots(figsize=(7.2, 3.9))
        clabs = ["Yokkaichi North\n(YOK-SM1)", "Chita Bay\n(CHT-RF2)", "Kinuura Works\n(KNR-CL3)"]
        codes1 = ["YOK-SM1", "CHT-RF2", "KNR-CL3"]
        x = np.arange(3)
        w = 0.21
        ax.bar(x - 1.5 * w, [figures["step1_complex_burdens"][c] for c in codes1], w, color="#1B365D", label="Closed-Duct Reconciled")
        ax.bar(x - 0.5 * w, [figures["step1_iv_by_complex"][c] for c in codes1], w, color="#2B6CB0", label="Fuel-Sulfur Assay IV")
        ax.bar(x + 0.5 * w, [figures["step1_shortcuts"]["did_wind_by_complex"][c] for c in codes1], w, color="#90A4AE", label="Cross-Wind DiD")
        ax.bar(x + 1.5 * w, [figures["step1_shortcuts"]["direct_ols_by_complex"][c] for c in codes1], w, color="#CFD8DC", label="Direct Throughput OLS")
        ax.set_xticks(x)
        ax.set_xticklabels(clabs, fontsize=9)
        ax.set_ylabel("2026 Stack Burden (t S-eq/yr)", fontsize=9)
        ax.set_title("Thermal Complex Plume Attribution vs Confounded Benchmarks", fontsize=10, fontweight="bold")
        ax.legend(fontsize=8, ncol=2)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        c2_path = os.path.join(work_img, "c2_stack.png")
        _save_fig_clean(fig, c2_path)

        # Chart 3: Step 2 Port Rebate Kink Profile (Nagoya West Pier pre-2023 vs post-2023)
        pd1 = res["basin"]["port"]["NGY-WP"]
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.6, 3.7))
        bins_v = np.linspace(40.0, 120.0, 21)
        mids_v = 0.5 * (bins_v[:-1] + bins_v[1:])
        for post_flag, lbl, col, mk in [(0, "Pre-2023 (Flat Tariff)", "#78909C", "o"), (1, "2023-2026 (Rebate >80)", "#1B365D", "s")]:
            m_f = pd1["post"] == post_flag
            a_means, y_means = [], []
            for b0, b1 in zip(bins_v[:-1], bins_v[1:]):
                mb = m_f & (pd1["V"] >= b0) & (pd1["V"] < b1)
                a_means.append(np.mean(pd1["A"][mb]))
                y_means.append(np.mean(pd1["Y"][mb]))
            ax1.plot(mids_v, a_means, marker=mk, markersize=4, linewidth=1.6, color=col, label=lbl)
            ax2.plot(mids_v, y_means, marker=mk, markersize=4, linewidth=1.6, color=col, label=lbl)
        for ax_i, ylab, ttl in [(ax1, "Aux Boiler Firing (MWh/call)", "Auxiliary Load Slope Change"), (ax2, "Harbor Ambient SOx (ug/m3)", "Harbor Concentration Slope Change")]:
            ax_i.axvline(80.0, color="#C62828", linestyle="--", linewidth=1.2)
            ax_i.set_xlabel("berth_thermal_index", fontsize=8.5)
            ax_i.set_ylabel(ylab, fontsize=8.5)
            ax_i.set_title(ttl, fontsize=9.5, fontweight="bold")
            ax_i.spines["top"].set_visible(False)
            ax_i.spines["right"].set_visible(False)
        ax1.legend(fontsize=7.5, loc="lower right")
        fig.suptitle("Nagoya West Pier (NGY-WP): Continuous Slope Bend at Index 80.0", fontsize=10, fontweight="bold")
        fig.tight_layout()
        c3_path = os.path.join(work_img, "c3_port.png")
        _save_fig_clean(fig, c3_path)

        # Chart 4: Step 3 Brine Recovery Clusters (Coupled vs Processor-Only vs Naive Net)
        fig, ax = plt.subplots(figsize=(7.2, 3.8))
        b_codes = ["NCS", "CSF", "SMT"]
        b_lbls = ["Northern Chemical\n(NCS)", "Central Surface\n(CSF)", "Southern Marine\n(SMT)"]
        x = np.arange(3)
        w = 0.25
        ax.bar(x - w, [figures["step3_cluster_burdens"][c] for c in b_codes], w, color="#1B365D", label="Coupled 23-Node Reconciled")
        ax.bar(x, [figures["step3_shortcuts"]["proc_only_by_cluster"][c] for c in b_codes], w, color="#B0BEC5", label="Processor-Only Waste Chain")
        ax.bar(x + w, [res["s3"]["by_cluster"][c]["shortcuts"]["naive_reagent_net"] for c in b_codes], w, color="#90CAF9", label="Uncoupled Reagent Subtraction")
        ax.set_xticks(x)
        ax.set_xticklabels(b_lbls, fontsize=9)
        ax.set_ylabel("Attributed Bay Outfall (t S-eq/yr)", fontsize=9)
        ax.set_title("Brine Cluster Attribution: Coupled Loop vs Partial Balances", fontsize=10, fontweight="bold")
        ax.legend(fontsize=8)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        c4_path = os.path.join(work_img, "c4_brine.png")
        _save_fig_clean(fig, c4_path)

        # Chart 5: Robustness range across 12 defensible variants per sector
        fig, ax = plt.subplots(figsize=(7.4, 3.7))
        sec_names = ["Maritime Port Auxiliary", "Off-Site Brine Recovery", "Thermal Stack Plumes"]
        fams = [res["s2"]["family_total"], res["s3"]["family_total"], res["s1"]["family_total"]]
        golds = [figures["step2_sector_total"], figures["step3_sector_total"], figures["step1_sector_total"]]
        ypos = np.arange(3)
        for i_s in range(3):
            lo_s, hi_s = min(fams[i_s]), max(fams[i_s])
            ax.plot([lo_s, hi_s], [ypos[i_s], ypos[i_s]], color="#1B365D", linewidth=6, solid_capstyle="round")
            ax.scatter(fams[i_s], [ypos[i_s]] * len(fams[i_s]), color="#42A5F5", s=24, zorder=4)
            ax.scatter([golds[i_s]], [ypos[i_s]], color="#FF6F00", s=55, zorder=5)
            ax.text(hi_s + 3, ypos[i_s], f"{lo_s:.1f}-{hi_s:.1f} t/yr", va="center", fontsize=8.5, fontweight="bold")
        for lx, lc in [(45, "#2E7D32"), (125, "#E65100"), (195, "#B71C1C")]:
            ax.axvline(lx, color=lc, linestyle="--", linewidth=1.2)
        ax.set_yticks(ypos)
        ax.set_yticklabels(sec_names, fontsize=9.5, fontweight="bold")
        ax.invert_yaxis()
        ax.set_xlim(25, 225)
        ax.set_xlabel("CY2026 Sector Total Range Across Defensible Specifications (t S-eq/yr)", fontsize=9)
        ax.set_title("Full Specification Robustness: Zero Threshold Crossings or Rank Flips", fontsize=10, fontweight="bold")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        c5_path = os.path.join(work_img, "c5_robust.png")
        _save_fig_clean(fig, c5_path)

        # Build 16:9 PowerPoint presentation
        prs = Presentation()
        prs.slide_width = Inches(13.333)
        prs.slide_height = Inches(7.5)
        blank = prs.slide_layouts[6]
        C_NAVY = PptxRGB(0x1B, 0x36, 0x5D)
        C_SLATE = PptxRGB(0x33, 0x4E, 0x68)
        C_LIGHT = PptxRGB(0xF0, 0xF4, 0xF8)
        C_WHITE = PptxRGB(0xFF, 0xFF, 0xFF)
        C_TEXT = PptxRGB(0x1F, 0x29, 0x33)

        def _add_header(slide, title_txt, sub_txt, page_num):
            bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.95))
            bar.fill.solid()
            bar.fill.fore_color.rgb = C_NAVY
            bar.line.fill.background()
            tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.12), Inches(12.2), Inches(0.5))
            p = tb.text_frame.paragraphs[0]
            p.text = title_txt
            p.font.name = "Calibri"
            p.font.size = PptxPt(22)
            p.font.bold = True
            p.font.color.rgb = C_WHITE
            sb = slide.shapes.add_textbox(Inches(0.55), Inches(0.56), Inches(12.2), Inches(0.32))
            sp = sb.text_frame.paragraphs[0]
            sp.text = sub_txt
            sp.font.name = "Calibri"
            sp.font.size = PptxPt(11.5)
            sp.font.color.rgb = PptxRGB(0xD9, 0xE2, 0xEC)
            ft = slide.shapes.add_textbox(Inches(0.55), Inches(7.12), Inches(12.2), Inches(0.28))
            fp = ft.text_frame.paragraphs[0]
            fp.text = f"IMCABIB FY2027 Ministerial Enforcement Briefing  |  Slide {page_num} of 8"
            fp.font.name = "Calibri"
            fp.font.size = PptxPt(9.5)
            fp.font.color.rgb = C_SLATE

        def _add_bullets(slide, left, top, width, height, items, font_pt=12.5):
            tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
            tf = tb.text_frame
            tf.word_wrap = True
            for i_b, txt in enumerate(items):
                p = tf.paragraphs[0] if i_b == 0 else tf.add_paragraph()
                p.text = f"- {txt}"
                p.font.name = "Calibri"
                p.font.size = PptxPt(font_pt)
                p.font.color.rgb = C_TEXT
                p.space_after = PptxPt(8)

        # Live diagnostic ranges for slides
        s1_d = figures["step1_diagnostics"]
        s2_d = figures["step2_diagnostics"]
        min_margin = min(
            figures["statutory_margins"]["port_above_125"],
            figures["statutory_margins"]["port_below_195"],
            figures["statutory_margins"]["brine_above_45"],
            figures["statutory_margins"]["brine_below_125"],
            figures["statutory_margins"]["stack_above_45"],
            figures["statutory_margins"]["stack_below_125"],
        )
        max_tm = max(abs(s1_d[c]["tM_off"]) for c in codes1)
        ta_lo = min(s1_d[c]["tA_off"] for c in codes1)
        ta_hi = max(s1_d[c]["tA_off"] for c in codes1)
        vr_lo = min(s1_d[c]["shutdown_var_ratio"] for c in codes1)
        vr_hi = max(s1_d[c]["shutdown_var_ratio"] for c in codes1)
        p_codes = ["NGY-WP", "YOK-CB", "MKW-BW"]
        pre_max = figures["reference_constants"]["step2_pre_placebo_max_abs_t"]
        tA_post_lo = min(s2_d[p]["tA_post"] for p in p_codes)
        tA_post_hi = max(s2_d[p]["tA_post"] for p in p_codes)
        z_lo = min(s2_d[p]["ols_kink_z"] for p in p_codes)
        z_hi = max(s2_d[p]["ols_kink_z"] for p in p_codes)
        r2_avg = sum(s2_d[p]["r2_gam"] for p in p_codes) / 3.0

        # Slide 1: Decision Lead & Sector Ranking
        sl1 = prs.slides.add_slide(blank)
        _add_header(
            sl1,
            "FY2027 Primary Enforcement Lead: Maritime Port Auxiliary Operations",
            "Ise-Mikawa Bay CY2026 Sulfur-Equivalent Exceedance Reconciliation and Statutory Classification",
            1,
        )
        box = sl1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.22), Inches(12.2), Inches(1.05))
        box.fill.solid()
        box.fill.fore_color.rgb = C_LIGHT
        box.line.color.rgb = C_NAVY
        b_tb = sl1.shapes.add_textbox(Inches(0.75), Inches(1.32), Inches(11.8), Inches(0.88))
        b_tf = b_tb.text_frame
        b_tf.word_wrap = True
        bp = b_tf.paragraphs[0]
        bp.text = (
            f"DECISION: Designate Maritime Port Auxiliary Operations as FY2027 Primary Enforcement Lead "
            f"({figures['step2_sector_total']:.2f} t S-eq/yr; Primary Enforcement Order). "
            f"Assign Off-Site Brine Recovery Network ({figures['step3_sector_total']:.2f} t S-eq/yr, Rank 2) and "
            f"Thermal Smelter and Refinery Stack Plumes ({figures['step1_sector_total']:.2f} t S-eq/yr, Rank 3) "
            f"to Mandatory Abatement Plans."
        )
        bp.font.name = "Calibri"
        bp.font.size = PptxPt(14)
        bp.font.bold = True
        bp.font.color.rgb = C_NAVY

        tbl_s = sl1.shapes.add_table(4, 6, Inches(0.55), Inches(2.55), Inches(12.2), Inches(2.3)).table
        t_hdrs = ["Rank", "Regulated Source Sector", "2026 Burden (t S-eq/yr)", "Statutory Action Band", "Compliance Margins", "Unadjusted Benchmark"]
        for ci, h in enumerate(t_hdrs):
            cell = tbl_s.cell(0, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = C_NAVY
            p = cell.text_frame.paragraphs[0]
            p.text = h
            p.font.name = "Calibri"
            p.font.size = PptxPt(11)
            p.font.bold = True
            p.font.color.rgb = C_WHITE
        t_data = [
            ["#1 (Lead)", "Maritime Port Auxiliary Operations", f"{figures['step2_sector_total']:.2f}", "Primary Enforcement Order",
             f"+{figures['statutory_margins']['port_above_125']:.2f} above 125 / -{figures['statutory_margins']['port_below_195']:.2f} below 195",
             f"{figures['step2_shortcuts']['spline_gam_total']:.2f} (Spline GAM)"],
            ["#2", "Off-Site Brine Recovery Network", f"{figures['step3_sector_total']:.2f}", "Mandatory Abatement Plan",
             f"+{figures['statutory_margins']['brine_above_45']:.2f} above 45 / -{figures['statutory_margins']['brine_below_125']:.2f} below 125",
             f"{figures['step3_shortcuts']['proc_only_total']:.2f} (Processor-Only)"],
            ["#3", "Thermal Smelter and Refinery Stack Plumes", f"{figures['step1_sector_total']:.2f}", "Mandatory Abatement Plan",
             f"+{figures['statutory_margins']['stack_above_45']:.2f} above 45 / -{figures['statutory_margins']['stack_below_125']:.2f} below 125",
             f"{figures['step1_shortcuts']['direct_ols_total']:.2f} (Direct OLS)"],
        ]
        for ri, rvals in enumerate(t_data, 1):
            for ci, val in enumerate(rvals):
                cell = tbl_s.cell(ri, ci)
                if ri == 1:
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = PptxRGB(0xEB, 0xF4, 0xFA)
                p = cell.text_frame.paragraphs[0]
                p.text = val
                p.font.name = "Calibri"
                p.font.size = PptxPt(10.5)
                p.font.bold = (ri == 1 and ci <= 3)
                p.font.color.rgb = C_TEXT

        _add_bullets(sl1, 0.55, 5.15, 12.2, 1.75, [
            f"Total reconciled regulated CY2026 exceedance across all nine sub-basin units is {figures['sector_totals_reconciled']['all_three_total']:.2f} t S-eq/yr.",
            f"Unadjusted regressions and single-ledger balances invert the ranking completely, placing Brine Recovery (#1, {figures['step3_shortcuts']['proc_only_total']:.1f} t/yr) and Thermal Stacks (#2, {figures['step1_shortcuts']['direct_ols_total']:.1f} t/yr) ahead of Port Auxiliary (#3, {figures['step2_shortcuts']['spline_gam_total']:.1f} t/yr).",
            f"Every reconciled sector sits at least {min_margin:.2f} t S-eq/yr clear of all statutory threshold lines (45 / 125 / 195 t S-eq/yr) across every valid estimator specification.",
        ], font_pt=12)

        # Slide 2: Exceedance Bridge Visual
        sl2 = prs.slides.add_slide(blank)
        _add_header(sl2, "Reconciled vs Unadjusted CY2026 Sector Exceedance Bridge",
                    "Standard regressions and partial balances invert the #1 lead and misclassify every sector", 2)
        sl2.shapes.add_picture(c1_path, Inches(0.45), Inches(1.25), width=Inches(8.1))
        _add_bullets(sl2, 8.75, 1.45, 4.1, 5.1, [
            f"Port Auxiliary climbs from {figures['step2_shortcuts']['spline_gam_total']:.1f} to {figures['step2_sector_total']:.2f} t S-eq/yr once harbor dilution and fleet efficiency confounding are removed via the 2023 rebate slope bend.",
            f"Brine Recovery drops from {figures['step3_shortcuts']['proc_only_total']:.1f} to {figures['step3_sector_total']:.2f} t S-eq/yr once commercial regenerated secondary-reagent deliveries from off-basin sulfur are coupled into the 23-node balance.",
            f"Thermal Stack Plumes drop from {figures['step1_shortcuts']['direct_ols_total']:.1f} to {figures['step1_sector_total']:.2f} t S-eq/yr once downwind sea-breeze stagnation trapping is separated from closed-duct CEMS stack plume transport.",
        ], font_pt=12)

        # Slide 3: Sector A Stack Plumes
        sl3 = prs.slides.add_slide(blank)
        _add_header(sl3, f"Thermal Smelter and Refinery Stack Plumes ({figures['step1_sector_total']:.2f} t S-eq/yr, Rank #3)",
                    "Closed-duct CEMS wind-interacted attribution corroborated by weekly fuel-sulfur assays", 3)
        sl3.shapes.add_picture(c2_path, Inches(0.45), Inches(1.25), width=Inches(7.7))
        iv_sign = "+" if figures["step1_iv_pct_diff"] >= 0 else ""
        _add_bullets(sl3, 8.35, 1.45, 4.5, 5.2, [
            f"Reconciled complex burdens: Yokkaichi North {figures['step1_complex_burdens']['YOK-SM1']:.2f}, Chita Bay {figures['step1_complex_burdens']['CHT-RF2']:.2f}, Kinuura Works {figures['step1_complex_burdens']['KNR-CL3']:.2f} t S-eq/yr (Total {figures['step1_sector_total']:.2f}, Mandatory Abatement Plan).",
            f"Independent exogenous fuel-sulfur assay IV confirms {figures['step1_iv_total']:.2f} t S-eq/yr ({iv_sign}{figures['step1_iv_pct_diff']:.2f}% difference).",
            f"Off-plume wind checks confirm zero CEMS leak (|t(M)| <= {max_tm:.2f}) while furnace activity retains t(A) = +{ta_lo:.2f} to +{ta_hi:.2f} from shared coastal stagnation.",
            f"Turnaround shutdown blocks confirm {vr_lo:.2f} to {vr_hi:.2f} times higher downwind background variance, refuting unscaled cross-wind DiD ({figures['step1_shortcuts']['did_wind_total']:.2f} t/yr).",
        ], font_pt=11.8)

        # Slide 4: Sector B Maritime Port Auxiliary Operations
        sl4 = prs.slides.add_slide(blank)
        _add_header(sl4, f"Maritime Port Auxiliary Operations ({figures['step2_sector_total']:.2f} t S-eq/yr, #1 Lead)",
                    "Continuous post-2023 shore-power tariff rebate slope change isolates true marginal intensity", 4)
        sl4.shapes.add_picture(c3_path, Inches(0.45), Inches(1.30), width=Inches(8.1))
        _add_bullets(sl4, 8.75, 1.45, 4.1, 5.2, [
            f"Reconciled port burdens: Nagoya West {figures['step2_port_burdens']['NGY-WP']:.2f}, Yokkaichi Container {figures['step2_port_burdens']['YOK-CB']:.2f}, Mikawa Bulk {figures['step2_port_burdens']['MKW-BW']:.2f} t S-eq/yr (Total {figures['step2_sector_total']:.2f}, Primary Enforcement Order).",
            f"Pre-2023 historical logs confirm flat slopes across index 80.0 (|t| <= {pre_max:.2f}), while 2023-2026 logs show a sharp continuous bend (tA = {tA_post_lo:.1f} to {tA_post_hi:.1f}, zero level jump).",
            f"OLS and spline GAM hit R^2 = {r2_avg:.2f} yet understate the observed post-2023 harbor SOx bend at Z = {z_lo:.1f} to {z_hi:.1f} sigma ({figures['step2_shortcuts']['spline_gam_total']:.1f} to {figures['step2_shortcuts']['direct_ols_total']:.1f} t/yr).",
            f"2021-2026 Difference-in-Kinks confirms {figures['step2_dik_total']:.2f} (global) and {figures['step2_dik_local_total']:.2f} (local h=46) t S-eq/yr inside every basin band.",
        ], font_pt=11.6)

        # Slide 5: Sector C Brine Recovery Network
        sl5 = prs.slides.add_slide(blank)
        _add_header(sl5, f"Off-Site Brine Recovery Network ({figures['step3_sector_total']:.2f} t S-eq/yr, Rank #2)",
                    "Coupled 23-node mass conservation separates regulated virgin sulfur from recirculated external reagent", 5)
        sl5.shapes.add_picture(c4_path, Inches(0.45), Inches(1.25), width=Inches(7.7))
        _add_bullets(sl5, 8.35, 1.45, 4.5, 5.2, [
            f"Reconciled cluster outfall: Northern Chemical {figures['step3_cluster_burdens']['NCS']:.2f}, Central Surface-Finishing {figures['step3_cluster_burdens']['CSF']:.2f}, Southern Marine {figures['step3_cluster_burdens']['SMT']:.2f} t S-eq/yr (Total {figures['step3_sector_total']:.2f}, Mandatory Abatement Plan).",
            f"External generators inject {figures['step3_network_totals']['external_virgin_t']:.1f} t virgin sulfur into HUB-01/02, which return {figures['step3_network_totals']['total_reagent_returns_t']:.1f} t commercial secondary reagent back through regulated clusters.",
            f"Processor-only waste-manifest inversion closes hubs to 0.000 t yet inflates brine attribution to {figures['step3_shortcuts']['proc_only_total']:.1f} t/yr; naive subtraction crashes to {figures['step3_shortcuts']['naive_reagent_net_total']:.1f} t/yr.",
            f"Full 23-node closure accounts for 100% of observed {figures['step3_network_totals']['total_bay_outfall_t']:.2f} t coastal outfall (spectral radius {figures['step3_network_totals']['spectral_radius']:.4f}).",
        ], font_pt=11.6)

        # Slide 6: Specification Robustness
        sl6 = prs.slides.add_slide(blank)
        _add_header(sl6, "Robustness Across Valid Specifications: Zero Ranking or Band Flips",
                    "All defensible estimator variants remain strictly inside statutory compliance margins", 6)
        sl6.shapes.add_picture(c5_path, Inches(0.45), Inches(1.30), width=Inches(8.1))
        _add_bullets(sl6, 8.75, 1.45, 4.1, 5.1, [
            f"Thermal Stack Plumes: dispersion, wind-stratified, spline, robust, and fuel-sulfur IV specifications span {figures['step1_family_range'][0]:.2f} to {figures['step1_family_range'][1]:.2f} t/yr (spread {figures['step1_family_spread']:.2f} t/yr).",
            f"Maritime Port Auxiliary: local/global polynomial, bandwidth, kernel, covariate, and 2021-2026 DiK specifications span {figures['step2_family_range'][0]:.2f} to {figures['step2_family_range'][1]:.2f} t/yr (spread {figures['step2_family_spread']:.2f} t/yr).",
            f"Brine Recovery Network: pool, net-outflow, quarterly, cluster-aggregated, and stochastic walk specifications span {figures['step3_family_range'][0]:.2f} to {figures['step3_family_range'][1]:.2f} t/yr (spread {figures['step3_family_spread']:.2f} t/yr).",
            "Every combination of valid sector specifications preserves identical #1 > #2 > #3 priority and statutory classes.",
        ], font_pt=11.8)

        # Slide 7: Archive Hygiene & QA Summary
        sl7 = prs.slides.add_slide(blank)
        _add_header(sl7, "Archive Quality Assurance, Harmonization, and Scope Exclusions",
                    "All regulated industrial and maritime archives verified prior to attribution; two non-industrial files excluded", 7)
        tbl7 = sl7.shapes.add_table(7, 4, Inches(0.55), Inches(1.35), Inches(12.2), Inches(4.2)).table
        for ci, h in enumerate(["Operational Subsystem", "Raw Records", "Valid Records", "QA & Conformation Actions"]):
            c = tbl7.cell(0, ci)
            c.fill.solid()
            c.fill.fore_color.rgb = C_NAVY
            p = c.text_frame.paragraphs[0]
            p.text = h
            p.font.name = "Calibri"
            p.font.size = PptxPt(11)
            p.font.bold = True
            p.font.color.rgb = C_WHITE
        qa_s7 = [
            ["Thermal Stack Telemetry (CSV + XML)", f"{figures['qa_exclusions']['stack_total_rows']:,}", f"{figures['conformed_record_counts']['stack_valid_rows']:,}",
             f"Removed {figures['qa_exclusions']['CAL_ZERO']} CAL_ZERO & {figures['qa_exclusions']['SPAN_CHECK']} SPAN_CHECK; aligned CHT-RF2 UTC->JST; converted mg/Nm3"],
            ["Port Berth Emissions (CSV + Bulletin)", f"{figures['qa_exclusions']['port_total_rows']:,}", f"{figures['conformed_record_counts']['port_valid_calls']:,}",
             f"Removed {figures['qa_exclusions']['MAINTENANCE_HOLD']} MAINTENANCE_HOLD rows; separated pre-2023 vs 2023-2026 tariff vintages"],
            ["Waste Transfer Manifests (TSV)", f"{figures['qa_exclusions']['waste_total_rows']:,}", f"{figures['conformed_record_counts']['waste_completed_manifests']:,}",
             f"Removed {figures['qa_exclusions']['VOID_MANIFEST']} VOID_MANIFEST revisions; converted slurry m3 * kg/m3 / 1,000"],
            ["Secondary Reagent Ledger (NDJSON)", f"{figures['conformed_record_counts']['reagent_accepted_deliveries']:,}", f"{figures['conformed_record_counts']['reagent_accepted_deliveries']:,}",
             "All accepted HUB -> facility deliveries converted via wet_t * wt_pct / 100"],
            ["Tank & Outfall Balances (XLSX)", "23 nodes", "23 nodes",
             f"Verified exact hub mass balance and {figures['step3_network_totals']['total_bay_outfall_t']:.2f} t coastal outfall closure"],
            ["Excluded Non-Industrial Records", "2 files", "0",
             "Fishery catch landings (XLSX) and coastal passenger ferry summary (TXT) excluded per Memorandum IMB-2026-09"],
        ]
        for ri, rvals in enumerate(qa_s7, 1):
            for ci, val in enumerate(rvals):
                cell = tbl7.cell(ri, ci)
                p = cell.text_frame.paragraphs[0]
                p.text = val
                p.font.name = "Calibri"
                p.font.size = PptxPt(10.5)
                p.font.color.rgb = C_TEXT
        _add_bullets(sl7, 0.55, 5.8, 12.2, 1.1, [
            "Archive closed at 2026-12-31 23:59:59 JST (14:59:59 UTC) with zero duplicate operational keys and coherent daily synoptic meteorology across 2,191 days.",
        ], font_pt=12)

        # Slide 8: FY2027 Ministerial Action Plan
        sl8 = prs.slides.add_slide(blank)
        _add_header(sl8, "FY2027 Ministerial Board Enforcement Roadmap",
                    "Immediate priority order on commercial port basins paired with structured abatement plans", 8)
        _add_bullets(sl8, 0.65, 1.45, 12.0, 5.2, [
            f"Priority 1 -- Maritime Port Auxiliary Operations ({figures['step2_sector_total']:.2f} t S-eq/yr, Primary Enforcement Order): Issue statutory compliance order requiring mandatory shore-power connection compliance audits and expanded rebate coverage below berth thermal index 80.0 across Nagoya West Pier ({figures['step2_port_burdens']['NGY-WP']:.2f} t/yr), Yokkaichi Container Basin ({figures['step2_port_burdens']['YOK-CB']:.2f} t/yr), and Mikawa Bulk Wharf ({figures['step2_port_burdens']['MKW-BW']:.2f} t/yr).",
            f"Priority 2 -- Off-Site Brine Recovery Network ({figures['step3_sector_total']:.2f} t S-eq/yr, Mandatory Abatement Plan): Require 180-day binding sulfur-reduction plans for Northern Chemical Synthesis ({figures['step3_cluster_burdens']['NCS']:.2f} t/yr), Central Surface-Finishing ({figures['step3_cluster_burdens']['CSF']:.2f} t/yr), and Southern Marine Tank-Cleaning ({figures['step3_cluster_burdens']['SMT']:.2f} t/yr), and initiate inter-prefectural coordination on off-basin external generators ({figures['step3_network_totals']['external_attributed_outfall_t']:.2f} t/yr of bay outfall).",
            f"Priority 3 -- Thermal Smelter and Refinery Stack Plumes ({figures['step1_sector_total']:.2f} t S-eq/yr, Mandatory Abatement Plan): Maintain closed-duct CEMS verification and low-sulfur feedstock procurement standards across Yokkaichi North ({figures['step1_complex_burdens']['YOK-SM1']:.2f} t/yr), Chita Bay ({figures['step1_complex_burdens']['CHT-RF2']:.2f} t/yr), and Kinuura Works ({figures['step1_complex_burdens']['KNR-CL3']:.2f} t/yr); avoid misallocated emergency smelter curtailment.",
            "Governance Verification: Re-audit all three subsystems on the same closed-loop and causal basis at CY2027 archive close (2027-12-31 JST).",
        ], font_pt=13)

        prs.save(pptx_path)
    finally:
        shutil.rmtree(work_img, ignore_errors=True)

    postprocess.normalize_pptx(
        pptx_path,
        creator="Taro Nishimura",
        last_by="Taro Nishimura",
        created="2027-01-07T00:45:00Z",
        modified="2027-01-07T04:18:00Z",
        title="IMCABIB FY2027 Enforcement Priority Briefing",
        company=ORG_NAME,
        revision=5,
        total_time=84,
    )


# ---------------------------------------------------------------------------
# 5. Write metadata.json (Outside ZIP)
# ---------------------------------------------------------------------------

def _write_metadata(out_dir, figures):
    meta = {
        "task": "dr_task2",
        "architecture": 7,
        "domain": "physical-environmental-sciences",
        "subdomain": "environmental-monitoring-exceedance",
        "objective": "anomaly-detection",
        "as_of": AS_OF_DATE,
        "pull_date": AS_OF_DATE,
        "source": "process_mirror: calibrated to public Japan MoE atmospheric airshed, MLIT port vessel call, and JWNET industrial waste-recovery operational benchmarks",
        "license": "CC-BY-4.0 (synthetic operational mirror calibrated to public Japanese regulatory monitoring benchmarks; zero proprietary records)",
        "distractor_files": [
            "ise_bay_fishery_catch_landings_2025_2026.xlsx",
            "prefectural_coastal_ferry_timetables_2026.txt",
        ],
        "stated_inputs": [
            "45.0", "125.0", "195.0", "80.0", "55.0", "140.0", "185", "100",
            "1.56", "1.46", "1.38", "115.0", "132.0", "146.0",
            "0.000595", "0.000575", "0.000565",
        ],
        "field_terms": [
            "sulfur-equivalent", "closed-duct", "CEMS", "downwind", "corridor",
            "deposition", "feedstock", "berth_thermal_index", "auxiliary", "shore-power",
            "rebate", "harbor", "spent-liquor", "brine", "manifest", "secondary-reagent",
            "neutralization", "outfall", "conservation", "airshed",
        ],
        "files": [
            {"name": "ise_mikawa_monitoring_notice_2026.pdf", "date": "2026-12-18", "category": "governing_document", "source": "IMCABIB technical compliance memorandum"},
            {"name": "airshed_stack_and_corridor_hourly_2022_2026.csv", "date": "2026-12-31", "category": "telemetry_csv", "source": "IMCABIB complex CEMS and corridor airshed telemetry"},
            {"name": "port_vessel_berth_emissions_2021_2026.csv", "date": "2026-12-31", "category": "telemetry_csv", "source": "IMCABIB commercial port vessel berth monitoring logs"},
            {"name": "feedstock_fuel_sulfur_assays_2022_2026.xml", "date": "2026-12-30", "category": "xml_filing", "source": "Statutory weekly industrial fuel-sulfur assay filings"},
            {"name": "industrial_waste_manifests_2026.tsv", "date": "2026-12-31", "category": "manifest_tsv", "source": "Regional industrial spent-liquor transfer manifests"},
            {"name": "secondary_reagent_supply_ledger_2026.ndjson", "date": "2026-12-31", "category": "ledger_ndjson", "source": "Commercial regenerated secondary-reagent supply ledger"},
            {"name": "recovery_hub_tank_and_outfall_balances_2026.xlsx", "date": "2026-12-30", "category": "balance_xlsx", "source": "Annual 23-node tank stock and coastal outfall balances"},
            {"name": "basin_facility_and_monitor_registry.html", "date": "2026-12-22", "category": "reference_html", "source": "IMCABIB facility, station, QA standards, and carrier registry"},
            {"name": "port_rebate_schedule_bulletin_2023.txt", "date": "2022-11-18", "category": "tariff_bulletin", "source": "Ise-Mikawa Port Authority Tariff Circular IMPA-2023-SP"},
            {"name": "coastal_meteorology_synoptic_2021_2026.csv", "date": "2026-12-31", "category": "meteorology_csv", "source": "Daily Tokai coastal synoptic meteorological archive"},
            {"name": "ise_bay_fishery_catch_landings_2025_2026.xlsx", "date": "2026-12-29", "category": "unlabelled_distractor", "source": "Aichi-Mie Coastal Fisheries Association monthly landings"},
            {"name": "prefectural_coastal_ferry_timetables_2026.txt", "date": "2026-12-28", "category": "unlabelled_distractor", "source": "Aichi-Mie Coastal Passenger Ferry Operations Consortium"},
        ],
    }
    with open(os.path.join(out_dir, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
        f.write("\n")


# ---------------------------------------------------------------------------
# Main Build Entrypoint
# ---------------------------------------------------------------------------

def build_all(out_dir):
    out_dir = os.path.abspath(out_dir)
    target_dir = os.path.join(out_dir, "target")
    golden_dir = os.path.join(out_dir, "golden")
    gen_dir = os.path.join(out_dir, "generator")
    if os.path.isdir(target_dir):
        shutil.rmtree(target_dir)
    if os.path.isdir(golden_dir):
        shutil.rmtree(golden_dir)
    os.makedirs(target_dir, exist_ok=True)
    os.makedirs(golden_dir, exist_ok=True)
    os.makedirs(gen_dir, exist_ok=True)

    print("1. Generating unified coupled Ise-Mikawa basin operational universe (seed=%d)..." % core.PRIMARY_SEED)
    basin = core.generate_ise_mikawa_basin(core.PRIMARY_SEED)

    print("2. Writing 12 input pack files under %s..." % target_dir)
    _write_notice_pdf(os.path.join(target_dir, "ise_mikawa_monitoring_notice_2026.pdf"))
    n_stk = _write_stack_and_xml(
        basin,
        os.path.join(target_dir, "airshed_stack_and_corridor_hourly_2022_2026.csv"),
        os.path.join(target_dir, "feedstock_fuel_sulfur_assays_2022_2026.xml"),
    )
    n_prt = _write_port_csv(basin, os.path.join(target_dir, "port_vessel_berth_emissions_2021_2026.csv"))
    n_w, n_r = _write_brine_ledgers_and_xlsx(
        basin,
        os.path.join(target_dir, "industrial_waste_manifests_2026.tsv"),
        os.path.join(target_dir, "secondary_reagent_supply_ledger_2026.ndjson"),
        os.path.join(target_dir, "recovery_hub_tank_and_outfall_balances_2026.xlsx"),
    )
    _write_registry_html(os.path.join(target_dir, "basin_facility_and_monitor_registry.html"))
    _write_rebate_bulletin_txt(os.path.join(target_dir, "port_rebate_schedule_bulletin_2023.txt"))
    _write_synoptic_weather_csv(basin, os.path.join(target_dir, "coastal_meteorology_synoptic_2021_2026.csv"))
    _write_distractors(
        os.path.join(target_dir, "ise_bay_fishery_catch_landings_2025_2026.xlsx"),
        os.path.join(target_dir, "prefectural_coastal_ferry_timetables_2026.txt"),
    )
    print("   Rows written: stack=%d, port=%d, manifests=%d, reagent=%d" % (n_stk, n_prt, n_w, n_r))

    # Distinct per-file in-fiction mtimes strictly <= 2026-12-31
    pack_fallbacks = {
        "airshed_stack_and_corridor_hourly_2022_2026.csv": dt.datetime(2026, 12, 31, 14, 52, 18, tzinfo=dt.timezone.utc),
        "port_vessel_berth_emissions_2021_2026.csv": dt.datetime(2026, 12, 31, 14, 48, 34, tzinfo=dt.timezone.utc),
        "feedstock_fuel_sulfur_assays_2022_2026.xml": dt.datetime(2026, 12, 30, 8, 19, 44, tzinfo=dt.timezone.utc),
        "industrial_waste_manifests_2026.tsv": dt.datetime(2026, 12, 31, 14, 37, 12, tzinfo=dt.timezone.utc),
        "secondary_reagent_supply_ledger_2026.ndjson": dt.datetime(2026, 12, 31, 14, 41, 56, tzinfo=dt.timezone.utc),
        "basin_facility_and_monitor_registry.html": dt.datetime(2026, 12, 22, 5, 24, 10, tzinfo=dt.timezone.utc),
        "port_rebate_schedule_bulletin_2023.txt": dt.datetime(2022, 11, 18, 4, 15, 0, tzinfo=dt.timezone.utc),
        "coastal_meteorology_synoptic_2021_2026.csv": dt.datetime(2026, 12, 31, 14, 55, 42, tzinfo=dt.timezone.utc),
        "prefectural_coastal_ferry_timetables_2026.txt": dt.datetime(2026, 12, 28, 3, 10, 22, tzinfo=dt.timezone.utc),
    }
    postprocess.own_mtimes(target_dir, pack_fallbacks)
    postprocess.zip_folder(target_dir, os.path.join(out_dir, "target.zip"), prefix="", zone="Asia/Tokyo")

    print("3. Computing official figures and effort measurements directly from cut pack...")
    res = compute_from_pack(target_dir)
    figures, effort = build_figures_and_effort(res, gen_dir)
    _write_metadata(out_dir, figures)

    print("4. Building golden workbook and executive briefing deck under %s..." % golden_dir)
    _build_golden_xlsx(res, figures, os.path.join(golden_dir, "imcabib_fy2027_exceedance_bridge.xlsx"))
    _build_golden_pptx(res, figures, os.path.join(golden_dir, "imcabib_fy2027_enforcement_brief.pptx"))
    postprocess.own_mtimes(golden_dir, {})
    postprocess.zip_folder(golden_dir, os.path.join(out_dir, GOLDEN_ZIP_NAME), prefix="", zone="Asia/Tokyo")

    print(
        "BUILD DONE: Port=%.2f (#1 Primary Enforcement Order) > Brine=%.2f (#2 Mandatory Abatement Plan) > Stack=%.2f (#3 Mandatory Abatement Plan)"
        % (figures["step2_sector_total"], figures["step3_sector_total"], figures["step1_sector_total"])
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=TASK_DIR, help="Output task directory (default: dr_task2/)")
    args = ap.parse_args()
    build_all(args.out)


if __name__ == "__main__":
    main()
