#!/usr/bin/env python3
"""task33/generator/world.py: Deterministic world wrapper, calendars, personas, and file stamps for Architecture 8.

Imports frozen task33/generator/core.py without altering any parameter, equation, threshold,
unit cost, miss-probability curve, or seed (SEED = 3308).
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

# Fresh Chilean personas drawn via guard.py names --geo Chile --seed 3308 --n 5
PERSONAS = {
    "director": "Lucas Soto",
    "lead_metrologist": "Vicente Vidal",
    "ops_planner": "María Bustamante",
    "field_engineer": "Jorge Poblete",
    "atmos_scientist": "Tatiana López",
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

# 12 multi-format files under task33/target/ (6+ format families, zero boilerplate opening tells)
TARGET_FILES = {
    "governance_pdf": "AURC_Watchdog_Governance_FY26_27.pdf",
    "enclosure_db": "enclosure_qc_archive.db",
    "ops_schedule": "radiometry_ops_schedule_FY27.xlsx",
    "spectral_resid": "spectral_irradiance_residuals_2022_2026.csv",
    "spectral_alerts": "spectral_alerts_2022_2026.ndjson",
    "pyr_watchdog": "pyranometer_watchdog_hourly_2022_2026.csv",
    "dc_bus_tsv": "station_dc_power_bus.tsv",
    "pyr_certs": "pyranometer_acceptance_certs.json",
    "network_summary": "observatory_network_summary.csv",
    "field_log": "field_calibration_bulletins.log",
    "dist_ozone": "radiosonde_ozone_profiles_2026.xlsx",
    "dist_sky": "sky_imager_cloud_index.json",
}

GOLDEN_FILES = {
    "workbook": "aurc_watchdog_calibration_workbook.xlsx",
    "briefing": "aurc_watchdog_policy_brief.pptx",
}

# Distinct UTC container creation/modification stamps (all pack stamps <= as_of 2027-01-15)
CONTAINER_STAMPS = {
    "governance_pdf": (
        dt.datetime(2027, 1, 8, 13, 14, 22, tzinfo=dt.timezone.utc),
        dt.datetime(2027, 1, 8, 16, 42, 11, tzinfo=dt.timezone.utc),
    ),
    "ops_schedule": ("2027-01-11T14:22:08Z", "2027-01-12T18:05:34Z"),
    "dist_ozone": ("2027-01-05T11:36:19Z", "2027-01-06T15:18:47Z"),
    # Golden deliverables authored after as_of 2027-01-15
    "golden_xlsx": ("2027-01-18T13:11:42Z", "2027-01-19T17:28:15Z"),
    "golden_pptx": ("2027-01-19T14:04:19Z", "2027-01-20T16:47:53Z"),
}

# Distinct per-file UTC mtimes for target/ (non-container files use exact values here;
# container files use their own modified stamp via postprocess.own_mtimes)
TARGET_MTIMES = {
    "enclosure_qc_archive.db": dt.datetime(2027, 1, 13, 19, 12, 44, tzinfo=dt.timezone.utc),
    "spectral_irradiance_residuals_2022_2026.csv": dt.datetime(2027, 1, 13, 21, 34, 18, tzinfo=dt.timezone.utc),
    "spectral_alerts_2022_2026.ndjson": dt.datetime(2027, 1, 14, 10, 48, 29, tzinfo=dt.timezone.utc),
    "pyranometer_watchdog_hourly_2022_2026.csv": dt.datetime(2027, 1, 14, 14, 23, 51, tzinfo=dt.timezone.utc),
    "station_dc_power_bus.tsv": dt.datetime(2027, 1, 14, 16, 15, 7, tzinfo=dt.timezone.utc),
    "pyranometer_acceptance_certs.json": dt.datetime(2027, 1, 9, 17, 52, 33, tzinfo=dt.timezone.utc),
    "observatory_network_summary.csv": dt.datetime(2027, 1, 15, 11, 27, 14, tzinfo=dt.timezone.utc),
    "field_calibration_bulletins.log": dt.datetime(2027, 1, 12, 20, 41, 6, tzinfo=dt.timezone.utc),
    "sky_imager_cloud_index.json": dt.datetime(2027, 1, 7, 16, 9, 38, tzinfo=dt.timezone.utc),
}

# Station geography across Antofagasta, Atacama, and Coquimbo (northern Chile)
STATION_META = {
    "Atacama Crest": {
        "region": "Antofagasta",
        "lat": -23.148,
        "lon": -67.812,
        "elevation_m": 4120,
        "tier": "Upstream",
        "ref_band_nm": "415-870 nm",
        "bus_program": "LiFePO4 48V-to-12.85V converter retrofit",
        "maint_window": "Q1/Q3 Austral Dry",
    },
    "Copiapo Mesa": {
        "region": "Atacama",
        "lat": -27.362,
        "lon": -70.045,
        "elevation_m": 2190,
        "tier": "Upstream",
        "ref_band_nm": "415-870 nm",
        "bus_program": "LiFePO4 48V-to-12.85V converter retrofit",
        "maint_window": "Q2/Q4 Shoulder",
    },
    "Elqui Ridge": {
        "region": "Coquimbo",
        "lat": -30.168,
        "lon": -70.614,
        "elevation_m": 2680,
        "tier": "Upstream",
        "ref_band_nm": "415-870 nm",
        "bus_program": "LiFePO4 48V-to-12.85V converter retrofit",
        "maint_window": "Q1/Q3 Austral Dry",
    },
    "Huasco Bench": {
        "region": "Atacama",
        "lat": -28.594,
        "lon": -70.488,
        "elevation_m": 1920,
        "tier": "Upstream",
        "ref_band_nm": "415-870 nm",
        "bus_program": "AGM eco-float life-extension step-down",
        "maint_window": "Q2/Q4 Shoulder",
    },
    "Pampa Salar": {
        "region": "Antofagasta",
        "lat": -24.084,
        "lon": -68.419,
        "elevation_m": 3840,
        "tier": "Downstream",
        "ref_band_nm": "415-1020 nm",
        "bus_program": "LiFePO4 48V-to-12.85V converter retrofit",
        "maint_window": "Q1/Q3 Austral Dry",
    },
    "Taltal Bluff": {
        "region": "Antofagasta",
        "lat": -25.412,
        "lon": -70.456,
        "elevation_m": 320,
        "tier": "Downstream",
        "ref_band_nm": "415-1020 nm",
        "bus_program": "Existing regulated 12.85V bus retained",
        "maint_window": "Q2/Q4 Coastal",
    },
}


def non_leap_dates():
    """Return exact 1,825 calendar dates spanning 2022-01-01..2026-12-31 excluding 2024-02-29."""
    dates = []
    for yr in range(2022, 2027):
        d = dt.date(yr, 1, 1)
        end = dt.date(yr, 12, 31)
        while d <= end:
            if not (d.month == 2 and d.day == 29):
                dates.append(d)
            d += dt.timedelta(days=1)
    assert len(dates) == core.N_DAYS
    return dates


def s2_hour_timestamps():
    """Return 10,950 clean ISO-8601 UTC timestamps (6 daylight solar hours/day, 14:00..19:00Z)."""
    dates = non_leap_dates()
    stamps = []
    for d in dates:
        for hr in (14, 15, 16, 17, 18, 19):
            stamps.append(dt.datetime(d.year, d.month, d.day, hr, 0, 0, tzinfo=dt.timezone.utc))
    assert len(stamps) == core.N_HOURS_S2
    return stamps


def s1_monday_dates():
    """Return 260 consecutive Mondays from 2022-01-03 through 2026-12-21 (week 130 == 2024-07-01)."""
    d0 = dt.date(2022, 1, 3)
    mondays = [d0 + dt.timedelta(days=7 * w) for w in range(core.N_WEEKS)]
    assert mondays[0] == dt.date(2022, 1, 3)
    assert mondays[129] == dt.date(2024, 6, 24)
    assert mondays[130] == dt.date(2024, 7, 1)
    assert mondays[-1] == dt.date(2026, 12, 21)
    return mondays


def s1_quarter_labels():
    """Return 20 quarter labels 2022-Q1 .. 2026-Q4."""
    return [f"{2022 + q // 4}-Q{(q % 4) + 1}" for q in range(core.N_QUARTERS)]


def s3_check_slot_timestamps(rng):
    """Return 1,100 monotonic clear-sky check UTC timestamps across 2022-2026 (220/year)."""
    dates = non_leap_dates()
    stamps = []
    for yr_idx in range(core.N_YEARS):
        yr_dates = dates[yr_idx * 365 : (yr_idx + 1) * 365]
        # Deterministically choose 220 distinct days in the year
        chosen = np.sort(rng.choice(365, size=core.CHECKS_PER_PYR_YR, replace=False))
        hours = rng.integers(14, 20, size=core.CHECKS_PER_PYR_YR)
        mins = rng.choice([0, 15, 30, 45], size=core.CHECKS_PER_PYR_YR)
        for day_i, hr, mn in zip(chosen, hours, mins):
            d = yr_dates[int(day_i)]
            stamps.append(dt.datetime(d.year, d.month, d.day, int(hr), int(mn), 0, tzinfo=dt.timezone.utc))
    assert len(stamps) == core.N_CHECKS_HIST
    assert len(set(stamps)) == len(stamps)
    return stamps


def build_world():
    """Run frozen core.world(SEED) and attach deterministic serials, calendars, and non-deciding metadata."""
    W = core.world(SEED)
    aux_rng = np.random.default_rng(np.random.SeedSequence(SEED + 9001))

    # Non-hyphenated enclosure serials ENC1001..ENC1216 (order shuffled within observatories in IDs)
    n_enc = core.N_OBS * core.N_ENC_HIST
    enc_ids = [f"ENC{1001 + i:04d}" for i in range(n_enc)]

    # Reconciled installation dates from 2022-Q1 age (age in rows_q==0 equals enc_age_base)
    s1 = W["s1"]
    q0_mask = s1["rows_q"] == 0
    enc_age_2022q1 = np.zeros(n_enc)
    enc_age_2022q1[s1["rows_enc"][q0_mask]] = s1["rows_age"][q0_mask]
    enc_installed = []
    ref_2022 = dt.date(2022, 1, 1)
    for e_i in range(n_enc):
        days_old = int(round(float(enc_age_2022q1[e_i]) * 365.25))
        enc_installed.append((ref_2022 - dt.timedelta(days=days_old)).isoformat())

    mount_types = ["Dual-Axis Sun Tracker Mk-IV", "Equatorial Tracker ET-32", "Azimuth-Elevation Pedestal AE-18"]
    enc_mounts = [mount_types[int(aux_rng.integers(0, len(mount_types)))] for _ in range(n_enc)]
    technicians = ["Vicente Vidal", "Jorge Poblete", "station maintenance crew"]
    enc_techs = [technicians[int(aux_rng.integers(0, len(technicians)))] for _ in range(n_enc)]

    # Non-hyphenated pyranometer serials SMP2001..SMP2036
    n_pyr = core.N_PYR_TOT
    pyr_serials = [f"SMP{2001 + u:04d}" for u in range(n_pyr)]
    pyr_models = ["CMP21-V", "SMP22-V", "CMP11-V"]
    pyr_dome_batches = ["DB2019A", "DB2020B", "DB2021C"]
    pyr_meta = []
    for u in range(n_pyr):
        oi = int(W["s3"]["pyr_obs"][u])
        vh_active = float(W["s3"]["pyr_vhold"][u])
        sens = round(float(aux_rng.uniform(8.20, 10.65)), 3)
        n_revs = int(aux_rng.choice([2, 3]))
        revs = []
        # Earlier superseded revisions (2018-2020) before 2021 factory fan-controller benching
        rev_dates = sorted([
            dt.date(2018 + k, int(aux_rng.integers(2, 11)), int(aux_rng.integers(3, 26)))
            for k in range(n_revs - 1)
        ])
        # Final active revision in late 2021 (effective across all of 2022-2026)
        final_date = dt.date(2021, int(aux_rng.integers(6, 12)), int(aux_rng.integers(2, 24)))
        rev_dates.append(final_date)
        labs = ["Antofagasta Optical Bench", "Santiago Metrology Lab", "La Serena Radiometry Bench"]
        for r_idx, rdate in enumerate(rev_dates):
            if r_idx < len(rev_dates) - 1:
                delta_v = float(aux_rng.choice([-1.0, 1.0]) * aux_rng.uniform(0.32, 0.48))
                vh_rev = round(vh_active + delta_v, 2)
                sens_rev = round(sens + float(aux_rng.uniform(-0.18, 0.18)), 3)
                note = "Pre-overhaul factory acceptance bench" if r_idx == 0 else "Interim ventilator housing re-bench"
            else:
                vh_rev = round(vh_active, 2)
                sens_rev = sens
                note = "Post-overhaul ISO-9060 acceptance certification"
            revs.append({
                "cert_id": f"CERT{rdate.year}{u + 1:03d}R{r_idx + 1}",
                "effective_date": rdate.isoformat(),
                "lab_site": labs[int(aux_rng.integers(0, len(labs)))],
                "fan_hold_v": vh_rev,
                "sensitivity_uv_wm2": sens_rev,
                "bench_summary": note,
            })
        # Deliberately mix revision list order across units so callers must sort by effective_date
        if u % 2 == 1:
            revs = list(reversed(revs))
        elif len(revs) == 3 and u % 4 == 2:
            revs = [revs[1], revs[2], revs[0]]
        pyr_meta.append({
            "pyranometer_serial": pyr_serials[u],
            "observatory": core.OBSERVATORIES[oi],
            "model": pyr_models[u % len(pyr_models)],
            "dome_batch": pyr_dome_batches[(u // 2) % len(pyr_dome_batches)],
            "cert_revisions": revs,
        })

    return {
        "core": W,
        "enc_ids": enc_ids,
        "enc_installed": enc_installed,
        "enc_mounts": enc_mounts,
        "enc_techs": enc_techs,
        "mondays": s1_monday_dates(),
        "quarters": s1_quarter_labels(),
        "s2_timestamps": s2_hour_timestamps(),
        "s3_timestamps": s3_check_slot_timestamps(aux_rng),
        "pyr_serials": pyr_serials,
        "pyr_meta": pyr_meta,
        "aux_rng": aux_rng,
    }
