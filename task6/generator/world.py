#!/usr/bin/env python3
"""task6/generator/world.py (Architecture 13): Institutional constants, Canadian national
intermodal rail-port terminal metadata, file names, distinct container timestamps, and frozen
core.py references for Boreal Intermodal Freight Corp. (BIF).
"""
import datetime as dt
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402

ORG = "Boreal Intermodal Freight Corp."
SHORT_ORG = "BIF"
STANDARD_ID = "BIF-OPS-2027"
AS_OF = "2027-01-15"
UTC = dt.timezone.utc

SEED = core.SEED  # 61301
TERMINALS = list(core.TERMINALS)  # ["VAN-01", "PRU-02", "CGY-03", "WPG-04", "TOR-05", "MTL-06", "HAL-07"]
CREW_WEEKS = dict(core.CREW_WEEKS)
WAVE1_CAP_WEEKS = int(core.WAVE1_CAP_WEEKS)  # 110

W1 = float(core.W1)  # 1.00 CAD k / CAD k S1 penalty per 1,000 lifts
W2 = float(core.W2)  # 0.45 CAD k / crane rehandle-overrun hour (CAD 450/hr)
W3 = float(core.W3)  # 0.25 CAD k / diverted TEU (CAD 250/TEU)

S2_RATE_CAD_PER_HR = 450.0
S3_MARGIN_CAD_PER_TEU = 250.0
DWELL_HORIZON_HRS = 72.0

# Exact affine physical-unit encodings (zero clipping -> exact linear invariance with core.py)
CUSTOMS_RISK_BASE = 55.0
CUSTOMS_RISK_SCALE = 10.0
VESSEL_DELAY_BASE_HRS = 24.0
VESSEL_DELAY_SCALE_HRS = 4.0
AMBIENT_TEMP_BASE_C = 6.0
AMBIENT_TEMP_SCALE_C = 9.0
YARD_UTIL_BASE_PCT = 72.0
YARD_UTIL_SCALE_PCT = 5.5
RAIL_FREIGHT_IDX_BASE = 100.0
RAIL_FREIGHT_IDX_SCALE = 8.0

OUTCOME_LABELS = ("EXPRESS_CLEAR", "RAIL_CUTOFF_MISS", "EXTENDED_STORAGE")
SHIPPER_CLASSES = tuple(core.S2_CLASSES)
GATE_WINDOWS = tuple(core.S3_WINDOWS)

