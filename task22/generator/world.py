#!/usr/bin/env python3
"""task22/generator/world.py (Architecture 7): World constants, filenames, issuer stamps,
and helper utilities for Red Austral de Transmision S.A. (Chile, seed 22701).
"""
import datetime as dt
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402

SEED = core.SEED
ZONES = list(core.ZONES)
NZ = core.NZ
Z_IDX = dict(core.Z_IDX)

ZONE_CODES = {
    "Atacama": "ATA",
    "Biobio": "BIO",
    "Coquimbo": "COQ",
    "Los Lagos": "LAG",
    "Maule": "MAU",
    "Valparaiso": "VAL",
}

ORG = "Red Austral de Transmision S.A."
ORG_SHORT = "Red Austral"
AS_OF = "2027-01-12"

# Personas strictly drawn from guard.py names (zero corpus collision)
PEOPLE = {
    "reliability": "Rodrigo Fuenzalida",
    "protection": "Camila Valdivieso",
    "dispatch": "Patricio Bustamante",
    "settlements": "Francisca Aldunate",
}

# Exact 16 input pack filenames under target/ (13 operational + 3 unlabelled distractors)
FILES = {
    # System 1: HV Substation Condition-Watch & ACPU Commissioning
    "watch_spells": "substation_watch_spells_2021_2026.csv",
    "acpu_log": "acpu_commissioning_log_2021_2026.csv",
    "watch_fleet": "watch_fleet_2026_12.csv",
    "bay_xwalk": "bay_id_migration_crosswalk_2024.csv",
    # System 2: HV Transmission Corridors & Bus Flows
    "corr_panel": "corridor_outage_panel_2021_2026.csv",
    "corr_reg": "corridor_asset_register.csv",
    "bus_flows": "substation_bus_flows_2021_2026.csv",
    "transfer_plan": "grid_transfer_plan_2027.xlsx",
    # System 3: Industrial FFR Firming Contracts & Telemetry
    "ffr_reg": "ffr_contract_register_2021_2026.csv",
    "ffr_tel": "ffr_monthly_telemetry_2021_2026.csv",
    "ffr_roster": "active_ffr_roster_2026_12.csv",
    "peak_hrs": "peak_contingency_hours_2027.csv",
    # Governing Standard (PDF)
    "std_pdf": "rs_2027_reliability_standard.pdf",
    # Three unlabelled operational distractors
    "dist_ot": "crew_overtime_expenses_2026.xlsx",
    "dist_oil": "transformer_oil_vendor_invoices_2026.csv",
    "dist_comms": "scada_comms_uptime_2026.csv",
}

DISTRACTOR_KEYS = ("dist_ot", "dist_oil", "dist_comms")
DISTRACTOR_FILES = [FILES[k] for k in DISTRACTOR_KEYS]

# Golden deliverable filenames under golden/ and golden.zip
GOLDEN_CSV = "red_austral_2027_standby_reserve.csv"
GOLDEN_XLSX = "red_austral_2027_reliability_conformation.xlsx"
GOLDEN_PPTX = "red_austral_2027_committee_briefing.pptx"
GOLDEN_FILES = [GOLDEN_CSV, GOLDEN_XLSX, GOLDEN_PPTX]

# Distinct container stamps (no two files share created or modified; pack <= 2027-01-11, golden 2027-01-13..16)
CONTAINER_STAMPS = {
    # Pack PDF (created, modified)
    "std_pdf": (
        FILES["std_pdf"],
        PEOPLE["reliability"],
        "2026-11-19T14:22:08",
        "2026-11-24T16:45:19",
    ),
    # Pack XLSXs (creator, last_by, created_z, modified_z)
    "transfer_plan": (
        FILES["transfer_plan"],
        PEOPLE["dispatch"],
        PEOPLE["reliability"],
        "2026-12-02T10:14:00Z",
        "2026-12-18T15:37:42Z",
    ),
    "dist_ot": (
        FILES["dist_ot"],
        "Field Operations Payroll",
        PEOPLE["dispatch"],
        "2027-01-04T09:08:00Z",
        "2027-01-08T11:29:16Z",
    ),
    # Golden XLSX & PPTX (strictly after as_of 2027-01-12)
    "golden_xlsx": (
        GOLDEN_XLSX,
        PEOPLE["reliability"],
        PEOPLE["reliability"],
        "2027-01-13T11:06:00Z",
        "2027-01-14T16:48:23Z",
    ),
    "golden_pptx": (
        GOLDEN_PPTX,
        PEOPLE["reliability"],
        PEOPLE["reliability"],
        "2027-01-14T17:12:00Z",
        "2027-01-15T14:27:51Z",
    ),
}

