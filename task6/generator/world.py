#!/usr/bin/env python3
"""task6/generator/world.py (Architecture 12): Institutional constants, Swiss national
optical-fiber backbone metadata, file names, distinct container timestamps, and frozen
core.py references for Helvetia Glasfaser AG (HGF).
"""
import datetime as dt
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402

ORG = "Helvetia Glasfaser AG"
SHORT_ORG = "HGF"
STANDARD_ID = "HGF-SLA-2027"
AS_OF = "2027-01-14"
UTC = dt.timezone.utc

SEED = core.SEED  # 61201
RINGS = list(core.RINGS)  # ["GEN-01", "LAU-02", "BRN-03", "BAS-04", "ZUR-05", "LUG-06", "STG-07"]
RING_NAMES = dict(core.RING_NAMES)

W1 = core.W1  # 0.65
W2 = core.W2  # 0.26
W3 = core.W3  # 10.0
THRESHOLD = core.THRESHOLD  # 240.0

SLA_CHF_PER_MIN = 12.50
FEC_CHF_PER_EVENT = 5.00
STATUTORY_WEEKS = 52
NODES_PER_100KM = 10
SHIFTS_PER_WEEK = int(core.S1_SHIFTS_PER_WEEK)  # 21

# Affine physical-unit encodings (exact linear invariance for all Step 1, Step 2, Step 3 estimators)
TRAFFIC_BASE_GBPS = 180.0
TRAFFIC_SCALE_GBPS = 25.0
DEPOT_CAP_BASE_TBPS = 16.0
RACK_READY_BASE_PCT = 80.0
RACK_READY_SCALE_PCT = 2.5
DWDM_UTIL_BASE_PCT = 62.0
DWDM_UTIL_SCALE_PCT = 4.5
NODE_AGE_BASE_YR = 11.0
NODE_AGE_SCALE_YR = 2.5

SHIFT_LABELS = ("NIGHT_00", "DAY_08", "EVENING_16")
CABINET_LABELS = ("AERIAL_POLE", "BURIED_VAULT")

# West-to-east Swiss regional optical backbone ring metadata (non-alphabetical order)
RING_META = {
    "GEN-01": {
        "name": "Geneve",
        "legacy": "CH-GE-01",
        "canton": "GE",
        "alpine": False,
        "noc_hub": "GVA-NOC1",
        "depot_bay_group": "DEP-LEM-A",
        "route_km": 412,
        "draft_x_2027": 18.8,
        "draft_p_2027": 17.8,
        "draft_p3_2027": 0.21,
        "utility": "SIG Services Industriels Geneve",
    },
    "LAU-02": {
        "name": "Lausanne",
        "legacy": "CH-VD-02",
        "canton": "VD",
        "alpine": True,
        "noc_hub": "LSN-NOC2",
        "depot_bay_group": "DEP-LEM-B",
        "route_km": 386,
        "draft_x_2027": 13.8,
        "draft_p_2027": 21.4,
        "draft_p3_2027": 0.23,
        "utility": "Romande Energie SA",
    },
    "BRN-03": {
        "name": "Bern",
        "legacy": "CH-BE-03",
        "canton": "BE",
        "alpine": True,
        "noc_hub": "BRN-NOC3",
        "depot_bay_group": "DEP-MIT-A",
        "route_km": 528,
        "draft_x_2027": 14.0,
        "draft_p_2027": 18.2,
        "draft_p3_2027": 0.31,
        "utility": "BKW Energie AG",
    },
    "BAS-04": {
        "name": "Basel",
        "legacy": "CH-BS-04",
        "canton": "BS",
        "alpine": False,
        "noc_hub": "BSL-NOC4",
        "depot_bay_group": "DEP-RHI-A",
        "route_km": 294,
        "draft_x_2027": 14.2,
        "draft_p_2027": 14.6,
        "draft_p3_2027": 0.21,
        "utility": "IWB Industrielle Werke Basel",
    },
    "ZUR-05": {
        "name": "Zurich",
        "legacy": "CH-ZH-05",
        "canton": "ZH",
        "alpine": False,
        "noc_hub": "ZRH-NOC5",
        "depot_bay_group": "DEP-LIM-A",
        "route_km": 465,
        "draft_x_2027": 9.2,
        "draft_p_2027": 18.4,
        "draft_p3_2027": 0.23,
        "utility": "EKZ Elektrizitaetswerke Kanton Zurich",
    },
    "LUG-06": {
        "name": "Lugano",
        "legacy": "CH-TI-06",
        "canton": "TI",
        "alpine": True,
        "noc_hub": "LUG-NOC6",
        "depot_bay_group": "DEP-TIC-A",
        "route_km": 348,
        "draft_x_2027": 14.2,
        "draft_p_2027": 17.6,
        "draft_p3_2027": 0.12,
        "utility": "AET Azienda Elettrica Ticinese",
    },
    "STG-07": {
        "name": "St. Gallen",
        "legacy": "CH-SG-07",
        "canton": "SG",
        "alpine": True,
        "noc_hub": "STG-NOC7",
        "depot_bay_group": "DEP-OST-A",
        "route_km": 419,
        "draft_x_2027": 8.2,
        "draft_p_2027": 20.4,
        "draft_p3_2027": 0.30,
        "utility": "SAK St.Gallisch-Appenzellische Kraftwerke",
    },
}

