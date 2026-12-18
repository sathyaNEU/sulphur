#!/usr/bin/env python3
"""dr_task2 (Architecture 7b) -- Complete Pack, Golden, Figures, Effort, and Metadata Builder.

Builds the Ise-Mikawa Coastal Airshed and Bay Integrity Bureau (IMCABIB) FY2027
Sulfur-Equivalent Exceedance Root-Cause Bridge pack (13 files across 8 formats),
golden deliverables (XLSX workbook + DOCX decision memorandum), ZIP archives,
figures.json, effort.json, and metadata.json.

Supports --out <dir> for byte-identical scratch rebuild verification.
"""
import argparse
import csv
import datetime as dt
import json
import math
import os
import re
import shutil
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches as DocxInches, Pt as DocxPt, RGBColor as DocxRGB
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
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
BASE_2026 = dt.datetime(2026, 1, 1, 0, 0, 0)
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
    "TSU-MQ": {"monitor_id": "IM-HBR-TS04", "berth_prefix": "TSM", "zone": "ZONE-TSU"},
}

EXT_BUNKER_CODES = {
    "TOKYO-OHI": "Tokyo Ohi",
    "YOKOHAMA-HM": "Yokohama Honmoku",
    "OSAKA-NANKO": "Osaka Nanko",
    "KOBE-ROKKO": "Kobe Rokko",
    "SHIMIZU-OKT": "Shimizu Okitsu",
}
GRADE_NAMES = {0: "MGO_DMA", 1: "VLSFO_RMG", 2: "HSFO_RMK"}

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
    "HUB-02": ("Chita Midori Acid Recovery Plant", "Recovery Hub", "HUB", "Aichi", "ZONE-CHT", "Secondary reagent refining and distribution"),
    "HUB-03": ("Yokkaichi Central Neutralization Terminal", "Recovery Hub", "HUB", "Mie", "ZONE-YOK", "Multi-stage chemical brine stabilization"),
    "HUB-04": ("Kinuura Bay Transfer and Blending Hub", "Recovery Hub", "HUB", "Aichi", "ZONE-MKW", "Regional spent-liquor transfer and buffering"),
    "HUB-05": ("Ise West Coastal Polishing Outfall", "Recovery Hub", "HUB", "Mie", "ZONE-YOK", "Final biological polishing and marine outfall"),
    "HUB-06": ("Mikawa South Deep-Water Polishing Outfall", "Recovery Hub", "HUB", "Aichi", "ZONE-MKW", "Final clarifier polishing and bay discharge"),
}


def _call_label_list(s1_tot, s2_tot, s3_tot):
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
# 1. Input Pack Writers (13 Files in target/)
# ---------------------------------------------------------------------------

def _write_notice_pdf(path):
    """File 1: ise_mikawa_monitoring_notice_2026.pdf (2-page compliance memorandum via officepdf)."""
    s_title = ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=12.5, spaceBefore=0, spaceAfter=3, alignment=TA_LEFT)
    s_sub = ParagraphStyle("Sub", fontName="Helvetica", fontSize=8.3, spaceBefore=0, spaceAfter=6, alignment=TA_LEFT)
    s_h = ParagraphStyle("H", fontName="Helvetica-Bold", fontSize=9.5, spaceBefore=7, spaceAfter=2.5, alignment=TA_LEFT)
    s_b = ParagraphStyle("B", fontName="Helvetica", fontSize=8.4, spaceBefore=0, spaceAfter=4.0, alignment=TA_JUSTIFY)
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
            "record across the Yokkaichi, Chita-Nagoya, Kinuura-Mikawa, and Tsu-Matsusaka coastal zones.", s_b
        ),
        Paragraph(
            "Regulated sulfur-equivalent accounting covers the industrial thermal stacks, commercial maritime port "
            "auxiliary operations, and industrial spent-liquor and regenerated secondary-reagent recovery network "
            "facilities filed in the FY2026 Facility and Monitor Register, together with statutory weekly fuel-sulfur "
            "assay filings, regional bunker delivery notes, coastal voyage transit logs, annual vessel and recovery-node "
            "tank soundings, and regional coastal synoptic meteorology. Technical quality-assurance exclusion codes, "
            "station UTC-to-JST clock settings, exhaust duct certifications, and physical mass conversion formulas are "
            "published in the FY2026 Facility and Monitor Register. Non-industrial prefectural coastal fishery landings "
            "and public passenger ferry schedules fall outside regulated industrial sulfur-equivalent accounting.", s_b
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
            "Basin (YOK-CB), Mikawa Bulk Wharf (MKW-BW), and Tsu-Matsusaka Coastal Quay (TSU-MQ). Each terminal's "
            "Calendar Year 2026 auxiliary exceedance burden (t S-eq/yr) is defined as the total physical elemental "
            "sulfur mass combusted by vessel auxiliary boilers during completed Calendar Year 2026 berth stays at that "
            "terminal. Under basin marine fuel-switching standards, commercial vessels operate two segregated bunker "
            "systems: a primary low-sulfur marine gas oil (MGO) service tank used during coastal emission-control "
            "transit and port hoteling, and a secondary heavy-fuel bunker tank used on open-sea passages that serves "
            "as automatic backup supply whenever on-board MGO inventory is exhausted.", s_b
        ),
        Paragraph(
            "Whenever vessel auxiliary combustion at berth draws backup supply from the on-board heavy-fuel tank, "
            "emitted sulfur mass equals fuel mass combusted multiplied by the concurrent sulfur mass fraction of the "
            "fuel held in that tank at the time of combustion. Port berth logs, certified regional bunker delivery "
            "notes (BDNs), coastal voyage transit logs, harbor ambient monitoring readings, and certified 1 January "
            "and 31 December vessel tank soundings form part of the regulated Calendar Year 2026 maritime archive.", s_b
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
    """Files 2 & 6: airshed_stack_and_corridor_hourly_2022_2026.csv and feedstock_fuel_sulfur_assays_2022_2026.xml."""
    rng = np.random.default_rng(core.PRIMARY_SEED + 101)
    xml_root = ET.Element("feedstock_sulfur_assay_filings", attrib={
        "authority": "IMCABIB",
        "period": "2022-2026",
        "unit": "wt_pct_sulfur",
    })
    remarks = ["Auto check ok", "Coastal haze", "Wind shift logged", "Filter cleaned", "Routine telemetry check"]
    rows_out = []
    for cfg in core.COMPLEXES:
        code = cfg["code"]
        meta = COMPLEX_META[code]
        sd = basin["stack"][code]
        n = len(sd["days"])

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

            rem = str(remarks[int(rng.integers(0, len(remarks)))]) if rng.random() < 0.22 else ""
            rows_out.append({
                "receiving_port_code": meta["discharge_port"],
                "complex_code": code,
                "record_id": "",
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
                "sensor_remark": rem,
                "_sort_jst": ts_jst.strftime("%Y-%m-%d %H:%M:%S"),
            })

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
                "receiving_port_code": meta["discharge_port"],
                "complex_code": code,
                "record_id": "",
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
                "sensor_remark": "Scheduled analyzer zero/span test",
                "_sort_jst": ts_jst.strftime("%Y-%m-%d %H:%M:%S"),
            })

    rows_out.sort(key=lambda r: (r["_sort_jst"], r["complex_code"], r["qa_status"]))
    for seq_i, r in enumerate(rows_out, 1):
        r["record_id"] = f"STK-{seq_i:06d}"
        del r["_sort_jst"]

    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows_out[0].keys()))
        w.writeheader()
        w.writerows(rows_out)

    ET.indent(xml_root, space="  ")
    ET.ElementTree(xml_root).write(xml_path, encoding="utf-8", xml_declaration=True)
    return len(rows_out)