# West-to-east Canadian regional intermodal rail-port terminal metadata (non-alphabetical order)
TERMINAL_META = {
    "VAN-01": {
        "name": "Vancouver",
        "legacy": "CA-BC-V1",
        "province": "BC",
        "corridor": "Pacific Gateway",
        "rail_partner": "CN/CPKC West",
        "crew_weeks": CREW_WEEKS["VAN-01"],
        "annual_lifts_k": 342,
        "draft_comp_2027": 2.5,
        "draft_mix_2027": (0.48, 0.14, 0.38),
        "draft_plan_fee": (58.0, 43.0, 30.8),
        "bridge_corridor": "Fraser River Port Access / Golden Ears",
    },
    "PRU-02": {
        "name": "Prince Rupert",
        "legacy": "CA-BC-P2",
        "province": "BC",
        "corridor": "Skeena Rail",
        "rail_partner": "CN North",
        "crew_weeks": CREW_WEEKS["PRU-02"],
        "annual_lifts_k": 218,
        "draft_comp_2027": 3.0,
        "draft_mix_2027": (0.46, 0.14, 0.40),
        "draft_plan_fee": (58.5, 43.2, 30.8),
        "bridge_corridor": "Ridley Island Commercial Access Corridor",
    },
    "CGY-03": {
        "name": "Calgary",
        "legacy": "CA-AB-C3",
        "province": "AB",
        "corridor": "Foothills Inland",
        "rail_partner": "CPKC Prairie",
        "crew_weeks": CREW_WEEKS["CGY-03"],
        "annual_lifts_k": 196,
        "draft_comp_2027": -6.0,
        "draft_mix_2027": (0.68, 0.12, 0.20),
        "draft_plan_fee": (58.0, 43.5, 30.6),
        "bridge_corridor": "SE Calgary Heavy-Haul Permit Route",
    },
    "WPG-04": {
        "name": "Winnipeg",
        "legacy": "CA-MB-W4",
        "province": "MB",
        "corridor": "Prairie Hub",
        "rail_partner": "CN Symington",
        "crew_weeks": CREW_WEEKS["WPG-04"],
        "annual_lifts_k": 184,
        "draft_comp_2027": 3.0,
        "draft_mix_2027": (0.44, 0.16, 0.40),
        "draft_plan_fee": (64.0, 45.0, 29.0),
        "bridge_corridor": "CentrePort Canada Commercial Access",
    },
    "TOR-05": {
        "name": "Toronto-Vaughan",
        "legacy": "CA-ON-T5",
        "province": "ON",
        "corridor": "Golden Horseshoe",
        "rail_partner": "CPKC / CN Central",
        "crew_weeks": CREW_WEEKS["TOR-05"],
        "annual_lifts_k": 412,
        "draft_comp_2027": 11.5,
        "draft_mix_2027": (0.74, 0.12, 0.14),
        "draft_plan_fee": (59.0, 43.6, 31.0),
        "bridge_corridor": "Highway 407 ETR Freight Corridor",
    },
    "MTL-06": {
        "name": "Montreal",
        "legacy": "CA-QC-M6",
        "province": "QC",
        "corridor": "St. Lawrence",
        "rail_partner": "CN / CPKC East",
        "crew_weeks": CREW_WEEKS["MTL-06"],
        "annual_lifts_k": 315,
        "draft_comp_2027": 10.0,
        "draft_mix_2027": (0.16, 0.10, 0.74),
        "draft_plan_fee": (64.0, 45.2, 26.8),
        "bridge_corridor": "Autoroute 25 / 30 Tolled Bridge Corridor",
    },
    "HAL-07": {
        "name": "Halifax",
        "legacy": "CA-NS-H7",
        "province": "NS",
        "corridor": "Atlantic Gateway",
        "rail_partner": "CN Atlantic",
        "crew_weeks": CREW_WEEKS["HAL-07"],
        "annual_lifts_k": 204,
        "draft_comp_2027": 3.5,
        "draft_mix_2027": (0.44, 0.16, 0.40),
        "draft_plan_fee": (64.5, 45.5, 29.0),
        "bridge_corridor": "Halifax Harbour MacKay Bridge",
    },
}

LEGACY_TO_CANON = {v["legacy"]: k for k, v in TERMINAL_META.items()}

PEOPLE = {
    "ops_dir": "Courtney Bruce",
    "rail_lead": "Tara Lucero",
    "yard_lead": "Jessica Peters",
    "gate_lead": "Nicholas Huber",
    "plan_lead": "Joshua Perez",
    "gov_lead": "Cindy Newton",
    "fin_lead": "David Fields",
    "eng_lead": "John Hendricks",
}

FILES = {
    "charter_pdf": "BIF_OPS_2027_Charter.pdf",
    "minutes_docx": "terminal_ops_review_minutes_dec2026.docx",
    "crosswalk": "terminal_code_crosswalk.csv",
    "plan_xlsx": "terminal_operating_plan_2027.xlsx",
    "dwell_csv": "import_container_dwell_2024_2026.csv",
    "activations_csv": "priority_lane_activations_2024_2026.csv",
    "turnaround_csv": "yard_turnaround_events_2024_2026.csv",
    "agreements_csv": "shipper_service_agreements_2024_2026.csv",
    "gate_vol_csv": "terminal_gate_volumes_2024_2026.csv",
    "tariffs_csv": "gate_surcharge_tariffs_2024_2026.csv",
    "dist_diesel": "cn_cpkc_locomotive_diesel_index_2024_2026.csv",
    "dist_tolls": "provincial_drayage_bridge_tolls_2024_2026.csv",
    "dist_snow": "terminal_winter_snow_removal_ledger_2024_2026.xlsx",
}

