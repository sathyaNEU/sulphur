#!/usr/bin/env python3
"""Stage 3 input pack generator for dr_task2 Architecture 9 (v9).

Writes all 11 operational and compliance files into dr_task2/target/ directly from
core.simulate_antwerp_ghent_corridor(PRIMARY_SEED), preserving 0.000% drift across
Steps 1, 2, and 3, exact cross-table conservation, organic Flemish calendar/ID mess,
distinct per-file timestamps (<= as_of 2027-01-05), and zero method hints or tells.
"""

import csv
import datetime as dt
import json
import math
import os
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
REPO = os.path.abspath(os.path.join(TASK_DIR, ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import postprocess  # noqa: E402

AS_OF_DATE = "2027-01-05"

BELGIAN_HOLIDAYS_2026 = {
    dt.date(2026, 1, 1),   # Nieuwjaar
    dt.date(2026, 4, 6),   # Paasmaandag
    dt.date(2026, 5, 1),   # Dag van de Arbeid
    dt.date(2026, 5, 14),  # O.H. Hemelvaart
    dt.date(2026, 5, 25),  # Pinkstermaandag
    dt.date(2026, 7, 21),  # Nationale Feestdag
    dt.date(2026, 8, 15),  # O.L.V. Hemelvaart
    dt.date(2026, 11, 1),  # Allerheiligen
    dt.date(2026, 11, 11), # Wapenstilstand
    dt.date(2026, 12, 25), # Kerstmis
}

STATION_META = [
    ("VMM-01", "Beveren Polderdijk",        "ANTWERP_WEST"),
    ("VMM-02", "Kruibeke Veer",             "ANTWERP_WEST"),
    ("VMM-03", "Bazel Scheldeoever",        "ANTWERP_WEST"),
    ("VMM-04", "Hoboken Polderstad",        "ANTWERP_EAST"),
    ("VMM-05", "Doel Ouden Doel",           "ANTWERP_WEST"),
    ("VMM-06", "Kieldrecht Melseledijk",    "ANTWERP_WEST"),
    ("VMM-07", "Linkeroever Burcht",        "ANTWERP_EAST"),
    ("VMM-08", "Schelle Rupelmonding",      "ANTWERP_EAST"),
    ("VMM-09", "Niel Kasteelstraat",        "ANTWERP_EAST"),
    ("VMM-10", "Assenede Kanaalrand",       "GENT_NORTH"),
    ("VMM-11", "Evergem Langerbrugge-Zuid", "GENT_SOUTH"),
    ("VMM-12", "Oostakker Schansakker",     "GENT_SOUTH"),
    ("VMM-13", "Desteldonk Klaverdries",    "GENT_SOUTH"),
    ("VMM-14", "Sint-Amandsberg Havenlaan", "GENT_SOUTH"),
    ("VMM-15", "Moerbeke Vaartkant",        "GENT_NORTH"),
    ("VMM-16", "Rieme Noordkaai",           "GENT_NORTH"),
    ("VMM-17", "Zelzate Klein-Rusland",     "GENT_NORTH"),
    ("VMM-18", "Kallo Waaslandhaven",       "ANTWERP_WEST"),
]

PAVING_BY_RUNOFF = [
    (0.89, "Monolithic Epoxy-Sealed Concrete"),
    (0.86, "Dense Jointed Industrial Concrete"),
    (0.83, "Heavy-Duty Bituminous Asphalt"),
    (0.80, "Aged Cracked Asphalt & Concrete Apron"),
    (0.00, "Permeable Gravel-Edged Industrial Pad"),
]


def _paving_class(c_runoff):
    for thr, label in PAVING_BY_RUNOFF:
        if c_runoff >= thr:
            return label
    return "Industrial Concrete Paving"


def _workdays_2026(start_date, end_date):
    cur = start_date
    out = []
    while cur <= end_date:
        if cur.weekday() < 5 and cur not in BELGIAN_HOLIDAYS_2026:
            out.append(cur)
        cur += dt.timedelta(days=1)
    return out


def _slot_to_cet_iso(slot_idx):
    base = dt.datetime(2026, 1, 1, 0, 0, 0) + dt.timedelta(minutes=10 * int(slot_idx))
    return base.strftime("%Y-%m-%dT%H:%M:%S+01:00")


def _uv_to_speed_dir_from(u_east, v_north):
    spd = math.hypot(u_east, v_north)
    dir_from = (270.0 - math.degrees(math.atan2(v_north, u_east))) % 360.0
    return spd, dir_from


def _write_compliance_memo(target_dir):
    path = os.path.join(target_dir, "viesr_permit_compliance_memos_2026.txt")
    text = """VLAAMSE INDUSTRIELE EMISSIE- EN SANERINGSRAAD (VIESR)
INTER-REGIONAL COMPLIANCE AND ENFORCEMENT DIRECTORATE - ANTWERP / GENT
================================================================================
Document Ref:   VIESR-2026-M19
Issue Date:     2027-01-04
From:           Bram Vermeulen, Chief Environmental Compliance Auditor
To:             VIESR 2027 Enforcement & Containment Certification Panel
Subject:        Closed-2026 Compliance Audit Basis and 2027 MCCO Rules
================================================================================

1. ARCHIVE CUT-OFF AND REGULATED FACILITY SCOPE

The 2026 industrial environmental compliance archive closes strictly at
2026-12-31 23:59:59 CET (22:59:59 UTC). All meteorological telemetry, ambient
monitoring arrivals, facility operations logs, stormwater basin measurements,
and continuous emissions monitoring (CEMS) records reflect that closed calendar
year.

Compliance certification under Flemish VLAREM-II and EU Industrial Emissions
Directive (IED) permits covers the fourteen registered industrial chemical,
metallurgical, and hazardous-waste facilities along the Antwerp-Beveren-Gent-
Zelzate corridor listed in Table 1 of viesr_facility_permit_register.html
(FAC-01 through FAC-14).

2. STATUTORY COMPLIANCE GATES (CLOSED-2026 EVALUATION)

Each registered facility is evaluated independently across three statutory
compliance ceilings measured in their native physical units. Cross-pathway
offsetting or netting is not permitted under VLAREM-II enforcement rules.

  Gate 1 - Attributed Annual Acute Perimeter Vapor Exceedances (events/yr)
    Count of 2026 acute ambient H2S/VOC exceedance episodes recorded across the
    eighteen public VMM perimeter monitoring stations (ambient_perimeter_
    exceedances_2026.csv) originating from each registered facility. Each
    facility's annual statutory ceiling (Cap1) is filed in Table 1 of the
    facility permit register. A facility breaches Gate 1 whenever its
    attributed annual episode count is greater than or equal to Cap1.

  Gate 2 - Uncontained Active Chemical-Handling Yard Share (% of active yard)
    Percentage of each facility's regulated active chemical-handling yard
    footprint (zone classes PROCESS_PAD, TANK_YARD, and LOADING_BAY within the
    registered chemical-zone coordinates in Table 3 of the permit register and
    site_stormwater_culverts_2026.ndjson) whose surface stormwater runoff
    drains to an uncontrolled canal culvert (CANAL_CULVERT) rather than a
    lined site retention basin inlet (RETENTION_INLET). A share greater than
    or equal to 15.0% uncontained (equivalently less than 85.0% lined retention
    capture) breaches Gate 2.

  Gate 3 - Continuous Multi-Analyte Process Compliance (% off-regime shifts)
    Percentage of valid 2026 non-turnaround operating shifts in
    facility_multiparameter_cems_2026.csv whose five co-emitted continuous
    stack analytes (SO2, NOx, CO, HCl, and TOC in mg/Nm3) fall outside the
    99% chi-square normal operating boundary (df = 5, critical value 15.086)
    of that facility's normal operating chemical relationship conditioned on
    shift steam load (steam_load_pct) and regional ambient air temperature
    (ambient_temp_c). An off-regime shift share greater than or equal to 10.0%
    breaches Gate 3.

3. 2027 MANDATORY CONTINUOUS CONTAINMENT ORDER (MCCO) CERTIFICATION

Under Article 42 of the VIESR Corridor Enforcement Framework, a facility enters
the certified 2027 Mandatory Continuous Containment Order (MCCO) roster if and
only if it breaches one or more of the three statutory gates above (logical OR
across Gate 1, Gate 2, and Gate 3). All statutory thresholds are evaluated
inclusive of equality (>=) on unrounded facility compliance metrics. Quality-
assurance status codes, station coordinates, parcel boundaries, and datum
conventions (Belgian Lambert-72 horizontal km; m TAW vertical datum) are
governed by viesr_facility_permit_register.html.

Signed,
Bram Vermeulen
Chief Environmental Compliance Auditor, VIESR
"""
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def _write_counsel_eml(target_dir):
    path = os.path.join(target_dir, "viesr_enforcement_counsel_thread_2026.eml")
    text = """From: Katrien Goossens <k.goossens@viesr-corridor.be>
To: Bram Vermeulen <b.vermeulen@viesr-corridor.be>, Lotte Peeters <l.peeters@viesr-corridor.be>, Koenraad Bogaert <k.bogaert@viesr-corridor.be>
Date: Mon, 04 Jan 2027 14:42:18 +0100
Subject: Re: Closed-2026 Corridor Archive Conventions and VLAREM-II Scoping
Message-ID: <20270104144218.viesr.kg04@viesr-corridor.be>
MIME-Version: 1.0
Content-Type: text/plain; charset=utf-8

Bram, Lotte, Koenraad,

Confirming the final telemetry and operational extract conventions for the
closed 2026 archive before you transmit the bundle to the panel:

1. Regional meteorology (flanders_met_10min_2026.csv) follows VMM standard
   fixed CET (UTC+1) timestamps all year without daylight-saving skips, so
   every 10-minute interval aligns cleanly across the four regional masts.
   Brief single-mast telemetry outages are marked TELEM_DROP with blank wind
   fields.
2. Continuous emissions records (facility_multiparameter_cems_2026.csv) carry
   UTC shift timestamps (shift_ts_utc) and per-shift steam_load_pct alongside
   the five stack analytes. Rows flagged CAL_SPAN or MAINT_TURNAROUND are
   calibration checks or scheduled outage periods and are excluded from the
   valid operating shift count. Daily status and mean operating load reconcile
   in facility_operations_daily_2026.tsv.

Best regards,
Katrien Goossens
Process Telemetry Inspector, VIESR

------------------------------------------------------------------------
From: Koenraad Bogaert <k.bogaert@viesr-corridor.be>
To: Bram Vermeulen <b.vermeulen@viesr-corridor.be>, Lotte Peeters <l.peeters@viesr-corridor.be>, Katrien Goossens <k.goossens@viesr-corridor.be>
Date: Sat, 02 Jan 2027 11:16:05 +0100
Subject: Re: Closed-2026 Corridor Archive Conventions and VLAREM-II Scoping

All,

One clarification on the 2026 yard elevation surveys and retention sump logs:
the geodetic RTK/LiDAR point clouds in facility_site_lidar_dem_2026.tsv
(elevations in m TAW) cover each entire industrial site footprint, including
non-chemical administrative courtyards, internal access roads, and parking
aprons (ADMIN_COURTYARD, ACCESS_ROAD, PARKING_APR). Site retention basins
recorded in facility_storm_sump_logs_2026.csv collect whole-parcel stormwater,
whereas Gate 2 statutory compliance is evaluated strictly over the regulated
active chemical-handling yard footprint (PROCESS_PAD, TANK_YARD, LOADING_BAY
inside the parcel coordinates listed in Table 3 of the permit register and the
culvert register). Sump inflow rows flagged AUDIT_HOLD reflect pump-meter
verification checks and are excluded from storm comparisons.

Koenraad Bogaert
Hydrometry and Geomatics Lead, VIESR

------------------------------------------------------------------------
From: Lotte Peeters <l.peeters@viesr-corridor.be>
To: Bram Vermeulen <b.vermeulen@viesr-corridor.be>, Koenraad Bogaert <k.bogaert@viesr-corridor.be>, Katrien Goossens <k.goossens@viesr-corridor.be>
Date: Tue, 29 Dec 2026 16:08:44 +0100
Subject: Re: Closed-2026 Corridor Archive Conventions and VLAREM-II Scoping

Bram,

Legal confirmation on two recurring VLAREM-II perimeter enforcement questions:

- Multi-station arrivals: When a drifting vapor plume triggers two public VMM
  ambient stations in sequence, the VMM dispatch log assigns both arrivals the
  same corridor_episode_id in ambient_perimeter_exceedances_2026.csv. Under
  VLAREM-II statutory counting practice, each unique corridor_episode_id counts
  once toward a facility's annual Cap1 ceiling, anchored on the peak-
  concentration station arrival whenever two stations record the same episode.
  Rows marked CAL_SPAN are routine analyzer span tests and do not count as
  exceedances.
- Turnaround shutdowns: While a facility is logged in scheduled
  MAINT_TURNAROUND in facility_operations_daily_2026.tsv, process trains are
  depressurized and offline, generating zero regulated acute vapor releases
  and zero operating CEMS shifts.

Regards,
Lotte Peeters
Enforcement Counsel, VIESR

------------------------------------------------------------------------
From: Bram Vermeulen <b.vermeulen@viesr-corridor.be>
To: Lotte Peeters <l.peeters@viesr-corridor.be>, Koenraad Bogaert <k.bogaert@viesr-corridor.be>, Katrien Goossens <k.goossens@viesr-corridor.be>
Date: Mon, 28 Dec 2026 09:24:11 +0100
Subject: Closed-2026 Corridor Archive Conventions and VLAREM-II Scoping

Team,

As the 2026 monitoring year closes on 31 December at 23:59:59 CET, please reply
in this thread with any legal, geomatics, or telemetry clarifications that the
panel will need alongside the year-end Q4 permit register and January compliance
memo for the 2027 Mandatory Continuous Containment Order certification.

Bram Vermeulen
Chief Environmental Compliance Auditor, VIESR
"""
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def _write_permit_register_html(target_dir, world):
    path = os.path.join(target_dir, "viesr_facility_permit_register.html")
    permit_refs = {
        "FAC-01": "VLAREM-ANT-2021-0118",
        "FAC-02": "VLAREM-ANT-2022-0204",
        "FAC-03": "VLAREM-ANT-2020-0087",
        "FAC-04": "VLAREM-ANT-2023-0312",
        "FAC-05": "VLAREM-OVL-2021-0419",
        "FAC-06": "VLAREM-OVL-2022-0506",
        "FAC-07": "VLAREM-OVL-2020-0611",
        "FAC-08": "VLAREM-OVL-2023-0702",
        "FAC-09": "VLAREM-OVL-2021-0815",
        "FAC-10": "VLAREM-OVL-2022-0903",
        "FAC-11": "VLAREM-ANT-2021-1022",
        "FAC-12": "VLAREM-ANT-2023-1109",
        "FAC-13": "VLAREM-ANT-2022-1214",
        "FAC-14": "VLAREM-OVL-2020-1305",
    }

    permit_classes = {
        "FAC-01": "VLAREM_CLASS_1A", "FAC-02": "VLAREM_CLASS_1B", "FAC-03": "VLAREM_CLASS_1A",
        "FAC-04": "VLAREM_CLASS_1A", "FAC-05": "VLAREM_CLASS_1B", "FAC-06": "VLAREM_CLASS_1B",
        "FAC-07": "VLAREM_CLASS_1B", "FAC-08": "VLAREM_CLASS_1A", "FAC-09": "VLAREM_CLASS_1A",
        "FAC-10": "VLAREM_CLASS_1B", "FAC-11": "VLAREM_CLASS_1A", "FAC-12": "VLAREM_CLASS_1B",
        "FAC-13": "VLAREM_CLASS_1A", "FAC-14": "VLAREM_CLASS_1B",
    }

    t1_rows = []
    for f in core.FACILITIES:
        fid, name, cluster, x_km, y_km, cap1, cap2, cap3 = f[0], f[1], f[2], f[3], f[4], f[5], f[6], f[7]
        pcls = permit_classes[fid]
        t1_rows.append(
            f"<tr><td>{fid}</td><td>{name}</td><td>{cluster}</td>"
            f"<td class='num'>{x_km:.3f}</td><td class='num'>{y_km:.3f}</td>"
            f"<td>{pcls}</td><td class='num'>{int(cap1)}</td>"
            f"<td class='num'>{cap2:.1f}%</td><td class='num'>{cap3:.1f}%</td>"
            f"<td>{permit_refs[fid]}</td></tr>"
        )

    t2_st_rows = []
    for (sid, sx, sy), (_, sname, sector) in zip(core.STATIONS, STATION_META):
        t2_st_rows.append(
            f"<tr><td>{sid}</td><td>{sname}</td><td>VMM_PERIMETER</td><td>{sector}</td>"
            f"<td class='num'>{sx:.3f}</td><td class='num'>{sy:.3f}</td></tr>"
        )
    for mid, mname, mx, my in core.MET_MASTS:
        sec = "ANTWERP_WEST" if mx < 12.0 else "GENT_NORTH"
        t2_st_rows.append(
            f"<tr><td>{mid}</td><td>{mname}</td><td>REGIONAL_MET_MAST</td><td>{sec}</td>"
            f"<td class='num'>{mx:.3f}</td><td class='num'>{my:.3f}</td></tr>"
        )

    t3_rows = []
    for f in core.FACILITIES:
        fid = f[0]
        yd = world["yards"][fid]
        lx, ly = yd["Lx"], yd["Ly"]
        u0, u1 = yd["chem_box_u"]
        v0, v1 = yd["chem_box_v"]
        c_run = yd["c_runoff"]
        t3_rows.append(
            f"<tr><td>{fid}</td>"
            f"<td class='num'>{lx:.2f}</td><td class='num'>{ly:.2f}</td>"
            f"<td class='num'>{u0 * lx:.2f}</td><td class='num'>{u1 * lx:.2f}</td>"
            f"<td class='num'>{v0 * ly:.2f}</td><td class='num'>{v1 * ly:.2f}</td>"
            f"<td>{_paving_class(c_run)}</td><td class='num'>{c_run:.2f}</td><td>m TAW</td></tr>"
        )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>VIESR Corridor Facility and Asset Register (VIESR-REG-2026-Q4)</title>
<style>
  body {{ font-family: "Segoe UI", Arial, sans-serif; color: #1b2430; margin: 28px 36px; background: #fafbfc; }}
  h1 {{ font-size: 20px; border-bottom: 2px solid #1e3a5f; padding-bottom: 6px; color: #1e3a5f; }}
  h2 {{ font-size: 15px; margin-top: 24px; color: #24476e; }}
  .meta {{ font-size: 12px; color: #4a5a6a; margin-bottom: 18px; }}
  table {{ border-collapse: collapse; width: 100%; font-size: 12px; background: #fff; margin-top: 8px; }}
  th, td {{ border: 1px solid #d0d8e2; padding: 5px 8px; text-align: left; }}
  th {{ background: #e8eef5; color: #1b2430; font-weight: 600; }}
  td.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  tr:nth-child(even) {{ background: #f6f8fb; }}
</style>
</head>
<body>
<h1>Vlaamse Industriele Emissie- en Saneringsraad (VIESR) - Facility &amp; Asset Register</h1>
<div class="meta">
  Register Ref: VIESR-REG-2026-Q4 | Effective Archive Close: 2026-12-31 23:59:59 CET | Issued: 2026-12-31 |
  Horizontal CRS: Belgian Lambert-72 Local Corridor Offset (km) | Vertical Datum: m TAW (Tweede Algemene Waterpassing)
</div>

<h2>Table 1. Permitted Industrial Facilities and 2026 Statutory Compliance Ceilings</h2>
<table>
  <thead>
    <tr>
      <th>facility_id</th><th>facility_name</th><th>cluster</th>
      <th>lambert72_x_km</th><th>lambert72_y_km</th><th>permit_class</th>
      <th>cap1_events_yr</th><th>cap2_uncontained_pct</th><th>cap3_off_regime_pct</th><th>permit_ref</th>
    </tr>
  </thead>
  <tbody>
    {"".join(t1_rows)}
  </tbody>
</table>

<h2>Table 2. Public VMM Ambient Perimeter Monitoring Stations and Regional Meteorological Masts</h2>
<table>
  <thead>
    <tr>
      <th>station_or_mast_id</th><th>site_name</th><th>asset_role</th><th>corridor_sector</th>
      <th>lambert72_x_km</th><th>lambert72_y_km</th>
    </tr>
  </thead>
  <tbody>
    {"".join(t2_st_rows)}
  </tbody>
</table>

<h2>Table 3. Industrial Parcel Dimensions, Active Chemical-Handling Yard Polygons, and Runoff Coefficients</h2>
<table>
  <thead>
    <tr>
      <th>facility_id</th><th>parcel_lx_m</th><th>parcel_ly_m</th>
      <th>chem_x_min_m</th><th>chem_x_max_m</th><th>chem_y_min_m</th><th>chem_y_max_m</th>
      <th>paving_surface_class</th><th>runoff_coeff_c</th><th>vertical_datum</th>
    </tr>
  </thead>
  <tbody>
    {"".join(t3_rows)}
  </tbody>
</table>

<h2>Table 4. Archive QA Flags and Yard Zone Classifications</h2>
<table>
  <thead>
    <tr><th>code</th><th>category</th><th>operational_definition</th></tr>
  </thead>
  <tbody>
    <tr><td>VALID</td><td>qa_flag</td><td>Verified operational telemetry or compliance observation included in closed-2026 evaluation.</td></tr>
    <tr><td>MAINT_TURNAROUND</td><td>qa_flag / status_code</td><td>Scheduled facility maintenance outage; process units offline and excluded from valid operating shift counts and acute emissions.</td></tr>
    <tr><td>CAL_SPAN</td><td>qa_flag</td><td>Routine analyzer zero/span calibration test excluded from compliance counts and operating shift denominators.</td></tr>
    <tr><td>TELEM_DROP</td><td>qa_flag</td><td>Single-mast meteorological telemetry dropout; wind speed and direction fields left blank.</td></tr>
    <tr><td>AUDIT_HOLD</td><td>qa_flag</td><td>Retention-sump pump meter check flagged out of storm inflow verification.</td></tr>
    <tr><td>PROCESS_PAD</td><td>zone_class (Active Chemical)</td><td>Regulated active chemical process area inside Gate 2 containment boundary.</td></tr>
    <tr><td>TANK_YARD</td><td>zone_class (Active Chemical)</td><td>Regulated active bulk chemical storage yard inside Gate 2 containment boundary.</td></tr>
    <tr><td>LOADING_BAY</td><td>zone_class (Active Chemical)</td><td>Regulated active tanker/rail chemical transfer bay inside Gate 2 containment boundary.</td></tr>
    <tr><td>ADMIN_COURTYARD</td><td>zone_class (Non-Chemical)</td><td>Administrative or warehouse paved courtyard excluded from Gate 2 active chemical footprint.</td></tr>
    <tr><td>ACCESS_ROAD</td><td>zone_class (Non-Chemical)</td><td>Internal paved heavy-vehicle lane excluded from Gate 2 active chemical footprint.</td></tr>
    <tr><td>PARKING_APR</td><td>zone_class (Non-Chemical)</td><td>Perimeter staff parking apron excluded from Gate 2 active chemical footprint.</td></tr>
  </tbody>
</table>
</body>
</html>
"""
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(html)


def _write_met_10min_csv(target_dir, world, rng):
    path = os.path.join(target_dir, "flanders_met_10min_2026.csv")
    u_obs = world["u_masts"]
    v_obs = world["v_masts"]
    temp_10m = world["temp_10min"]
    daily_rain = world["daily_rain_mm"]
    n_slots = u_obs.shape[0]
    n_days = 365
    slots_per_day = 144

    # Distribute daily rainfall organically across 10-min intervals of rainy days so that
    # the 4-mast daily sum matches daily_rain_mm identically!
    rain_10m = np.zeros((n_slots, 4), dtype=float)
    mast_rain_mult = np.array([1.02, 0.98, 1.01, 0.99], dtype=float)  # mean = 1.000
    mast_temp_off = np.array([0.14, -0.11, -0.09, 0.06], dtype=float)  # mean = 0.000
    # Add realistic independent per-mast temperature microclimate variation whose
    # 4-mast mean is identically 0.000 at every 10-min slot (preserves exact regional mean!).
    t_raw = rng.normal(0.0, 0.14, size=(n_slots, 4))
    t_ar = np.zeros_like(t_raw)
    for s in range(1, n_slots):
        t_ar[s] = 0.88 * t_ar[s - 1] + t_raw[s]
    t_ar -= t_ar.mean(axis=1, keepdims=True)
    for d in range(n_days):
        tot = float(daily_rain[d])
        if tot <= 0.0:
            continue
        # Rain event spans 3 to 12 hours (18 to 72 slots) with gamma-peaked profile
        dur = int(rng.integers(18, 66))
        start_in_day = int(rng.integers(6, slots_per_day - dur - 2))
        w = rng.gamma(1.6, 1.0, size=dur)
        w = w / np.sum(w) * tot
        for k in range(dur):
            sl = d * slots_per_day + start_in_day + k
            rain_10m[sl, :] = w[k] * mast_rain_mult

    # Precompute ISO timestamps for all 52,560 slots
    ts_list = [_slot_to_cet_iso(s) for s in range(n_slots)]
    mast_ids = [m[0] for m in core.MET_MASTS]
    notes_pool = [
        "sonic anemometer heater active",
        "routine mast checklist completed",
        "tipping-bucket rain gauge cleared",
        "estuarine fog sensor check",
        "link latency recovered",
    ]

    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "mast_id", "ts_cet", "wind_speed_m_s", "wind_dir_from_deg",
            "ambient_temp_c", "rain_mm_10m", "qa_flag", "station_remark",
        ])
        for m in range(4):
            mid = mast_ids[m]
            t_off = float(mast_temp_off[m])
            t_var = t_ar[:, m]
            u_col = u_obs[:, m]
            v_col = v_obs[:, m]
            r_col = rain_10m[:, m]
            # ~0.3% occasional organic field remarks on valid rows
            note_mask = rng.random(n_slots) < 0.0025
            note_idx = rng.integers(0, len(notes_pool), size=n_slots)
            for s in range(n_slots):
                tc = temp_10m[s] + t_off + t_var[s]
                rm = r_col[s]
                u_val = u_col[s]
                v_val = v_col[s]
                if not (math.isfinite(u_val) and math.isfinite(v_val)):
                    w.writerow([
                        mid, ts_list[s], "", "", f"{tc:.3f}", f"{rm:.4f}",
                        "TELEM_DROP", "wind channel packet loss",
                    ])
                else:
                    spd, wdir = _uv_to_speed_dir_from(u_val, v_val)
                    rem = notes_pool[note_idx[s]] if note_mask[s] else ""
                    w.writerow([
                        mid, ts_list[s], f"{spd:.5f}", f"{wdir:.3f}",
                        f"{tc:.3f}", f"{rm:.4f}", "VALID", rem,
                    ])


def _write_perimeter_exceedances_csv(target_dir, world, rng):
    path = os.path.join(target_dir, "ambient_perimeter_exceedances_2026.csv")
    # Build canonical corridor_episode_id & single consistent pollutant_code per episode
    ep_map = {}
    ep_poll = {}
    ep_counter = 1
    rows = []
    evs_sorted = sorted(world["events"], key=lambda e: (e["arrival_slot"], e["station_idx"]))
    field_notes = [
        "VMM automatic 10-min peak threshold alarm",
        "corridor perimeter alert confirmed on dual channel",
        "mobile officer notified of ambient spike",
        "automated canister grab triggered",
        "",
    ]

    for ev in evs_sorted:
        pg = ev["pair_group"]
        ep_key = pg if pg is not None else ev["event_id"]
        if ep_key not in ep_map:
            ep_map[ep_key] = f"EP-2026-{ep_counter:04d}"
            ep_poll[ep_key] = "H2S" if rng.random() < 0.62 else "VOC"
            ep_counter += 1
        ep_id = ep_map[ep_key]
        poll = ep_poll[ep_key]
        dur = int(ev["duration_min"])
        if ev["pair_role"] == "secondary":
            dur = max(15, dur - int(rng.choice([5, 10])))
        note = field_notes[int(rng.integers(0, len(field_notes)))] if rng.random() < 0.24 else ""
        rows.append({
            "slot": ev["arrival_slot"],
            "station_id": ev["station_id"],
            "arrival_ts_cet": _slot_to_cet_iso(ev["arrival_slot"]),
            "corridor_episode_id": ep_id,
            "pollutant_code": poll,
            "peak_conc_ug_m3": f"{ev['peak_conc_ug_m3']:.1f}",
            "duration_min": dur,
            "qa_flag": "VALID",
            "field_note": note,
        })

    # Add 16 routine CAL_SPAN calibration tests distributed across stations/months
    cal_slots = np.sort(rng.integers(144 * 5, 144 * 358, size=16))
    for k, sl in enumerate(cal_slots):
        st_id = core.STATIONS[int(rng.integers(0, len(core.STATIONS)))][0]
        rows.append({
            "slot": int(sl),
            "station_id": st_id,
            "arrival_ts_cet": _slot_to_cet_iso(int(sl)),
            "corridor_episode_id": f"CAL-2026-{k + 1:03d}",
            "pollutant_code": "H2S" if rng.random() < 0.55 else "VOC",
            "peak_conc_ug_m3": f"{rng.uniform(45.0, 95.0):.1f}",
            "duration_min": int(rng.choice([15, 20, 25, 30])),
            "qa_flag": "CAL_SPAN",
            "field_note": "scheduled bottle span verification",
        })

    # Sort chronologically first, then assign monotonically interleaved alarm IDs
    rows.sort(key=lambda r: (r["slot"], r["station_id"], r["corridor_episode_id"]))
    id_cursor = 10412
    for r in rows:
        id_cursor += int(rng.integers(3, 19))
        r["event_id"] = f"VMM-AL-{id_cursor}"

    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "event_id", "station_id", "arrival_ts_cet", "corridor_episode_id",
            "pollutant_code", "peak_conc_ug_m3", "duration_min", "qa_flag", "field_note",
        ])
        for r in rows:
            w.writerow([
                r["event_id"], r["station_id"], r["arrival_ts_cet"], r["corridor_episode_id"],
                r["pollutant_code"], r["peak_conc_ug_m3"], r["duration_min"], r["qa_flag"], r["field_note"],
            ])
    return len(rows)


def _write_lidar_and_culverts(target_dir, world, rng):
    lidar_path = os.path.join(target_dir, "facility_site_lidar_dem_2026.tsv")
    culv_path = os.path.join(target_dir, "site_stormwater_culverts_2026.ndjson")

    workdays = _workdays_2026(dt.date(2026, 2, 16), dt.date(2026, 10, 15))
    # Give each facility 2-3 realistic field survey campaign workdays
    survey_dates_by_fac = {}
    for fi, fac in enumerate(core.FACILITIES):
        fid = fac[0]
        base_idx = int(rng.integers(0, len(workdays) - 6))
        survey_dates_by_fac[fid] = [workdays[base_idx + k].isoformat() for k in range(3)]

    rtk_notes_chem = [
        "RTK fixed ambiguity <= 8 mm",
        "concrete joint seam point",
        "curb edge pick",
        "drain apron survey shot",
        "",
    ]
    rtk_notes_nonchem = [
        "RTK fixed ambiguity <= 8 mm",
        "paved courtyard shot",
        "surface grade check",
        "",
    ]
    pt_cursor = 400100
    n_lidar = 0
    with open(lidar_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow([
            "facility_id", "survey_pt_id", "x_m", "y_m", "elev_m_taw",
            "zone_class", "survey_date", "rtk_remark",
        ])
        for fac in core.FACILITIES:
            fid = fac[0]
            yd = world["yards"][fid]
            lx, ly = yd["Lx"], yd["Ly"]
            u0, u1 = yd["chem_box_u"]
            v0, v1 = yd["chem_box_v"]
            xs, ys, zs = yd["x_pts"], yd["y_pts"], yd["z_pts"]
            sdates = survey_dates_by_fac[fid]
            # Shuffle point order so drain picks and infill shots are interleaved organically
            perm = rng.permutation(len(xs))
            fac_rows = []
            for idx_p in perm:
                x_v, y_v, z_v = float(xs[idx_p]), float(ys[idx_p]), float(zs[idx_p])
                u_v, v_v = x_v / lx, y_v / ly
                in_chem = (u0 <= u_v <= u1) and (v0 <= v_v <= v1)
                if in_chem:
                    rel_u = (u_v - u0) / max(u1 - u0, 1e-6)
                    if rel_u < 0.36:
                        zcls = "PROCESS_PAD"
                    elif rel_u < 0.72:
                        zcls = "TANK_YARD"
                    else:
                        zcls = "LOADING_BAY"
                    notes_src = rtk_notes_chem
                else:
                    if v_v < v0:
                        zcls = "ACCESS_ROAD"
                        notes_src = rtk_notes_chem
                    elif u_v < u0:
                        zcls = "ADMIN_COURTYARD"
                        notes_src = rtk_notes_nonchem
                    else:
                        zcls = "PARKING_APR"
                        notes_src = rtk_notes_nonchem
                strip_idx = int(np.clip(math.floor(3.0 * u_v + float(rng.normal(0.0, 0.16))), 0, len(sdates) - 1))
                sdate = sdates[strip_idx]
                rem = notes_src[int(rng.integers(0, len(notes_src)))] if rng.random() < 0.14 else ""
                fac_rows.append((sdate, x_v, y_v, z_v, zcls, rem))
            fac_rows.sort(key=lambda r: (r[0], rng.random()))
            for sdate, x_v, y_v, z_v, zcls, rem in fac_rows:
                pt_cursor += int(rng.integers(2, 11))
                w.writerow([
                    fid, f"RTK-{fid[-2:]}-{pt_cursor}", f"{x_v:.4f}", f"{y_v:.4f}",
                    f"{z_v:.5f}", zcls, sdate, rem,
                ])
                n_lidar += 1

    insp_workdays = _workdays_2026(dt.date(2026, 3, 2), dt.date(2026, 11, 20))
    culv_lines = []
    for fi, fac in enumerate(core.FACILITIES):
        fid = fac[0]
        yd = world["yards"][fid]
        lx, ly = yd["Lx"], yd["Ly"]
        u0, u1 = yd["chem_box_u"]
        v0, v1 = yd["chem_box_v"]
        rx, ry = yd["ret_xy"]
        cx, cy = yd["can_xy"]
        z_min = float(np.min(yd["z_pts"]))
        insp1 = insp_workdays[int(rng.integers(0, len(insp_workdays)))].isoformat()
        insp2 = insp_workdays[int(rng.integers(0, len(insp_workdays)))].isoformat()
        chem_box_m = {
            "x_min_m": round(u0 * lx, 4),
            "x_max_m": round(u1 * lx, 4),
            "y_min_m": round(v0 * ly, 4),
            "y_max_m": round(v1 * ly, 4),
        }
        culv_lines.append(json.dumps({
            "asset_id": f"DRN-{fid[-2:]}-RET01",
            "facility_id": fid,
            "drain_type": "RETENTION_INLET",
            "x_m": round(float(rx), 4),
            "y_m": round(float(ry), 4),
            "invert_elev_m_taw": round(z_min - float(rng.uniform(0.65, 1.15)), 3),
            "pipe_diam_mm": int(rng.choice([450, 500, 600])),
            "parcel_lx_m": round(float(lx), 4),
            "parcel_ly_m": round(float(ly), 4),
            "chem_zone_m": chem_box_m,
            "runoff_coeff_c": round(float(yd["c_runoff"]), 2),
            "last_inspected_date": insp1,
        }))
        culv_lines.append(json.dumps({
            "asset_id": f"DRN-{fid[-2:]}-CAN01",
            "facility_id": fid,
            "drain_type": "CANAL_CULVERT",
            "x_m": round(float(cx), 4),
            "y_m": round(float(cy), 4),
            "invert_elev_m_taw": round(z_min - float(rng.uniform(0.70, 1.25)), 3),
            "pipe_diam_mm": int(rng.choice([500, 600, 700])),
            "parcel_lx_m": round(float(lx), 4),
            "parcel_ly_m": round(float(ly), 4),
            "chem_zone_m": chem_box_m,
            "runoff_coeff_c": round(float(yd["c_runoff"]), 2),
            "last_inspected_date": insp2,
        }))

    with open(culv_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(culv_lines) + "\n")
    return n_lidar


def _write_storm_sump_logs_csv(target_dir, world, rng):
    path = os.path.join(target_dir, "facility_storm_sump_logs_2026.csv")
    rows = []
    notes = ["retention lift pump normal", "basin level gauge verified", "screen rack cleared post-storm", ""]
    base_date = dt.date(2026, 1, 1)

    for fac in core.FACILITIES:
        fid = fac[0]
        yd = world["yards"][fid]
        for sd, vol in zip(yd["storm_days"], yd["sump_vols_m3"]):
            sdate = (base_date + dt.timedelta(days=int(sd))).isoformat()
            pump_hr = round(float(vol) / float(rng.uniform(145.0, 185.0)), 2)
            rem = notes[int(rng.integers(0, len(notes)))] if rng.random() < 0.20 else ""
            rows.append([sdate, fid, f"{float(vol):.2f}", f"{pump_hr:.2f}", "VALID", rem])

    # Add 12 AUDIT_HOLD meter-check rows on non-storm drizzle days with realistic varied pump_hours
    non_storm = [d for d in range(10, 355) if d not in set(int(x) for x in world["storm_days"])]
    hold_days = rng.choice(non_storm, size=12, replace=False)
    for k, hd in enumerate(hold_days):
        fid = core.FAC_IDS[k % len(core.FAC_IDS)]
        sdate = (base_date + dt.timedelta(days=int(hd))).isoformat()
        vol_h = float(rng.uniform(80.0, 260.0))
        phr_h = round(vol_h / float(rng.uniform(105.0, 165.0)), 2)
        rows.append([sdate, fid, f"{vol_h:.2f}", f"{phr_h:.2f}", "AUDIT_HOLD", "flowmeter calibration purge"])

    # Sort chronologically first, then assign monotonically interleaved sump log IDs
    rows.sort(key=lambda r: (r[0], r[1], r[4]))
    log_cursor = 72005
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["sump_log_id", "facility_id", "storm_date", "captured_inflow_m3", "pump_hours", "qa_flag", "basin_remark"])
        for sdate, fid, vol, phr, qaf, rem in rows:
            log_cursor += int(rng.integers(3, 17))
            w.writerow([f"SMP-{log_cursor}", fid, sdate, vol, phr, qaf, rem])
    return len(rows)


def _write_cems_and_daily_ops(target_dir, world, rng):
    cems_path = os.path.join(target_dir, "facility_multiparameter_cems_2026.csv")
    ops_path = os.path.join(target_dir, "facility_operations_daily_2026.tsv")

    shift_codes = ["S1_DAY", "S2_EVE", "S3_NIGHT"]
    # Shift start UTC hours (CET 06:00 -> 05:00Z, 14:00 -> 13:00Z, 22:00 -> 21:00Z)
    shift_utc_hr = [5, 13, 21]
    base_dt = dt.datetime(2026, 1, 1, 0, 0, 0)
    op_notes = [
        "scrubber circulation nominal",
        "shift handover verified",
        "boiler trim tuned",
        "analyzer auto-zero passed",
        "",
    ]

    cems_rows = []
    # Track exact daily shift counts and mean steam load for cross-table conservation
    daily_loads = {(fid, d): [] for fid in core.FAC_IDS for d in range(365)}

    for fi, fac in enumerate(core.FACILITIES):
        fid = fac[0]
        cd = world["cems"][fid]
        days = cd["shift_days"]
        sh_in_day = cd["shift_idx_in_day"]
        load_pct = cd["load_pct"]
        Y = cd["Y"]
        for i in range(len(days)):
            d = int(days[i])
            si = int(sh_in_day[i])
            ts = (base_dt + dt.timedelta(days=d, hours=shift_utc_hr[si])).strftime("%Y-%m-%dT%H:%M:%SZ")
            lp = float(load_pct[i])
            daily_loads[(fid, d)].append(lp)
            rem = op_notes[int(rng.integers(0, len(op_notes)))] if rng.random() < 0.08 else ""
            cems_rows.append((
                ts, fid, shift_codes[si],
                f"{lp:.4f}",
                f"{Y[i, 0]:.4f}", f"{Y[i, 1]:.4f}", f"{Y[i, 2]:.4f}",
                f"{Y[i, 3]:.4f}", f"{Y[i, 4]:.4f}",
                "VALID", rem,
            ))

        # Add ~6-7 routine CAL_SPAN calibration rows per facility (~92 total)
        cal_days = rng.choice(np.where(world["active_day"][fi])[0], size=int(rng.integers(6, 8)), replace=False)
        for cd_i in cal_days:
            ts = (base_dt + dt.timedelta(days=int(cd_i), hours=9, minutes=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
            cems_rows.append((
                ts, fid, "S1_DAY",
                f"{rng.uniform(55.0, 82.0):.4f}",
                f"{rng.uniform(95.0, 110.0):.4f}", f"{rng.uniform(190.0, 215.0):.4f}",
                f"{rng.uniform(48.0, 56.0):.4f}", f"{rng.uniform(9.5, 11.5):.4f}",
                f"{rng.uniform(14.0, 17.0):.4f}",
                "CAL_SPAN", "automated zero-span cylinder check",
            ))

        # Add 4 MAINT_TURNAROUND offline monitor rows per facility (56 total) with realistic zero-floor noise
        t_days = np.where(~world["active_day"][fi])[0]
        pick_t = t_days[::max(1, len(t_days) // 4)][:4]
        for td_i in pick_t:
            ts = (base_dt + dt.timedelta(days=int(td_i), hours=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
            cems_rows.append((
                ts, fid, "S1_DAY",
                "0.0000",
                f"{rng.uniform(0.35, 1.35):.4f}", f"{rng.uniform(0.70, 2.20):.4f}",
                f"{rng.uniform(0.25, 1.05):.4f}", f"{rng.uniform(0.06, 0.34):.4f}",
                f"{rng.uniform(0.10, 0.45):.4f}",
                "MAINT_TURNAROUND", "scheduled unit turnaround offline",
            ))

    # Sort chronologically first, then assign monotonically interleaved shift_record_id values
    cems_rows.sort(key=lambda r: (r[0], r[1], r[2], r[9]))
    rec_cursor = 300100
    with open(cems_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "shift_record_id", "facility_id", "shift_ts_utc", "shift_code",
            "steam_load_pct", "so2_mg_nm3", "nox_mg_nm3", "co_mg_nm3",
            "hcl_mg_nm3", "toc_mg_nm3", "qa_flag", "operator_note",
        ])
        for ts, fid, sc, lp, s0, s1, s2, s3, s4, qaf, rem in cems_rows:
            rec_cursor += int(rng.integers(2, 13))
            w.writerow([f"CEMS-{rec_cursor}", fid, ts, sc, lp, s0, s1, s2, s3, s4, qaf, rem])

    base_d = dt.date(2026, 1, 1)
    with open(ops_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow([
            "facility_id", "op_date", "status_code", "operating_shifts",
            "daily_mean_steam_load_pct", "active_trains", "ops_note",
        ])
        for fi, fac in enumerate(core.FACILITIES):
            fid = fac[0]
            base_trains = 3 if fac[10] >= 2.25 else 2
            for d in range(365):
                ds = (base_d + dt.timedelta(days=d)).isoformat()
                if world["active_day"][fi, d]:
                    lds = daily_loads[(fid, d)]
                    n_sh_d = len(lds)
                    mean_lp = float(np.mean(lds)) if lds else 0.0
                    trains = base_trains if mean_lp >= 62.0 else max(1, base_trains - 1)
                    note = "winter campaign full load" if (fid == "FAC-13" and mean_lp > 84.0 and rng.random() < 0.12) else (
                        "routine shift log" if rng.random() < 0.03 else ""
                    )
                    w.writerow([fid, ds, "ACTIVE", n_sh_d, f"{mean_lp:.4f}", trains, note])
                else:
                    w.writerow([fid, ds, "MAINT_TURNAROUND", 0, "0.0000", 0, "annual turnaround depressurized"])
    return len(cems_rows)


def _write_distractor_dredging_xlsx(target_dir, rng):
    path = os.path.join(target_dir, "scheldt_berth_dredging_permits_2026.xlsx")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Berth_Dredging_Permits"

    hdr_fill = PatternFill("solid", fgColor="1E3A5F")
    hdr_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    headers = [
        "permit_no", "berth_zone", "contractor", "issue_date", "expiry_date",
        "authorized_m3", "dredged_actual_m3", "disposal_site", "waterway_status",
    ]
    ws.append(headers)
    for col_idx in range(1, len(headers) + 1):
        c = ws.cell(1, col_idx)
        c.fill = hdr_fill
        c.font = hdr_font
        c.alignment = Alignment(horizontal="center")

    berths = [
        "Deurganckdok West", "Kallo Lock Approach", "Delwaidedok North",
        "Kluizendok Ghent", "Rodenhuizedok Quay", "Mercatordok Basin",
        "Bevrijdingsdok Pier", "Churchilldok East", "Hansadok Berth 4",
    ]
    contractors = ["DEME Dredging NV", "Jan De Nul Group", "Herbosch-Kiere NV", "Baggerwerken Schelde"]
    disposals = ["North Sea Zeebrugge East", "Scheldt Plaat van Boomke", "Offshore S1 Dump"]
    workdays = _workdays_2026(dt.date(2026, 1, 12), dt.date(2026, 11, 18))

    p_no = 8801
    for i in range(42):
        p_no += int(rng.integers(3, 14))
        d_iss = workdays[int(rng.integers(0, len(workdays)))]
        d_exp = min(dt.date(2026, 12, 31), d_iss + dt.timedelta(days=int(rng.integers(25, 75))))
        auth = round(float(rng.lognormal(math.log(28000.0), 0.45)), 1)
        act = round(auth * float(rng.uniform(0.74, 0.99)), 1)
        ws.append([
            f"PAB-DRG-2026-{p_no}",
            berths[i % len(berths)],
            contractors[int(rng.integers(0, len(contractors)))],
            d_iss.isoformat(),
            d_exp.isoformat(),
            auth,
            act,
            disposals[int(rng.integers(0, len(disposals)))],
            "CLOSED" if d_exp < dt.date(2026, 12, 15) else "ACTIVE",
        ])

    for col in ("A", "B", "C", "D", "E", "F", "G", "H", "I"):
        ws.column_dimensions[col].width = 22

    ws2 = wb.create_sheet("Monthly_Rollup")
    ws2.append(["month_2026", "active_permits", "total_dredged_m3", "average_silt_density_kg_m3"])
    for m in range(1, 13):
        ws2.append([
            f"2026-{m:02d}",
            int(rng.integers(6, 14)),
            round(float(rng.uniform(72000.0, 148000.0)), 1),
            round(float(rng.uniform(1210.0, 1345.0)), 1),
        ])
    for col in ("A", "B", "C", "D"):
        ws2.column_dimensions[col].width = 24

    wb.save(path)
    postprocess.normalize_ooxml(
        path,
        creator="Port Infrastructure Desk",
        last_by="Port Infrastructure Desk",
        created="2027-01-02T11:14:22Z",
        modified="2027-01-03T15:09:41Z",
        title="Scheldt Berth Maintenance Dredging Permits 2026",
        excel=True,
        company="Port of Antwerp-Bruges Maritime Infrastructure",
    )


def _write_distractor_barge_txt(target_dir, rng):
    path = os.path.join(target_dir, "antwerp_lock_barge_transits_2026.txt")
    lines = [
        "DE VLAAMSE WATERWEG - SCHELDT & GHENT-TERNEUZEN LOCK TRAFFIC BULLETIN",
        "Publication Date: 2027-01-02",
        "Scope: Monthly Inland Barge Lockage Counts (Scheldt Corridor Waterways)",
        "--------------------------------------------------------------------------------",
        "Month     Kallo_Lock   Zandvliet_Lock   Terneuzen_West   Total_Cargoes_kt",
    ]
    for m in range(1, 13):
        kl = int(rng.integers(1120, 1490))
        zl = int(rng.integers(1840, 2310))
        tw = int(rng.integers(1410, 1790))
        kt = round(float(rng.uniform(3120.0, 4080.0)), 1)
        lines.append(f"2026-{m:02d}   {kl:10d}   {zl:14d}   {tw:14d}   {kt:16.1f}")
    lines.append("--------------------------------------------------------------------------------")
    lines.append("Compiled by Inland Navigation Statistics Desk, Antwerp.")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")


def _utc_dt(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)


def build_pack(target_dir=None, seed=core.PRIMARY_SEED):
    if target_dir is None:
        target_dir = os.path.join(TASK_DIR, "target")
    os.makedirs(target_dir, exist_ok=True)
    # Remove any stale files from prior runs
    for fn in os.listdir(target_dir):
        fp = os.path.join(target_dir, fn)
        if os.path.isfile(fp):
            os.remove(fp)

    world = core.simulate_antwerp_ghent_corridor(seed)
    rng = np.random.default_rng(seed + 7711)

    _write_compliance_memo(target_dir)
    _write_counsel_eml(target_dir)
    _write_permit_register_html(target_dir, world)
    _write_met_10min_csv(target_dir, world, rng)
    n_exc = _write_perimeter_exceedances_csv(target_dir, world, rng)
    n_lidar = _write_lidar_and_culverts(target_dir, world, rng)
    n_sump = _write_storm_sump_logs_csv(target_dir, world, rng)
    n_cems = _write_cems_and_daily_ops(target_dir, world, rng)
    _write_distractor_dredging_xlsx(target_dir, rng)
    _write_distractor_barge_txt(target_dir, rng)

    # Set distinct per-file mtimes strictly <= as_of (2027-01-05), authentic save order
    stamps = {
        "site_stormwater_culverts_2026.ndjson":      _utc_dt("2026-12-31T09:44:16Z"),
        "facility_site_lidar_dem_2026.tsv":          _utc_dt("2026-12-31T14:21:33Z"),
        "viesr_facility_permit_register.html":       _utc_dt("2026-12-31T16:15:11Z"),
        "facility_storm_sump_logs_2026.csv":         _utc_dt("2027-01-02T08:37:50Z"),
        "antwerp_lock_barge_transits_2026.txt":      _utc_dt("2027-01-02T10:12:08Z"),
        "facility_operations_daily_2026.tsv":        _utc_dt("2027-01-02T13:19:04Z"),
        "ambient_perimeter_exceedances_2026.csv":    _utc_dt("2027-01-02T17:05:42Z"),
        "facility_multiparameter_cems_2026.csv":     _utc_dt("2027-01-03T10:28:15Z"),
        "flanders_met_10min_2026.csv":               _utc_dt("2027-01-03T13:47:29Z"),
        "viesr_permit_compliance_memos_2026.txt":    _utc_dt("2027-01-04T09:18:36Z"),
        "viesr_enforcement_counsel_thread_2026.eml": _utc_dt("2027-01-04T14:42:18Z"),
    }
    postprocess.own_mtimes(target_dir, stamps)

    summary = {
        "files": sorted(os.listdir(target_dir)),
        "exceedance_rows": n_exc,
        "lidar_points": n_lidar,
        "sump_rows": n_sump,
        "cems_rows": n_cems,
        "met_rows": int(world["u_masts"].shape[0] * 4),
    }
    return world, summary


if __name__ == "__main__":
    _, summ = build_pack()
    print(json.dumps(summ, indent=2))
