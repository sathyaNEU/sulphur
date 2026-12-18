#!/usr/bin/env python3
"""task33/generator/world.py: Deterministic world wrapper, calendars, personas, and file stamps for Architecture 10.

Imports frozen task33/generator/core.py without altering any parameter, equation, quarter grid,
unit cost, optical-miss curve, planned heater schedule, cavity exposure/shutter schedule, or seed (SEED = 3309).
"""
import datetime as dt
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO_DIR = os.path.dirname(TASK_DIR)
WRITERS_DIR = os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")

if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402

SEED = core.SEED
AS_OF_DATE = "2027-01-15"
ORG_NAME = "Andean University Radiometry Consortium"
ORG_SHORT = "AURC"

# Chilean personas (guard.py names --geo Chile --seed 3308 --n 5)
PERSONAS = {
    "director": "Lucas Soto",
    "lead_metrologist": "Vicente Vidal",
    "ops_planner": "Maria Bustamante",
    "field_engineer": "Jorge Poblete",
    "atmos_scientist": "Tatiana Lopez",
}

TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
TARGET_ZIP = os.path.join(TASK_DIR, "target.zip")
GOLDEN_ZIP = os.path.join(TASK_DIR, "task33_golden.zip")
FIGURES_JSON = os.path.join(HERE, "figures.json")
EFFORT_JSON = os.path.join(HERE, "effort.json")
METADATA_JSON = os.path.join(TASK_DIR, "metadata.json")
SUBMISSION_MD = os.path.join(TASK_DIR, "submission.md")
PROMPT_TXT = os.path.join(TASK_DIR, "prompt.txt")

# 11 multi-format files under task33/target/ (7+ format families: pdf, xlsx, csv, ndjson, db, tsv, json, log)
TARGET_FILES = {
    "governance_pdf": "AURC_Recalibration_Governance_FY27.pdf",
    "ops_schedule": "radiometry_ops_schedule_FY27.xlsx",
    "spectral_resid": "spectral_irradiance_residuals_2022_2026.csv",
    "spectral_alerts": "spectral_alerts_2022_2026.ndjson",
    "dome_db": "pyranometer_dome_calibration.db",
    "battery_tsv": "station_battery_reserve.tsv",
    "cavity_csv": "cavity_thermal_balance_2022_2026.csv",
    "cavity_certs": "cavity_calibration_certs.json",
    "audit_log": "scada_logger_audit_2022_2026.log",
    "dist_baro": "observatory_barometric_precip_2022_2026.csv",
    "dist_coupons": "domes_uv_transmittance_coupons.tsv",
}

# 3 analyst-grade golden deliverables matching prompt.txt and DESIGN_NOTE.md
GOLDEN_FILES = {
    "schedule_csv": "aurc_recalibration_schedule.csv",
    "workbook": "aurc_recalibration_trajectory.xlsx",
    "briefing": "aurc_recalibration_brief.pptx",
}

# Distinct UTC container creation/modification stamps (pack <= as_of 2027-01-15; goldens > as_of)
CONTAINER_STAMPS = {
    "governance_pdf": (
        dt.datetime(2027, 1, 8, 12, 18, 14, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 8, 16, 47, 29, tzinfo=dt.timezone.utc),
    ),
    "ops_schedule": ("2027-01-11T13:19:41Z", "2027-01-12T17:42:06Z"),
    "golden_xlsx": ("2027-01-18T11:24:17Z", "2027-01-19T16:51:38Z"),
    "golden_pptx": ("2027-01-19T14:15:26Z", "2027-01-20T18:09:44Z"),
}

# Distinct UTC mtimes for non-container pack files (all <= 2027-01-15, none shared)
TARGET_MTIMES = {
    "spectral_irradiance_residuals_2022_2026.csv": dt.datetime(2027, 1, 13, 19, 21, 14, tzinfo=dt.timezone.utc),
    "spectral_alerts_2022_2026.ndjson": dt.datetime(2027, 1, 14, 9, 44, 52, tzinfo=dt.timezone.utc),
    "pyranometer_dome_calibration.db": dt.datetime(2027, 1, 13, 16, 8, 37, tzinfo=dt.timezone.utc),
    "station_battery_reserve.tsv": dt.datetime(2027, 1, 14, 13, 17, 9, tzinfo=dt.timezone.utc),
    "cavity_thermal_balance_2022_2026.csv": dt.datetime(2027, 1, 14, 15, 52, 41, tzinfo=dt.timezone.utc),
    "cavity_calibration_certs.json": dt.datetime(2027, 1, 9, 15, 33, 18, tzinfo=dt.timezone.utc),
    "scada_logger_audit_2022_2026.log": dt.datetime(2027, 1, 12, 19, 4, 27, tzinfo=dt.timezone.utc),
    "observatory_barometric_precip_2022_2026.csv": dt.datetime(2027, 1, 6, 14, 29, 53, tzinfo=dt.timezone.utc),
    "domes_uv_transmittance_coupons.tsv": dt.datetime(2027, 1, 7, 16, 48, 11, tzinfo=dt.timezone.utc),
}