# Distinct per-file mtimes for pack CSVs (all strictly before as_of 2027-01-12) and golden CSV (after as_of)
CSV_MTIMES = {
    FILES["bay_xwalk"]: "2024-07-22T15:18:10",
    FILES["corr_reg"]: "2026-12-14T13:42:05",
    FILES["peak_hrs"]: "2026-11-27T10:05:33",
    FILES["watch_fleet"]: "2027-01-05T08:19:44",
    FILES["ffr_roster"]: "2027-01-05T16:51:12",
    FILES["acpu_log"]: "2027-01-06T11:34:28",
    FILES["watch_spells"]: "2027-01-07T09:27:19",
    FILES["corr_panel"]: "2027-01-07T14:53:06",
    FILES["bus_flows"]: "2027-01-08T17:11:49",
    FILES["ffr_reg"]: "2027-01-09T10:46:21",
    FILES["ffr_tel"]: "2027-01-09T16:18:37",
    FILES["dist_oil"]: "2027-01-06T15:09:52",
    FILES["dist_comms"]: "2027-01-08T08:44:15",
}
GOLDEN_CSV_MTIME = "2027-01-15T15:04:18"

BAY_CLASSES = ["TRANSFORMER_BAY", "BREAKER_BAY", "BUS_COUPLER"]
VOLT_S1 = [110, 220, 500]
FIRMWARE_REVS = ["ACPU-3.2", "ACPU-3.4", "ACPU-4.0", "ACPU-4.1"]
CREW_CODES = {
    "Atacama": ["PROT-N1", "PROT-N2"],
    "Biobio": ["PROT-S1", "PROT-S2", "PROT-S3"],
    "Coquimbo": ["PROT-N3", "PROT-N4"],
    "Los Lagos": ["PROT-S4", "PROT-S5"],
    "Maule": ["PROT-C3", "PROT-C4"],
    "Valparaiso": ["PROT-C1", "PROT-C2", "PROT-C5"],
}

TRANSFER_PROJECTS = {
    "Atacama": ["NORT-SOL-27A", "NORT-SOL-27B", "ATA-REINF-27"],
    "Biobio": ["SUR-THERM-27A", "BIO-IND-27B", "BIO-CORR-27C"],
    "Coquimbo": ["COQ-WIND-27A", "COQ-LOOP-27B", "NORT-TIE-27"],
    "Los Lagos": ["LAG-HYDRO-27A", "SUR-EXP-27B", "LAG-LOOP-27C"],
    "Maule": ["MAU-RELIEF-27A", "MAU-SUB-27B", "CENT-TIE-27"],
    "Valparaiso": ["VAL-METRO-27A", "VAL-PORT-27B", "CENT-LOAD-27C"],
}

SEASON_BANDS_CHILE = [
    "SUMMER_PEAK", "SUMMER_PEAK", "AUTUMN_SHOULDER", "AUTUMN_SHOULDER",
    "AUTUMN_SHOULDER", "WINTER_PEAK", "WINTER_PEAK", "WINTER_PEAK",
    "SPRING_SHOULDER", "SPRING_SHOULDER", "SPRING_SHOULDER", "SUMMER_SHOULDER",
]

OIL_VENDORS = [
    "Lubricantes Dielectricos del Pacifico Ltda.",
    "Nynas Chile S.A.",
    "Quimica Aislante Andina SpA",
    "Servicios Dielectricos Australes S.A.",
    "Energia & Fluidos Industriales Ltda.",
]


def nonconst_id_nums(rng, n, start=10000, step_choices=(1, 2, 3, 4, 5, 7, 11)):
    """Generate strictly increasing non-constant-step integer IDs (satisfies H37)."""
    steps = rng.choice(step_choices, size=n)
    return start + np.cumsum(steps)


def ym_to_str(cal_m):
    """Convert 1-based month index from Jan 2021 (1=2021-01, 72=2026-12) to YYYY-MM."""
    yr = 2021 + (int(cal_m) - 1) // 12
    mo = ((int(cal_m) - 1) % 12) + 1
    return f"{yr:04d}-{mo:02d}"


def ym_add(year, month, delta_months):
    """Add delta_months to (year, month) where month is 1..12."""
    idx = (int(year) * 12 + (int(month) - 1)) + int(delta_months)
    return idx // 12, (idx % 12) + 1


def month_last_day(year, month):
    if month == 12:
        return 31
    return (dt.date(year, month + 1, 1) - dt.timedelta(days=1)).day


def fmt_date(d_obj, dmy=False):
    if dmy:
        return d_obj.strftime("%d/%m/%Y")
    return d_obj.strftime("%Y-%m-%d")
