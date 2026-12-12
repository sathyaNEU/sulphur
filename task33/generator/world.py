#!/usr/bin/env python3
"""task33/generator/world.py: Shared world metadata, paths, deterministic IDs, and timestamps
for task33 Architecture 7 (Andean University Radiometry & Calibration Consortium, Chile).

Imports frozen parameters and simulation functions directly from generator/core.py (SEED = 3307).
Zero hyphenated regional codes, zero legacy crosswalk, zero DRAFT_2026 supersession.
"""
import datetime as dt
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO_DIR = os.path.dirname(TASK_DIR)
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "task33_golden.zip")
WRITERS_DIR = os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")

if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core as CORE  # noqa: E402

SEED = CORE.SEED
LINE = CORE.LINE
OBSERVATORIES = list(CORE.OBSERVATORIES)
OBS_IDX = dict(CORE.OBS_IDX)
N_OBS = CORE.N_OBS
ALTITUDE_M = CORE.ALTITUDE_M
BARO_MEAN_KPA = CORE.BARO_MEAN_KPA
N_YEARS = CORE.N_YEARS
DAYS_PER_YEAR = CORE.DAYS_PER_YEAR
N_DAYS = CORE.N_DAYS
N_ENC_HIST = CORE.N_ENC_HIST
N_ENC_ACTIVE = CORE.N_ENC_ACTIVE
N_QUARTERS = CORE.N_QUARTERS
N_WEEKS = CORE.N_WEEKS
HOURS_PER_DAY_S3 = CORE.HOURS_PER_DAY_S3
N_HOURS_S3 = CORE.N_HOURS_S3
ALERT_THRESH_WM2 = CORE.ALERT_THRESH_WM2
S1_H_HIST = CORE.S1_H_HIST
S1_H_2027 = CORE.S1_H_2027
S3_DUTY_2027 = CORE.S3_DUTY_2027

ORG = "Andean University Radiometry & Calibration Consortium"
ORG_SHORT = "AURCC"
GEOGRAPHY = "Northern Chile (Antofagasta, Atacama, and Coquimbo regions)"
CURRENCY = "CLP"
AS_OF = "2027-01-14"
ARCHIVE_CLOSE = "2026-12-31"

# Personas strictly from guard.py names --geo Chile --seed 3307 (matching cards/task33.json)
PEOPLE = {
    "director": "David Jaramillo",
    "physicist": "Viviana Montecinos",
    "coordinator": "Francisco Almonacid",
    "auditor": "Paola C\u00e1ceres",
    "engineer": "Rub\u00e9n Vega",
}

OBS_META = {
    "Atacama Crest": {
        "region": "Antofagasta",
        "lat": -23.021,
        "lon": -67.754,
        "elevation_m": 4120,
        "baro_kpa": 61.5,
        "pyranometer_serial": "PYR101",
    },
    "Copiapo Mesa": {
        "region": "Atacama",
        "lat": -27.367,
        "lon": -70.332,
        "elevation_m": 2190,
        "baro_kpa": 78.2,
        "pyranometer_serial": "PYR201",
    },
    "Elqui Ridge": {
        "region": "Coquimbo",
        "lat": -30.089,
        "lon": -70.489,
        "elevation_m": 2680,
        "baro_kpa": 73.6,
        "pyranometer_serial": "PYR301",
    },
    "Huasco Bench": {
        "region": "Atacama",
        "lat": -28.612,
        "lon": -70.725,
        "elevation_m": 1920,
        "baro_kpa": 80.7,
        "pyranometer_serial": "PYR401",
    },
    "Pampa Salar": {
        "region": "Antofagasta",
        "lat": -24.148,
        "lon": -68.194,
        "elevation_m": 3840,
        "baro_kpa": 63.8,
        "pyranometer_serial": "PYR501",
    },
    "Taltal Bluff": {
        "region": "Antofagasta",
        "lat": -25.408,
        "lon": -70.483,
        "elevation_m": 320,
        "baro_kpa": 97.6,
        "pyranometer_serial": "PYR601",
    },
    "Vallenar Basin": {
        "region": "Atacama",
        "lat": -28.576,
        "lon": -70.759,
        "elevation_m": 1450,
        "baro_kpa": 85.2,
        "pyranometer_serial": "PYR701",
    },
}

# Exact 14 target files matching DESIGN_NOTE.md ## Build brief (0/6 house-template tells)
TARGET_FILES = {
    "terms_pdf": "AURCC_Accreditation_Terms_FY26_27.pdf",
    "transmittal_docx": "AURCC_Audit_Transmittal_Nov2026.docx",
    "bulletin_csv": "observatory_network_bulletin.csv",
    "pyranometer_csv": "pyranometer_check_events.csv",
    "calendar_csv": "solar_observing_calendar.csv",
    "drift_csv": "enclosure_drift_quarterly.csv",
    "barometry_csv": "manifold_barometry_weekly.csv",
    "manifest_csv": "purge_operating_roster.csv",
    "alerts_csv": "spectral_alert_events.csv",
    "residuals_csv": "spectral_residuals_hourly.csv",
    "duty_csv": "spectral_duty_schedule.csv",
    "mounts_csv": "instrument_mount_history.csv",
    "geomag_csv": "geomagnetic_magnetometer_hourly.csv",
    "seismic_csv": "seismic_microtremor_survey.csv",
}

GOLDEN_FILES = {
    "csv": "aurcc_observatory_status.csv",
    "xlsx": "aurcc_accreditation_workbook.xlsx",
    "pptx": "aurcc_accreditation_briefing.pptx",
}