def _write_maritime_fleet_files(basin, berth_csv_path, bdn_csv_path, voyage_tsv_path):
    """Files 3, 4, 5: port_vessel_berth_calls_2025_2026.csv, regional_bunker_delivery_notes_2025_2026.csv,
    and coastal_voyage_transits_2026.tsv."""
    rng = np.random.default_rng(core.PRIMARY_SEED + 209)
    pf = basin["port_fleet"]
    fleet = pf["fleet"]
    imos = fleet["imos"]
    ops = fleet["operators"]
    met = basin["daily_met"]
    temp_d = met["temp_daily"]
    wind_d = met["wind_daily"]
    stag_d = met["stag_daily"]

    berth_remarks = ["Pilot boarded on schedule", "Cargo crane delay", "Tug assist logged", "Normal hoteling", "Swell advisory"]
    bdn_notes = ["Barge meter verified", "Lab sample sealed", "ISO 8217 cert filed", "Night stem delivery"]
    leg_remarks = ["Clear coastal approach", "Irago channel traffic", "Moderate headwind", "Normal passage"]

    berth_rows = []
    bdn_rows = []
    leg_rows = []

    # --- A. Realistic 2025 prior-year berth calls & BDNs (same 1,420 vessels, coupled to 2025 synoptic weather) ---
    base_2025 = dt.datetime(2025, 1, 1, 0, 0, 0)
    day0_2025 = 1461  # 2025-01-01
    for v in range(pf["n_vessels"]):
        nc25 = max(4, int(fleet["n_cycles"][v]) + int(rng.integers(-1, 2)))
        hp = int(fleet["home_port"][v])
        p_w = np.array([p["fleet_share"] for p in core.PORTS], dtype=float)
        p_w[hp] *= 4.2
        p_w /= p_w.sum()
        wts = rng.gamma(shape=4.5, scale=1.0, size=nc25)
        cum = np.cumsum(wts) / np.sum(wts)
        c_ends = (1800 + cum * (365 * 1440 - 4800)).astype(int)
        c_starts = np.concatenate([[1200], c_ends[:-1] + 720])
        for ci in range(nc25):
            t0 = int(c_starts[ci])
            t1 = int(c_ends[ci])
            span = max(t1 - t0, 4320)
            p_idx = int(rng.choice(len(core.PORTS), p=p_w))
            pcfg = core.PORTS[p_idx]
            pcode = pcfg["code"]
            pmeta = PORT_META[pcode]
            b_hrs = round(float(rng.uniform(18.0, 42.0)), 2)
            q_b = round(float(b_hrs * rng.uniform(0.080, 0.122) * pcfg["berth_fuel_scale"]), 3)
            mwh = round(q_b / float(rng.uniform(0.205, 0.228)), 3)
            t_arr = t0 + int(0.62 * span)
            t_dep = min(t_arr + int(round(b_hrs * 60.0)), 365 * 1440 - 60)
            if t_dep <= t_arr + 60:
                t_arr = max(60, t_dep - int(round(b_hrs * 60.0)))
            g_day = day0_2025 + min(max(t_arr // 1440, 0), 364)
            temp_b = float(temp_d[g_day] + rng.normal(0.0, 1.15))
            wind_b = float(core._soft_cap(core._soft_floor(0.84 * wind_d[g_day] + 0.42 + rng.normal(0.0, 0.70), 1.25, 0.45), 15.8, 0.9))
            s_decl = round(float(rng.uniform(0.085, 0.095)), 4)
            s_em = q_b * (s_decl / 100.0) * (1.0 if rng.random() < 0.85 else float(rng.uniform(8.0, 22.0)))
            sox = float(core._soft_cap(core._soft_floor(
                18.5 + 24.5 * ((s_em * 1000.0 / max(b_hrs, 1.0)) / wind_b) + 0.18 * (temp_b - 16.0) - 1.15 * wind_b + 2.4 * stag_d[g_day] + rng.normal(0.0, 5.2),
                3.2, 1.5), 245.0, 6.0))
            arr_dt = base_2025 + dt.timedelta(minutes=t_arr)
            dep_dt = base_2025 + dt.timedelta(minutes=t_dep)
            berth_rows.append({
                "carrier_id": ops[v],
                "port_code": pcode,
                "vessel_imo": imos[v],
                "call_id": "",
                "monitor_id": pmeta["monitor_id"],
                "berth_id": f"{pmeta['berth_prefix']}-B{int(rng.integers(1, 13)):02d}",
                "arrival_timestamp_jst": arr_dt.strftime("%Y-%m-%d %H:%M:%S"),
                "departure_timestamp_jst": dep_dt.strftime("%Y-%m-%d %H:%M:%S"),
                "berth_hours": f"{b_hrs:.2f}",
                "aux_boiler_mwh": f"{mwh:.3f}",
                "aux_fuel_burned_t": f"{q_b:.3f}",
                "declared_berth_grade": "MGO_DMA",
                "declared_sulfur_wt_pct": f"{s_decl:.4f}",
                "harbor_sox_ugm3": f"{sox:.3f}",
                "wind_speed_ms": f"{wind_b:.3f}",
                "air_temperature_c": f"{temp_b:.2f}",
                "call_status": "COMPLETED",
                "berth_remark": str(berth_remarks[int(rng.integers(0, len(berth_remarks)))]) if rng.random() < 0.24 else "",
            })
            # 2025 BDN entries (~55% of cycles)
            if rng.random() < 0.55:
                ext_nm = core.EXTERNAL_BUNKER_PORTS[int(rng.integers(0, len(core.EXTERNAL_BUNKER_PORTS)))]
                is_mgo = rng.random() < 0.58
                g_nm = "MGO_DMA" if is_mgo else ("HSFO_RMK" if (82 <= (t0 // 1440) <= 272) else "VLSFO_RMG")
                q_del = round(float(rng.uniform(14.0, 62.0)) if is_mgo else float(rng.uniform(145.0, 210.0)), 3)
                s_lab = round(float(rng.uniform(0.082, 0.098)) if is_mgo else (float(rng.uniform(2.50, 2.94)) if g_nm == "HSFO_RMK" else float(rng.uniform(0.420, 0.485))), 4)
                bdn_dt = base_2025 + dt.timedelta(minutes=t0 + int(0.12 * span))
                bdn_rows.append({
                    "carrier_id": ops[v],
                    "bunker_port_code": ext_nm,
                    "vessel_imo": imos[v],
                    "bdn_id": "",
                    "bunker_port_name": EXT_BUNKER_CODES[ext_nm],
                    "delivery_timestamp_jst": bdn_dt.strftime("%Y-%m-%d %H:%M:%S"),
                    "fuel_grade": g_nm,
                    "delivered_mass_t": f"{q_del:.3f}",
                    "lab_sulfur_wt_pct": f"{s_lab:.4f}",
                    "bdn_status": "COMPLETED",
                    "surveyor_note": str(bdn_notes[int(rng.integers(0, len(bdn_notes)))]) if rng.random() < 0.26 else "",
                })

    # --- B. Exact CY2026 operational events from core.py (bit-for-bit exact!) ---
    n_ev = len(pf["ev_v"])
    cy26_berth_indices = []
    cy26_bdn_indices = []
    cy26_leg_indices = []
    for ei in range(n_ev):
        v = int(pf["ev_v"][ei])
        k = int(pf["ev_kind"][ei])
        t_start = int(pf["ev_t_start"][ei])
        t_end = int(pf["ev_t"][ei])
        dt_start = BASE_2026 + dt.timedelta(minutes=t_start)
        dt_end = BASE_2026 + dt.timedelta(minutes=t_end)
        if k == core.EV_BERTH:
            p_idx = int(pf["ev_port"][ei])
            pcode = core.PORTS[p_idx]["code"]
            pmeta = PORT_META[pcode]
            cy26_berth_indices.append(ei)
            berth_rows.append({
                "carrier_id": ops[v],
                "port_code": pcode,
                "vessel_imo": imos[v],
                "call_id": "",
                "monitor_id": pmeta["monitor_id"],
                "berth_id": f"{pmeta['berth_prefix']}-B{int(rng.integers(1, 13)):02d}",
                "arrival_timestamp_jst": dt_start.strftime("%Y-%m-%d %H:%M:%S"),
                "departure_timestamp_jst": dt_end.strftime("%Y-%m-%d %H:%M:%S"),
                "berth_hours": f"{float(pf['ev_berth_hrs'][ei]):.2f}",
                "aux_boiler_mwh": f"{float(pf['ev_aux_mwh'][ei]):.3f}",
                "aux_fuel_burned_t": f"{float(pf['ev_q_mgo'][ei]):.3f}",
                "declared_berth_grade": "MGO_DMA",
                "declared_sulfur_wt_pct": f"{float(pf['ev_s_pct'][ei]):.4f}",
                "harbor_sox_ugm3": f"{float(pf['ev_harbor_sox'][ei]):.3f}",
                "wind_speed_ms": f"{float(pf['ev_wind'][ei]):.3f}",
                "air_temperature_c": f"{float(pf['ev_temp'][ei]):.2f}",
                "call_status": "COMPLETED",
                "berth_remark": str(berth_remarks[int(rng.integers(0, len(berth_remarks)))]) if rng.random() < 0.24 else "",
            })
        elif k in (core.EV_BDN_MGO, core.EV_BDN_HF):
            ext_nm = core.EXTERNAL_BUNKER_PORTS[int(pf["ev_ext_port"][ei])]
            g_nm = GRADE_NAMES[int(pf["ev_grade"][ei])]
            q_del = float(pf["ev_q_mgo"][ei]) if k == core.EV_BDN_MGO else float(pf["ev_q_hf"][ei])
            cy26_bdn_indices.append(ei)
            bdn_rows.append({
                "carrier_id": ops[v],
                "bunker_port_code": ext_nm,
                "vessel_imo": imos[v],
                "bdn_id": "",
                "bunker_port_name": EXT_BUNKER_CODES[ext_nm],
                "delivery_timestamp_jst": dt_end.strftime("%Y-%m-%d %H:%M:%S"),
                "fuel_grade": g_nm,
                "delivered_mass_t": f"{q_del:.3f}",
                "lab_sulfur_wt_pct": f"{float(pf['ev_s_pct'][ei]):.4f}",
                "bdn_status": "COMPLETED",
                "surveyor_note": str(bdn_notes[int(rng.integers(0, len(bdn_notes)))]) if rng.random() < 0.26 else "",
            })
        elif k == core.EV_PASSAGE:
            pcode = core.PORTS[int(pf["ev_port"][ei])]["code"]
            ext_nm = core.EXTERNAL_BUNKER_PORTS[int(pf["ev_ext_port"][ei])]
            cy26_leg_indices.append(ei)
            leg_rows.append({
                "carrier_id": ops[v],
                "dest_port_code": pcode,
                "vessel_imo": imos[v],
                "leg_id": "",
                "origin_port_code": ext_nm,
                "departure_timestamp_jst": dt_start.strftime("%Y-%m-%d %H:%M:%S"),
                "arrival_timestamp_jst": dt_end.strftime("%Y-%m-%d %H:%M:%S"),
                "eca_transit_fuel_t": f"{float(pf['ev_q_mgo'][ei]):.3f}",
                "open_sea_fuel_t": f"{float(pf['ev_q_hf'][ei]):.3f}",
                "leg_status": "COMPLETED",
                "passage_remark": str(leg_remarks[int(rng.integers(0, len(leg_remarks)))]) if rng.random() < 0.23 else "",
            })

    # --- C. Realistic symmetric QA exclusion rows (MAINTENANCE_HOLD, VOID_BDN, VOID_LEG) ---
    qa_b_sel = rng.choice(cy26_berth_indices, size=486, replace=False)
    for ei in qa_b_sel:
        v = int(pf["ev_v"][ei])
        pcode = core.PORTS[int(pf["ev_port"][ei])]["code"]
        pmeta = PORT_META[pcode]
        t_s = int(pf["ev_t_start"][ei]) + int(rng.integers(5, 25))
        t_e = min(t_s + int(rng.integers(180, 600)), 365 * 1440 - 30)
        b_hrs = round((t_e - t_s) / 60.0, 2)
        q_b = round(max(0.25, float(pf["ev_q_mgo"][ei]) * float(rng.uniform(0.15, 0.35))), 3)
        berth_rows.append({
            "carrier_id": ops[v],
            "port_code": pcode,
            "vessel_imo": imos[v],
            "call_id": "",
            "monitor_id": pmeta["monitor_id"],
            "berth_id": f"{pmeta['berth_prefix']}-B{int(rng.integers(1, 13)):02d}",
            "arrival_timestamp_jst": (BASE_2026 + dt.timedelta(minutes=t_s)).strftime("%Y-%m-%d %H:%M:%S"),
            "departure_timestamp_jst": (BASE_2026 + dt.timedelta(minutes=t_e)).strftime("%Y-%m-%d %H:%M:%S"),
            "berth_hours": f"{b_hrs:.2f}",
            "aux_boiler_mwh": f"{round(q_b / 0.215, 3):.3f}",
            "aux_fuel_burned_t": f"{q_b:.3f}",
            "declared_berth_grade": "MGO_DMA",
            "declared_sulfur_wt_pct": f"{float(pf['ev_s_pct'][ei]):.4f}",
            "harbor_sox_ugm3": f"{float(core._soft_floor(float(pf['ev_harbor_sox'][ei]) + float(rng.normal(0.0, 2.5)), 3.0, 1.0)):.3f}",
            "wind_speed_ms": f"{float(core._soft_floor(float(pf['ev_wind'][ei]) + float(rng.normal(0.0, 0.2)), 1.3, 0.35)):.3f}",
            "air_temperature_c": f"{float(pf['ev_temp'][ei]) + float(rng.normal(0.0, 0.3)):.2f}",
            "call_status": "MAINTENANCE_HOLD",
            "berth_remark": "Berth crane / dry-layup hold excluded",
        })

    qa_bdn_sel = rng.choice(cy26_bdn_indices, size=314, replace=False)
    for ei in qa_bdn_sel:
        v = int(pf["ev_v"][ei])
        ext_nm = core.EXTERNAL_BUNKER_PORTS[int(pf["ev_ext_port"][ei])]
        g_nm = GRADE_NAMES[int(pf["ev_grade"][ei])]
        q_del = float(pf["ev_q_mgo"][ei]) if int(pf["ev_kind"][ei]) == core.EV_BDN_MGO else float(pf["ev_q_hf"][ei])
        t_v = min(int(pf["ev_t"][ei]) + int(rng.integers(4, 35)), 365 * 1440 - 15)
        bdn_rows.append({
            "carrier_id": ops[v],
            "bunker_port_code": ext_nm,
            "vessel_imo": imos[v],
            "bdn_id": "",
            "bunker_port_name": EXT_BUNKER_CODES[ext_nm],
            "delivery_timestamp_jst": (BASE_2026 + dt.timedelta(minutes=t_v)).strftime("%Y-%m-%d %H:%M:%S"),
            "fuel_grade": g_nm,
            "delivered_mass_t": f"{round(q_del * float(rng.uniform(0.92, 1.08)), 3):.3f}",
            "lab_sulfur_wt_pct": f"{float(pf['ev_s_pct'][ei]):.4f}",
            "bdn_status": "VOID_BDN",
            "surveyor_note": "Superseded barge quantity receipt",
        })

    qa_leg_sel = rng.choice(cy26_leg_indices, size=268, replace=False)
    for ei in qa_leg_sel:
        v = int(pf["ev_v"][ei])
        pcode = core.PORTS[int(pf["ev_port"][ei])]["code"]
        ext_nm = core.EXTERNAL_BUNKER_PORTS[int(pf["ev_ext_port"][ei])]
        t_s = int(pf["ev_t_start"][ei]) + int(rng.integers(10, 45))
        t_e = min(int(pf["ev_t"][ei]) + int(rng.integers(10, 45)), 365 * 1440 - 15)
        if t_e <= t_s:
            t_e = min(t_s + 120, 365 * 1440 - 10)
        leg_rows.append({
            "carrier_id": ops[v],
            "dest_port_code": pcode,
            "vessel_imo": imos[v],
            "leg_id": "",
            "origin_port_code": ext_nm,
            "departure_timestamp_jst": (BASE_2026 + dt.timedelta(minutes=t_s)).strftime("%Y-%m-%d %H:%M:%S"),
            "arrival_timestamp_jst": (BASE_2026 + dt.timedelta(minutes=t_e)).strftime("%Y-%m-%d %H:%M:%S"),
            "eca_transit_fuel_t": f"{round(float(pf['ev_q_mgo'][ei]) * float(rng.uniform(0.85, 1.15)), 3):.3f}",
            "open_sea_fuel_t": f"{round(float(pf['ev_q_hf'][ei]) * float(rng.uniform(0.85, 1.15)), 3):.3f}",
            "leg_status": "VOID_LEG",
            "passage_remark": "Amended AIS voyage filing",
        })

    # Sort chronologically and assign sequential IDs
    berth_rows.sort(key=lambda r: (r["arrival_timestamp_jst"], r["port_code"], r["vessel_imo"], r["call_status"]))
    for si, r in enumerate(berth_rows, 1):
        r["call_id"] = f"PRT-{si:06d}"

    bdn_rows.sort(key=lambda r: (r["delivery_timestamp_jst"], r["vessel_imo"], r["fuel_grade"], r["bdn_status"]))
    for si, r in enumerate(bdn_rows, 1):
        r["bdn_id"] = f"BDN-{si:06d}"

    leg_rows.sort(key=lambda r: (r["departure_timestamp_jst"], r["vessel_imo"], r["dest_port_code"], r["leg_status"]))
    for si, r in enumerate(leg_rows, 1):
        r["leg_id"] = f"VOY-2026-{si:06d}"

    with open(berth_csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(berth_rows[0].keys()))
        w.writeheader()
        w.writerows(berth_rows)

    with open(bdn_csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(bdn_rows[0].keys()))
        w.writeheader()
        w.writerows(bdn_rows)

    with open(voyage_tsv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(leg_rows[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(leg_rows)

    return len(berth_rows), len(bdn_rows), len(leg_rows)


def _quarter_date_range(q):
    starts = {1: dt.date(2026, 1, 1), 2: dt.date(2026, 4, 1), 3: dt.date(2026, 7, 1), 4: dt.date(2026, 10, 1)}
    ends = {1: dt.date(2026, 3, 31), 2: dt.date(2026, 6, 30), 3: dt.date(2026, 9, 30), 4: dt.date(2026, 12, 31)}
    return starts[q], ends[q]


def _pick_uniform_precision_waste_closing(rem_t, rng):
    if rem_t <= 1e-6:
        return 12.00, 0.0001
    vol_pref = float(np.clip(rem_t * 1000.0 / float(rng.uniform(3.2, 7.8)), 10.00, 34.00))
    vol_m3 = round(vol_pref, 2)
    conc = round(rem_t * 1000.0 / vol_m3, 4)
    return vol_m3, max(0.0001, conc)


def _pick_uniform_precision_reagent_closing(rem_t, lo_pct, hi_pct, rng):
    mid_pct = float(rng.uniform(lo_pct + 0.15, hi_pct - 0.15))
    wet_t = round(rem_t * 100.0 / mid_pct, 3)
    if wet_t < 0.050:
        wet_t = 0.050
    wt_pct = round(rem_t * 100.0 / wet_t, 4)
    if wt_pct < lo_pct or wt_pct > hi_pct:
        wt_pct = round(mid_pct, 4)
        wet_t = max(0.020, round(rem_t * 100.0 / wt_pct, 3))
        wt_pct = round(rem_t * 100.0 / wet_t, 4)
    return wet_t, wt_pct


def _write_brine_ledgers_and_xlsx(basin, tsv_path, ndjson_path, xlsx_path):
    """Files 7, 8, 9: industrial_waste_manifests_2026.tsv, secondary_reagent_supply_ledger_2026.ndjson,
    and recovery_hub_tank_and_outfall_balances_2026.xlsx (3 sheets including Vessel_Tank_Soundings)."""
    rng = np.random.default_rng(core.PRIMARY_SEED + 303)
    bd = basin["brine"]
    pf = basin["port_fleet"]
    fleet = pf["fleet"]
    nodes = bd["nodes"]
    W = bd["W_waste"]
    R = bd["R_reagent"]
    wind_2026 = basin["daily_met"]["wind_daily"][1826:]

    q_day_probs = {}
    for q_num in (1, 2, 3, 4):
        d0, d1 = _quarter_date_range(q_num)
        off0 = (d0 - dt.date(2026, 1, 1)).days
        span = (d1 - d0).days + 1
        w_slice = wind_2026[off0:off0 + span]
        wt_days = np.where(w_slice > 8.0, 0.42, np.where(w_slice < 4.5, 1.18, 1.00))
        q_day_probs[q_num] = wt_days / wt_days.sum()

    marine_carriers = list(core.SHARED_MARINE_OPERATORS)
    road_carriers = ["TOKAI-CHEM-TRK", "NAGOYA-HAZ-LOG"]
    all_carriers = marine_carriers + road_carriers
    manifest_notes = ["Weighbridge slip attached", "Composite grab sample ok", "Sealed tanker hatch", "Routine manifest audit"]

    waste_rows = []
    q_waste_totals = [0.0, 0.0, 0.0, 0.0]

    for i in range(len(nodes)):
        for j in range(len(nodes)):
            total_t = float(W[i, j])
            if total_t <= 1e-12:
                continue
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

            # Landlocked Gifu EXT-02 uses strictly inland road-tanker haulage!
            if nodes[i] == "EXT-02":
                edge_carriers = road_carriers
                c_probs = np.array([0.54, 0.46])
            else:
                edge_carriers = all_carriers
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
                        "carrier_id": str(rng.choice(edge_carriers, p=c_probs)),
                        "manifest_id": "",
                        "dispatch_date_jst": ship_d.isoformat(),
                        "quarter": f"2026-Q{q_num}",
                        "origin_node": nodes[i],
                        "destination_node": nodes[j],
                        "slurry_volume_m3": f"{vol_m3:.2f}",
                        "sulfur_conc_kg_m3": f"{conc:.4f}",
                        "manifest_status": "COMPLETED",
                        "manifest_note": str(manifest_notes[int(rng.integers(0, len(manifest_notes)))]) if rng.random() < 0.22 else "",
                    })
                q_waste_totals[q_idx] += acc
                edge_acc += acc

    active_w_edges = [(i, j) for i in range(len(nodes)) for j in range(len(nodes)) if W[i, j] > 0.5]
    for _ in range(180):
        i, j = active_w_edges[int(rng.integers(0, len(active_w_edges)))]
        q_num = int(rng.integers(1, 5))
        d0, d1 = _quarter_date_range(q_num)
        span_days = (d1 - d0).days + 1
        ship_d = d0 + dt.timedelta(days=int(rng.choice(span_days, p=q_day_probs[q_num])))
        vol_m3 = round(float(rng.uniform(15.0, 30.0)), 2)
        conc = round(float(rng.uniform(2.5, 9.5)), 4)
        c_pool = road_carriers if nodes[i] == "EXT-02" else all_carriers
        waste_rows.append({
            "carrier_id": str(rng.choice(c_pool)),
            "manifest_id": "",
            "dispatch_date_jst": ship_d.isoformat(),
            "quarter": f"2026-Q{q_num}",
            "origin_node": nodes[i],
            "destination_node": nodes[j],
            "slurry_volume_m3": f"{vol_m3:.2f}",
            "sulfur_conc_kg_m3": f"{conc:.4f}",
            "manifest_status": "VOID_MANIFEST",
            "manifest_note": "Superseded manifest filing",
        })

    waste_rows.sort(key=lambda r: (r["dispatch_date_jst"], r["origin_node"], r["destination_node"], r["carrier_id"], r["manifest_status"]))
    for seq_i, r in enumerate(waste_rows, 1):
        r["manifest_id"] = f"JW-2026-{seq_i:06d}"

    with open(tsv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(waste_rows[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(waste_rows)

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
                        "carrier_id": str(rng.choice(all_carriers, p=[0.22, 0.22, 0.18, 0.20, 0.18])),
                        "reagent_grade": g_name,
                        "wet_mass_t": round(wet_t, 3),
                        "sulfur_wt_pct": round(wt_pct, 4),
                        "invoice_jpy": int(round(wet_t * unit_price)),
                        "delivery_status": "ACCEPTED",
                    })
                q_reagent_totals[q_idx] += acc
                edge_acc += acc

    reagent_rows.sort(key=lambda r: (r["delivery_date_jst"], r["supplier_hub_code"], r["buyer_facility_code"], r["reagent_grade"]))
    for seq_i, r in enumerate(reagent_rows, 1):
        r["delivery_id"] = f"SRG-2026-{seq_i:05d}"

    with open(ndjson_path, "w", encoding="utf-8") as f:
        for rec in reagent_rows:
            f.write(json.dumps(rec, separators=(",", ":")) + "\n")

    # 3-sheet recovery_hub_tank_and_outfall_balances_2026.xlsx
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
            round(float(bd["s_open"][idx_n]), 6),
            round(float(bd["s_close"][idx_n]), 6),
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
    for ci, w_val in enumerate([13, 40, 20, 14, 24, 24, 36, 24], 1):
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
        ws2.append([f"2026-Q{q_idx + 1}", q_w_disp[q_idx], q_r_disp[q_idx], q_ret_vals[q_idx], q_out_vals[q_idx]])
        for col_i in range(1, 6):
            cell = ws2.cell(q_idx + 2, col_i)
            cell.font = body_font
            cell.border = border
            if col_i >= 2:
                cell.number_format = "#,##0.0000"
                cell.alignment = Alignment(horizontal="right")

    ws2.append(["2026 Total", round(sum(q_w_disp), 4), round(sum(q_r_disp), 4), round(sum(q_ret_vals), 4), round(sum(q_out_vals), 4)])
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

    # Sheet 3: Vessel_Tank_Soundings (Jan 1 opening and Dec 31 closing MGO + Heavy Fuel soundings for all 1,420 vessels)
    ws3 = wb.create_sheet("Vessel_Tank_Soundings")
    headers3 = [
        "vessel_imo", "carrier_id", "vessel_class", "home_port_code",
        "mgo_tank_cap_t", "hf_tank_cap_t",
        "mgo_open_2026_01_01_t", "mgo_open_sulfur_wt_pct",
        "mgo_close_2026_12_31_t", "mgo_close_sulfur_wt_pct",
        "hf_open_2026_01_01_t", "hf_open_sulfur_wt_pct",
        "hf_close_2026_12_31_t", "hf_close_sulfur_wt_pct",
    ]
    ws3.append(headers3)
    for col_i in range(1, len(headers3) + 1):
        c = ws3.cell(1, col_i)
        c.fill = hdr_fill
        c.font = hdr_font
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = border

    order_imo = sorted(range(pf["n_vessels"]), key=lambda vi: fleet["imos"][vi])
    for r_pos, vi in enumerate(order_imo, 2):
        ws3.append([
            fleet["imos"][vi],
            fleet["operators"][vi],
            fleet["vessel_class"][vi],
            core.PORTS[int(fleet["home_port"][vi])]["code"],
            round(float(fleet["mgo_cap"][vi]), 2),
            round(float(fleet["hf_cap"][vi]), 2),
            round(float(pf["mgo_open_t"][vi]), 3),
            round(float(pf["mgo_open_s"][vi]), 4),
            round(float(pf["mgo_close_t"][vi]), 6),
            round(float(pf["mgo_close_s"][vi]), 4),
            round(float(pf["hf_open_t"][vi]), 3),
            round(float(pf["hf_open_s"][vi]), 4),
            round(float(pf["hf_close_t"][vi]), 6),
            round(float(pf["hf_close_s"][vi]), 4),
        ])
        for col_i in range(1, len(headers3) + 1):
            cell = ws3.cell(r_pos, col_i)
            cell.font = body_font
            cell.border = border
            if col_i >= 5:
                cell.alignment = Alignment(horizontal="right")
                cell.number_format = "0.0000" if col_i in (8, 10, 12, 14) else "#,##0.000"

    ws3.freeze_panes = "A2"
    for ci, w_val in enumerate([13, 21, 24, 15, 15, 14, 20, 20, 21, 21, 20, 20, 21, 21], 1):
        ws3.column_dimensions[get_column_letter(ci)].width = w_val

    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path,
        creator="Yumi Morimoto",
        last_by="Yumi Morimoto",
        created="2026-12-28T01:35:00Z",
        modified="2026-12-30T05:12:00Z",
        title="CY2026 Regional Recovery Node and Commercial Fleet Tank Soundings",
        excel=True,
        company=ORG_NAME,
    )
    return len(waste_rows), len(reagent_rows)


def _write_registry_html(html_path):
    """File 10: basin_facility_and_monitor_registry.html (5 tables)."""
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
            f"<td>{m['zone']}</td><td>{m['monitor_id']}</td><td>{m['berth_prefix']}-B01..B12</td>"
            f"<td>Dual-tank ECA fuel-switching compliance zone (MGO primary / heavy-fuel backup)</td></tr>"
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

<h2>Table 2. Regulated Commercial Maritime Port Terminals and Harbor Monitors</h2>
<table>
<thead>
<tr>
  <th>Port ID</th><th>Terminal Name</th><th>Jurisdiction</th><th>Coastal Zone</th><th>Harbor Monitor</th>
  <th>Registered Berths</th><th>Auxiliary Fuel Compliance Regime</th>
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
  <td>Commercial Maritime Port Berth Calls, Regional BDNs &amp; Voyage Transits</td>
  <td>MAINTENANCE_HOLD, VOID_BDN, VOID_LEG</td>
  <td>All maritime timestamps are logged in JST; retain COMPLETED records only. Elemental sulfur mass combusted (t S-eq) equals fuel mass burned (t) multiplied by sulfur weight percentage divided by 100.</td>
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

<h2>Table 5. Licensed Tokai Regional Chemical, Coastal Marine &amp; Inland Road Carriers</h2>
<table>
<thead>
<tr>
  <th>Carrier ID</th><th>Service Mode</th><th>Authorized Operational Scope</th>
</tr>
</thead>
<tbody>
<tr><td>ISE-BULK-LINE</td><td>Coastal Parcel Tanker</td><td>Dual-licensed for Ise-Mikawa commercial port calls (NGY-WP, YOK-CB, MKW-BW, TSU-MQ) and coastal liquid brine / regenerated reagent transfers</td></tr>
<tr><td>CHITA-LIQ-TRANS</td><td>Coastal Parcel Tanker</td><td>Dual-licensed for commercial port calls and Chita-Yokkaichi-Mikawa spent-liquor / commercial reagent marine transfers</td></tr>
<tr><td>MIKAWA-ENV-HAUL</td><td>Coastal Barge &amp; Tanker</td><td>Dual-licensed for Mikawa-Kinuura-Tsu port calls and marine tank-washings / polishing-hub brine transfers</td></tr>
<tr><td>TOKAI-CHEM-TRK</td><td>Inland Road Tanker</td><td>Prefectural hazardous-liquid road carriage across Aichi, Mie, and landlocked Gifu Prefecture (EXT-02)</td></tr>
<tr><td>NAGOYA-HAZ-LOG</td><td>Inland Road Tanker</td><td>Licensed industrial spent-acid and commercial secondary-reagent road tanker logistics across Aichi, Mie, and Gifu</td></tr>
</tbody>
</table>
</body>
</html>
"""
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(doc)


def _write_synoptic_weather_csv(basin, csv_path):
    """File 11: coastal_meteorology_synoptic_2021_2026.csv."""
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
        gust_str = "" if rng.random() < 0.045 else f"{wind * float(rng.uniform(1.24, 1.56)):.2f}"
        rows.append({
            "date_jst": cal_d.isoformat(),
            "station_id": "JMA-CHUBU-SYN",
            "daily_air_temperature_c": f"{float(temp_d[d_i]):.2f}",
            "mean_baro_hpa": f"{float(baro_d[d_i]):.2f}",
            "prevailing_wind_ms": f"{wind:.2f}",
            "wind_gust_ms": gust_str,
            "coastal_humidity_pct": f"{hum:.1f}",
        })
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def _write_distractors(fish_xlsx_path, ferry_txt_path):
    """Files 12 & 13: unlabelled non-industrial distractors (XLSX + TXT)."""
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
Published: 2026-12-31 | Coverage Period: 2026-01-01 through 2026-12-31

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
            "name": tds[1], "prefecture": tds[2], "zone": tds[3], "monitor_id": tds[4],
        }
    for tr in re.findall(r"<tr>(.*?)</tr>", tbls[2], re.S):
        tds = [re.sub(r"<[^>]+>", "", td).strip() for td in re.findall(r"<td>(.*?)</td>", tr, re.S)]
        node_reg[tds[0]] = {
            "name": tds[1], "category": tds[2], "cluster": tds[3], "prefecture": tds[4], "zone": tds[5],
        }
    return stk_reg, prt_reg, node_reg


def compute_from_pack(target_dir):
    """Read ONLY shipped files in target_dir and recompute all official figures, variants, and diagnostics."""
    stk_reg, prt_reg, node_reg = _parse_registry_html(os.path.join(target_dir, "basin_facility_and_monitor_registry.html"))

    # --- Step 1: Stack CSV + XML ---
    xml_tree = ET.parse(os.path.join(target_dir, "feedstock_fuel_sulfur_assays_2022_2026.xml"))
    lot_sulfur = {}
    for comp_el in xml_tree.getroot().findall("complex"):
        ccode = comp_el.attrib["complex_code"]
        for lot_el in comp_el.findall("assay_lot"):
            lot_sulfur[(ccode, lot_el.attrib["lot_code"])] = float(lot_el.find("sulfur_wt_pct").text)

    s1_raw = {c: [] for c in stk_reg}
    s1_valid = {c: [] for c in stk_reg}
    s1_qa = {"CAL_ZERO": 0, "SPAN_CHECK": 0, "VALID": 0}
    with open(os.path.join(target_dir, "airshed_stack_and_corridor_hourly_2022_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            c = r["complex_code"]
            qa = r["qa_status"]
            s1_qa[qa] = s1_qa.get(qa, 0) + 1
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
    s1_quick = {}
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
        rarr = s1_raw[c]
        r_dw = np.array([x[7] for x in rarr], dtype=int) == 1
        r_26 = np.array([x[1] for x in rarr], dtype=bool) & r_dw
        r_A = np.array([x[2] for x in rarr], dtype=float)
        r_Y = np.array([x[8] for x in rarr], dtype=float)
        r_X = np.column_stack([r_A[r_dw], np.ones(np.sum(r_dw)),
                               np.array([x[9] for x in rarr])[r_dw], np.array([x[10] for x in rarr])[r_dw]])
        cq, _ = core._ols(r_X, r_Y[r_dw])
        s1_quick[c] = float(cfg["k_deposition"] * np.mean(cq[0] * r_A[r_26]))

    # --- Step 2: Vessel Tank Soundings + Berth Calls + BDNs + Coastal Voyage Transits ---
    wb_bal = openpyxl.load_workbook(os.path.join(target_dir, "recovery_hub_tank_and_outfall_balances_2026.xlsx"), data_only=True)
    ws_v = wb_bal["Vessel_Tank_Soundings"]
    imos, ops, vclasses, home_ports = [], [], [], []
    mgo_cap, hf_cap = [], []
    mgo_open_t, mgo_open_s, mgo_close_t, mgo_close_s = [], [], [], []
    hf_open_t, hf_open_s, hf_close_t, hf_close_s = [], [], [], []
    port_code_to_idx = {p["code"]: i for i, p in enumerate(core.PORTS)}
    for row in ws_v.iter_rows(min_row=2, values_only=True):
        if not row or not row[0]:
            continue
        imos.append(str(row[0]))
        ops.append(str(row[1]))
        vclasses.append(str(row[2]))
        home_ports.append(port_code_to_idx[str(row[3])])
        mgo_cap.append(float(row[4]))
        hf_cap.append(float(row[5]))
        mgo_open_t.append(float(row[6]))
        mgo_open_s.append(float(row[7]))
        mgo_close_t.append(float(row[8]))
        mgo_close_s.append(float(row[9]))
        hf_open_t.append(float(row[10]))
        hf_open_s.append(float(row[11]))
        hf_close_t.append(float(row[12]))
        hf_close_s.append(float(row[13]))
    imo_to_idx = {im: i for i, im in enumerate(imos)}
    n_v = len(imos)

    ev_v, ev_t, ev_t_start, ev_kind, ev_port, ev_ext_port = [], [], [], [], [], []
    ev_q_mgo, ev_q_hf, ev_s_pct, ev_grade = [], [], [], []
    ev_berth_hrs, ev_aux_mwh, ev_wind, ev_temp, ev_harbor_sox = [], [], [], [], []

    s2_qa = {
        "berth_total_rows": 0, "berth_2025_rows": 0, "berth_2026_completed": 0, "MAINTENANCE_HOLD": 0,
        "bdn_total_rows": 0, "bdn_2025_rows": 0, "bdn_2026_completed": 0, "VOID_BDN": 0,
        "leg_total_rows": 0, "leg_2026_completed": 0, "VOID_LEG": 0,
    }
    s2_quick_by_p = {p["code"]: 0.0 for p in core.PORTS}
    s2_port_stats = {p["code"]: {"calls_2026": 0, "berth_hours": 0.0, "aux_mwh": 0.0, "aux_fuel_t": 0.0} for p in core.PORTS}

    def _to_min_2026(ts_str):
        d = dt.datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S")
        return int(round((d - BASE_2026).total_seconds() / 60.0)), d.year

    with open(os.path.join(target_dir, "port_vessel_berth_calls_2025_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s2_qa["berth_total_rows"] += 1
            pcode = r["port_code"]
            q_b = float(r["aux_fuel_burned_t"])
            decl_s = float(r["declared_sulfur_wt_pct"])
            t_s, yr = _to_min_2026(r["arrival_timestamp_jst"])
            t_e, _ = _to_min_2026(r["departure_timestamp_jst"])
            if yr == 2026:
                s2_quick_by_p[pcode] += q_b * (decl_s / 100.0)  # raw uncleaned CY2026 declared MGO (incl MAINTENANCE_HOLD)
            if r["call_status"] != "COMPLETED":
                s2_qa["MAINTENANCE_HOLD"] += 1
                continue
            if yr < 2026:
                s2_qa["berth_2025_rows"] += 1
                continue
            s2_qa["berth_2026_completed"] += 1
            v = imo_to_idx[r["vessel_imo"]]
            p_idx = port_code_to_idx[pcode]
            b_hrs = float(r["berth_hours"])
            mwh = float(r["aux_boiler_mwh"])
            s2_port_stats[pcode]["calls_2026"] += 1
            s2_port_stats[pcode]["berth_hours"] += b_hrs
            s2_port_stats[pcode]["aux_mwh"] += mwh
            s2_port_stats[pcode]["aux_fuel_t"] += q_b
            ev_v.append(v); ev_t.append(t_e); ev_t_start.append(t_s)
            ev_kind.append(core.EV_BERTH); ev_port.append(p_idx); ev_ext_port.append(-1)
            ev_q_mgo.append(q_b); ev_q_hf.append(0.0); ev_s_pct.append(decl_s); ev_grade.append(0)
            ev_berth_hrs.append(b_hrs); ev_aux_mwh.append(mwh)
            ev_wind.append(float(r["wind_speed_ms"])); ev_temp.append(float(r["air_temperature_c"]))
            ev_harbor_sox.append(float(r["harbor_sox_ugm3"]))

    ext_code_to_idx = {k: i for i, k in enumerate(core.EXTERNAL_BUNKER_PORTS)}
    grade_to_idx = {v: k for k, v in GRADE_NAMES.items()}
    with open(os.path.join(target_dir, "regional_bunker_delivery_notes_2025_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s2_qa["bdn_total_rows"] += 1
            if r["bdn_status"] != "COMPLETED":
                s2_qa["VOID_BDN"] += 1
                continue
            t_d, yr = _to_min_2026(r["delivery_timestamp_jst"])
            if yr < 2026:
                s2_qa["bdn_2025_rows"] += 1
                continue
            s2_qa["bdn_2026_completed"] += 1
            v = imo_to_idx[r["vessel_imo"]]
            g_id = grade_to_idx[r["fuel_grade"]]
            is_mgo = (g_id == 0)
            q_d = float(r["delivered_mass_t"])
            ev_v.append(v); ev_t.append(t_d); ev_t_start.append(t_d)
            ev_kind.append(core.EV_BDN_MGO if is_mgo else core.EV_BDN_HF)
            ev_port.append(-1); ev_ext_port.append(ext_code_to_idx[r["bunker_port_code"]])
            ev_q_mgo.append(q_d if is_mgo else 0.0); ev_q_hf.append(0.0 if is_mgo else q_d)
            ev_s_pct.append(float(r["lab_sulfur_wt_pct"])); ev_grade.append(g_id)
            ev_berth_hrs.append(0.0); ev_aux_mwh.append(0.0)
            ev_wind.append(0.0); ev_temp.append(0.0); ev_harbor_sox.append(0.0)

    with open(os.path.join(target_dir, "coastal_voyage_transits_2026.tsv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            s2_qa["leg_total_rows"] += 1
            if r["leg_status"] != "COMPLETED":
                s2_qa["VOID_LEG"] += 1
                continue
            s2_qa["leg_2026_completed"] += 1
            v = imo_to_idx[r["vessel_imo"]]
            t_s, _ = _to_min_2026(r["departure_timestamp_jst"])
            t_e, _ = _to_min_2026(r["arrival_timestamp_jst"])
            ev_v.append(v); ev_t.append(t_e); ev_t_start.append(t_s)
            ev_kind.append(core.EV_PASSAGE); ev_port.append(port_code_to_idx[r["dest_port_code"]])
            ev_ext_port.append(ext_code_to_idx[r["origin_port_code"]])
            ev_q_mgo.append(float(r["eca_transit_fuel_t"])); ev_q_hf.append(float(r["open_sea_fuel_t"]))
            ev_s_pct.append(0.0); ev_grade.append(0)
            ev_berth_hrs.append(0.0); ev_aux_mwh.append(0.0)
            ev_wind.append(0.0); ev_temp.append(0.0); ev_harbor_sox.append(0.0)

    ev_v = np.asarray(ev_v, dtype=np.int32)
    ev_t = np.asarray(ev_t, dtype=np.int32)
    order = np.lexsort((ev_t, ev_v))
    pack_port_fleet = {
        "n_vessels": n_v,
        "fleet": {
            "imos": imos, "operators": ops, "vessel_class": vclasses,
            "home_port": np.asarray(home_ports, dtype=int),
            "mgo_cap": np.asarray(mgo_cap, dtype=float),
            "hf_cap": np.asarray(hf_cap, dtype=float),
        },
        "mgo_open_t": np.asarray(mgo_open_t, dtype=float),
        "mgo_open_s": np.asarray(mgo_open_s, dtype=float),
        "hf_open_t": np.asarray(hf_open_t, dtype=float),
        "hf_open_s": np.asarray(hf_open_s, dtype=float),
        "mgo_close_t": np.asarray(mgo_close_t, dtype=float),
        "mgo_close_s": np.asarray(mgo_close_s, dtype=float),
        "hf_close_t": np.asarray(hf_close_t, dtype=float),
        "hf_close_s": np.asarray(hf_close_s, dtype=float),
        "ev_v": ev_v[order],
        "ev_t": ev_t[order],
        "ev_t_start": np.asarray(ev_t_start, dtype=np.int32)[order],
        "ev_kind": np.asarray(ev_kind, dtype=np.int8)[order],
        "ev_port": np.asarray(ev_port, dtype=np.int8)[order],
        "ev_ext_port": np.asarray(ev_ext_port, dtype=np.int8)[order],
        "ev_q_mgo": np.asarray(ev_q_mgo, dtype=np.float64)[order],
        "ev_q_hf": np.asarray(ev_q_hf, dtype=np.float64)[order],
        "ev_s_pct": np.asarray(ev_s_pct, dtype=np.float64)[order],
        "ev_grade": np.asarray(ev_grade, dtype=np.int8)[order],
        "ev_berth_hrs": np.asarray(ev_berth_hrs, dtype=np.float64)[order],
        "ev_aux_mwh": np.asarray(ev_aux_mwh, dtype=np.float64)[order],
        "ev_wind": np.asarray(ev_wind, dtype=np.float64)[order],
        "ev_temp": np.asarray(ev_temp, dtype=np.float64)[order],
        "ev_harbor_sox": np.asarray(ev_harbor_sox, dtype=np.float64)[order],
        "truth_by_port": {p["code"]: 0.0 for p in core.PORTS},
    }

    # --- Step 3: Waste Manifests TSV + Secondary Reagent NDJSON + Node_Tank_Balances ---
    nodes = [f for cl in core.BRINE_CLUSTERS for f in cl["facilities"]] + core.EXTERNAL_GENERATORS + core.RECOVERY_HUBS
    n_nodes = len(nodes)
    idx = {name: i for i, name in enumerate(nodes)}
    W = np.zeros((n_nodes, n_nodes), dtype=float)
    W_raw_all = np.zeros((n_nodes, n_nodes), dtype=float)
    R = np.zeros((n_nodes, n_nodes), dtype=float)
    s3_qa = {"COMPLETED": 0, "VOID_MANIFEST": 0, "REAGENT_ACCEPTED": 0}
    q_w_sums = np.zeros(4, dtype=float)

    with open(os.path.join(target_dir, "industrial_waste_manifests_2026.tsv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            st = r["manifest_status"]
            s3_qa[st] = s3_qa.get(st, 0) + 1
            mass_t = float(r["slurry_volume_m3"]) * float(r["sulfur_conc_kg_m3"]) / 1000.0
            i, j = idx[r["origin_node"]], idx[r["destination_node"]]
            W_raw_all[i, j] += mass_t
            if st == "COMPLETED":
                W[i, j] += mass_t
                q_w_sums[int(r["quarter"][-1]) - 1] += mass_t

    with open(os.path.join(target_dir, "secondary_reagent_supply_ledger_2026.ndjson"), encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            if rec.get("delivery_status") == "ACCEPTED":
                s3_qa["REAGENT_ACCEPTED"] += 1
                mass_t = float(rec["wet_mass_t"]) * float(rec["sulfur_wt_pct"]) / 100.0
                R[idx[rec["supplier_hub_code"]], idx[rec["buyer_facility_code"]]] += mass_t

    ws_bal = wb_bal["Node_Tank_Balances"]
    s_open = np.zeros(n_nodes)
    s_close = np.zeros(n_nodes)
    q_abs = np.zeros(n_nodes)
    o_bay = np.zeros(n_nodes)
    for row in ws_bal.iter_rows(min_row=2, values_only=True):
        if not row or not row[0]:
            continue
        i = idx[str(row[0])]
        s_open[i] = float(row[4])
        s_close[i] = float(row[5])
        q_abs[i] = float(row[6])
        o_bay[i] = float(row[7])

    F_full = W + R
    v_rec = np.maximum(0.0, (s_close - s_open) + q_abs + o_bay + F_full.sum(axis=1) - F_full.sum(axis=0))
    hub_resid_max = float(np.max(np.abs((s_close[17:] - s_open[17:]) + q_abs[17:] + o_bay[17:] + F_full[17:].sum(axis=1) - F_full[:, 17:].sum(axis=0))))
    v_rec[17:] = 0.0
    T_pool = s_close + q_abs + o_bay + F_full.sum(axis=1)
    P_full = F_full / T_pool[:, None]
    d_pool = o_bay / T_pool
    f_bay = np.linalg.solve(np.eye(n_nodes) - P_full, d_pool)
    eig_max = float(np.max(np.abs(np.linalg.eigvals(P_full))))

    pack_brine = {
        "nodes": nodes, "idx": idx, "W_waste": W, "R_reagent": R, "F_full": F_full,
        "o_bay": o_bay, "q_abs": q_abs, "s_open": s_open, "s_close": s_close,
        "v_true": v_rec, "T_pool": T_pool, "P_true": P_full, "d_true": d_pool,
        "f_bay_true": f_bay, "eig_max": eig_max, "hub_resid_max": hub_resid_max,
        "truth_by_cluster": {
            cl["code"]: float(sum(v_rec[idx[fn]] * f_bay[idx[fn]] for fn in cl["facilities"]))
            for cl in core.BRINE_CLUSTERS
        },
    }
    raw_rate = float(o_bay[17:].sum() / W_raw_all[:17, 17:].sum())
    s3_quick = core._brine_cluster_sums(W_raw_all[:17, 17:].sum(axis=1) * raw_rate, idx)

    pack_basin = {"seed": core.PRIMARY_SEED, "stack": pack_stack, "port_fleet": pack_port_fleet, "brine": pack_brine}
    s1 = core.evaluate_step1(pack_basin)
    s2 = core.evaluate_step2(pack_basin)
    s3 = core.evaluate_step3(pack_basin)

    # Extra per-complex Step 1 parameters and per-port Step 2 replay fuel/stockout breakdown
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
        s1_params[c] = {
            "n_valid": int(len(sd["days"])),
            "n_2026_downwind": int(np.sum(m26)),
            "alpha_hat": float(c1[0]),
            "alpha_kappa_hat": float(c1[1]),
            "beta0_hat": float(c2[0]),
            "beta1_hat": float(c2[1]),
            "mean_causal_conc_2026": float(np.mean((c2[0] + c2[1] * sd["inv_u"][m26]) * dM_26)),
            "k_deposition": float(cfg["k_deposition"]),
        }

    # Exact per-terminal MGO vs backup heavy-fuel split for workbook & memo
    s2_breakdown = {p["code"]: {"mgo_burned_t": 0.0, "hf_backup_t": 0.0, "mgo_s_t": 0.0, "hf_s_t": 0.0} for p in core.PORTS}
    ev_v_a = pack_port_fleet["ev_v"]
    ev_k_a = pack_port_fleet["ev_kind"]
    ev_p_a = pack_port_fleet["ev_port"]
    ev_qm_a = pack_port_fleet["ev_q_mgo"]
    ev_qh_a = pack_port_fleet["ev_q_hf"]
    ev_sp_a = pack_port_fleet["ev_s_pct"]
    starts = np.searchsorted(ev_v_a, np.arange(n_v), side="left")
    ends = np.searchsorted(ev_v_a, np.arange(n_v), side="right")
    passage_backup_t = 0.0
    for v in range(n_v):
        mt, ms = float(pack_port_fleet["mgo_open_t"][v]), float(pack_port_fleet["mgo_open_s"][v])
        ht, hs = float(pack_port_fleet["hf_open_t"][v]), float(pack_port_fleet["hf_open_s"][v])
        for ei in range(starts[v], ends[v]):
            k = int(ev_k_a[ei])
            if k == core.EV_BDN_MGO:
                q_in, s_in = float(ev_qm_a[ei]), float(ev_sp_a[ei])
                if mt + q_in > 0:
                    ms = (mt * ms + q_in * s_in) / (mt + q_in)
                mt += q_in
            elif k == core.EV_BDN_HF:
                q_in, s_in = float(ev_qh_a[ei]), float(ev_sp_a[ei])
                if ht + q_in > 0:
                    hs = (ht * hs + q_in * s_in) / (ht + q_in)
                ht += q_in
            elif k == core.EV_PASSAGE:
                ht = max(ht - float(ev_qh_a[ei]), 0.0)
                q_e = float(ev_qm_a[ei])
                mu = min(mt, q_e)
                bk = q_e - mu
                mt = max(mt - mu, 0.0)
                ht = max(ht - bk, 0.0)
                passage_backup_t += bk
            elif k == core.EV_BERTH:
                pcode = core.PORTS[int(ev_p_a[ei])]["code"]
                q_b = float(ev_qm_a[ei])
                mu = min(mt, q_b)
                bk = q_b - mu
                mt = max(mt - mu, 0.0)
                ht = max(ht - bk, 0.0)
                s2_breakdown[pcode]["mgo_burned_t"] += mu
                s2_breakdown[pcode]["hf_backup_t"] += bk
                s2_breakdown[pcode]["mgo_s_t"] += mu * (ms / 100.0)
                s2_breakdown[pcode]["hf_s_t"] += bk * (hs / 100.0)

    for p in core.PORTS:
        pc = p["code"]
        s2_breakdown[pc].update(s2_port_stats[pc])
        bk = s2_breakdown[pc]["hf_backup_t"]
        s2_breakdown[pc]["eff_hf_s_pct"] = (100.0 * s2_breakdown[pc]["hf_s_t"] / bk) if bk > 0 else 0.0
        s2_breakdown[pc]["eff_mgo_s_pct"] = (100.0 * s2_breakdown[pc]["mgo_s_t"] / max(s2_breakdown[pc]["mgo_burned_t"], 1e-9))

    return {
        "basin": pack_basin,
        "s1": s1, "s2": s2, "s3": s3,
        "s1_params": s1_params,
        "s2_breakdown": s2_breakdown,
        "s2_passage_backup_t": float(passage_backup_t),
        "s1_qa_counts": s1_qa, "s2_qa_counts": s2_qa, "s3_qa_counts": s3_qa,
        "s1_quick": s1_quick, "s2_quick": s2_quick_by_p, "s3_quick": s3_quick,
    }


# ---------------------------------------------------------------------------
# 3. Emit figures.json and effort.json from Cut-Pack Measurements
# ---------------------------------------------------------------------------

def build_figures_and_effort(res, out_gen_dir):
    s1, s2, s3 = res["s1"], res["s2"], res["s3"]
    bd = res["basin"]["brine"]
    s2d = s2["diagnostics"]

    s1_gold = {c: round(s1["by_complex"][c]["golden"], 2) for c in s1["by_complex"]}
    s1_bands = {}
    for c, cv in s1["by_complex"].items():
        g = cv["golden"]
        s1_bands[c] = _round_band_outward(min(min(cv["family"]), g * 0.968), max(max(cv["family"]), g * 1.032), 2)

    s2_gold = {p: round(s2["by_port"][p]["golden"], 2) for p in s2["by_port"]}
    s2_bands = {}
    for p, pv in s2["by_port"].items():
        g = pv["golden"]
        s2_bands[p] = _round_band_outward(min(min(pv["family"]), g * 0.968), max(max(pv["family"]), g * 1.032), 2)

    s3_gold = {cl: round(s3["by_cluster"][cl]["golden"], 2) for cl in s3["by_cluster"]}
    s3_bands = {}
    for cl, cv in s3["by_cluster"].items():
        g = cv["golden"]
        s3_bands[cl] = _round_band_outward(min(min(cv["family"]), g * 0.968), max(max(cv["family"]), g * 1.032), 2)

    tot_s1 = round(s1["golden_total"], 2)
    tot_s2 = round(s2["golden_total"], 2)
    tot_s3 = round(s3["golden_total"], 2)
    gold_call = _call_label_list(s1["golden_total"], s2["golden_total"], s3["golden_total"])

    iv_raw_tot = float(sum(s1["by_complex"][c]["iv_check"] for c in s1["by_complex"]))
    iv_by_c = {c: round(s1["by_complex"][c]["iv_check"], 2) for c in s1["by_complex"]}
    iv_tot = round(iv_raw_tot, 2)
    s1_fam_lo, s1_fam_hi = round(min(s1["family_total"]), 2), round(max(s1["family_total"]), 2)
    s2_fam_lo, s2_fam_hi = round(min(s2["family_total"]), 2), round(max(s2["family_total"]), 2)
    s3_fam_lo, s3_fam_hi = round(min(s3["family_total"]), 2), round(max(s3["family_total"]), 2)

    fifo_idx = s2["variant_names"].index("replay_fifo_hf")
    lifo_idx = s2["variant_names"].index("replay_lifo_hf")
    latest_idx = s2["variant_names"].index("replay_latest_bdn_hf")
    mc_idx = s3["variant_names"].index("coupled_mc_60k")
    net_out_idx = s3["variant_names"].index("coupled_net_outflow")

    n_s1_valid = res["s1_qa_counts"]["VALID"]
    n_s1_qa = res["s1_qa_counts"]["CAL_ZERO"] + res["s1_qa_counts"]["SPAN_CHECK"]
    s2q = res["s2_qa_counts"]
    n_s3_valid = res["s3_qa_counts"]["COMPLETED"]
    n_s3_qa = res["s3_qa_counts"]["VOID_MANIFEST"]
    n_s3_reag = res["s3_qa_counts"]["REAGENT_ACCEPTED"]

    conformed_counts = {
        "stack_valid_rows": n_s1_valid,
        "port_cy2026_completed_calls": s2q["berth_2026_completed"],
        "bdn_cy2026_completed": s2q["bdn_2026_completed"],
        "voyage_cy2026_completed_legs": s2q["leg_2026_completed"],
        "waste_completed_manifests": n_s3_valid,
        "reagent_accepted_deliveries": n_s3_reag,
    }

    total_berth_backup_t = sum(v["hf_backup_t"] for v in res["s2_breakdown"].values())
    total_berth_fuel_t = sum(v["aux_fuel_t"] for v in res["s2_breakdown"].values())

    figures = {
        "conformed_record_counts": conformed_counts,
        "qa_exclusions": {
            "CAL_ZERO": res["s1_qa_counts"]["CAL_ZERO"],
            "SPAN_CHECK": res["s1_qa_counts"]["SPAN_CHECK"],
            "stack_qa_total": n_s1_qa,
            "stack_total_rows": n_s1_valid + n_s1_qa,
            "MAINTENANCE_HOLD": s2q["MAINTENANCE_HOLD"],
            "berth_total_rows": s2q["berth_total_rows"],
            "berth_2025_rows": s2q["berth_2025_rows"],
            "VOID_BDN": s2q["VOID_BDN"],
            "bdn_total_rows": s2q["bdn_total_rows"],
            "bdn_2025_rows": s2q["bdn_2025_rows"],
            "VOID_LEG": s2q["VOID_LEG"],
            "leg_total_rows": s2q["leg_total_rows"],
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
        "step2_family_spread": round(s2_fam_hi - s2_fam_lo, 2),
        "step2_port_family_ranges": {
            p: [round(min(pv["family"]), 2), round(max(pv["family"]), 2)] for p, pv in s2["by_port"].items()
        },
        "step2_fifo_by_port": {p: round(s2["by_port"][p]["family"][fifo_idx], 2) for p in s2["by_port"]},
        "step2_fifo_total": round(s2["family_total"][fifo_idx], 2),
        "step2_lifo_by_port": {p: round(s2["by_port"][p]["family"][lifo_idx], 2) for p in s2["by_port"]},
        "step2_lifo_total": round(s2["family_total"][lifo_idx], 2),
        "step2_latest_bdn_total": round(s2["family_total"][latest_idx], 2),
        "step2_breakdown": {
            p: {k: round(v, 3) if isinstance(v, float) else v for k, v in bv.items()}
            for p, bv in res["s2_breakdown"].items()
        },
        "step2_fleet_diagnostics": {
            "n_vessels": res["basin"]["port_fleet"]["n_vessels"],
            "total_berth_fuel_t": round(total_berth_fuel_t, 2),
            "berth_hf_backup_t": round(total_berth_backup_t, 2),
            "passage_hf_backup_t": round(res["s2_passage_backup_t"], 2),
            "berth_backup_share_pct": round(100.0 * total_berth_backup_t / max(total_berth_fuel_t, 1e-9), 2),
            "mgo_surplus_over_berth_ratio": round(s2d["mgo_surplus_over_berth_ratio"], 2),
            "max_mgo_close_err_t": round(s2["max_mgo_close_err"], 6),
            "max_hf_close_err_t": round(s2["max_hf_close_err"], 6),
            "n_neg_prorata_vessels": int(s2d["n_neg_prorata_vessels"]),
            "min_prorata_mgo_t": round(s2d["min_prorata_mgo_t"], 2),
            "t_gold_vs_prorata": round(s2d["t_gold_vs_pr"], 2),
            "t_prorata_vs_gold": round(s2d["t_pr_vs_gold"], 2),
            "t_gold_vs_ann_hf": round(s2d["t_gold_vs_ahf"], 2),
            "t_ann_hf_vs_gold": round(s2d["t_ahf_vs_gold"], 2),
            "r2_sox_gold": round(s2d["r2_sox_gold"], 4),
            "r2_sox_prorata": round(s2d["r2_sox_prorata"], 4),
            "r2_sox_decl": round(s2d["r2_sox_decl"], 4),
        },
        "step2_shortcuts": {
            "declared_mgo_total": round(s2["declared_mgo_total"], 2),
            "annual_prorata_total": round(s2["annual_prorata_total"], 2),
            "chrono_mgo_ann_hf_total": round(s2["chrono_mgo_ann_hf_total"], 2),
            "all_deficit_max_hf_total": round(s2["all_deficit_max_hf_total"], 2),
            "port_month_agg_total": round(s2["port_month_agg_total"], 2),
            "berth_only_chrono_total": round(s2["berth_only_chrono_total"], 2),
            "declared_mgo_by_port": {p: round(pv["shortcuts"]["declared_mgo"], 2) for p, pv in s2["by_port"].items()},
            "annual_prorata_by_port": {p: round(pv["shortcuts"]["annual_prorata"], 2) for p, pv in s2["by_port"].items()},
            "chrono_ann_hf_by_port": {p: round(pv["shortcuts"]["chrono_mgo_ann_hf"], 2) for p, pv in s2["by_port"].items()},
            "all_deficit_max_hf_by_port": {p: round(pv["shortcuts"]["all_deficit_max_hf"], 2) for p, pv in s2["by_port"].items()},
            "pct_bias_declared": round(100.0 * (s2["declared_mgo_total"] - s2["golden_total"]) / s2["golden_total"], 1),
            "pct_bias_prorata": round(100.0 * (s2["annual_prorata_total"] - s2["golden_total"]) / s2["golden_total"], 1),
            "pct_bias_chrono_ann_hf": round(100.0 * (s2["chrono_mgo_ann_hf_total"] - s2["golden_total"]) / s2["golden_total"], 1),
        },
        "step3_cluster_burdens": s3_gold,
        "step3_cluster_bands": s3_bands,
        "step3_sector_total": tot_s3,
        "step3_family_range": [s3_fam_lo, s3_fam_hi],
        "step3_family_spread": round(s3_fam_hi - s3_fam_lo, 2),
        "step3_cluster_family_ranges": {
            cl: [round(min(cv["family"]), 2), round(max(cv["family"]), 2)] for cl, cv in s3["by_cluster"].items()
        },
        "step3_net_outflow_by_cluster": {cl: round(s3["by_cluster"][cl]["family"][net_out_idx], 2) for cl in s3["by_cluster"]},
        "step3_net_outflow_total": round(s3["family_total"][net_out_idx], 2),
        "step3_mc_by_cluster": {cl: round(s3["by_cluster"][cl]["family"][mc_idx], 2) for cl in s3["by_cluster"]},
        "step3_mc_total": round(s3["family_total"][mc_idx], 2),
        "step3_network_totals": {
            "total_bay_outfall_t": round(float(bd["o_bay"].sum()), 2),
            "total_waste_manifests_t": round(float(bd["W_waste"].sum()), 2),
            "total_reagent_returns_t": round(float(bd["R_reagent"].sum()), 2),
            "sector_c_virgin_t": round(float(bd["v_true"][:12].sum()), 2),
            "external_virgin_t": round(float(bd["v_true"][12:17].sum()), 2),
            "external_attributed_outfall_t": round(float(np.dot(bd["v_true"][12:17], bd["f_bay_true"][12:17])), 2),
            "opening_stock_attributed_outfall_t": round(float(np.dot(bd["s_open"], bd["f_bay_true"])), 2),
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
            "k_deposition": [cfg["k_deposition"] for cfg in core.COMPLEXES],
            "station_bearings_deg": [cfg["station_bearing_deg"] for cfg in core.COMPLEXES],
            "n_port_terminals": len(core.PORTS),
            "n_brine_nodes": 23,
            "n_pack_files": 13,
            "n_in_scope_files": 11,
            "n_cartesian_variants_primary": 1728,
            "n_cartesian_variants_3seeds": 5184,
            "mc_trajectories": 60000,
            "mc_seed": 2026,
            "unit_divisors": [100, 1000, 1000000],
            "step1_power_exponents": [-0.85, -1.15],
            "step2_heel_pcts": [0.3, 0.6],
            "step2_port_mean_mgo_s": 0.090,
            "rubric_points": [15, 25, 25, 25, 10, 100, 60, 35, 10, 8.33, 6.25],
        },
    }

    h_s1, h_s2, h_s3 = s1["direct_ols_total"], s2["declared_mgo_total"], s3["proc_only_total"]
    reflex_call = _call_label_list(h_s1, h_s2, h_s3)
    quick_call = _call_label_list(sum(res["s1_quick"].values()), sum(res["s2_quick"].values()), sum(res["s3_quick"].values()))
    drop_s1_call = _call_label_list(s1["direct_ols_total"], s2["golden_total"], s3["golden_total"])
    drop_s2_call = _call_label_list(s1["golden_total"], s2["annual_prorata_total"], s3["golden_total"])
    drop_s3_call = _call_label_list(s1["golden_total"], s2["golden_total"], s3["proc_only_total"])
    alone_s1_call = _call_label_list(s1["golden_total"], h_s2, h_s3)
    alone_s2_call = _call_label_list(h_s1, s2["golden_total"], h_s3)
    alone_s3_call = _call_label_list(h_s1, h_s2, s3["golden_total"])

    golden_fam_entries = []
    for k in range(12):
        c_k = _call_label_list(s1["family_total"][k], s2["family_total"][k], s3["family_total"][k])
        golden_fam_entries.append({
            "name": f"{s1['variant_names'][k]} + {s2['variant_names'][k]} + {s3['variant_names'][k]}",
            "answer": c_k,
        })

    sp1, sp2, sp3 = s1_fam_hi - s1_fam_lo, s2_fam_hi - s2_fam_lo, s3_fam_hi - s3_fam_lo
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
            "Step1": {"title": "Thermal smelter and refinery stack plume causal exceedance estimation", "hard": True, "share": 25.0},
            "Step2": {"title": "Maritime port auxiliary chronological two-tank bunker reserve adequacy replay", "hard": True, "share": 25.0},
            "Step3": {"title": "Off-site brine recovery network closed-loop multi-ledger mass reconciliation", "hard": True, "share": 25.0},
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
                        "port_cy2026_completed_calls": s2q["berth_total_rows"],
                        "bdn_cy2026_completed": 0,
                        "voyage_cy2026_completed_legs": 0,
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
                "name": "Port auxiliary two-tank bunker reserve replay burdens (Step 2)",
                "graded_as": "Step 2 result",
                "step": "Step2",
                "figure": "step2_port_burdens",
                "depends": ["R1"],
                "golden": s2_gold,
                "bands": s2_bands,
                "precedent": ["L11", "L26"],
                "passes": {
                    "quick": {p: round(v, 2) for p, v in res["s2_quick"].items()},
                    "careful": {p: round(pv["shortcuts"]["annual_prorata"], 2) for p, pv in s2["by_port"].items()},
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
                "sentence": "Track each vessel's MGO and heavy-fuel tanks chronologically across bunker deliveries, coastal ECA transits, and port berth stays rather than using declared berth grades or annual pro-rata splits.",
                "rescues": ["R3"],
            },
            {
                "sentence": "Couple commercial regenerated secondary-reagent return deliveries from recovery hubs back to regulated facilities inside the 23-node mass balance.",
                "rescues": ["R4"],
            },
        ],
        "judgments": {
            "total": 4,
            "items": [
                {"id": "J1", "name": "Closed-duct stack front-door dispersion estimation verified by fuel-sulfur assay IV", "kind": "deep", "precedent": ["L28", "L08"]},
                {"id": "J2", "name": "Vessel-by-vessel chronological two-tank bunker reserve adequacy and fuel-switchover replay across four terminals", "kind": "deep", "precedent": ["L11", "L26"]},
                {"id": "J3", "name": "Coupled 23-node facility-processor closed-loop brine and secondary-reagent mass balance reconciliation", "kind": "deep", "precedent": ["L58", "N25"]},
                {"id": "J4", "name": "Layer-1 QA exclusions, JST/UTC alignment, and unit harmonization across 13 archive files", "kind": "reflex", "precedent": ["R01"]},
            ],
        },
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
                    "name": "Vessel-by-vessel chronological two-tank bunker reserve adequacy and switchover replay",
                    "kind": "stump",
                    "step": "Step2",
                    "precedent": ["L11", "L26"],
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
                {"name": "reflex_direct_decl_proc", "answer": reflex_call},
                {"name": "rigorous_did_prorata_proc", "answer": _call_label_list(s1["did_wind_total"], s2["annual_prorata_total"], s3["proc_only_total"])},
                {"name": "generous_over_alldef_net", "answer": _call_label_list(s1["over_corr_total"], s2["all_deficit_max_hf_total"], s3["naive_reagent_net_total"])},
                {"name": "hedge_backdoor_pm_1hop", "answer": _call_label_list(s1["backdoor_m_total"], s2["port_month_agg_total"], s3["renorm_1hop_total"])},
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
# 4. Golden Deliverables (XLSX Workbook + DOCX Decision Memorandum)
# ---------------------------------------------------------------------------

def _build_golden_xlsx(res, figures, xlsx_path):
    """Build domain-native imcabib_fy2027_exceedance_bridge.xlsx with live formulas across all 10 units."""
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

    hdrs1 = [
        "Regulated Sector", "Reconciled 2026 Burden (t S-eq/yr)", "FY2027 Priority Rank",
        "Statutory Action Band", "Margin to Lower Line", "Headroom to Next Line",
        "Unadjusted Benchmark (t S-eq/yr)", "Unadjusted Bias (t S-eq/yr)", "Reconciled Share",
    ]
    for ci, h in enumerate(hdrs1, 1):
        ws1.cell(7, ci, h)
    _style_hdr(ws1, 7, 9)
    ws1.row_dimensions[7].height = 28

    sector_links = [
        ("Maritime Port Auxiliary Operations", "='Port Fleet Replay'!K8", figures["step2_shortcuts"]["declared_mgo_total"]),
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
    ws1.cell(11, 4, "Lead: Maritime Port Auxiliary Operations")
    ws1.cell(11, 7, "=SUM(G8:G10)")
    ws1.cell(11, 8, "=G11-B11")
    ws1.cell(11, 9, "=SUM(I8:I10)")
    _style_row(ws1, 11, 9, bold=True, fill=tot_fill, num_cols={2, 7, 8})
    ws1.cell(11, 9).number_format = "0.0%"
    ws1.cell(11, 9).alignment = Alignment(horizontal="right")

    ws1["A13"] = "CY2026 Sub-Basin Burden Breakdown (All Ten Regulated Sub-Basin Units)"
    ws1["A13"].font = f_sec
    hdr_sub = ["Sector", "Unit Code", "Unit Name", "2026 Burden (t S-eq/yr)", "Low Band", "High Band", "Share of Sector"]
    for ci, h in enumerate(hdr_sub, 1):
        ws1.cell(14, ci, h)
    _style_hdr(ws1, 14, 7)

    sub_rows = [
        ("Maritime Port Auxiliary", "NGY-WP", "Nagoya West Pier", "='Port Fleet Replay'!K4", figures["step2_port_bands"]["NGY-WP"], "$B$8"),
        ("Maritime Port Auxiliary", "YOK-CB", "Yokkaichi Container Basin", "='Port Fleet Replay'!K5", figures["step2_port_bands"]["YOK-CB"], "$B$8"),
        ("Maritime Port Auxiliary", "MKW-BW", "Mikawa Bulk Wharf", "='Port Fleet Replay'!K6", figures["step2_port_bands"]["MKW-BW"], "$B$8"),
        ("Maritime Port Auxiliary", "TSU-MQ", "Tsu-Matsusaka Coastal Quay", "='Port Fleet Replay'!K7", figures["step2_port_bands"]["TSU-MQ"], "$B$8"),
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

    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "Reconciled vs Unadjusted CY2026 Sector Burdens (t S-eq/yr)"
    chart.y_axis.title = "t S-eq/yr"
    chart.add_data(Reference(ws1, min_col=2, min_row=7, max_row=10), titles_from_data=True)
    chart.add_data(Reference(ws1, min_col=7, min_row=7, max_row=10), titles_from_data=True)
    chart.set_categories(Reference(ws1, min_col=1, min_row=8, max_row=10))
    chart.width = 16
    chart.height = 9.5
    ws1.add_chart(chart, "A27")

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
        for col_4dp in (5, 6, 7, 8):
            ws2.cell(rr, col_4dp).number_format = "0.0000"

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

    # ---------------- Sheet 3: Port Fleet Replay (4 Terminals) ----------------
    ws3 = wb.create_sheet("Port Fleet Replay")
    ws3.merge_cells("A1:K1")
    ws3["A1"] = "Sector B: Commercial Maritime Fleet Chronological Two-Tank Bunker Reserve Operations (CY2026)"
    ws3["A1"].fill = navy
    ws3["A1"].font = f_title
    ws3.row_dimensions[1].height = 24

    hdrs3 = [
        "Port Code", "Terminal Name", "CY2026 Calls", "Total Aux Fuel (t)",
        "MGO Burned (t)", "Eff. MGO S (%)", "MGO Sulfur (t)",
        "Backup HF Burned (t)", "Eff. Backup HF S (%)", "Backup HF Sulfur (t)",
        "2026 Total Burden (t S-eq/yr)",
    ]
    for ci, h in enumerate(hdrs3, 1):
        ws3.cell(3, ci, h)
    _style_hdr(ws3, 3, 11)

    for idx_p, pcfg in enumerate(core.PORTS):
        rr = 4 + idx_p
        p = pcfg["code"]
        bk = res["s2_breakdown"][p]
        ws3.cell(rr, 1, p)
        ws3.cell(rr, 2, pcfg["name"])
        ws3.cell(rr, 3, bk["calls_2026"])
        ws3.cell(rr, 4, f"=E{rr}+H{rr}")
        ws3.cell(rr, 5, round(bk["mgo_burned_t"], 3))
        ws3.cell(rr, 6, round(bk["eff_mgo_s_pct"], 4))
        ws3.cell(rr, 7, f"=E{rr}*F{rr}/100")
        ws3.cell(rr, 8, round(bk["hf_backup_t"], 3))
        ws3.cell(rr, 9, round(bk["eff_hf_s_pct"], 4))
        ws3.cell(rr, 10, f"=H{rr}*I{rr}/100")
        ws3.cell(rr, 11, f"=G{rr}+J{rr}")
        _style_row(ws3, rr, 11, num_cols={4, 5, 6, 7, 8, 9, 10, 11})
        ws3.cell(rr, 3).number_format = "#,##0"
        ws3.cell(rr, 6).number_format = "0.0000"
        ws3.cell(rr, 9).number_format = "0.0000"

    ws3.cell(8, 1, "Sector B Total")
    ws3.cell(8, 2, "Maritime Port Auxiliary Operations (Four Terminals)")
    ws3.cell(8, 3, "=SUM(C4:C7)")
    ws3.cell(8, 4, "=SUM(D4:D7)")
    ws3.cell(8, 5, "=SUM(E4:E7)")
    ws3.cell(8, 7, "=SUM(G4:G7)")
    ws3.cell(8, 8, "=SUM(H4:H7)")
    ws3.cell(8, 10, "=SUM(J4:J7)")
    ws3.cell(8, 11, "=SUM(K4:K7)")
    _style_row(ws3, 8, 11, bold=True, fill=tot_fill, num_cols={4, 5, 7, 8, 10, 11})
    ws3.cell(8, 3).number_format = "#,##0"

    ws3["A10"] = "Physical Verification & Comparison Against Non-Chronological and Single-Tank Benchmarks"
    ws3["A10"].font = f_sec
    hdr_d3 = [
        "Port Code", "Declared MGO (t/yr)", "Annual Pro-Rata (t/yr)",
        "Single-Tank MGO + Ann. Mean HF (t/yr)", "All-Deficit Max HF (t/yr)",
        "FIFO HF Variant (t/yr)", "LIFO HF Variant (t/yr)",
    ]
    for ci, h in enumerate(hdr_d3, 1):
        ws3.cell(11, ci, h)
    _style_hdr(ws3, 11, 7)
    for idx_p, pcfg in enumerate(core.PORTS):
        rr = 12 + idx_p
        p = pcfg["code"]
        ws3.cell(rr, 1, p)
        ws3.cell(rr, 2, figures["step2_shortcuts"]["declared_mgo_by_port"][p])
        ws3.cell(rr, 3, figures["step2_shortcuts"]["annual_prorata_by_port"][p])
        ws3.cell(rr, 4, figures["step2_shortcuts"]["chrono_ann_hf_by_port"][p])
        ws3.cell(rr, 5, figures["step2_shortcuts"]["all_deficit_max_hf_by_port"][p])
        ws3.cell(rr, 6, figures["step2_fifo_by_port"][p])
        ws3.cell(rr, 7, figures["step2_lifo_by_port"][p])
        _style_row(ws3, rr, 7, num_cols={2, 3, 4, 5, 6, 7})
    ws3.cell(16, 1, "Sector Total")
    for ci, col_l in enumerate(["B", "C", "D", "E", "F", "G"], 2):
        ws3.cell(16, ci, f"=SUM({col_l}12:{col_l}15)")
    _style_row(ws3, 16, 7, bold=True, fill=tot_fill, num_cols={2, 3, 4, 5, 6, 7})

    fd = figures["step2_fleet_diagnostics"]
    ws3["A18"] = "Fleet Physical Closure & Harbor Ambient Corroboration"
    ws3["A18"].font = f_sec
    diag_items = [
        ("Dec 31 Tank Sounding Max Closure Error (MGO / Heavy Fuel)", f"{fd['max_mgo_close_err_t']:.6f} t / {fd['max_hf_close_err_t']:.6f} t"),
        ("Inventory-Adjusted Net Annual Fleet MGO Draw / Berth Fuel Ratio", f"{fd['mgo_surplus_over_berth_ratio']:.2f} times"),
        ("Vessels Falling More Than 1.0 t Below Zero Under Annual Pro-Rata", f"{fd['n_neg_prorata_vessels']} vessels (minimum implied MGO balance {fd['min_prorata_mgo_t']:.2f} t)"),
        ("Outside-Bay Coastal ECA Passage Backup Heavy-Fuel Draw", f"{fd['passage_hf_backup_t']:.2f} t (vs {fd['berth_hf_backup_t']:.2f} t at Ise-Mikawa berths)"),
        ("Independent Harbor SOx Physical Corroboration (Two-Tank vs Pro-Rata / Ann-Mean HF)", f"t = +{fd['t_gold_vs_prorata']:.1f} (pro-rata t = {fd['t_prorata_vs_gold']:+.2f}); t = +{fd['t_gold_vs_ann_hf']:.1f} (ann-mean HF t = {fd['t_ann_hf_vs_gold']:+.2f})"),
    ]
    for di, (lbl, val) in enumerate(diag_items, 19):
        ws3.cell(di, 1, lbl)
        ws3.merge_cells(start_row=di, start_column=1, end_row=di, end_column=4)
        ws3.cell(di, 5, val)
        ws3.merge_cells(start_row=di, start_column=5, end_row=di, end_column=11)
        ws3.cell(di, 1).font = f_bold
        ws3.cell(di, 5).font = f_body
    ws3.freeze_panes = "A4"
    for ci, wv in enumerate([13, 28, 13, 17, 15, 14, 15, 19, 17, 18, 22], 1):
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
        ws4.cell(rr, 3, round(float(bd["s_open"][idx_n]), 6))
        ws4.cell(rr, 4, round(float(bd["s_close"][idx_n]), 6))
        ws4.cell(rr, 5, round(float(bd["q_abs"][idx_n]), 6))
        ws4.cell(rr, 6, round(float(bd["o_bay"][idx_n]), 6))
        ws4.cell(rr, 7, round(float(out_sum[idx_n]), 6))
        ws4.cell(rr, 8, round(float(in_sum[idx_n]), 6))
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
    ws5.merge_cells("A1:H1")
    ws5["A1"] = "Comparison of Defensible Specification Variants and Rejected Unadjusted Benchmarks"
    ws5["A1"].fill = navy
    ws5["A1"].font = f_title
    ws5.row_dimensions[1].height = 24

    hdrs5 = ["Sector", "Specification / Benchmark", "Status", "Unit 1 (t/yr)", "Unit 2 (t/yr)", "Unit 3 (t/yr)", "Unit 4 (t/yr)", "Sector Total (t/yr)"]
    for ci, h in enumerate(hdrs5, 1):
        ws5.cell(3, ci, h)
    _style_hdr(ws5, 3, 8)

    s1, s2, s3 = res["s1"], res["s2"], res["s3"]
    alt_rows = [
        ("Stack Plumes", "Primary closed-duct wind-interacted attribution", "Primary",
         s1["by_complex"]["YOK-SM1"]["golden"], s1["by_complex"]["CHT-RF2"]["golden"], s1["by_complex"]["KNR-CL3"]["golden"], None),
        ("Stack Plumes", "Exogenous feedstock fuel-sulfur assay 2SLS IV", "Valid variant",
         s1["by_complex"]["YOK-SM1"]["iv_check"], s1["by_complex"]["CHT-RF2"]["iv_check"], s1["by_complex"]["KNR-CL3"]["iv_check"], None),
        ("Stack Plumes", "4-quartile wind-stratified attribution", "Valid variant",
         s1["by_complex"]["YOK-SM1"]["family"][7], s1["by_complex"]["CHT-RF2"]["family"][7], s1["by_complex"]["KNR-CL3"]["family"][7], None),
        ("Stack Plumes", "Direct throughput OLS (omitting CEMS stack stream)", "Rejected",
         s1["by_complex"]["YOK-SM1"]["shortcuts"]["direct_ols"], s1["by_complex"]["CHT-RF2"]["shortcuts"]["direct_ols"], s1["by_complex"]["KNR-CL3"]["shortcuts"]["direct_ols"], None),
        ("Stack Plumes", "Downwind minus off-plume cross-wind DiD", "Rejected",
         s1["by_complex"]["YOK-SM1"]["shortcuts"]["did_wind"], s1["by_complex"]["CHT-RF2"]["shortcuts"]["did_wind"], s1["by_complex"]["KNR-CL3"]["shortcuts"]["did_wind"], None),
        ("Port Auxiliary", "Primary well-mixed two-tank chronological replay (4 terminals)", "Primary",
         s2["by_port"]["NGY-WP"]["golden"], s2["by_port"]["YOK-CB"]["golden"], s2["by_port"]["MKW-BW"]["golden"], s2["by_port"]["TSU-MQ"]["golden"]),
        ("Port Auxiliary", "FIFO heavy-fuel lot draw two-tank chronological replay", "Valid variant",
         s2["by_port"]["NGY-WP"]["family"][1], s2["by_port"]["YOK-CB"]["family"][1], s2["by_port"]["MKW-BW"]["family"][1], s2["by_port"]["TSU-MQ"]["family"][1]),
        ("Port Auxiliary", "LIFO heavy-fuel lot draw two-tank chronological replay", "Valid variant",
         s2["by_port"]["NGY-WP"]["family"][2], s2["by_port"]["YOK-CB"]["family"][2], s2["by_port"]["MKW-BW"]["family"][2], s2["by_port"]["TSU-MQ"]["family"][2]),
        ("Port Auxiliary", "Declared berth MGO logbook grade (ignoring tank stockouts)", "Rejected",
         s2["by_port"]["NGY-WP"]["shortcuts"]["declared_mgo"], s2["by_port"]["YOK-CB"]["shortcuts"]["declared_mgo"], s2["by_port"]["MKW-BW"]["shortcuts"]["declared_mgo"], s2["by_port"]["TSU-MQ"]["shortcuts"]["declared_mgo"]),
        ("Port Auxiliary", "Vessel annual pro-rata deficit split at annual-mean heavy fuel", "Rejected",
         s2["by_port"]["NGY-WP"]["shortcuts"]["annual_prorata"], s2["by_port"]["YOK-CB"]["shortcuts"]["annual_prorata"], s2["by_port"]["MKW-BW"]["shortcuts"]["annual_prorata"], s2["by_port"]["TSU-MQ"]["shortcuts"]["annual_prorata"]),
        ("Port Auxiliary", "Single-tank chronological MGO replay at annual-mean heavy fuel", "Rejected",
         s2["by_port"]["NGY-WP"]["shortcuts"]["chrono_mgo_ann_hf"], s2["by_port"]["YOK-CB"]["shortcuts"]["chrono_mgo_ann_hf"], s2["by_port"]["MKW-BW"]["shortcuts"]["chrono_mgo_ann_hf"], s2["by_port"]["TSU-MQ"]["shortcuts"]["chrono_mgo_ann_hf"]),
        ("Port Auxiliary", "All annual MGO deficits assigned to berth at peak HSFO sulfur", "Rejected",
         s2["by_port"]["NGY-WP"]["shortcuts"]["all_deficit_max_hf"], s2["by_port"]["YOK-CB"]["shortcuts"]["all_deficit_max_hf"], s2["by_port"]["MKW-BW"]["shortcuts"]["all_deficit_max_hf"], s2["by_port"]["TSU-MQ"]["shortcuts"]["all_deficit_max_hf"]),
        ("Brine Recovery", "Primary coupled 23-node pool-basis mass conservation", "Primary",
         s3["by_cluster"]["NCS"]["golden"], s3["by_cluster"]["CSF"]["golden"], s3["by_cluster"]["SMT"]["golden"], None),
        ("Brine Recovery", "Steady-state net-outflow coupled basis", "Valid variant",
         s3["by_cluster"]["NCS"]["family"][1], s3["by_cluster"]["CSF"]["family"][1], s3["by_cluster"]["SMT"]["family"][1], None),
        ("Brine Recovery", "Seeded stochastic absorbing-walk verification (60k, seed 2026)", "Valid variant",
         s3["by_cluster"]["NCS"]["family"][11], s3["by_cluster"]["CSF"]["family"][11], s3["by_cluster"]["SMT"]["family"][11], None),
        ("Brine Recovery", "Processor-only waste-manifest chain (omitting reagent returns)", "Rejected",
         s3["by_cluster"]["NCS"]["shortcuts"]["proc_only"], s3["by_cluster"]["CSF"]["shortcuts"]["proc_only"], s3["by_cluster"]["SMT"]["shortcuts"]["proc_only"], None),
        ("Brine Recovery", "Naive reagent subtraction without coupled facility-hub loop", "Rejected",
         s3["by_cluster"]["NCS"]["shortcuts"]["naive_reagent_net"], s3["by_cluster"]["CSF"]["shortcuts"]["naive_reagent_net"], s3["by_cluster"]["SMT"]["shortcuts"]["naive_reagent_net"], None),
    ]
    for idx_a, (sec, desc, st, u1, u2, u3, u4) in enumerate(alt_rows):
        rr = 4 + idx_a
        ws5.cell(rr, 1, sec)
        ws5.cell(rr, 2, desc)
        ws5.cell(rr, 3, st)
        ws5.cell(rr, 4, round(u1, 2))
        ws5.cell(rr, 5, round(u2, 2))
        ws5.cell(rr, 6, round(u3, 2))
        if u4 is not None:
            ws5.cell(rr, 7, round(u4, 2))
        ws5.cell(rr, 8, f"=SUM(D{rr}:G{rr})")
        _style_row(ws5, rr, 8, bold=(st == "Primary"), fill=(accent_fill if st == "Primary" else None), num_cols={4, 5, 6, 7, 8})
    ws5.freeze_panes = "A4"
    for ci, wv in enumerate([16, 56, 14, 13, 13, 13, 13, 18], 1):
        ws5.column_dimensions[get_column_letter(ci)].width = wv

    # ---------------- Sheet 6: Sources and QA (All 13 Files) ----------------
    ws6 = wb.create_sheet("Sources and QA")
    ws6.merge_cells("A1:E1")
    ws6["A1"] = "Archive Inventory, Quality-Assurance Exclusions, and Scope Reconciliation (13 Files)"
    ws6["A1"].fill = navy
    ws6["A1"].font = f_title
    ws6.row_dimensions[1].height = 24

    hdrs6 = ["Archive File", "Scope Status", "Total Rows / Records", "Valid CY2026 / Active", "QA Exclusions / Handling"]
    for ci, h in enumerate(hdrs6, 1):
        ws6.cell(3, ci, h)
    _style_hdr(ws6, 3, 5)

    qa = figures["qa_exclusions"]
    cc = figures["conformed_record_counts"]
    qa_rows = [
        ("ise_mikawa_monitoring_notice_2026.pdf", "In Scope", 2, 2, "Compliance Memorandum IMB-2026-09: CY2026 JST cutoff, physical accounting definitions, lower-inclusive lines 45/125/195"),
        ("basin_facility_and_monitor_registry.html", "In Scope", 30, 30, "3 complexes, 4 port terminals, 23 brine nodes, QA exclusions, UTC/JST clocks, mass conversions, 5 carriers"),
        ("airshed_stack_and_corridor_hourly_2022_2026.csv", "In Scope", qa["stack_total_rows"], cc["stack_valid_rows"],
         f"Excluded {qa['CAL_ZERO']} CAL_ZERO and {qa['SPAN_CHECK']} SPAN_CHECK; aligned CHT-RF2 UTC->JST; converted mg/Nm3->kg/block"),
        ("feedstock_fuel_sulfur_assays_2022_2026.xml", "In Scope", 783, 783, "Weekly feedstock sulfur wt% and discharge port joined by (complex_code, lot_code)"),
        ("port_vessel_berth_calls_2025_2026.csv", "In Scope", qa["berth_total_rows"], cc["port_cy2026_completed_calls"],
         f"Excluded {qa['MAINTENANCE_HOLD']} MAINTENANCE_HOLD rows and {qa['berth_2025_rows']:,} prior-year 2025 calls"),
        ("regional_bunker_delivery_notes_2025_2026.csv", "In Scope", qa["bdn_total_rows"], cc["bdn_cy2026_completed"],
         f"Excluded {qa['VOID_BDN']} VOID_BDN superseded receipts and {qa['bdn_2025_rows']:,} prior-year 2025 stems"),
        ("coastal_voyage_transits_2026.tsv", "In Scope", qa["leg_total_rows"], cc["voyage_cy2026_completed_legs"],
         f"Excluded {qa['VOID_LEG']} VOID_LEG amended filings; retained CY2026 coastal ECA and open-sea fuel burns"),
        ("industrial_waste_manifests_2026.tsv", "In Scope", qa["waste_total_rows"], cc["waste_completed_manifests"],
         f"Excluded {qa['VOID_MANIFEST']} VOID_MANIFEST revisions; converted slurry m3 * kg/m3 / 1,000 -> t S-eq"),
        ("secondary_reagent_supply_ledger_2026.ndjson", "In Scope", cc["reagent_accepted_deliveries"], cc["reagent_accepted_deliveries"],
         "All accepted HUB -> regulated facility deliveries converted via wet_t * wt_pct / 100"),
        ("recovery_hub_tank_and_outfall_balances_2026.xlsx", "In Scope", 1443, 1443, "23 brine node tank/outfall balances + 1,420 Jan 1/Dec 31 vessel tank soundings"),
        ("coastal_meteorology_synoptic_2021_2026.csv", "In Scope", 2191, 2191, "Daily Tokai synoptic weather archive (incl. 2024-02-29 leap day)"),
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
    for ci, wv in enumerate([46, 12, 18, 22, 68], 1):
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
    fig.savefig(path, dpi=180, bbox_inches="tight", facecolor="white", metadata={"Software": None})
    plt.close(fig)


def _shade_cell(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'))


def _set_cell_margins(cell, top=60, bottom=60, left=100, right=100):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def _build_golden_docx(res, figures, docx_path):
    """Build concise formal Ministerial Enforcement Decision Memorandum (docx) opening on Page 1 with ranking & lead."""
    work_img = tempfile.mkdtemp(prefix="imcabib-docx-charts-")
    try:
        # Chart 1: Reconciled vs Unadjusted Sector Bridge
        fig, ax = plt.subplots(figsize=(6.4, 3.3))
        labels = ["Maritime Port\nAuxiliary", "Off-Site Brine\nRecovery", "Thermal Stack\nPlumes"]
        rec_vals = [figures["step2_sector_total"], figures["step3_sector_total"], figures["step1_sector_total"]]
        unadj_vals = [
            figures["step2_shortcuts"]["declared_mgo_total"],
            figures["step3_shortcuts"]["proc_only_total"],
            figures["step1_shortcuts"]["direct_ols_total"],
        ]
        y = np.arange(len(labels))
        h = 0.34
        ax.barh(y + h / 2, rec_vals, height=h, color="#1B365D", label="Reconciled Burden")
        ax.barh(y - h / 2, unadj_vals, height=h, color="#B0BEC5", label="Unadjusted Benchmark")
        for line_x, col_l, lbl_l in [(45, "#2E7D32", "45"), (125, "#E65100", "125"), (195, "#B71C1C", "195")]:
            ax.axvline(line_x, color=col_l, linestyle="--", linewidth=1.1, alpha=0.85)
            ax.text(line_x + 2, 2.48, lbl_l, color=col_l, fontsize=8, fontweight="bold")
        for i_v, (rv, uv) in enumerate(zip(rec_vals, unadj_vals)):
            ax.text(rv + 3, y[i_v] + h / 2, f"{rv:.1f}", va="center", fontsize=8.5, fontweight="bold", color="#1B365D")
            ax.text(uv + 3, y[i_v] - h / 2, f"{uv:.1f}", va="center", fontsize=8, color="#546E7A")
        ax.set_yticks(y)
        ax.set_yticklabels(labels, fontsize=9, fontweight="bold")
        ax.invert_yaxis()
        ax.set_xlim(0, 275)
        ax.set_xlabel("CY2026 Sulfur-Equivalent Burden (t S-eq/yr)", fontsize=8.5)
        ax.set_title("Reconciled vs Unadjusted CY2026 Regulated Sector Burdens", fontsize=9.5, fontweight="bold")
        ax.legend(loc="lower right", frameon=True, fontsize=8)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        c1_path = os.path.join(work_img, "c1_bridge.png")
        _save_fig_clean(fig, c1_path)

        # Chart 2: Four-Terminal Port Auxiliary Two-Tank Replay vs Partial Benchmarks
        fig, ax = plt.subplots(figsize=(6.4, 3.3))
        pcodes = ["NGY-WP", "YOK-CB", "MKW-BW", "TSU-MQ"]
        plabs = ["Nagoya West\nPier", "Yokkaichi\nContainer", "Mikawa Bulk\nWharf", "Tsu-Matsusaka\nQuay"]
        x = np.arange(4)
        w = 0.20
        ax.bar(x - 1.5 * w, [figures["step2_port_burdens"][p] for p in pcodes], w, color="#1B365D", label="Two-Tank Replay")
        ax.bar(x - 0.5 * w, [figures["step2_shortcuts"]["chrono_ann_hf_by_port"][p] for p in pcodes], w, color="#42A5F5", label="Single-Tank + Ann. HF")
        ax.bar(x + 0.5 * w, [figures["step2_shortcuts"]["annual_prorata_by_port"][p] for p in pcodes], w, color="#90A4AE", label="Annual Pro-Rata")
        ax.bar(x + 1.5 * w, [figures["step2_shortcuts"]["declared_mgo_by_port"][p] for p in pcodes], w, color="#CFD8DC", label="Declared MGO")
        ax.set_xticks(x)
        ax.set_xticklabels(plabs, fontsize=8.5)
        ax.set_ylabel("2026 Auxiliary Burden (t S-eq/yr)", fontsize=8.5)
        ax.set_title("Four-Terminal Port Auxiliary Sulfur Burden: Two-Tank Operations vs Shortcuts", fontsize=9.5, fontweight="bold")
        ax.legend(fontsize=7.5, ncol=2)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        c2_path = os.path.join(work_img, "c2_port.png")
        _save_fig_clean(fig, c2_path)

        # Chart 3: Stack Plumes & Brine Recovery Side-by-Side
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.5, 3.1))
        c_codes = ["YOK-SM1", "CHT-RF2", "KNR-CL3"]
        x1 = np.arange(3)
        w1 = 0.25
        ax1.bar(x1 - w1, [figures["step1_complex_burdens"][c] for c in c_codes], w1, color="#1B365D", label="Reconciled")
        ax1.bar(x1, [figures["step1_iv_by_complex"][c] for c in c_codes], w1, color="#2B6CB0", label="Assay IV")
        ax1.bar(x1 + w1, [figures["step1_shortcuts"]["direct_ols_by_complex"][c] for c in c_codes], w1, color="#CFD8DC", label="Direct OLS")
        ax1.set_xticks(x1)
        ax1.set_xticklabels(["Yokkaichi", "Chita", "Kinuura"], fontsize=8)
        ax1.set_ylabel("t S-eq/yr", fontsize=8)
        ax1.set_title("Thermal Stack Plumes", fontsize=9, fontweight="bold")
        ax1.legend(fontsize=7)
        ax1.spines["top"].set_visible(False)
        ax1.spines["right"].set_visible(False)

        b_codes = ["NCS", "CSF", "SMT"]
        ax2.bar(x1 - w1, [figures["step3_cluster_burdens"][c] for c in b_codes], w1, color="#1B365D", label="Coupled 23-Node")
        ax2.bar(x1, [figures["step3_shortcuts"]["proc_only_by_cluster"][c] for c in b_codes], w1, color="#B0BEC5", label="Processor-Only")
        ax2.bar(x1 + w1, [res["s3"]["by_cluster"][c]["shortcuts"]["naive_reagent_net"] for c in b_codes], w1, color="#90CAF9", label="Naive Net")
        ax2.set_xticks(x1)
        ax2.set_xticklabels(["Northern", "Central", "Southern"], fontsize=8)
        ax2.set_title("Brine Recovery Clusters", fontsize=9, fontweight="bold")
        ax2.legend(fontsize=7)
        ax2.spines["top"].set_visible(False)
        ax2.spines["right"].set_visible(False)
        fig.tight_layout()
        c3_path = os.path.join(work_img, "c3_stack_brine.png")
        _save_fig_clean(fig, c3_path)

        # Chart 4: Robustness Range Across All 12 Variants per Sector
        fig, ax = plt.subplots(figsize=(6.4, 2.9))
        sec_names = ["Maritime Port Auxiliary", "Off-Site Brine Recovery", "Thermal Stack Plumes"]
        fams = [res["s2"]["family_total"], res["s3"]["family_total"], res["s1"]["family_total"]]
        golds = [figures["step2_sector_total"], figures["step3_sector_total"], figures["step1_sector_total"]]
        ypos = np.arange(3)
        for i_s in range(3):
            lo_s, hi_s = min(fams[i_s]), max(fams[i_s])
            ax.plot([lo_s, hi_s], [ypos[i_s], ypos[i_s]], color="#1B365D", linewidth=5.5, solid_capstyle="round")
            ax.scatter(fams[i_s], [ypos[i_s]] * len(fams[i_s]), color="#42A5F5", s=20, zorder=4)
            ax.scatter([golds[i_s]], [ypos[i_s]], color="#FF6F00", s=46, zorder=5)
            ax.text(hi_s + 3, ypos[i_s], f"{lo_s:.1f} to {hi_s:.1f} t/yr", va="center", fontsize=8, fontweight="bold")
        for lx, lc in [(45, "#2E7D32"), (125, "#E65100"), (195, "#B71C1C")]:
            ax.axvline(lx, color=lc, linestyle="--", linewidth=1.1)
        ax.set_yticks(ypos)
        ax.set_yticklabels(sec_names, fontsize=8.5, fontweight="bold")
        ax.invert_yaxis()
        ax.set_xlim(25, 230)
        ax.set_xlabel("CY2026 Sector Total Across 12 Valid Specifications (t S-eq/yr)", fontsize=8.5)
        ax.set_title("Full Specification Robustness: Zero Threshold Crossings or Rank Flips", fontsize=9.5, fontweight="bold")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        c4_path = os.path.join(work_img, "c4_robust.png")
        _save_fig_clean(fig, c4_path)

        # Build DOCX strictly without List Bullet / List Number styles (zero numPr for postprocess.normalize_docx!)
        doc = docx.Document()
        for sec in doc.sections:
            sec.top_margin = DocxInches(0.75)
            sec.bottom_margin = DocxInches(0.75)
            sec.left_margin = DocxInches(0.80)
            sec.right_margin = DocxInches(0.80)

        normal_style = doc.styles["Normal"]
        normal_style.font.name = "Times New Roman"
        normal_style.font.size = DocxPt(10)
        normal_style.font.color.rgb = DocxRGB(0x1F, 0x29, 0x33)
        rPr = normal_style.element.get_or_add_rPr()
        rFonts = rPr.find(qn("w:rFonts"))
        if rFonts is None:
            rFonts = OxmlElement("w:rFonts")
            rPr.insert(0, rFonts)
        rFonts.set(qn("w:ascii"), "Times New Roman")
        rFonts.set(qn("w:hAnsi"), "Times New Roman")

        C_NAVY = DocxRGB(0x1B, 0x36, 0x5D)
        C_SLATE = DocxRGB(0x4A, 0x55, 0x68)

        def add_heading_line(txt, size=12.5, space_before=10, space_after=4):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = DocxPt(space_before)
            p.paragraph_format.space_after = DocxPt(space_after)
            p.paragraph_format.keep_with_next = True
            r = p.add_run(txt)
            r.bold = True
            r.font.name = "Times New Roman"
            r.font.size = DocxPt(size)
            r.font.color.rgb = C_NAVY
            return p

        def add_body(txt, bold_prefix=None, space_after=5):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = DocxPt(0)
            p.paragraph_format.space_after = DocxPt(space_after)
            p.paragraph_format.line_spacing = 1.12
            if bold_prefix:
                rb = p.add_run(bold_prefix)
                rb.bold = True
                rb.font.name = "Times New Roman"
                rb.font.size = DocxPt(10)
                rb.font.color.rgb = C_NAVY
            r = p.add_run(txt)
            r.font.name = "Times New Roman"
            r.font.size = DocxPt(10)
            return p

        def add_styled_table(headers, rows, col_widths):
            tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            tbl.style = "Table Grid"
            for ci, h in enumerate(headers):
                cell = tbl.cell(0, ci)
                cell.width = DocxInches(col_widths[ci])
                _shade_cell(cell, "1B365D")
                _set_cell_margins(cell, 55, 55, 80, 80)
                p = cell.paragraphs[0]
                p.paragraph_format.space_after = DocxPt(0)
                r = p.add_run(h)
                r.bold = True
                r.font.name = "Times New Roman"
                r.font.size = DocxPt(8.8)
                r.font.color.rgb = DocxRGB(0xFF, 0xFF, 0xFF)
            for ri, rvals in enumerate(rows, 1):
                fill = "EBF4FA" if ri == 1 else ("F7FAFC" if ri % 2 == 0 else "FFFFFF")
                for ci, val in enumerate(rvals):
                    cell = tbl.cell(ri, ci)
                    cell.width = DocxInches(col_widths[ci])
                    _shade_cell(cell, fill)
                    _set_cell_margins(cell, 45, 45, 80, 80)
                    p = cell.paragraphs[0]
                    p.paragraph_format.space_after = DocxPt(0)
                    r = p.add_run(str(val))
                    r.font.name = "Times New Roman"
                    r.font.size = DocxPt(8.6)
                    if ri == 1 and ci <= 2:
                        r.bold = True
            return tbl

        # --- PAGE 1: Formal Header + Executive Decision + Sector Ranking & Statutory Margins ---
        p_org = doc.add_paragraph()
        p_org.paragraph_format.space_after = DocxPt(2)
        r_org = p_org.add_run("ISE-MIKAWA COASTAL AIRSHED AND BAY INTEGRITY BUREAU (IMCABIB)")
        r_org.bold = True
        r_org.font.size = DocxPt(13.5)
        r_org.font.color.rgb = C_NAVY

        p_sub = doc.add_paragraph()
        p_sub.paragraph_format.space_after = DocxPt(8)
        r_sub = p_sub.add_run("MINISTERIAL ENFORCEMENT DECISION MEMORANDUM  |  FY2027 PRIORITY DESIGNATION  |  7 JANUARY 2027")
        r_sub.bold = True
        r_sub.font.size = DocxPt(9.0)
        r_sub.font.color.rgb = C_SLATE

        meta_tbl = doc.add_table(rows=3, cols=2)
        meta_tbl.style = "Table Grid"
        meta_pairs = [
            ("TO:", "Joint Aichi-Mie Ministerial Enforcement Board (Nagoya / Tsu)"),
            ("FROM:", "Taro Nishimura, Senior Compliance Analyst (Approved by Satoshi Kobayashi, Director of Coastal Compliance Standards)"),
            ("SUBJECT:", "CY2026 Sulfur-Equivalent Exceedance Reconciliation, Sector Priority Ranking, and FY2027 Statutory Enforcement Designation"),
        ]
        for ri, (k, v) in enumerate(meta_pairs):
            c0, c1 = meta_tbl.cell(ri, 0), meta_tbl.cell(ri, 1)
            c0.width, c1.width = DocxInches(1.05), DocxInches(5.85)
            _shade_cell(c0, "EDF2F7")
            _set_cell_margins(c0, 35, 35, 70, 70)
            _set_cell_margins(c1, 35, 35, 70, 70)
            p0, p1 = c0.paragraphs[0], c1.paragraphs[0]
            p0.paragraph_format.space_after = DocxPt(0)
            p1.paragraph_format.space_after = DocxPt(0)
            rk = p0.add_run(k); rk.bold = True; rk.font.size = DocxPt(8.8); rk.font.color.rgb = C_NAVY
            rv = p1.add_run(v); rv.font.size = DocxPt(8.8)

        add_heading_line("1. Executive Enforcement Designation and Sector Ranking", size=11.5, space_before=9, space_after=4)
        call_tbl = doc.add_table(rows=1, cols=1)
        call_tbl.style = "Table Grid"
        ccell = call_tbl.cell(0, 0)
        ccell.width = DocxInches(6.90)
        _shade_cell(ccell, "EBF4FA")
        _set_cell_margins(ccell, 70, 70, 110, 110)
        cp = ccell.paragraphs[0]
        cp.paragraph_format.space_after = DocxPt(0)
        rc1 = cp.add_run("GOVERNING DESIGNATION: ")
        rc1.bold = True; rc1.font.size = DocxPt(9.8); rc1.font.color.rgb = C_NAVY
        rc2 = cp.add_run(
            f"Designate Maritime Port Auxiliary Operations as the FY2027 Primary Enforcement Lead "
            f"({figures['step2_sector_total']:.2f} t S-eq/yr; Rank 1; Primary Enforcement Order), ahead of "
            f"Off-Site Brine Recovery Network ({figures['step3_sector_total']:.2f} t S-eq/yr; Rank 2; Mandatory Abatement Plan) "
            f"and Thermal Smelter and Refinery Stack Plumes ({figures['step1_sector_total']:.2f} t S-eq/yr; Rank 3; Mandatory Abatement Plan). "
            f"Total reconciled CY2026 regulated exceedance across all ten sub-basin units is "
            f"{figures['sector_totals_reconciled']['all_three_total']:.2f} t S-eq/yr."
        )
        rc2.font.size = DocxPt(9.5)

        p_sp = doc.add_paragraph(); p_sp.paragraph_format.space_after = DocxPt(3)
        sm = figures["statutory_margins"]
        add_styled_table(
            ["Rank", "Regulated Source Sector", "2026 Burden (t/yr)", "Statutory Action Band", "Compliance Margins (45 / 125 / 195)", "Unadjusted Benchmark"],
            [
                ["#1 (Lead)", "Maritime Port Auxiliary Operations", f"{figures['step2_sector_total']:.2f}", "Primary Enforcement Order",
                 f"+{sm['port_above_125']:.2f} above 125 / -{sm['port_below_195']:.2f} below 195", f"{figures['step2_shortcuts']['declared_mgo_total']:.2f} (Declared MGO)"],
                ["#2", "Off-Site Brine Recovery Network", f"{figures['step3_sector_total']:.2f}", "Mandatory Abatement Plan",
                 f"+{sm['brine_above_45']:.2f} above 45 / -{sm['brine_below_125']:.2f} below 125", f"{figures['step3_shortcuts']['proc_only_total']:.2f} (Processor-Only)"],
                ["#3", "Thermal Smelter and Refinery Stack Plumes", f"{figures['step1_sector_total']:.2f}", "Mandatory Abatement Plan",
                 f"+{sm['stack_above_45']:.2f} above 45 / -{sm['stack_below_125']:.2f} below 125", f"{figures['step1_shortcuts']['direct_ols_total']:.2f} (Direct OLS)"],
            ],
            [0.68, 1.72, 0.85, 1.25, 1.38, 1.02],
        )

        add_heading_line("2. Complete CY2026 Sub-Basin Burden Breakdown (Ten Regulated Units)", size=11.0, space_before=9, space_after=4)
        add_styled_table(
            ["Regulated Sector", "Sub-Basin Unit", "2026 Burden (t/yr)", "Valid Range (t/yr)", "Sector Share"],
            [
                ["Maritime Port Auxiliary", "Nagoya West Pier", f"{figures['step2_port_burdens']['NGY-WP']:.2f}", f"{figures['step2_port_bands']['NGY-WP'][0]:.2f} to {figures['step2_port_bands']['NGY-WP'][1]:.2f}", f"{100.0*figures['step2_port_burdens']['NGY-WP']/figures['step2_sector_total']:.1f}%"],
                ["Maritime Port Auxiliary", "Yokkaichi Container Basin", f"{figures['step2_port_burdens']['YOK-CB']:.2f}", f"{figures['step2_port_bands']['YOK-CB'][0]:.2f} to {figures['step2_port_bands']['YOK-CB'][1]:.2f}", f"{100.0*figures['step2_port_burdens']['YOK-CB']/figures['step2_sector_total']:.1f}%"],
                ["Maritime Port Auxiliary", "Mikawa Bulk Wharf", f"{figures['step2_port_burdens']['MKW-BW']:.2f}", f"{figures['step2_port_bands']['MKW-BW'][0]:.2f} to {figures['step2_port_bands']['MKW-BW'][1]:.2f}", f"{100.0*figures['step2_port_burdens']['MKW-BW']/figures['step2_sector_total']:.1f}%"],
                ["Maritime Port Auxiliary", "Tsu-Matsusaka Coastal Quay", f"{figures['step2_port_burdens']['TSU-MQ']:.2f}", f"{figures['step2_port_bands']['TSU-MQ'][0]:.2f} to {figures['step2_port_bands']['TSU-MQ'][1]:.2f}", f"{100.0*figures['step2_port_burdens']['TSU-MQ']/figures['step2_sector_total']:.1f}%"],
                ["Off-Site Brine Recovery", "Northern Chemical Synthesis", f"{figures['step3_cluster_burdens']['NCS']:.2f}", f"{figures['step3_cluster_bands']['NCS'][0]:.2f} to {figures['step3_cluster_bands']['NCS'][1]:.2f}", f"{100.0*figures['step3_cluster_burdens']['NCS']/figures['step3_sector_total']:.1f}%"],
                ["Off-Site Brine Recovery", "Central Surface-Finishing", f"{figures['step3_cluster_burdens']['CSF']:.2f}", f"{figures['step3_cluster_bands']['CSF'][0]:.2f} to {figures['step3_cluster_bands']['CSF'][1]:.2f}", f"{100.0*figures['step3_cluster_burdens']['CSF']/figures['step3_sector_total']:.1f}%"],
                ["Off-Site Brine Recovery", "Southern Marine Tank-Cleaning", f"{figures['step3_cluster_burdens']['SMT']:.2f}", f"{figures['step3_cluster_bands']['SMT'][0]:.2f} to {figures['step3_cluster_bands']['SMT'][1]:.2f}", f"{100.0*figures['step3_cluster_burdens']['SMT']/figures['step3_sector_total']:.1f}%"],
                ["Thermal Stack Plumes", "Yokkaichi North Smelter", f"{figures['step1_complex_burdens']['YOK-SM1']:.2f}", f"{figures['step1_complex_bands']['YOK-SM1'][0]:.2f} to {figures['step1_complex_bands']['YOK-SM1'][1]:.2f}", f"{100.0*figures['step1_complex_burdens']['YOK-SM1']/figures['step1_sector_total']:.1f}%"],
                ["Thermal Stack Plumes", "Chita Bay Refinery", f"{figures['step1_complex_burdens']['CHT-RF2']:.2f}", f"{figures['step1_complex_bands']['CHT-RF2'][0]:.2f} to {figures['step1_complex_bands']['CHT-RF2'][1]:.2f}", f"{100.0*figures['step1_complex_burdens']['CHT-RF2']/figures['step1_sector_total']:.1f}%"],
                ["Thermal Stack Plumes", "Kinuura Calcining Works", f"{figures['step1_complex_burdens']['KNR-CL3']:.2f}", f"{figures['step1_complex_bands']['KNR-CL3'][0]:.2f} to {figures['step1_complex_bands']['KNR-CL3'][1]:.2f}", f"{100.0*figures['step1_complex_burdens']['KNR-CL3']/figures['step1_sector_total']:.1f}%"],
            ],
            [1.65, 2.15, 1.05, 1.25, 0.80],
        )

        p_img1 = doc.add_paragraph()
        p_img1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img1.paragraph_format.space_before = DocxPt(8)
        p_img1.add_run().add_picture(c1_path, width=DocxInches(6.2))

        # --- Section 3: Maritime Port Auxiliary Operations (#1 Lead) ---
        fd = figures["step2_fleet_diagnostics"]
        s2s = figures["step2_shortcuts"]
        add_heading_line(f"3. Maritime Port Auxiliary Operations ({figures['step2_sector_total']:.2f} t S-eq/yr, Rank #1 Lead)", size=11.5)
        add_body(
            f"Linking {figures['conformed_record_counts']['port_cy2026_completed_calls']:,} completed CY2026 berth calls across "
            f"all four Ise-Mikawa commercial terminals with {figures['conformed_record_counts']['bdn_cy2026_completed']:,} regional "
            f"bunker delivery notes, {figures['conformed_record_counts']['voyage_cy2026_completed_legs']:,} coastal voyage transit legs, "
            f"and certified Jan 1 and Dec 31 vessel tank soundings across {fd['n_vessels']:,} commercial vessels resolves the "
            f"dominant basin exceedance source. Although inventory-adjusted net annual fleet MGO draw exceeds Ise-Mikawa berth fuel demand by "
            f"{fd['mgo_surplus_over_berth_ratio']:.2f} times (masking stockouts in declared logbook totals of {s2s['declared_mgo_total']:.2f} t/yr "
            f"and port-month aggregates of {s2s['port_month_agg_total']:.2f} t/yr), coastal emission-control transit draws deplete "
            f"tight-schedule vessels' MGO tanks ahead of peak Q2-Q3 summer berth congestion.",
            bold_prefix="Two-Tank Operational Findings: ",
        )
        add_body(
            f"Across CY2026, commercial vessels burned {fd['berth_hf_backup_t']:,.2f} t of backup heavy fuel at Ise-Mikawa berths "
            f"({fd['berth_backup_share_pct']:.1f}% of {fd['total_berth_fuel_t']:,.1f} t berth fuel demand) plus {fd['passage_hf_backup_t']:,.2f} t "
            f"on outside-bay coastal passages. Because Q2-Q3 bunker stems supply high-sulfur heavy fuel oil (HSFO, 2.50% to 2.94% S) "
            f"while Q1 and Q4 stems supply VLSFO (0.42% to 0.49% S), chronological tracking of both tanks is indispensable. "
            f"Annual vessel pro-rata splits ({s2s['annual_prorata_total']:.2f} t/yr) violate physical tank non-negativity by more than 1.0 t on "
            f"{fd['n_neg_prorata_vessels']} vessels (down to {fd['min_prorata_mgo_t']:.2f} t), while single-tank chronological MGO tracking "
            f"priced at annual-mean heavy-fuel sulfur stalls at {s2s['chrono_mgo_ann_hf_total']:.2f} t/yr (below the 125.0 t line). "
            f"Chronological two-tank tracking closes every vessel's Dec 31 tank sounding to {fd['max_mgo_close_err_t']:.6f} t (MGO) and "
            f"{fd['max_hf_close_err_t']:.6f} t (heavy fuel), and is corroborated independently by harbor perimeter SOx monitors "
            f"(encompassing t = +{fd['t_gold_vs_prorata']:.1f} over pro-rata [t = {fd['t_prorata_vs_gold']:+.2f}] and "
            f"t = +{fd['t_gold_vs_ann_hf']:.1f} over annual-mean heavy fuel [t = {fd['t_ann_hf_vs_gold']:+.2f}]).",
            bold_prefix="Physical Closure and Harbor Corroboration: ",
        )
        p_img2 = doc.add_paragraph()
        p_img2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img2.add_run().add_picture(c2_path, width=DocxInches(6.2))

        # --- Section 4: Brine Recovery (#2) and Thermal Stacks (#3) ---
        nt = figures["step3_network_totals"]
        s1d = figures["step1_diagnostics"]
        s1s = figures["step1_shortcuts"]
        s3s = figures["step3_shortcuts"]
        iv_sign = "+" if figures["step1_iv_pct_diff"] >= 0 else ""
        add_heading_line(f"4. Off-Site Brine Recovery Network ({figures['step3_sector_total']:.2f} t S-eq/yr, Rank #2)", size=11.5)
        add_body(
            f"Reconciling {figures['conformed_record_counts']['waste_completed_manifests']:,} completed waste manifests "
            f"({nt['total_waste_manifests_t']:.2f} t S-eq), {figures['conformed_record_counts']['reagent_accepted_deliveries']:,} "
            f"commercial regenerated secondary-reagent deliveries ({nt['total_reagent_returns_t']:.2f} t S-eq), and annual tank "
            f"and coastal outfall balances across all 23 basin nodes places Off-Site Brine Recovery at {figures['step3_sector_total']:.2f} t S-eq/yr "
            f"(Northern Chemical Synthesis {figures['step3_cluster_burdens']['NCS']:.2f}, Central Surface-Finishing {figures['step3_cluster_burdens']['CSF']:.2f}, "
            f"Southern Marine Tank-Cleaning {figures['step3_cluster_burdens']['SMT']:.2f}; Mandatory Abatement Plan). "
            f"Off-basin external generators inject {nt['external_virgin_t']:.2f} t of virgin sulfur into regeneration hubs, which return "
            f"commercial regenerated acid to basin manufacturing plants. Processor-only waste-manifest balances close every hub to 0.000 t "
            f"yet misattribute recirculated external sulfur to regulated clusters ({s3s['proc_only_total']:.2f} t/yr, +{s3s['pct_bias_proc_only']:.1f}% bias), "
            f"whereas naive uncoupled reagent subtraction crashes to {s3s['naive_reagent_net_total']:.2f} t/yr. Coupled 23-node mass conservation "
            f"(spectral radius {nt['spectral_radius']:.4f}) accounts for 100% of observed {nt['total_bay_outfall_t']:.2f} t coastal bay outfall "
            f"({nt['external_attributed_outfall_t']:.2f} t external, {nt['opening_stock_attributed_outfall_t']:.2f} t opening stock carryover).",
            bold_prefix="Closed-Loop Network Attribution: ",
        )

        add_heading_line(f"5. Thermal Smelter and Refinery Stack Plumes ({figures['step1_sector_total']:.2f} t S-eq/yr, Rank #3)", size=11.5)
        ta_lo = min(s1d[c]["tA_off"] for c in c_codes)
        ta_hi = max(s1d[c]["tA_off"] for c in c_codes)
        max_tm = max(abs(s1d[c]["tM_off"]) for c in c_codes)
        vr_lo = min(s1d[c]["shutdown_var_ratio"] for c in c_codes)
        vr_hi = max(s1d[c]["shutdown_var_ratio"] for c in c_codes)
        add_body(
            f"Harmonizing {figures['conformed_record_counts']['stack_valid_rows']:,} valid 4-hour monitoring blocks across "
            f"Yokkaichi North Smelter ({figures['step1_complex_burdens']['YOK-SM1']:.2f} t/yr), Chita Bay Refinery "
            f"({figures['step1_complex_burdens']['CHT-RF2']:.2f} t/yr), and Kinuura Calcining Works "
            f"({figures['step1_complex_burdens']['KNR-CL3']:.2f} t/yr) yields a combined burden of {figures['step1_sector_total']:.2f} t S-eq/yr "
            f"(Mandatory Abatement Plan). Direct furnace-throughput regressions ({s1s['direct_ols_total']:.2f} t/yr, +{s1s['pct_bias_direct_ols']:.1f}%) "
            f"and cross-wind differences ({s1s['did_wind_total']:.2f} t/yr) mistake shared sea-breeze stagnation trapping for stack plumes. "
            f"Off-plume wind checks confirm zero sealed-duct bypass (|t(M)| <= {max_tm:.2f} vs t(A) = +{ta_lo:.1f} to +{ta_hi:.1f}), "
            f"scheduled shutdown blocks confirm {vr_lo:.2f} to {vr_hi:.2f} times higher downwind background variance, and independent "
            f"exogenous weekly feedstock fuel-sulfur assays confirm {figures['step1_iv_total']:.2f} t S-eq/yr ({iv_sign}{figures['step1_iv_pct_diff']:.2f}% gap).",
            bold_prefix="Closed-Duct Attribution and Assay Corroboration: ",
        )
        p_img3 = doc.add_paragraph()
        p_img3.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img3.add_run().add_picture(c3_path, width=DocxInches(6.3))

        # --- Section 6: Robustness and FY2027 Ministerial Action Plan ---
        add_heading_line("6. Robustness Across Valid Specifications and FY2027 Enforcement Roadmap", size=11.5)
        add_body(
            f"Every valid specification across all three subsystems preserves the identical ranking and statutory classes with "
            f"zero flips across all 1,728 three-sector combinations: Maritime Port Auxiliary spans {figures['step2_family_range'][0]:.2f} to "
            f"{figures['step2_family_range'][1]:.2f} t/yr (including well-mixed {figures['step2_sector_total']:.2f}, FIFO {figures['step2_fifo_total']:.2f}, "
            f"LIFO {figures['step2_lifo_total']:.2f}, and latest-BDN {figures['step2_latest_bdn_total']:.2f} t/yr), Off-Site Brine Recovery spans "
            f"{figures['step3_family_range'][0]:.2f} to {figures['step3_family_range'][1]:.2f} t/yr, and Thermal Stack Plumes span "
            f"{figures['step1_family_range'][0]:.2f} to {figures['step1_family_range'][1]:.2f} t/yr.",
            bold_prefix="Specification Stability: ",
        )
        p_img4 = doc.add_paragraph()
        p_img4.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img4.add_run().add_picture(c4_path, width=DocxInches(6.2))

        add_body(
            f"Issue a Primary Enforcement Order requiring pre-arrival MGO reserve adequacy verification, mandatory Q2-Q3 bunker stem "
            f"pre-clearing, and dockside shore-power or barge-MGO top-up enforcement across Nagoya West Pier ({figures['step2_port_burdens']['NGY-WP']:.2f} t/yr), "
            f"Yokkaichi Container Basin ({figures['step2_port_burdens']['YOK-CB']:.2f} t/yr), Mikawa Bulk Wharf ({figures['step2_port_burdens']['MKW-BW']:.2f} t/yr), "
            f"and Tsu-Matsusaka Coastal Quay ({figures['step2_port_burdens']['TSU-MQ']:.2f} t/yr).",
            bold_prefix="Priority 1 Action (Maritime Port Auxiliary Operations): ",
        )
        add_body(
            f"Issue 180-day binding Mandatory Abatement Plans for Northern Chemical Synthesis, Central Surface-Finishing, and Southern "
            f"Marine Tank-Cleaning alongside inter-prefectural sulfur-reduction coordination targeting off-basin generators "
            f"({nt['external_attributed_outfall_t']:.2f} t/yr of bay outfall).",
            bold_prefix="Priority 2 Action (Off-Site Brine Recovery Network): ",
        )
        add_body(
            "Issue 180-day Mandatory Abatement Plans maintaining closed-duct CEMS auditing and low-sulfur feedstock procurement "
            "ceilings across Yokkaichi North Smelter, Chita Bay Refinery, and Kinuura Calcining Works while avoiding misallocated "
            "emergency smelter curtailment.",
            bold_prefix="Priority 3 Action (Thermal Smelter and Refinery Stack Plumes): ",
        )

        doc.save(docx_path)
    finally:
        shutil.rmtree(work_img, ignore_errors=True)

    postprocess.normalize_docx(
        docx_path,
        creator="Taro Nishimura",
        last_by="Satoshi Kobayashi",
        created="2027-01-07T00:45:00Z",
        modified="2027-01-07T04:18:00Z",
        revision=5,
        total_time=86,
        seed="dr_task2_arch7b_memo",
        title="IMCABIB FY2027 Enforcement Priority Decision Memorandum",
        company=ORG_NAME,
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
        "source": "process_mirror: calibrated to public Japan MoE atmospheric airshed, MLIT port vessel call and IMO bunker delivery, and JWNET industrial waste-recovery operational benchmarks",
        "license": "CC-BY-4.0 (synthetic operational mirror calibrated to public Japanese regulatory monitoring benchmarks; zero proprietary records)",
        "distractor_files": [
            "ise_bay_fishery_catch_landings_2025_2026.xlsx",
            "prefectural_coastal_ferry_timetables_2026.txt",
        ],
        "stated_inputs": [
            "45.0", "125.0", "195.0", "55.0", "100",
            "1.56", "1.46", "1.38", "115.0", "132.0", "146.0",
        ],
        "field_terms": [
            "sulfur-equivalent", "closed-duct", "CEMS", "downwind", "corridor",
            "deposition", "feedstock", "auxiliary", "bunker", "MGO", "VLSFO", "HSFO",
            "sounding", "harbor", "spent-liquor", "brine", "manifest", "secondary-reagent",
            "neutralization", "outfall", "conservation", "airshed",
        ],
        "files": [
            {"name": "ise_mikawa_monitoring_notice_2026.pdf", "date": "2026-12-18", "category": "governing_document", "source": "IMCABIB technical compliance memorandum"},
            {"name": "airshed_stack_and_corridor_hourly_2022_2026.csv", "date": "2026-12-31", "category": "telemetry_csv", "source": "IMCABIB complex CEMS and corridor airshed telemetry"},
            {"name": "port_vessel_berth_calls_2025_2026.csv", "date": "2026-12-31", "category": "telemetry_csv", "source": "IMCABIB four-terminal commercial port berth call logs"},
            {"name": "regional_bunker_delivery_notes_2025_2026.csv", "date": "2026-12-31", "category": "bunker_csv", "source": "Regional Tokai/Kansai port bunker delivery notes (BDNs)"},
            {"name": "coastal_voyage_transits_2026.tsv", "date": "2026-12-31", "category": "voyage_tsv", "source": "CY2026 regional coastal ECA and open-sea vessel transit legs"},
            {"name": "feedstock_fuel_sulfur_assays_2022_2026.xml", "date": "2026-12-30", "category": "xml_filing", "source": "Statutory weekly industrial fuel-sulfur assay filings"},
            {"name": "industrial_waste_manifests_2026.tsv", "date": "2026-12-31", "category": "manifest_tsv", "source": "Regional industrial spent-liquor transfer manifests"},
            {"name": "secondary_reagent_supply_ledger_2026.ndjson", "date": "2026-12-31", "category": "ledger_ndjson", "source": "Commercial regenerated secondary-reagent supply ledger"},
            {"name": "recovery_hub_tank_and_outfall_balances_2026.xlsx", "date": "2026-12-30", "category": "balance_xlsx", "source": "Annual basin brine balances and registered commercial vessel tank soundings"},
            {"name": "basin_facility_and_monitor_registry.html", "date": "2026-12-22", "category": "reference_html", "source": "IMCABIB facility, terminal, QA standards, and carrier registry"},
            {"name": "coastal_meteorology_synoptic_2021_2026.csv", "date": "2026-12-31", "category": "meteorology_csv", "source": "Daily Tokai coastal synoptic meteorological archive"},
            {"name": "ise_bay_fishery_catch_landings_2025_2026.xlsx", "date": "2026-12-29", "category": "unlabelled_distractor", "source": "Aichi-Mie Coastal Fisheries Association monthly landings"},
            {"name": "prefectural_coastal_ferry_timetables_2026.txt", "date": "2026-12-31", "category": "unlabelled_distractor", "source": "Aichi-Mie Coastal Passenger Ferry Operations Consortium"},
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

    print("2. Writing 13 input pack files under %s..." % target_dir)
    _write_notice_pdf(os.path.join(target_dir, "ise_mikawa_monitoring_notice_2026.pdf"))
    n_stk = _write_stack_and_xml(
        basin,
        os.path.join(target_dir, "airshed_stack_and_corridor_hourly_2022_2026.csv"),
        os.path.join(target_dir, "feedstock_fuel_sulfur_assays_2022_2026.xml"),
    )
    n_bth, n_bdn, n_leg = _write_maritime_fleet_files(
        basin,
        os.path.join(target_dir, "port_vessel_berth_calls_2025_2026.csv"),
        os.path.join(target_dir, "regional_bunker_delivery_notes_2025_2026.csv"),
        os.path.join(target_dir, "coastal_voyage_transits_2026.tsv"),
    )
    n_w, n_r = _write_brine_ledgers_and_xlsx(
        basin,
        os.path.join(target_dir, "industrial_waste_manifests_2026.tsv"),
        os.path.join(target_dir, "secondary_reagent_supply_ledger_2026.ndjson"),
        os.path.join(target_dir, "recovery_hub_tank_and_outfall_balances_2026.xlsx"),
    )
    _write_registry_html(os.path.join(target_dir, "basin_facility_and_monitor_registry.html"))
    _write_synoptic_weather_csv(basin, os.path.join(target_dir, "coastal_meteorology_synoptic_2021_2026.csv"))
    _write_distractors(
        os.path.join(target_dir, "ise_bay_fishery_catch_landings_2025_2026.xlsx"),
        os.path.join(target_dir, "prefectural_coastal_ferry_timetables_2026.txt"),
    )
    print("   Rows written: stack=%d, berths=%d, bdns=%d, voyages=%d, manifests=%d, reagent=%d" % (
        n_stk, n_bth, n_bdn, n_leg, n_w, n_r
    ))

    # Distinct per-file in-fiction mtimes strictly <= 2026-12-31
    pack_fallbacks = {
        "airshed_stack_and_corridor_hourly_2022_2026.csv": dt.datetime(2026, 12, 31, 14, 52, 18, tzinfo=dt.timezone.utc),
        "port_vessel_berth_calls_2025_2026.csv": dt.datetime(2026, 12, 31, 14, 48, 34, tzinfo=dt.timezone.utc),
        "regional_bunker_delivery_notes_2025_2026.csv": dt.datetime(2026, 12, 31, 14, 45, 12, tzinfo=dt.timezone.utc),
        "coastal_voyage_transits_2026.tsv": dt.datetime(2026, 12, 31, 14, 43, 50, tzinfo=dt.timezone.utc),
        "feedstock_fuel_sulfur_assays_2022_2026.xml": dt.datetime(2026, 12, 30, 8, 19, 44, tzinfo=dt.timezone.utc),
        "industrial_waste_manifests_2026.tsv": dt.datetime(2026, 12, 31, 14, 37, 12, tzinfo=dt.timezone.utc),
        "secondary_reagent_supply_ledger_2026.ndjson": dt.datetime(2026, 12, 31, 14, 41, 56, tzinfo=dt.timezone.utc),
        "basin_facility_and_monitor_registry.html": dt.datetime(2026, 12, 22, 5, 24, 10, tzinfo=dt.timezone.utc),
        "coastal_meteorology_synoptic_2021_2026.csv": dt.datetime(2026, 12, 31, 14, 55, 42, tzinfo=dt.timezone.utc),
        "prefectural_coastal_ferry_timetables_2026.txt": dt.datetime(2026, 12, 31, 14, 30, 22, tzinfo=dt.timezone.utc),
    }
    postprocess.own_mtimes(target_dir, pack_fallbacks)
    postprocess.zip_folder(target_dir, os.path.join(out_dir, "target.zip"), prefix="", zone="Asia/Tokyo")

    print("3. Computing official figures and effort measurements directly from cut pack...")
    res = compute_from_pack(target_dir)
    figures, effort = build_figures_and_effort(res, gen_dir)
    _write_metadata(out_dir, figures)

    print("4. Building golden workbook and ministerial decision memorandum under %s..." % golden_dir)
    _build_golden_xlsx(res, figures, os.path.join(golden_dir, "imcabib_fy2027_exceedance_bridge.xlsx"))
    _build_golden_docx(res, figures, os.path.join(golden_dir, "imcabib_fy2027_enforcement_memorandum.docx"))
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