GOLDEN_FILES = {
    "json": "boreal_2027_wave1_schedule.json",
    "xlsx": "boreal_2027_terminal_risk_model.xlsx",
}

# Strictly distinct per-file timestamps (every pack file <= 2027-01-14 < AS_OF 2027-01-15)
# officepdf.build takes aware datetimes (created, modified); postprocess takes ISO UTC strings ending Z
# (Word normalize_docx requires :00Z seconds).
PDF_STAMP = (
    FILES["charter_pdf"],
    PEOPLE["ops_dir"],
    dt.datetime(2026, 12, 16, 14, 15, 0, tzinfo=UTC),
    dt.datetime(2026, 12, 16, 15, 22, 10, tzinfo=UTC),
)

DOCX_STAMP = (
    FILES["minutes_docx"],
    PEOPLE["gov_lead"],
    PEOPLE["ops_dir"],
    "2026-12-14T16:40:00Z",
    "2026-12-15T11:14:00Z",
)

XLSX_STAMPS = {
    FILES["plan_xlsx"]: (
        PEOPLE["plan_lead"],
        PEOPLE["ops_dir"],
        "2026-12-09T13:18:42Z",
        "2026-12-11T17:05:19Z",
    ),
    FILES["dist_snow"]: (
        PEOPLE["fin_lead"],
        PEOPLE["fin_lead"],
        "2027-01-02T10:11:25Z",
        "2027-01-03T14:37:51Z",
    ),
}

FILE_MTIMES = {
    FILES["crosswalk"]: dt.datetime(2026, 10, 19, 14, 8, 12, tzinfo=UTC),
    FILES["plan_xlsx"]: dt.datetime(2026, 12, 11, 17, 5, 19, tzinfo=UTC),
    FILES["minutes_docx"]: dt.datetime(2026, 12, 15, 11, 14, 0, tzinfo=UTC),
    FILES["charter_pdf"]: dt.datetime(2026, 12, 16, 15, 22, 10, tzinfo=UTC),
    FILES["dist_snow"]: dt.datetime(2027, 1, 3, 14, 37, 51, tzinfo=UTC),
    FILES["dist_diesel"]: dt.datetime(2027, 1, 4, 9, 14, 27, tzinfo=UTC),
    FILES["dist_tolls"]: dt.datetime(2027, 1, 5, 11, 42, 9, tzinfo=UTC),
    FILES["agreements_csv"]: dt.datetime(2027, 1, 6, 10, 29, 44, tzinfo=UTC),
    FILES["tariffs_csv"]: dt.datetime(2027, 1, 7, 15, 16, 38, tzinfo=UTC),
    FILES["activations_csv"]: dt.datetime(2027, 1, 8, 13, 51, 17, tzinfo=UTC),
    FILES["dwell_csv"]: dt.datetime(2027, 1, 9, 16, 23, 54, tzinfo=UTC),
    FILES["turnaround_csv"]: dt.datetime(2027, 1, 11, 12, 7, 31, tzinfo=UTC),
    FILES["gate_vol_csv"]: dt.datetime(2027, 1, 12, 18, 4, 46, tzinfo=UTC),
}

GOLDEN_STAMPS = {
    GOLDEN_FILES["json"]: dt.datetime(2027, 1, 16, 14, 19, 28, tzinfo=UTC),
    GOLDEN_FILES["xlsx"]: (
        PEOPLE["eng_lead"],
        PEOPLE["plan_lead"],
        "2027-01-16T15:42:11Z",
        "2027-01-17T10:28:37Z",
    ),
}