GOLDEN_MTIMES = {
    "aurc_recalibration_schedule.csv": dt.datetime(2027, 1, 18, 15, 39, 22, tzinfo=dt.timezone.utc),
}

# Station geography across Antofagasta, Atacama, and Coquimbo (northern Chile)
STATION_META = {
    "Atacama Crest": {
        "region": "Antofagasta",
        "lat": -23.148,
        "lon": -67.812,
        "elevation_m": 4120,
        "tier": "Upstream",
        "pyranometer_model": "CMP22-S",
        "ventilation_unit": "CVF4-HT",
        "heater_program": "High-altitude anti-frost heater upgrade (78 W)",
        "daq_channel": "CAV-CH01",
        "baro_mean_hpa": 619.4,
    },
    "Copiapo Mesa": {
        "region": "Atacama",
        "lat": -27.362,
        "lon": -70.045,
        "elevation_m": 2190,
        "tier": "Upstream",
        "pyranometer_model": "SR30-D1",
        "ventilation_unit": "VSU-200",
        "heater_program": "Mid-altitude eco-duty power conservation (18 W)",
        "daq_channel": "CAV-CH02",
        "baro_mean_hpa": 782.1,
    },
    "Elqui Ridge": {
        "region": "Coquimbo",
        "lat": -30.168,
        "lon": -70.614,
        "elevation_m": 2680,
        "tier": "Upstream",
        "pyranometer_model": "CMP22-S",
        "ventilation_unit": "CVF4-HT",
        "heater_program": "High-altitude anti-frost heater upgrade (76 W)",
        "daq_channel": "CAV-CH03",
        "baro_mean_hpa": 737.6,
    },
    "Huasco Bench": {
        "region": "Atacama",
        "lat": -28.594,
        "lon": -70.488,
        "elevation_m": 1920,
        "tier": "Upstream",
        "pyranometer_model": "SR30-D1",
        "ventilation_unit": "CVF4-HT",
        "heater_program": "Valley radiative-cooling heater upgrade (72 W)",
        "daq_channel": "CAV-CH04",
        "baro_mean_hpa": 808.3,
    },
    "Pampa Salar": {
        "region": "Antofagasta",
        "lat": -24.084,
        "lon": -68.419,
        "elevation_m": 3840,
        "tier": "Downstream",
        "pyranometer_model": "CMP22-S",
        "ventilation_unit": "CVF4-HT",
        "heater_program": "High-altitude anti-frost heater upgrade (74 W)",
        "daq_channel": "CAV-CH05",
        "baro_mean_hpa": 642.8,
    },
    "Taltal Bluff": {
        "region": "Antofagasta",
        "lat": -25.412,
        "lon": -70.456,
        "elevation_m": 320,
        "tier": "Downstream",
        "pyranometer_model": "SR30-D1",
        "ventilation_unit": "VSU-200",
        "heater_program": "Coastal marine-layer eco-duty schedule (20 W)",
        "daq_channel": "CAV-CH06",
        "baro_mean_hpa": 976.5,
    },
}