LEGACY_TO_CANON = {v["legacy"]: k for k, v in RING_META.items()}

PEOPLE = {
    "ops_dir": "Branislav Keller",
    "noc_lead": "Sabri Seiler",
    "dwdm_lead": "Raffael Steffen",
    "field_lead": "Jose Grob",
    "plan_lead": "Nikolaos Gut",
    "gov_lead": "Julian Blum",
}

FILES = {
    "charter_pdf": "HGF_SLA_2027_Charter.pdf",
    "minutes_docx": "network_ops_review_minutes_dec2026.docx",
    "crosswalk": "ring_code_crosswalk.csv",
    "schedule_xlsx": "backbone_schedule_2027.xlsx",
    "sla_shifts": "ring_traffic_and_sla_penalties_2024_2026.csv",
    "depot_avail": "noc_transponder_availability_2024_2026.csv",
    "amp_ber": "amplifier_thermal_load_and_ber_2024_2026.csv",
    "otdr_checks": "access_node_otdr_checks_2024_2026.csv",
    "node_repairs": "node_emergency_repairs_2024_2026.csv",
    "dist_power": "alpine_transit_power_tariffs_2024_2026.csv",
    "dist_duct": "cantonal_duct_lease_index_2024_2026.csv",
    "dist_freight": "spare_optics_warehouse_freight_2024_2026.xlsx",
}

GOLDEN_JSON = "hgf_2027_backbone_designations.json"
GOLDEN_XLSX = "hgf_2027_ring_reliability_model.xlsx"

# Distinct per-file container timestamps (chronologically coherent:
# Board ratifies APPROVED_2027 on 11 Dec 2026 -> Minutes 15 Dec -> Charter Ed. 3.4 16 Dec -> Exports Jan 2027 <= AS_OF 2027-01-14)
PDF_STAMP = (
    FILES["charter_pdf"],
    PEOPLE["ops_dir"],
    dt.datetime(2026, 12, 16, 9, 14, 22, tzinfo=UTC),
)
# Word timestamps require whole minutes (:00Z)
DOCX_STAMP = (
    FILES["minutes_docx"],
    PEOPLE["ops_dir"],
    PEOPLE["gov_lead"],
    "2026-12-15T14:20:00Z",
    "2026-12-15T17:08:00Z",
)
OFFICE_STAMPS = [
    (
        FILES["schedule_xlsx"],
        PEOPLE["plan_lead"],
        PEOPLE["ops_dir"],
        "2026-11-05T08:30:00Z",
        "2026-12-11T16:42:14Z",
    ),
    (
        FILES["dist_freight"],
        PEOPLE["field_lead"],
        PEOPLE["field_lead"],
        "2026-10-15T10:12:00Z",
        "2026-12-21T11:34:41Z",
    ),
]
GOLDEN_XLSX_STAMP = (
    GOLDEN_XLSX,
    PEOPLE["plan_lead"],
    PEOPLE["ops_dir"],
    "2027-01-15T09:40:00Z",
    "2027-01-16T15:28:19Z",
)
GOLDEN_EXPORTED = {
    GOLDEN_JSON: dt.datetime(2027, 1, 16, 15, 19, 43, tzinfo=UTC),
}

EXPORTED = {
    FILES["crosswalk"]:    dt.datetime(2026, 10, 16, 11, 18, 27, tzinfo=UTC),
    FILES["dist_power"]:   dt.datetime(2027, 1, 3, 12, 31, 42, tzinfo=UTC),
    FILES["dist_duct"]:    dt.datetime(2027, 1, 4, 9, 44, 15, tzinfo=UTC),
    FILES["depot_avail"]:  dt.datetime(2027, 1, 5, 13, 27, 51, tzinfo=UTC),
    FILES["sla_shifts"]:   dt.datetime(2027, 1, 6, 15, 42, 18, tzinfo=UTC),
    FILES["amp_ber"]:      dt.datetime(2027, 1, 7, 10, 53, 39, tzinfo=UTC),
    FILES["otdr_checks"]:  dt.datetime(2027, 1, 9, 14, 16, 24, tzinfo=UTC),
    FILES["node_repairs"]: dt.datetime(2027, 1, 11, 11, 49, 8, tzinfo=UTC),
}

START_DATE = dt.date(2024, 1, 1)


def day_to_iso(day_idx):
    return (START_DATE + dt.timedelta(days=int(day_idx))).isoformat()