# Distinct per-file UTC timestamps (all business days <= 2027-01-14; no two files share a stamp)
UTC = dt.timezone.utc
TARGET_MTIMES = {
    "AURCC_Accreditation_Terms_FY26_27.pdf": dt.datetime(2026, 10, 16, 14, 22, 18, tzinfo=UTC),
    "AURCC_Audit_Transmittal_Nov2026.docx": dt.datetime(2026, 11, 18, 16, 41, 0, tzinfo=UTC),
    "solar_observing_calendar.csv": dt.datetime(2026, 12, 14, 13, 15, 42, tzinfo=UTC),
    "purge_operating_roster.csv": dt.datetime(2026, 12, 16, 17, 8, 27, tzinfo=UTC),
    "spectral_duty_schedule.csv": dt.datetime(2026, 12, 18, 15, 33, 51, tzinfo=UTC),
    "instrument_mount_history.csv": dt.datetime(2027, 1, 4, 12, 47, 14, tzinfo=UTC),
    "pyranometer_check_events.csv": dt.datetime(2027, 1, 5, 14, 19, 36, tzinfo=UTC),
    "enclosure_drift_quarterly.csv": dt.datetime(2027, 1, 6, 15, 52, 8, tzinfo=UTC),
    "manifold_barometry_weekly.csv": dt.datetime(2027, 1, 7, 13, 28, 44, tzinfo=UTC),
    "spectral_alert_events.csv": dt.datetime(2027, 1, 8, 16, 11, 29, tzinfo=UTC),
    "spectral_residuals_hourly.csv": dt.datetime(2027, 1, 11, 14, 37, 5, tzinfo=UTC),
    "geomagnetic_magnetometer_hourly.csv": dt.datetime(2027, 1, 11, 18, 4, 52, tzinfo=UTC),
    "seismic_microtremor_survey.csv": dt.datetime(2027, 1, 12, 13, 45, 19, tzinfo=UTC),
    "observatory_network_bulletin.csv": dt.datetime(2027, 1, 12, 17, 26, 33, tzinfo=UTC),
}

GOLDEN_STAMPS = {
    "aurcc_observatory_status.csv": (
        dt.datetime(2027, 1, 14, 14, 12, 11, tzinfo=UTC),
        dt.datetime(2027, 1, 14, 14, 12, 11, tzinfo=UTC),
    ),
    "aurcc_accreditation_workbook.xlsx": (
        dt.datetime(2027, 1, 14, 14, 38, 0, tzinfo=UTC),
        dt.datetime(2027, 1, 14, 15, 27, 0, tzinfo=UTC),
    ),
    "aurcc_accreditation_briefing.pptx": (
        dt.datetime(2027, 1, 14, 15, 46, 0, tzinfo=UTC),
        dt.datetime(2027, 1, 14, 16, 44, 0, tzinfo=UTC),
    ),
}

GOLDEN_MTIMES = {k: v[1] for k, v in GOLDEN_STAMPS.items()}


def iso_z(dt_obj):
    return dt_obj.strftime("%Y-%m-%dT%H:%M:%SZ")


def enc_id(enc_idx):
    """Canonical hyphen-free enclosure identifier (ENC101..ENC736 for N_ENC_HIST=36)."""
    idx = int(enc_idx)
    assert 0 <= idx < N_OBS * N_ENC_HIST, f"enc_idx out of range: {idx}"
    obs_i = idx // N_ENC_HIST
    local_j = idx % N_ENC_HIST
    return f"ENC{(obs_i + 1) * 100 + local_j + 1:03d}"


def enc_idx_from_id(eid):
    """Invert enc_id() back to 0..(N_OBS*N_ENC_HIST - 1) integer index."""
    num = int(str(eid).strip().upper().replace("ENC", ""))
    obs_i = (num // 100) - 1
    local_j = (num % 100) - 1
    assert 0 <= obs_i < N_OBS and 0 <= local_j < N_ENC_HIST, f"Invalid enclosure_id: {eid!r}"
    return obs_i * N_ENC_HIST + local_j


def std_365_dates():
    """Return exact 1,825 non-leap calendar dates spanning 2022-01-01 to 2026-12-31 (excluding 2024-02-29)."""
    out = []
    for yr in range(2022, 2027):
        cur = dt.date(yr, 1, 1)
        end = dt.date(yr, 12, 31)
        while cur <= end:
            if not (cur.month == 2 and cur.day == 29):
                out.append(cur)
            cur += dt.timedelta(days=1)
    assert len(out) == N_DAYS, f"Expected {N_DAYS} dates, got {len(out)}"
    return out


def quarter_end_date(q_idx):
    """Quarter index 0..19 -> calendar quarter end date in 2022..2026."""
    yr = 2022 + int(q_idx) // 4
    q_num = (int(q_idx) % 4) + 1
    md = {1: (3, 31), 2: (6, 30), 3: (9, 30), 4: (12, 31)}[q_num]
    return dt.date(yr, md[0], md[1])


def week_start_date(w_idx):
    """Week index 0..259 -> exact contiguous Monday start dates from 2022-01-03 through 2026-12-21."""
    d = dt.date(2022, 1, 3) + dt.timedelta(days=7 * int(w_idx))
    assert d.weekday() == 0, f"Expected Monday for week {w_idx}, got {d}"
    return d


def fmt_date(d, chilean=False):
    if chilean:
        return f"{d.day:02d}-{d.month:02d}-{d.year:04d}"
    return f"{d.year:04d}-{d.month:02d}-{d.day:02d}"