# Revision-dated cavity radiometer thermopile calibration certificates (uV per W/m^2).
# Stored in varied non-chronological revision order per observatory so latest effective_date
# selection prior to 2022-01-01 governs early-2022 raw mV conversion.
# Every cert_id year aligns cleanly to its effective_date year.
CAVITY_CERT_HISTORY = [
    {
        "observatory": "Atacama Crest",
        "cavity_serial": "PMO6-CL-104",
        "window_type": "Suprasil-300 Quartz",
        "calibration_revisions": [
            {
                "cert_id": "AURC-CAV-2020-118",
                "effective_date": "2020-08-19",
                "cal_lab": "AURC Primary Optical Bench",
                "uv_per_wm2": 13.420,
                "zero_offset_uv": 0.14,
            },
            {
                "cert_id": "AURC-CAV-2021-207",
                "effective_date": "2021-10-14",
                "cal_lab": "PMOD/WRC Davos Intercomparison",
                "uv_per_wm2": 14.680,
                "zero_offset_uv": 0.08,
            },
            {
                "cert_id": "AURC-CAV-2019-041",
                "effective_date": "2019-06-11",
                "cal_lab": "INM-CL Radiometry",
                "uv_per_wm2": 12.950,
                "zero_offset_uv": 0.19,
            },
        ],
    },
    {
        "observatory": "Copiapo Mesa",
        "cavity_serial": "PMO6-CL-119",
        "window_type": "Suprasil-300 Quartz",
        "calibration_revisions": [
            {
                "cert_id": "AURC-CAV-2019-053",
                "effective_date": "2019-07-03",
                "cal_lab": "INM-CL Radiometry",
                "uv_per_wm2": 14.110,
                "zero_offset_uv": 0.17,
            },
            {
                "cert_id": "AURC-CAV-2020-131",
                "effective_date": "2020-09-22",
                "cal_lab": "AURC Primary Optical Bench",
                "uv_per_wm2": 13.780,
                "zero_offset_uv": 0.12,
            },
            {
                "cert_id": "AURC-CAV-2021-214",
                "effective_date": "2021-09-28",
                "cal_lab": "PMOD/WRC Davos Intercomparison",
                "uv_per_wm2": 12.840,
                "zero_offset_uv": 0.07,
            },
        ],
    },
    {
        "observatory": "Elqui Ridge",
        "cavity_serial": "PMO6-CL-137",
        "window_type": "Suprasil-300 Quartz",
        "calibration_revisions": [
            {
                "cert_id": "AURC-CAV-2021-229",
                "effective_date": "2021-11-04",
                "cal_lab": "PMOD/WRC Davos Intercomparison",
                "uv_per_wm2": 15.240,
                "zero_offset_uv": 0.09,
            },
            {
                "cert_id": "AURC-CAV-2019-068",
                "effective_date": "2019-05-29",
                "cal_lab": "INM-CL Radiometry",
                "uv_per_wm2": 13.860,
                "zero_offset_uv": 0.21,
            },
            {
                "cert_id": "AURC-CAV-2020-144",
                "effective_date": "2020-08-05",
                "cal_lab": "AURC Primary Optical Bench",
                "uv_per_wm2": 14.290,
                "zero_offset_uv": 0.13,
            },
        ],
    },
    {
        "observatory": "Huasco Bench",
        "cavity_serial": "PMO6-CL-152",
        "window_type": "Suprasil-300 Quartz",
        "calibration_revisions": [
            {
                "cert_id": "AURC-CAV-2020-152",
                "effective_date": "2020-07-17",
                "cal_lab": "AURC Primary Optical Bench",
                "uv_per_wm2": 12.690,
                "zero_offset_uv": 0.15,
            },
            {
                "cert_id": "AURC-CAV-2019-079",
                "effective_date": "2019-06-24",
                "cal_lab": "INM-CL Radiometry",
                "uv_per_wm2": 12.310,
                "zero_offset_uv": 0.20,
            },
            {
                "cert_id": "AURC-CAV-2021-236",
                "effective_date": "2021-10-19",
                "cal_lab": "PMOD/WRC Davos Intercomparison",
                "uv_per_wm2": 13.910,
                "zero_offset_uv": 0.06,
            },
        ],
    },
    {
        "observatory": "Pampa Salar",
        "cavity_serial": "PMO6-CL-168",
        "window_type": "Suprasil-300 Quartz",
        "calibration_revisions": [
            {
                "cert_id": "AURC-CAV-2019-084",
                "effective_date": "2019-08-08",
                "cal_lab": "INM-CL Radiometry",
                "uv_per_wm2": 15.610,
                "zero_offset_uv": 0.18,
            },
            {
                "cert_id": "AURC-CAV-2021-243",
                "effective_date": "2021-11-12",
                "cal_lab": "PMOD/WRC Davos Intercomparison",
                "uv_per_wm2": 14.360,
                "zero_offset_uv": 0.08,
            },
            {
                "cert_id": "AURC-CAV-2020-169",
                "effective_date": "2020-09-09",
                "cal_lab": "AURC Primary Optical Bench",
                "uv_per_wm2": 15.050,
                "zero_offset_uv": 0.14,
            },
        ],
    },
    {
        "observatory": "Taltal Bluff",
        "cavity_serial": "PMO6-CL-183",
        "window_type": "Suprasil-300 Quartz",
        "calibration_revisions": [
            {
                "cert_id": "AURC-CAV-2021-251",
                "effective_date": "2021-10-27",
                "cal_lab": "PMOD/WRC Davos Intercomparison",
                "uv_per_wm2": 13.180,
                "zero_offset_uv": 0.07,
            },
            {
                "cert_id": "AURC-CAV-2020-177",
                "effective_date": "2020-08-26",
                "cal_lab": "AURC Primary Optical Bench",
                "uv_per_wm2": 14.420,
                "zero_offset_uv": 0.11,
            },
            {
                "cert_id": "AURC-CAV-2019-096",
                "effective_date": "2019-07-15",
                "cal_lab": "INM-CL Radiometry",
                "uv_per_wm2": 14.880,
                "zero_offset_uv": 0.22,
            },
        ],
    },
]


def active_cavity_uv_map():
    """Return dict observatory -> latest effective_date uv_per_wm2 prior to 2022-01-01."""
    out = {}
    for entry in CAVITY_CERT_HISTORY:
        latest = max(entry["calibration_revisions"], key=lambda r: r["effective_date"])
        out[entry["observatory"]] = float(latest["uv_per_wm2"])
    return out


def non_leap_dates():
    """Return exact 1,825 calendar dates spanning 2022-01-01..2026-12-31 excluding 2024-02-29."""
    dates = []
    cur = dt.date(2022, 1, 1)
    end = dt.date(2026, 12, 31)
    while cur <= end:
        if not (cur.year == 2024 and cur.month == 2 and cur.day == 29):
            dates.append(cur)
        cur += dt.timedelta(days=1)
    assert len(dates) == core.N_DAYS, f"Expected {core.N_DAYS} dates, got {len(dates)}"
    return dates


def s1_daylight_slots():
    """Return list of 10,950 UTC ISO timestamps (14:00..19:00 UTC across 1,825 non-leap days)."""
    dates = non_leap_dates()
    slots = []
    for d in dates:
        for hr in (14, 15, 16, 17, 18, 19):
            slots.append(f"{d.isoformat()}T{hr:02d}:00:00Z")
    assert len(slots) == core.N_HOURS_S1
    return slots


def s3_sunlit_block_slots():
    """Return list of 7,300 contiguous sunlit 3-hour daytime block UTC timestamps (12, 15, 18, 21 UTC)."""
    dates = non_leap_dates()
    slots = []
    for d in dates:
        for hr in (12, 15, 18, 21):
            slots.append(f"{d.isoformat()}T{hr:02d}:00:00Z")
    assert len(slots) == core.S3_T_BLOCKS
    return slots


def s2_check_schedule(seed=SEED):
    """Generate deterministic non-uniform calibration check UTC timestamps and IDs for 6 x 2,000 checks.

    - Spans 2022-01-01..2026-12-31 across the 1,825 non-leap observing days (never 2024-02-29).
    - Non-uniform spacing (no constant step per H37), strictly increasing per observatory.
    - Cleanly splits across the 2024-07-01T00:00:00Z SQLite schema cutover (~1,000 legacy, ~1,000 v2 per site).
    - Returns list of per-observatory lists of dicts: {check_id, check_utc_dt, check_utc, local_ts_clt, is_v2}.
    """
    rng = np.random.default_rng(seed + 9102)
    dates = non_leap_dates()
    n_days = len(dates)  # 1825
    cutover_dt = dt.datetime(2024, 7, 1, 0, 0, 0, tzinfo=dt.timezone.utc)
    # Build 2,000 unique timestamps per station by drawing jittered slots over [0, 1825*24*60) non-leap minutes
    total_mins = n_days * 1440
    n_per = core.N_CHECKS_S2_PER_OBS
    schedule = {}
    for obs_i, obs_name in enumerate(core.OBSERVATORIES):
        # Stratified jittered grid across total_mins so checks cover all 5 years evenly with irregular intervals
        base = np.linspace(180, total_mins - 240, n_per)
        jitter = rng.integers(-420, 421, size=n_per)
        mins = np.clip(np.round(base).astype(int) + jitter, 30, total_mins - 30)
        mins.sort()
        # Enforce strictly increasing spacing >= 45 minutes with zero collisions
        for k in range(1, n_per):
            if mins[k] <= mins[k - 1] + 44:
                mins[k] = mins[k - 1] + int(rng.integers(47, 93))
        if mins[-1] >= total_mins:
            # Shift back proportionally if tail bumped
            overflow = mins[-1] - (total_mins - 30)
            mins = mins - overflow
            mins = np.maximum(mins, np.arange(n_per) * 15 + 15)
        rows = []
        cid_num = 1040 + obs_i * 731
        for k in range(n_per):
            m_val = int(mins[k])
            day_idx = m_val // 1440
            rem_min = m_val % 1440
            d = dates[day_idx]
            hr = rem_min // 60
            mn = rem_min % 60
            sec = int(rng.integers(0, 60))
            ts_utc = dt.datetime(d.year, d.month, d.day, hr, mn, sec, tzinfo=dt.timezone.utc)
            ts_clt = ts_utc - dt.timedelta(hours=4)
            cid_num += int(rng.integers(2, 9))
            rows.append({
                "check_id": f"DC-{obs_i + 1}-{d.year}-{cid_num:05d}",
                "check_utc_dt": ts_utc,
                "check_utc": ts_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "local_ts_clt": ts_clt.strftime("%Y-%m-%d %H:%M:%S"),
                "is_v2": ts_utc >= cutover_dt,
            })
        schedule[obs_name] = rows
    return schedule


def load_core_world():
    return core.world(SEED)
