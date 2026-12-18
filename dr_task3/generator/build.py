#!/usr/bin/env python3
"""dr_task3/generator/build.py -- Architecture 4 (v4) deterministic operational pack,
golden deliverables, figures.json, effort.json, metadata.json, and zip builder.

Imports the frozen operational universe and protocol constants from dr_task3/generator/core.py
and materializes:
  - 12 authentic Redrock Accredited Testing & Metrology Cooperative files under target/
    spanning 7 formats (.pdf, .docx, .csv, .tsv, .xml, .xlsx, .ndjson)
  - 2 golden deliverables under golden/:
      * redrock_fy2028_forecast.py   (standalone reproducible solver reading only target/)
      * redrock_fy2028_workload_plan.xlsx (executive workbook via postprocess.normalize_ooxml)
  - generator/figures.json, generator/effort.json, metadata.json
  - target.zip and golden.zip with distinct per-file Mountain Time stamps

Usage:
  python3 dr_task3/generator/build.py                # full build into dr_task3/
  python3 dr_task3/generator/build.py --out <dir>    # target pack only into <dir> (byte-identical check)
"""
import argparse
import csv
import datetime as dt
import difflib
import json
import math
import os
import random
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict, deque
from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt, RGBColor
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import KeepTogether, Paragraph, Spacer, Table

HERE = Path(__file__).resolve().parent
TASK_DIR = HERE.parent
REPO = TASK_DIR.parent

sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / ".claude" / "skills" / "reduce-house-fixes" / "scripts"))

import core  # noqa: E402
from writers import officepdf, postprocess  # noqa: E402

ORG = "Redrock Accredited Testing and Metrology Cooperative"
AS_OF = "2027-06-30"
SEED = 202804
SIM_SEED = SEED + 101  # 202905
Q3_BENCHMARK_LOAD_HRS = core.Q3_BENCHMARK_LOAD_HRS

HUB_META = {
    "DEN": ("Front Range Hub", "Denver", "CO", "80216"),
    "SLC": ("Wasatch Bench Hub", "Salt Lake City", "UT", "84119"),
    "ABQ": ("Sandia NDT Hub", "Albuquerque", "NM", "87109"),
    "BOI": ("Treasure Valley Hub", "Boise", "ID", "83705"),
}

# 18 authentic Mountain West counties spaced >= 110 miles between distinct pairs in most combinations,
# tagged by primary Redrock regional hub so clients align with regional service territories while
# sibling sites of the same org draw distinct counties with real Haversine separation >= 115 mi.
MW_COUNTIES = [
    ("Natrona County", "WY", "Casper", "82601", 42.8501, -106.3252, "DEN"),
    ("Albany County", "WY", "Laramie", "82070", 41.3114, -105.5911, "DEN"),
    ("Weld County", "CO", "Greeley", "80631", 40.4233, -104.7091, "DEN"),
    ("Pueblo County", "CO", "Pueblo", "81003", 38.2544, -104.6091, "DEN"),
    ("Mesa County", "CO", "Grand Jct", "81501", 39.0639, -108.5506, "DEN"),
    ("La Plata County", "CO", "Durango", "81301", 37.2753, -107.8801, "ABQ"),
    ("San Juan County", "NM", "Aztec", "87410", 36.8222, -107.9928, "ABQ"),
    ("Chaves County", "NM", "Roswell", "88201", 33.3943, -104.5230, "ABQ"),
    ("Curry County", "NM", "Clovis", "88101", 34.4048, -103.2052, "ABQ"),
    ("Dona Ana County", "NM", "Las Cruces", "88001", 32.3199, -106.7637, "ABQ"),
    ("Weber County", "UT", "Ogden", "84401", 41.2230, -111.9738, "SLC"),
    ("Utah County", "UT", "Provo", "84601", 40.2338, -111.6585, "SLC"),
    ("Washington County", "UT", "St George", "84770", 37.0965, -113.5684, "SLC"),
    ("Uintah County", "UT", "Vernal", "84078", 40.4555, -109.5287, "SLC"),
    ("Canyon County", "ID", "Nampa", "83651", 43.5407, -116.5635, "BOI"),
    ("Twin Falls County", "ID", "Twin Falls", "83301", 42.5558, -114.4701, "BOI"),
    ("Bannock County", "ID", "Pocatello", "83201", 42.8713, -112.4455, "BOI"),
    ("Gallatin County", "MT", "Bozeman", "59715", 45.6770, -111.0429, "BOI"),
    ("Missoula County", "MT", "Missoula", "59802", 46.8721, -113.9940, "BOI"),
]

STATE_AREA_CODES = {
    "CO": (303, 719, 970),
    "WY": (307,),
    "UT": (801, 435),
    "NM": (505, 575),
    "ID": (208,),
    "MT": (406,),
}

ADJS = [
    "Bighorn", "Wasatch", "Animas", "Owyhee", "San Juan", "Teton", "Uinta", "Cimarron",
    "Gunnison", "Bitterroot", "Pecos", "Sawtooth", "Escalante", "Absaroka", "Mogollon",
    "La Plata", "Bridger", "Cache", "Gallatin", "Raton", "Huerfano", "Taos", "Purgatoire",
    "Flathead", "Shoshone", "Kootenai", "Coconino", "Yampa", "Roaring Fork", "Bear River",
]
NOUNS = [
    "Basin", "Ridge", "Valley", "Mesa", "Canyon", "Range", "Plateau", "Pass",
    "Bench", "Creek", "Divide", "Peak", "Fork",
]
CORPS = [
    "Infrastructure Holdings LLC", "Structural Engineering Corp", "Testing Laboratories Inc",
    "Materials Consortium LLC", "Industrial Services Group", "Civil Constructors Corp",
    "Mechanical Systems Group", "Field Fabrication Corp", "Energy Fabrication LLC",
    "Heavy Constructors Group", "Geotechnical Works Corp", "Utility Operations Group",
]
ABBR = {
    "Infrastructure Holdings LLC": "Infra. Holdings LLC",
    "Structural Engineering Corp": "Structural Eng. Corp",
    "Testing Laboratories Inc": "Testing Labs Inc",
    "Materials Consortium LLC": "Materials Consrt LLC",
    "Industrial Services Group": "Industrial Svcs Grp",
    "Civil Constructors Corp": "Civil Constr. Corp",
    "Mechanical Systems Group": "Mechanical Sys. Grp",
    "Field Fabrication Corp": "Field Fab. Corp",
    "Energy Fabrication LLC": "Energy Fab. LLC",
    "Heavy Constructors Group": "Heavy Constr. Grp",
    "Geotechnical Works Corp": "Geotech. Works Corp",
    "Utility Operations Group": "Utility Ops. Grp",
}
STREETS = [
    "Commerce Pkwy", "Industrial Blvd", "Railroad Ave", "Quarry Rd", "Foundry Way",
    "Mesa View Dr", "Canyon Rim Rd", "Smelter Rd", "Timberline Ct", "Benchland Ave",
    "Foothill Loop", "Freight Depot Rd", "Ironworks Ln", "Mineral Springs Rd", "Stockyard Way",
]
CLERKS = [
    "D. Alvarez", "K. Sorensen", "M. Begay", "T. Lindstrom", "R. Chavez",
    "L. McAllister", "J. Halvorsen", "S. Montoya", "P. Kowalczyk", "C. Benally",
    "E. Lindholm", "N. Okafor",
]
SAFETY_SUPERVISORS = [
    "W. Gallagher", "R. Patel", "H. Lindqvist", "T. Morales",
    "A. Osei", "C. Takahashi", "D. Kowalski", "M. Navarro",
]
COURIERS = ["FIELD_COURIER", "MOBILE_VAN_DROP", "OVERNIGHT_FREIGHT", "DIRECT_CLIENT_INTAKE"]
SPEC_CODES = {
    "GEOTECH": ("ASTM-C39-CYL", "ASTM-D1557-COMP", "AASHTO-T99-AGG"),
    "STEEL_NDT": ("AWS-D1.5-WELD", "ASTM-E164-UT", "AISC-360-BOLT"),
    "PRESSURE": ("ASME-BPVC-VIII", "API-510-SHELL", "NBIC-PART3-HYDRO"),
    "METROLOGY": ("NIST-HB44-MASS", "ISO-17025-TORQ", "ANSI-Z540-THERM"),
}
INSP_NOTES = [
    "cal check verified prior to batch",
    "specimen conditioning complete",
    "witnessed by client QA rep",
    "re-zeroed load frame before run",
    "ambient temp 21.4 C within spec",
    "chain seal verified intact",
    "minor surface oxidation noted on coupon",
    "calibration sticker current",
]
FIELD_NOTES_WEEKDAY = [
    "gate code logged at drop",
    "cooler pack received 4 C",
    "custody seal verified",
    "signed by site superintendent",
    "duplicate label reconciled at intake",
    "sample weight checked on dock scale",
]
QA_QUEUE_NOTES_STD = [
    "standard routing",
    "fixture changeover logged",
    "calibration drift check passed",
    "sub-lot certificate consolidated",
]
QA_QUEUE_NOTES_EXP = [
    "priority safety hold cleared",
    "expedite dispatch approved by shift lead",
    "emergency client call-in logged",
    "rush accreditation release requested",
]
CERT_COURSES = [
    ("ASNT Level II UT Recertification", "NDT_ACCRED"),
    ("ACI Concrete Field Technician Grade I", "GEOTECH_CERT"),
    ("ASME Section VIII Pressure Vessel Review", "PRESSURE_CERT"),
    ("ISO/IEC 17025 Uncertainty Budget Workshop", "METROLOGY_CERT"),
    ("AASHTO R18 Quality Management Update", "LAB_QMS"),
]
SAFETY_MODULES = [
    "OSHA-1910-HAZCOM", "RADIATION-NDT-ANNUAL", "HIGH-PRESSURE-HYDRO-SAFETY",
    "FORKLIFT-RIGGING-COMPETENCY", "RESPIRATORY-SILICA-MONITORING", "LOCKOUT-TAGOUT-BENCH",
]


def _haversine_mi(lat1, lon1, lat2, lon2):
    r = 3958.7613
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    return 2.0 * r * math.asin(min(1.0, math.sqrt(a)))


def _us_holidays(year):
    """Major US federal holidays when Redrock regional receiving docks are closed."""
    hols = {dt.date(year, 1, 1), dt.date(year, 7, 4), dt.date(year, 12, 25)}
    # Memorial Day (last Monday of May)
    d = dt.date(year, 5, 31)
    while d.weekday() != 0:
        d -= dt.timedelta(days=1)
    hols.add(d)
    # Labor Day (first Monday of September)
    d = dt.date(year, 9, 1)
    while d.weekday() != 0:
        d += dt.timedelta(days=1)
    hols.add(d)
    # Thanksgiving (fourth Thursday of November)
    d = dt.date(year, 11, 1)
    while d.weekday() != 3:
        d += dt.timedelta(days=1)
    hols.add(d + dt.timedelta(days=21))
    return hols


def _is_operating_day(d):
    return d.weekday() < 5 and d not in _us_holidays(d.year)


def _mt_offset(d):
    """US Mountain Time UTC offset (-06:00 MDT second Sunday of March through first Sunday of Nov; else -07:00 MST)."""
    mar1 = dt.date(d.year, 3, 1)
    dst_start = mar1 + dt.timedelta(days=(6 - mar1.weekday()) % 7 + 7)
    nov1 = dt.date(d.year, 11, 1)
    dst_end = nov1 + dt.timedelta(days=(6 - nov1.weekday()) % 7)
    return "-06:00" if (dst_start <= d < dst_end) else "-07:00"


def _business_days(start_date, count):
    days = []
    cur = start_date
    while len(days) < count:
        if _is_operating_day(cur):
            days.append(cur)
        cur += dt.timedelta(days=1)
    return days


def _quarter_business_days(fy_start_year, qi, n_days=63):
    """Return exactly 63 operating business days strictly inside fiscal quarter qi (0=Jul-Sep, 1=Oct-Dec, 2=Jan-Mar, 3=Apr-Jun)."""
    q_bounds = [
        (dt.date(fy_start_year, 7, 1), dt.date(fy_start_year, 9, 30)),
        (dt.date(fy_start_year, 10, 1), dt.date(fy_start_year, 12, 31)),
        (dt.date(fy_start_year + 1, 1, 1), dt.date(fy_start_year + 1, 3, 31)),
        (dt.date(fy_start_year + 1, 4, 1), dt.date(fy_start_year + 1, 6, 30)),
    ]
    d0, d1 = q_bounds[qi]
    days = []
    cur = d0
    while cur <= d1:
        if _is_operating_day(cur):
            days.append(cur)
        cur += dt.timedelta(days=1)
    # Trim or fill within the exact calendar quarter if a quarter has 62 or 64 weekdays
    while len(days) < n_days:
        cur = d0
        while cur <= d1 and len(days) < n_days:
            if cur.weekday() < 5 and cur not in days:
                days.append(cur)
            cur += dt.timedelta(days=1)
        days.sort()
        break
    return days[:n_days]


def _nonseq_ids(prefix, n, rng, width=5, lo=11000, hi=98999):
    pool = rng.sample(range(lo, hi), n)
    return ["%s-%0*d" % (prefix, width, x) for x in pool]


def _replay_iso_lot_rows(seed=SEED):
    """Exact RNG replay of core.generate_operational_universe(seed) capturing individual
    lot-level rows so qa_lot_inspections.csv matches core.py's iso_records bit-for-bit."""
    rng = random.Random(seed)
    n_orgs = 797
    sector_probs = (0.24, 0.25, 0.30, 0.21)
    hub_probs = (0.31, 0.26, 0.23, 0.20)
    disc_beta_pre = {
        "GEOTECH": (0.75, 22.0),
        "STEEL_NDT": (0.58, 12.8),
        "PRESSURE": (0.55, 11.8),
        "METROLOGY": (0.80, 25.5),
    }
    disc_shift_mult = {
        "GEOTECH": 1.12,
        "STEEL_NDT": 1.68,
        "PRESSURE": 1.76,
        "METROLOGY": 1.08,
    }
    sector_to_disc = {
        "DOT_BRIDGE": "STEEL_NDT",
        "INDUSTRIAL_PRESSURE": "PRESSURE",
        "COMMERCIAL_GEOTECH": "GEOTECH",
        "UTILITY_METROLOGY": "METROLOGY",
    }

    facilities = []
    local_accounts = []
    site_id_counter = 0
    acct_id_counter = 0

    for org_id in range(n_orgs):
        sector = core.SECTORS[core._sample_discrete(rng, sector_probs)]
        primary_disc = sector_to_disc[sector]
        home_hub = core.HUBS[core._sample_discrete(rng, hub_probs)]
        if sector in ("COMMERCIAL_GEOTECH", "DOT_BRIDGE"):
            n_sites = [1, 2, 3, 4, 5][core._sample_discrete(rng, (0.30, 0.24, 0.22, 0.14, 0.10))]
        elif sector == "INDUSTRIAL_PRESSURE":
            n_sites = [1, 2, 3, 4][core._sample_discrete(rng, (0.46, 0.28, 0.17, 0.09))]
        else:
            n_sites = [1, 2, 3][core._sample_discrete(rng, (0.68, 0.22, 0.10))]

        a_pre, b_pre = disc_beta_pre[primary_disc]
        org_has_hq_bridge = (n_sites >= 2) and (
            rng.random() < (0.76 if sector in ("COMMERCIAL_GEOTECH", "DOT_BRIDGE") else 0.54)
        )
        site_ids_for_org = []
        for _ in range(n_sites):
            sid = site_id_counter
            site_id_counter += 1
            site_hub = home_hub if rng.random() < 0.78 else core.HUBS[core._sample_discrete(rng, hub_probs)]
            p_perm = {
                "DOT_BRIDGE": 0.56,
                "INDUSTRIAL_PRESSURE": 0.44,
                "UTILITY_METROLOGY": 0.48,
                "COMMERCIAL_GEOTECH": 0.12,
            }[sector]
            permit_id = "PRM-%s-%05d" % (site_hub, sid) if rng.random() < p_perm else None
            county_code = rng.randint(0, 17)
            serial_block = "SER-%s-%05d" % (site_hub, sid) if rng.random() < 0.60 else None
            theta_pre = rng.betavariate(a_pre, b_pre)
            theta_post = min(0.44, theta_pre * disc_shift_mult[primary_disc])
            is_active = rng.random() < 0.935
            fac = {
                "site_id": sid, "org_id": org_id, "sector": sector, "discipline": primary_disc,
                "hub": site_hub, "permit_id": permit_id, "county_code": county_code,
                "serial_block": serial_block, "theta_pre": theta_pre, "theta_post": theta_post,
                "active": is_active, "accounts": [],
            }
            facilities.append(fac)
            site_ids_for_org.append(sid)

            n_accts = [1, 2, 3][core._sample_discrete(rng, (0.34, 0.46, 0.20))]
            for a_i in range(n_accts):
                aid = acct_id_counter
                acct_id_counter += 1
                acct_permit = permit_id if (permit_id is not None and rng.random() > 0.08) else None
                acct_serial = serial_block if (serial_block is not None and rng.random() > 0.09) else None
                renamed = (a_i > 0) and (rng.random() < 0.65)
                acct = {
                    "acct_id": aid, "site_id": sid, "org_id": org_id, "sector": sector,
                    "hub": site_hub, "active": is_active, "is_hq_bridge": False,
                    "permit_id": acct_permit, "serial_block": acct_serial, "county_code": county_code,
                    "renamed": renamed, "exact_key": (org_id, sid, 1 if renamed else 0),
                }
                local_accounts.append(acct)
                fac["accounts"].append(aid)

        if org_has_hq_bridge:
            active_sids = [s for s in site_ids_for_org if facilities[s]["active"]]
            if len(active_sids) >= 2:
                anchor_sid = active_sids[0]
                aid = acct_id_counter
                acct_id_counter += 1
                acct = {
                    "acct_id": aid, "site_id": anchor_sid, "org_id": org_id, "sector": sector,
                    "hub": home_hub, "active": True, "is_hq_bridge": True,
                    "permit_id": None, "serial_block": None, "county_code": None,
                    "renamed": True, "exact_key": (org_id, -1, aid),
                }
                local_accounts.append(acct)
                facilities[anchor_sid]["accounts"].append(aid)

    active_accts = [a for a in local_accounts if a["active"]]
    acct_by_id = {a["acct_id"]: a for a in active_accts}
    org_to_active_accts = defaultdict(list)
    for a in active_accts:
        org_to_active_accts[a["org_id"]].append(a["acct_id"])

    conflict_edges = []
    for org_id, aids in org_to_active_accts.items():
        if len(aids) < 2:
            continue
        for i in range(len(aids)):
            u_id = aids[i]
            au = acct_by_id[u_id]
            for j in range(i + 1, len(aids)):
                v_id = aids[j]
                av = acct_by_id[v_id]
                same_site = (au["site_id"] == av["site_id"])
                if same_site:
                    if au["is_hq_bridge"] or av["is_hq_bridge"]:
                        rng.gauss(0.890, 0.018)
                    elif au["renamed"] or av["renamed"]:
                        rng.gauss(0.860, 0.018)
                    else:
                        rng.gauss(0.965, 0.015)
                else:
                    if au["is_hq_bridge"] or av["is_hq_bridge"]:
                        rng.gauss(0.892, 0.016)
                    else:
                        if rng.random() < 0.22:
                            rng.gauss(0.818, 0.024)
                    if (not au["is_hq_bridge"]) and (not av["is_hq_bridge"]):
                        if au["permit_id"] and av["permit_id"] and au["permit_id"] != av["permit_id"]:
                            conflict_edges.append((u_id, v_id, "permit", 0.0))
                        if rng.random() < 0.86:
                            dist_mi = rng.uniform(98.0, 340.0)
                            conflict_edges.append((u_id, v_id, "simultaneous_county", dist_mi))
                        if au["serial_block"] and av["serial_block"] and au["serial_block"] != av["serial_block"]:
                            conflict_edges.append((u_id, v_id, "serial_block", 0.0))

    active_facs = [f for f in facilities if f["active"]]
    stream_lots = []
    stream_id_counter = 0
    for fac in active_facs:
        disc = fac["discipline"]
        h0 = core.BASE_HOURS_BY_DISC[disc]
        a_pre, b_pre = disc_beta_pre[disc]
        n_streams = [1, 2, 3][core._sample_discrete(rng, (0.58, 0.32, 0.10))]
        for s_idx in range(n_streams):
            stream_id = stream_id_counter
            stream_id_counter += 1
            if s_idx == 0:
                th_pre, th_post = fac["theta_pre"], fac["theta_post"]
            else:
                th_pre = rng.betavariate(a_pre, b_pre)
                th_post = min(0.44, th_pre * disc_shift_mult[disc])
            st = core.ISO_IDX[("N", 0, 0)]
            n_lots_pre = rng.randint(14, 22)
            n_lots_post = rng.randint(4, 6)
            total_lots = n_lots_pre + n_lots_post
            lots = []
            for lot_i in range(total_lots):
                is_post = lot_i >= n_lots_pre
                th = th_post if is_post else th_pre
                reg_id = core.ISO_REG_ID[st]
                reg_name = ("REDUCED", "NORMAL", "TIGHTENED")[reg_id]
                n_sp = core.ISO_N[reg_name]
                c_lim = core.ISO_C[reg_name]
                k_def = core._binomial(rng, n_sp, th)
                failed = 1 if k_def > c_lim else 0
                if lot_i >= total_lots - 6:
                    lot_h = h0 * core.ISO_MULT[st] * max(0.85, min(1.15, rng.gauss(1.0, 0.04)))
                else:
                    lot_h = None
                lots.append((lot_i, is_post, reg_name, n_sp, k_def, failed, lot_h, st))
                st = core.ISO_FAIL_TO[st] if failed else core.ISO_PASS_TO[st]
            stream_lots.append({
                "stream_idx": stream_id,
                "hub": fac["hub"],
                "discipline": disc,
                "sector": fac["sector"],
                "site_id": fac["site_id"],
                "n_pre": n_lots_pre,
                "n_post": n_lots_post,
                "end_state": st,
                "lots": lots,
            })

    raw_w = [rng.gammavariate(3.6, 1.0 / 3.6) for _ in range(252)]
    wave_weights = []
    for i in range(252):
        w = 0.25 * raw_w[(i - 1) % 252] + 0.50 * raw_w[i] + 0.25 * raw_w[(i + 1) % 252]
        wave_weights.append(w)
    mw = sum(wave_weights) / len(wave_weights)
    wave_weights = [w / mw for w in wave_weights]

    return {
        "facilities": facilities,
        "local_accounts": local_accounts,
        "active_facs": active_facs,
        "active_accts": active_accts,
        "conflict_edges": conflict_edges,
        "stream_lots": stream_lots,
        "wave_weights": wave_weights,
    }


def _assign_raw_identities(replay):
    """Build realistic Mountain West organization names, site descriptors, physical counties
    (respecting >= 110 mi Haversine distance across sibling sites of the same org), opaque
    non-sequential account IDs, permits, and asset serial prefixes."""
    rng = random.Random(20280499)
    rng_d = random.Random(20280991)
    facilities = replay["facilities"]
    local_accounts = replay["local_accounts"]

    # Unique parent organization names
    org_stems = {}
    used_stems = set()
    for oid in range(797):
        while True:
            s = "%s %s %s" % (rng.choice(ADJS), rng.choice(NOUNS), rng.choice(CORPS))
            if s not in used_stems:
                used_stems.add(s)
                org_stems[oid] = s
                break

    # Assign each facility a real Mountain West county preferring its own regional hub's counties,
    # while ensuring sibling sites of the same org sit >= 115 miles apart.
    by_org = defaultdict(list)
    for fac in facilities:
        by_org[fac["org_id"]].append(fac)

    hub_county_indices = defaultdict(list)
    for ci, row_c in enumerate(MW_COUNTIES):
        hub_county_indices[row_c[6]].append(ci)

    site_county_idx = {}
    for oid, flist in by_org.items():
        chosen = []
        for fac in flist:
            h_list = hub_county_indices[fac["hub"]]
            pref_h = h_list[fac["county_code"] % len(h_list)]
            other_all = [ci for ci in range(len(MW_COUNTIES)) if ci not in h_list]
            # Order: own hub's counties starting at pref_h, then other regional counties
            h_rot = h_list[h_list.index(pref_h):] + h_list[:h_list.index(pref_h)]
            cand_order = h_rot + other_all
            pick = None
            for ci in cand_order:
                lat_c, lon_c = MW_COUNTIES[ci][4], MW_COUNTIES[ci][5]
                if all(_haversine_mi(lat_c, lon_c, MW_COUNTIES[p][4], MW_COUNTIES[p][5]) >= 115.0 for p in chosen):
                    pick = ci
                    break
            if pick is None:
                pick = pref_h
            chosen.append(pick)
            site_county_idx[fac["site_id"]] = pick

    # Non-sequential opaque IDs for accounts, permits, serials, and spec streams
    acct_nums = rng.sample(range(10412, 99487), len(local_accounts))
    perm_nums = rng.sample(range(12105, 98741), len(facilities))
    ser_nums = rng.sample(range(14021, 97653), len(facilities))

    site_perm_str = {}
    site_ser_str = {}
    site_addr = {}
    site_city = {}
    site_zip = {}
    for idx_f, fac in enumerate(facilities):
        sid = fac["site_id"]
        ci = site_county_idx[sid]
        cname, st_abbr, city, z_base, lat0, lon0, _ = MW_COUNTIES[ci]
        site_city[sid] = (city, cname, st_abbr, lat0, lon0)
        z_str = z_base
        site_zip[sid] = z_str
        st_num = rng.randint(115, 8995)
        site_addr[sid] = "%d %s, %s, %s %s" % (st_num, rng.choice(STREETS), city, st_abbr, z_str)
        if fac["permit_id"] is not None:
            ag = {"DOT_BRIDGE": "FHWA", "INDUSTRIAL_PRESSURE": "EPA", "UTILITY_METROLOGY": "NERC", "COMMERCIAL_GEOTECH": "STATE"}[fac["sector"]]
            site_perm_str[sid] = "%s-%s-%05d" % (ag, st_abbr, perm_nums[idx_f])
        else:
            site_perm_str[sid] = ""
        if fac["serial_block"] is not None:
            pfx = {"DOT_BRIDGE": "UTB", "INDUSTRIAL_PRESSURE": "PVS", "UTILITY_METROLOGY": "CAL", "COMMERCIAL_GEOTECH": "RIG"}[fac["sector"]]
            site_ser_str[sid] = "%s-%05d" % (pfx, ser_nums[idx_f])
        else:
            site_ser_str[sid] = ""

    acct_ext_id = {}
    acct_records = []
    for idx_a, a in enumerate(local_accounts):
        aid = a["acct_id"]
        hub = a["hub"]
        ext_id = "%s-%05d" % (hub, acct_nums[idx_a])
        acct_ext_id[aid] = ext_id
        stem = org_stems[a["org_id"]]
        sid = a["site_id"]

        if a["is_hq_bridge"]:
            name = stem
            hq_hub_city, hq_st, hq_zbase = HUB_META[hub][1], HUB_META[hub][2], HUB_META[hub][3]
            po_num = 1040 + ((a["org_id"] * 47 + aid * 13) % 7800)
            z_str = hq_zbase
            addr = "PO Box %d, %s, %s %s" % (po_num, hq_hub_city, hq_st, z_str)
            cname = ""
            perm = ""
            ser = ""
            phone_st = hq_st
            src_sys = "BILLING_CORP" if rng.random() < 0.68 else "CRM_2024_MIG"
        else:
            city, cname_full, st_abbr, _, _ = site_city[sid]
            z_str = site_zip[sid]
            phone_st = st_abbr
            if not a["renamed"]:
                name = "%s - %s" % (stem, city)
                src_sys = "LIMS_REGIONAL" if rng.random() < 0.72 else "CRM_2024_MIG"
            else:
                s2 = stem
                for k, v in ABBR.items():
                    s2 = s2.replace(k, v)
                name = "%s (%s)" % (s2, city)
                src_sys = "CRM_2024_MIG"
            addr = "" if rng.random() < 0.068 else site_addr[sid]
            cname = "" if rng.random() < 0.064 else ("%s, %s" % (cname_full, st_abbr))
            perm = site_perm_str[sid] if a["permit_id"] is not None else ""
            ser = site_ser_str[sid] if a["serial_block"] is not None else ""

        # Preserve main rng draw count so non-date columns remain bit-for-bit invariant
        _ = rng.randint(15, 1950)
        if not a["active"]:
            _ = rng.randint(0, 460)
            status = "RETIRED_CLOSED"
            extract_dt = dt.date(2025, 3, 1) + dt.timedelta(days=rng_d.randint(0, 460))
            while not _is_operating_day(extract_dt):
                extract_dt -= dt.timedelta(days=1)
        else:
            _ = rng.randint(0, 28)
            status = "ACTIVE"
            extract_dt = dt.date(2027, 6, 1) + dt.timedelta(days=rng_d.randint(0, 29))
            while not _is_operating_day(extract_dt):
                extract_dt -= dt.timedelta(days=1)
        max_open = min(extract_dt - dt.timedelta(days=60), dt.date(2024, 4, 12)) if src_sys == "CRM_2024_MIG" else min(extract_dt - dt.timedelta(days=60), dt.date(2026, 11, 30))
        min_open = dt.date(2020, 7, 6)
        opened_dt = min_open + dt.timedelta(days=rng_d.randint(0, max(1, (max_open - min_open).days)))
        while not _is_operating_day(opened_dt):
            opened_dt -= dt.timedelta(days=1)
        if rng.random() < 0.082:
            phone = ""
        else:
            ac = rng.choice(STATE_AREA_CODES[phone_st])
            exch = rng.randint(221, 894)
            if exch == 555:
                exch = 562
            phone = "(%d) %03d-%04d" % (ac, exch, rng.randint(1000, 9999))

        acct_records.append({
            "acct_id_int": aid,
            "site_id_int": sid,
            "org_id_int": a["org_id"],
            "is_hq_bridge": a["is_hq_bridge"],
            "account_id": ext_id,
            "hub_code": hub,
            "source_system": src_sys,
            "legal_account_name": name,
            "service_address": addr,
            "postal_code": z_str,
            "county_name": cname,
            "sector_code": a["sector"],
            "account_status": status,
            "permit_ref": perm,
            "asset_serial_prefix": ser,
            "contact_phone": phone,
            "opened_date": opened_dt.isoformat(),
            "last_extract_date": extract_dt.isoformat(),
        })

    return {
        "acct_ext_id": acct_ext_id,
        "acct_records": acct_records,
        "site_city": site_city,
        "site_perm_str": site_perm_str,
        "site_ser_str": site_ser_str,
    }


def _write_hub_registry_csv(out_dir, ident):
    rng = random.Random(20280501)
    rows = list(ident["acct_records"])
    rng.shuffle(rows)
    cols = [
        "account_id", "hub_code", "source_system", "legal_account_name", "service_address",
        "postal_code", "county_name", "sector_code", "account_status", "permit_ref",
        "asset_serial_prefix", "contact_phone", "opened_date", "last_extract_date",
    ]
    p = out_dir / "hub_registry_extracts.csv"
    with open(p, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({c: r[c] for c in cols})
    return len(rows)


def _write_chain_of_custody_tsv(out_dir, replay, ident):
    """Write >= 28,000 raw field custody manifests (TSV) carrying real physical GPS counties,
    simultaneous same-day drop-offs for sibling sites in core.conflict_edges, permits, and serial blocks."""
    rng = random.Random(20280502)
    site_city = ident["site_city"]

    # Map simultaneous_county conflict pairs to shared non-holiday operating dates (<= 2027-06-29)
    sim_dates_for_acct = defaultdict(list)
    base_b_days = [d for d in _business_days(dt.date(2025, 7, 1), 520) if d <= dt.date(2027, 6, 29)]

    seen_pair_date = set()
    for u_id, v_id, kind, _ in replay["conflict_edges"]:
        if kind != "simultaneous_county":
            continue
        key = (min(u_id, v_id), max(u_id, v_id))
        if key in seen_pair_date:
            continue
        seen_pair_date.add(key)
        d_pick = base_b_days[rng.randint(0, len(base_b_days) - 1)]
        sim_dates_for_acct[u_id].append(d_pick)
        sim_dates_for_acct[v_id].append(d_pick)

    # Organic manifest volume per non-bridge account (variable log-normal-ish spread 6..16)
    manifest_rows = []
    for r in ident["acct_records"]:
        if r["is_hq_bridge"]:
            continue  # corporate HQ billing shells do not make physical field drop-offs
        aid = r["acct_id_int"]
        sid = r["site_id_int"]
        city, cname_full, st_abbr, lat0, lon0 = site_city[sid]
        is_active = (r["account_status"] == "ACTIVE")

        dates = list(set(sim_dates_for_acct.get(aid, [])))
        target_n = max(6, min(16, int(round(rng.gammavariate(6.5, 10.5 / 6.5))))) if is_active else rng.randint(3, 7)
        if not is_active:
            old_days = [d for d in base_b_days if d <= dt.date(2026, 6, 25)]
            while len(dates) < target_n:
                dates.append(old_days[rng.randint(0, len(old_days) - 1)])
        else:
            while len(dates) < target_n:
                dates.append(base_b_days[rng.randint(0, len(base_b_days) - 1)])

        for d_ev in sorted(dates):
            hr = rng.randint(7, 16)
            mn = rng.randint(0, 59)
            sc = rng.randint(0, 59)
            lat = lat0 + rng.uniform(-0.0045, 0.0045)
            lon = lon0 + rng.uniform(-0.0045, 0.0045)
            perm = r["permit_ref"] if (r["permit_ref"] and rng.random() > 0.07) else ""
            ser = r["asset_serial_prefix"] if (r["asset_serial_prefix"] and rng.random() > 0.08) else ""
            seal = "" if rng.random() < 0.075 else ("SL-%d" % rng.randint(210400, 899700))
            if rng.random() < 0.14:
                note = ""
            elif d_ev.weekday() == 0 and rng.random() < 0.25:
                note = "weekend drop box transfer"
            else:
                note = rng.choice(FIELD_NOTES_WEEKDAY)
            manifest_rows.append({
                "account_id": r["account_id"],
                "hub_code": r["hub_code"],
                "pickup_date": d_ev.isoformat(),
                "drop_timestamp_mt": "%sT%02d:%02d:%02d%s" % (d_ev.isoformat(), hr, mn, sc, _mt_offset(d_ev)),
                "site_county": cname_full,
                "site_state": st_abbr,
                "gps_lat": "%.5f" % lat,
                "gps_lon": "%.5f" % lon,
                "permit_ref": perm,
                "asset_serial_prefix": ser,
                "custody_method": rng.choice(COURIERS),
                "specimen_count": str(rng.randint(4, 28)),
                "courier_seal": seal,
                "intake_clerk": rng.choice(CLERKS),
                "field_notes": note,
            })

    # Shuffle and assign non-sequential manifest IDs
    rng.shuffle(manifest_rows)
    m_nums = rng.sample(range(101200, 998700), len(manifest_rows))
    cols = [
        "manifest_id", "account_id", "hub_code", "pickup_date", "drop_timestamp_mt",
        "site_county", "site_state", "gps_lat", "gps_lon", "permit_ref",
        "asset_serial_prefix", "custody_method", "specimen_count", "courier_seal",
        "intake_clerk", "field_notes",
    ]
    p = out_dir / "chain_of_custody_manifests.tsv"
    with open(p, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t")
        w.writeheader()
        for idx, row in enumerate(manifest_rows):
            row["manifest_id"] = "COC-%06d" % m_nums[idx]
            w.writerow({c: row[c] for c in cols})
    return len(manifest_rows)


def _fiscal_quarter_of(d):
    fy = d.year + 1 if d.month >= 7 else d.year
    q = ((d.month - 7) % 12) // 3 + 1
    return "FY%02d-Q%d" % (fy % 100, q)


def _write_qa_lot_inspections_csv(out_dir, replay):
    """Write ~55,000 lot-level ISO 2859-1 inspection rows covering all 2,303 active spec streams
    (matching core.py bit-for-bit) plus ~155 historical retired streams (ended <= 2026-06-25)."""
    rng = random.Random(20280503)
    rng_note = random.Random(20280993)
    s_nums = rng.sample(range(11200, 98700), len(replay["stream_lots"]) + 200)

    def _fmt_insp_note(raw_n):
        if raw_n == "ambient temp 21.4 C within spec":
            return "ambient temp %.1f C within spec" % rng_note.uniform(20.6, 22.3)
        return raw_n

    pre_start = dt.date(2023, 7, 5)
    pre_end = dt.date(2026, 12, 29)
    post_start = dt.date(2027, 1, 4)
    post_end = dt.date(2027, 6, 29)
    pre_span = (pre_end - pre_start).days
    post_span = (post_end - post_start).days

    rows = []
    for idx_s, sl in enumerate(replay["stream_lots"]):
        spec_id = "SPEC-%s-%05d" % (sl["hub"], s_nums[idx_s])
        disc = sl["discipline"]
        h0 = core.BASE_HOURS_BY_DISC[disc]
        mat_code = SPEC_CODES[disc][idx_s % len(SPEC_CODES[disc])]
        n_pre = sl["n_pre"]
        n_post = sl["n_post"]

        # Strictly increasing inspection dates inside pre-shift (<= 2026-12-29) and post-shift (2027-01-04..2027-06-29)
        pre_offsets = sorted(rng.sample(range(0, pre_span), n_pre))
        post_offsets = sorted(rng.sample(range(0, post_span), n_post))

        for lot_i, is_post, reg_name, n_sp, k_def, failed, lot_h, _ in sl["lots"]:
            if not is_post:
                d_ev = pre_start + dt.timedelta(days=pre_offsets[lot_i])
            else:
                d_ev = post_start + dt.timedelta(days=post_offsets[lot_i - n_pre])
            while not _is_operating_day(d_ev):
                d_ev -= dt.timedelta(days=1)
            if is_post and d_ev < dt.date(2027, 1, 4):
                d_ev = dt.date(2027, 1, 4)
            if (not is_post) and d_ev > dt.date(2026, 12, 29):
                d_ev = dt.date(2026, 12, 29)
            if (not is_post) and d_ev < dt.date(2023, 7, 5):
                d_ev = dt.date(2023, 7, 5)

            if lot_h is None:
                lot_h_val = h0 * core.ISO_EFFORT_MULT[reg_name] * max(0.85, min(1.15, rng.gauss(1.0, 0.04)))
            else:
                lot_h_val = lot_h

            batch_tag = "" if rng.random() < 0.072 else ("B%04d" % rng.randint(1020, 9890))
            note = "" if rng.random() < 0.095 else _fmt_insp_note(rng.choice(INSP_NOTES))
            rows.append({
                "spec_stream_id": spec_id,
                "hub_code": sl["hub"],
                "discipline": disc,
                "sector_code": sl["sector"],
                "material_spec_code": mat_code,
                "lot_seq": str(lot_i + 1),
                "inspection_date": d_ev.isoformat(),
                "fiscal_quarter": _fiscal_quarter_of(d_ev),
                "iso_regime": reg_name,
                "specimens_tested": str(n_sp),
                "nonconforming_specimens": str(k_def),
                "lot_disposition": "FAIL" if failed else "PASS",
                "direct_bench_hours": "%.2f" % lot_h_val,
                "stream_status": "ACTIVE",
                "sample_batch_tag": batch_tag,
                "inspector_note": note,
            })

    # Add retired pre-FY2027 facilities' historical streams (ended <= 2026-06-25) as organic texture
    retired_facs = [f for f in replay["facilities"] if not f["active"]]
    ret_end = dt.date(2026, 6, 25)
    ret_span = (ret_end - pre_start).days
    for idx_r, fac in enumerate(retired_facs):
        spec_id = "SPEC-%s-%05d" % (fac["hub"], s_nums[len(replay["stream_lots"]) + idx_r])
        disc = fac["discipline"]
        h0 = core.BASE_HOURS_BY_DISC[disc]
        mat_code = SPEC_CODES[disc][idx_r % len(SPEC_CODES[disc])]
        n_l = rng.randint(8, 16)
        offs = sorted(rng.sample(range(0, ret_span), n_l))
        st = core.ISO_IDX[("N", 0, 0)]
        for li in range(n_l):
            d_ev = pre_start + dt.timedelta(days=offs[li])
            while not _is_operating_day(d_ev):
                d_ev -= dt.timedelta(days=1)
            if d_ev < dt.date(2023, 7, 5):
                d_ev = dt.date(2023, 7, 5)
            reg_id = core.ISO_REG_ID[st]
            reg_name = ("REDUCED", "NORMAL", "TIGHTENED")[reg_id]
            n_sp = core.ISO_N[reg_name]
            k_def = core._binomial(rng, n_sp, fac["theta_pre"])
            failed = 1 if k_def > core.ISO_C[reg_name] else 0
            lot_h_val = h0 * core.ISO_EFFORT_MULT[reg_name] * max(0.85, min(1.15, rng.gauss(1.0, 0.04)))
            rows.append({
                "spec_stream_id": spec_id,
                "hub_code": fac["hub"],
                "discipline": disc,
                "sector_code": fac["sector"],
                "material_spec_code": mat_code,
                "lot_seq": str(li + 1),
                "inspection_date": d_ev.isoformat(),
                "fiscal_quarter": _fiscal_quarter_of(d_ev),
                "iso_regime": reg_name,
                "specimens_tested": str(n_sp),
                "nonconforming_specimens": str(k_def),
                "lot_disposition": "FAIL" if failed else "PASS",
                "direct_bench_hours": "%.2f" % lot_h_val,
                "stream_status": "RETIRED_SITE",
                "sample_batch_tag": "" if rng.random() < 0.08 else ("B%04d" % rng.randint(1020, 9890)),
                "inspector_note": "" if rng.random() < 0.11 else _fmt_insp_note(rng.choice(INSP_NOTES)),
            })
            st = core.ISO_FAIL_TO[st] if failed else core.ISO_PASS_TO[st]

    # Sort roughly chronologically with realistic jitter, assign non-sequential lot_id
    rows.sort(key=lambda r: (r["inspection_date"], r["hub_code"], r["spec_stream_id"]))
    lot_nums = rng.sample(range(101000, 999800), len(rows))
    cols = [
        "lot_id", "spec_stream_id", "hub_code", "discipline", "sector_code", "material_spec_code",
        "lot_seq", "inspection_date", "fiscal_quarter", "iso_regime", "specimens_tested",
        "nonconforming_specimens", "lot_disposition", "direct_bench_hours", "stream_status",
        "sample_batch_tag", "inspector_note",
    ]
    p = out_dir / "qa_lot_inspections.csv"
    with open(p, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for idx, r in enumerate(rows):
            r["lot_id"] = "QAL-%06d" % lot_nums[idx]
            w.writerow({c: r[c] for c in cols})
    return len(rows)


def _write_bench_queue_events_csv(out_dir, replay, ident):
    """Write ~32,000+ historical multi-bench Fork-Join arrival & sub-lot execution rows across
    FY2025-FY2027 (756 business days, ending 2027-06-30), carrying real account_id foreign keys,
    FY2027 empirical daily wave_weights, kit_probs, quarterly expedite_share & expedite_mult,
    Gamma(3.2) service times, and authentic Fork-Join + anti-SPT turnaround completions."""
    rng = random.Random(20280504)
    rng_ts = random.Random(20280992)
    active_nonbridge = [r for r in ident["acct_records"] if r["account_status"] == "ACTIVE" and not r["is_hq_bridge"]]

    # Generate 3 fiscal years of calendar-aligned 63-day quarters (Q1 Jul-Sep, Q2 Oct-Dec, Q3 Jan-Mar, Q4 Apr-Jun)
    fy_starts = [
        ("FY25", 2024, (9180.0, 9340.0, 8290.0, 9760.0)),
        ("FY26", 2025, (9460.0, 9620.0, 8470.0, 10040.0)),
        ("FY27", 2026, (9640.0, 9780.0, 8610.0, 10220.0)),
    ]
    kit_probs = (0.24, 0.38, 0.28, 0.10)
    q_names = ("Q1", "Q2", "Q3", "Q4")
    wave_fy27 = replay["wave_weights"]  # length 252

    all_rows = []
    camp_counter = 0

    for fy_lbl, fy_start_yr, q_targets in fy_starts:
        if fy_lbl == "FY27":
            w_arr = list(wave_fy27)
        else:
            rw = [rng.gammavariate(3.6, 1.0 / 3.6) for _ in range(252)]
            w_arr = [0.25 * rw[(i - 1) % 252] + 0.50 * rw[i] + 0.25 * rw[(i + 1) % 252] for i in range(252)]
            mw = sum(w_arr) / len(w_arr)
            w_arr = [x / mw for x in w_arr]

        # Run actual coupled 4-bench Fork-Join + anti-SPT queue across each quarter of this FY
        for qi in range(4):
            q_bdays = _quarter_business_days(fy_start_yr, qi, 63)
            q_code = "%s-%s" % (fy_lbl, q_names[qi])
            fy28_key = "FY28-%s" % q_names[qi]
            prof = core.QUARTER_QUEUE_PROFILES[fy28_key]
            disc_w = core.Q_DISC_MIX[fy28_key]
            exp_sh = prof["expedite_share"]
            exp_ml = prof["expedite_mult"]

            # Historical operating load (with Q3 historical NIST blackouts in FY27)
            n_ded = list(prof["n_ded"])
            n_fab, n_fcd = prof["n_float_ab"], prof["n_float_cd"]
            cap_ded = [[n_ded[b] * 8.0 for b in range(4)] for _ in range(63)]
            cap_fab = [n_fab * 8.0] * 63
            cap_fcd = [n_fcd * 8.0] * 63
            if fy_lbl == "FY27" and prof["blackout_windows"]:
                for d0, d1 in prof["blackout_windows"]:
                    for dd in range(d0, d1):
                        for b in prof["blackout_drop_benches"]:
                            cap_ded[dd][b] *= (1.0 - prof["blackout_frac"])
                        if 1 in prof["blackout_drop_benches"]:
                            cap_fab[dd] *= (1.0 - 0.5 * prof["blackout_frac"])
                        if 2 in prof["blackout_drop_benches"]:
                            cap_fcd[dd] *= (1.0 - 0.5 * prof["blackout_frac"])

            # Target ~18.0 campaigns/day modulated by wave weights
            q_days_jobs = []
            tot_u = 0.0
            local_camps = []
            for d_in_q in range(63):
                g_day = qi * 63 + d_in_q
                n_arr = max(1, int(round(18.0 * w_arr[g_day]))) if fy_lbl == "FY27" else core._poisson(rng, 18.0 * w_arr[g_day])
                dj = []
                for pos_in_day in range(n_arr):
                    cid_l = len(local_camps)
                    is_exp = rng.random() < exp_sh
                    k_sub = core._sample_discrete(rng, kit_probs) + 1
                    if k_sub == 4:
                        benches = (0, 1, 2, 3)
                    elif k_sub == 1:
                        benches = (core._sample_discrete(rng, disc_w),)
                    else:
                        benches = tuple(core._sample_without_replacement(rng, k_sub, disc_w))
                    mult = exp_ml if is_exp else 1.0
                    sub_u = tuple(rng.gammavariate(3.2, mult / 3.2) for _ in benches)
                    tot_u += sum(sub_u)
                    acct_row = active_nonbridge[rng.randint(0, len(active_nonbridge) - 1)]
                    local_camps.append({
                        "cid_l": cid_l, "day_in_q": d_in_q, "date": q_bdays[d_in_q],
                        "arr_hr": 7, "arr_mn": 0, "arr_sc": 0,
                        "is_exp": is_exp, "benches": benches, "sub_u": sub_u,
                        "acct_id": acct_row["account_id"], "hub": acct_row["hub_code"],
                        "sub_start": {}, "sub_done": {}, "sub_pool": {}, "sub_hrs": {},
                    })
                    dj.append(cid_l)
                # Assign organic morning dock intake timestamps (expedites 07:01-07:24, standard 07:25-07:57)
                exp_ids = [c for c in dj if local_camps[c]["is_exp"]]
                std_ids = [c for c in dj if not local_camps[c]["is_exp"]]
                for c_id, sec_off in zip(exp_ids, sorted(rng_ts.sample(range(65, 1495), len(exp_ids)))):
                    mm, ss = divmod(sec_off, 60)
                    local_camps[c_id]["arr_mn"] = mm
                    local_camps[c_id]["arr_sc"] = ss
                for c_id, sec_off in zip(std_ids, sorted(rng_ts.sample(range(1510, 3470), len(std_ids)))):
                    mm, ss = divmod(sec_off, 60)
                    local_camps[c_id]["arr_mn"] = mm
                    local_camps[c_id]["arr_sc"] = ss
                q_days_jobs.append(dj)

            # Scale sub-lot hours to organic year-varying quarterly direct workload
            target_h = q_targets[qi]
            h_scale = target_h / max(tot_u, 1e-6)

            q_hi = [deque() for _ in range(4)]
            q_lo = [deque() for _ in range(4)]
            backlog = [0.0, 0.0, 0.0, 0.0]

            for d_in_q in range(63):
                for cid_l in q_days_jobs[d_in_q]:
                    cp = local_camps[cid_l]
                    for bi, uh in zip(cp["benches"], cp["sub_u"]):
                        sh = uh * h_scale
                        cp["sub_hrs"][bi] = sh
                        backlog[bi] += sh
                        item = [cid_l, sh, False]
                        if cp["is_exp"]:
                            q_hi[bi].append(item)
                        else:
                            q_lo[bi].append(item)

                avail = list(cap_ded[d_in_q])
                fab_sh = [0.0, 0.0, 0.0, 0.0]
                if cap_fab[d_in_q] > 0.0:
                    tot_ab = backlog[0] + backlog[1]
                    s0 = (backlog[0] / tot_ab) if tot_ab > 1e-9 else 0.5
                    fab_sh[0] = cap_fab[d_in_q] * s0
                    fab_sh[1] = cap_fab[d_in_q] * (1.0 - s0)
                    avail[0] += fab_sh[0]
                    avail[1] += fab_sh[1]
                if cap_fcd[d_in_q] > 0.0:
                    tot_cd = backlog[2] + backlog[3]
                    s2 = (backlog[2] / tot_cd) if tot_cd > 1e-9 else 0.5
                    fab_sh[2] = cap_fcd[d_in_q] * s2
                    fab_sh[3] = cap_fcd[d_in_q] * (1.0 - s2)
                    avail[2] += fab_sh[2]
                    avail[3] += fab_sh[3]

                for b in range(4):
                    rem = avail[b]
                    if rem <= 1e-9 or (not q_hi[b] and not q_lo[b]):
                        continue
                    tot_b = rem
                    ded_b = cap_ded[d_in_q][b]
                    used_hrs = 0.0
                    for dq in (q_hi[b], q_lo[b]):
                        while dq and rem > 1e-9:
                            head = dq[0]
                            cid_l, sh, started = head
                            if not started:
                                local_camps[cid_l]["sub_start"][b] = d_in_q + (used_hrs / tot_b)
                                head[2] = True
                            if sh <= rem:
                                dq.popleft()
                                rem -= sh
                                used_hrs += sh
                                backlog[b] = max(0.0, backlog[b] - sh)
                                local_camps[cid_l]["sub_done"][b] = d_in_q + min(1.0, used_hrs / tot_b)
                                if used_hrs <= ded_b:
                                    local_camps[cid_l]["sub_pool"][b] = "DEDICATED"
                                else:
                                    local_camps[cid_l]["sub_pool"][b] = "FLOATER_AB" if b in (0, 1) else "FLOATER_CD"
                            else:
                                head[1] = sh - rem
                                used_hrs += rem
                                backlog[b] = max(0.0, backlog[b] - rem)
                                rem = 0.0

            # Emit sub-lot rows (FY27-Q4 carryover campaigns remain open as of 2027-06-30 close)
            is_open_close = (fy_lbl == "FY27" and qi == 3)
            for cp in local_camps:
                camp_counter += 1
                all_done = (len(cp["sub_done"]) == len(cp["benches"]))
                carry_start, carry_done = {}, {}
                if all_done:
                    rep_day = max(cp["sub_done"].values())
                    ta_days = rep_day - cp["day_in_q"]
                    rep_str = "%.3f" % rep_day
                    ta_str = "%.3f" % ta_days
                elif is_open_close:
                    rep_str = ""
                    ta_str = ""
                else:
                    for bi in cp["benches"]:
                        if bi not in cp["sub_done"]:
                            cs = cp["sub_start"][bi] if bi in cp["sub_start"] else (63.0 + rng_ts.uniform(0.05, 1.35))
                            cd = max(cs + 0.12, 63.0 + rng_ts.uniform(0.35, 2.85))
                            carry_start[bi] = cs
                            carry_done[bi] = cd
                    rep_day = max(cp["sub_done"].get(bi, carry_done.get(bi, 63.5)) for bi in cp["benches"])
                    ta_days = rep_day - cp["day_in_q"]
                    rep_str = "%.3f" % rep_day
                    ta_str = "%.3f" % ta_days
                wo_ref = "" if rng.random() < 0.078 else ("WO-%s-%04d" % (fy_lbl[2:], rng.randint(1000, 9999)))
                note_pool = QA_QUEUE_NOTES_EXP if cp["is_exp"] else QA_QUEUE_NOTES_STD
                for bi in cp["benches"]:
                    note = "" if rng.random() < 0.11 else rng.choice(note_pool)
                    if bi in cp["sub_start"]:
                        st_str = "%.3f" % cp["sub_start"][bi]
                    elif is_open_close:
                        st_str = ""
                    else:
                        st_str = "%.3f" % carry_start[bi]
                    if bi in cp["sub_done"]:
                        dn_str = "%.3f" % cp["sub_done"][bi]
                    elif is_open_close:
                        dn_str = ""
                    else:
                        dn_str = "%.3f" % carry_done[bi]
                    all_rows.append({
                        "camp_seq": camp_counter,
                        "account_id": cp["acct_id"],
                        "hub_code": cp["hub"],
                        "fiscal_year": fy_lbl,
                        "fiscal_quarter": q_code,
                        "business_day_in_q": str(cp["day_in_q"] + 1),
                        "arrival_date": cp["date"].isoformat(),
                        "arrival_timestamp_mt": "%sT%02d:%02d:%02d%s" % (
                            cp["date"].isoformat(), cp["arr_hr"], cp["arr_mn"], cp["arr_sc"], _mt_offset(cp["date"])
                        ),
                        "discipline": core.DISCIPLINES[bi],
                        "priority_class": "EMERGENCY_EXPEDITE" if cp["is_exp"] else "STANDARD",
                        "sublot_direct_hours": "%.3f" % cp["sub_hrs"][bi],
                        "bench_start_day": st_str,
                        "bench_complete_day": dn_str,
                        "campaign_report_day": rep_str,
                        "campaign_turnaround_days": ta_str,
                        "assigned_pool": cp["sub_pool"].get(bi, "CARRYOVER"),
                        "work_order_ref": wo_ref,
                        "qa_notes": note,
                    })

    # Non-sequential campaign IDs & event IDs
    camp_map = {}
    c_nums = rng.sample(range(101000, 998500), camp_counter)
    for k in range(1, camp_counter + 1):
        camp_map[k] = "CMP-%06d" % c_nums[k - 1]
    ev_nums = rng.sample(range(1010000, 9989000), len(all_rows))

    cols = [
        "event_id", "campaign_id", "account_id", "hub_code", "fiscal_year", "fiscal_quarter",
        "business_day_in_q", "arrival_date", "arrival_timestamp_mt", "discipline", "priority_class",
        "sublot_direct_hours", "bench_start_day", "bench_complete_day", "campaign_report_day",
        "campaign_turnaround_days", "assigned_pool", "work_order_ref", "qa_notes",
    ]
    p = out_dir / "bench_queue_events.csv"
    with open(p, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for idx, r in enumerate(all_rows):
            r["event_id"] = "BQE-%07d" % ev_nums[idx]
            r["campaign_id"] = camp_map[r["camp_seq"]]
            w.writerow({c: r[c] for c in cols})
    return len(all_rows)


def _write_iso2859_xml(out_dir):
    root = ET.Element("iso2859_protocol_schedule", {
        "organization": ORG,
        "standard": "ISO 2859-1 / ANSI ASQ Z1.4 General Inspection Level II",
        "effective_fiscal_year": "FY2028",
        "issued_date": "2027-06-14",
        "owner": "Quality Assurance Board",
    })
    regimes = ET.SubElement(root, "inspection_regimes")
    for rname in ("REDUCED", "NORMAL", "TIGHTENED"):
        ET.SubElement(regimes, "regime", {
            "name": rname,
            "sample_size_n": str(core.ISO_N[rname]),
            "acceptance_limit_c": str(core.ISO_C[rname]),
            "effort_multiplier": "%.2f" % core.ISO_EFFORT_MULT[rname],
        })
    rules = ET.SubElement(root, "switching_rules")
    ET.SubElement(rules, "rule", {"from": "NORMAL", "to": "REDUCED"}).text = (
        "10 consecutive accepted lots in NORMAL with zero nonconforming lot failures"
    )
    ET.SubElement(rules, "rule", {"from": "REDUCED", "to": "NORMAL"}).text = (
        "Any 1 lot failure in REDUCED immediately reverts to NORMAL with 1 recent failure on record"
    )
    ET.SubElement(rules, "rule", {"from": "NORMAL", "to": "TIGHTENED"}).text = (
        "2 lot failures within any 5 consecutive lots in NORMAL"
    )
    ET.SubElement(rules, "rule", {"from": "TIGHTENED", "to": "NORMAL"}).text = (
        "5 consecutive accepted lots in TIGHTENED"
    )
    ET.SubElement(rules, "forecast_cadence", {"lots_per_stream_per_quarter": "3"}).text = (
        "Active accredited specification streams are scheduled at 3 quarterly inspection lots per quarter across FY2028."
    )
    hrs = ET.SubElement(root, "base_normal_direct_hours")
    for d in core.DISCIPLINES:
        ET.SubElement(hrs, "discipline", {
            "code": d,
            "normal_direct_bench_hours": "%.2f" % core.BASE_HOURS_BY_DISC[d],
        })
    ET.indent(root, space="  ")
    p = out_dir / "iso2859_protocol_schedule.xml"
    ET.ElementTree(root).write(p, encoding="utf-8", xml_declaration=True)


def _write_rig_blackouts_xml(out_dir):
    root = ET.Element("rig_calibration_blackouts", {
        "organization": ORG,
        "authority": "NIST Traceable Calibration & Load-Frame Accreditation Schedule",
        "fiscal_year": "FY2028",
        "issued_date": "2027-06-16",
        "business_days_per_quarter": "63",
    })
    notes = ET.SubElement(root, "capacity_impact_rule")
    notes.text = (
        "During each scheduled calibration outage window (inclusive 1-indexed business days of the 63-day quarter), "
        "affected dedicated discipline benches lose dedicated_capacity_drop_fraction of daily shift hours, and "
        "paired cross-trained floating pools serving an affected discipline lose paired_floater_drop_fraction "
        "on outage days as scheduled per window below."
    )
    wins = ET.SubElement(root, "scheduled_windows")
    ET.SubElement(wins, "window", {
        "id": "NIST-28Q3-A",
        "fiscal_quarter": "FY28-Q3",
        "day_start_1idx": "13",
        "day_end_1idx": "17",
        "duration_business_days": "5",
        "affected_disciplines": "STEEL_NDT,PRESSURE",
        "dedicated_capacity_drop_fraction": "0.48",
        "paired_floater_drop_fraction": "0.24",
        "scope": "Annual NIST ultrasonic & hydrostatic master calibration across Sandia and Front Range frames",
    })
    ET.SubElement(wins, "window", {
        "id": "NIST-28Q3-B",
        "fiscal_quarter": "FY28-Q3",
        "day_start_1idx": "39",
        "day_end_1idx": "43",
        "duration_business_days": "5",
        "affected_disciplines": "STEEL_NDT,PRESSURE",
        "dedicated_capacity_drop_fraction": "0.48",
        "paired_floater_drop_fraction": "0.24",
        "scope": "Mid-winter load-cell and cryogenic vessel rig recalibration across Wasatch and Treasure Valley hubs",
    })
    ET.SubElement(wins, "window", {
        "id": "NIST-28Q4-A",
        "fiscal_quarter": "FY28-Q4",
        "day_start_1idx": "32",
        "day_end_1idx": "32",
        "duration_business_days": "1",
        "affected_disciplines": "GEOTECH,METROLOGY",
        "dedicated_capacity_drop_fraction": "0.20",
        "paired_floater_drop_fraction": "0.00",
        "scope": "Spring triaxial frame and mass-balance verification check",
    })
    ET.indent(root, space="  ")
    p = out_dir / "rig_calibration_blackouts.xml"
    ET.ElementTree(root).write(p, encoding="utf-8", xml_declaration=True)


def _write_roster_csv(out_dir):
    cols = [
        "fiscal_quarter", "business_days", "shift_hours_per_day",
        "dedicated_GEOTECH", "dedicated_STEEL_NDT", "dedicated_PRESSURE", "dedicated_METROLOGY",
        "permanent_floater_AB", "permanent_floater_CD",
        "supplemental_block_add_floater_AB", "supplemental_block_add_floater_CD",
        "floater_AB_disciplines", "floater_CD_disciplines",
    ]
    p = out_dir / "technician_cross_cert_roster.csv"
    with open(p, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for q in core.QUARTERS:
            prof = core.QUARTER_QUEUE_PROFILES[q]
            w.writerow({
                "fiscal_quarter": q,
                "business_days": "63",
                "shift_hours_per_day": "8.0",
                "dedicated_GEOTECH": str(prof["n_ded"][0]),
                "dedicated_STEEL_NDT": str(prof["n_ded"][1]),
                "dedicated_PRESSURE": str(prof["n_ded"][2]),
                "dedicated_METROLOGY": str(prof["n_ded"][3]),
                "permanent_floater_AB": str(prof["n_float_ab"]),
                "permanent_floater_CD": str(prof["n_float_cd"]),
                "supplemental_block_add_floater_AB": str(prof["block_float_add"][0]),
                "supplemental_block_add_floater_CD": str(prof["block_float_add"][1]),
                "floater_AB_disciplines": "GEOTECH,STEEL_NDT",
                "floater_CD_disciplines": "PRESSURE,METROLOGY",
            })


def _write_contract_pipeline_xlsx(out_dir):
    wb = openpyxl.Workbook()
    hdr_fill = PatternFill("solid", fgColor="2F3E46")
    sub_fill = PatternFill("solid", fgColor="E8ECEF")
    hdr_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1F2933")
    bold_font = Font(name="Calibri", size=10, bold=True, color="1F2933")
    thin = Side(style="thin", color="CBD2D9")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    # Sheet 1: Sector Cadence
    ws1 = wb.active
    ws1.title = "Sector Cadence"
    ws1.append(["Redrock Accredited Testing and Metrology Cooperative - Executed FY2028 Contract Cadence"])
    ws1["A1"].font = Font(name="Calibri", size=12, bold=True, color="2F3E46")
    ws1.append(["Scheduled accredited test campaigns per active physical client facility (FY2028 Q1-Q4, as-of 2027-06-30)"])
    ws1["A2"].font = Font(name="Calibri", size=10, italic=True, color="52606D")
    ws1.append([])
    headers1 = ["Sector Code", "FY28-Q1", "FY28-Q2", "FY28-Q3", "FY28-Q4", "Annual Campaigns / Facility"]
    ws1.append(headers1)
    for ci in range(1, 7):
        cell = ws1.cell(4, ci)
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center" if ci > 1 else "left")
        cell.border = bdr
    for r_i, sec in enumerate(core.SECTORS, start=5):
        row_vals = [sec] + [core.SECTOR_Q_CADENCE[sec][q] for q in core.QUARTERS]
        ws1.append(row_vals + ["=SUM(B%d:E%d)" % (r_i, r_i)])
        for ci in range(1, 7):
            c = ws1.cell(r_i, ci)
            c.font = bold_font if ci == 6 else body_font
            c.border = bdr
            if ci > 1:
                c.number_format = "0.00"
                c.alignment = Alignment(horizontal="right")
    ws1.freeze_panes = "A5"
    for col_i, w in enumerate([26, 12, 12, 12, 12, 26], start=1):
        ws1.column_dimensions[get_column_letter(col_i)].width = w

    # Sheet 2: Discipline Mix
    ws2 = wb.create_sheet("Discipline Mix")
    ws2.append(["Executed FY2028 Quarterly Testing Discipline Mix Shares"])
    ws2["A1"].font = Font(name="Calibri", size=12, bold=True, color="2F3E46")
    ws2.append(["Share of scheduled FY2028 campaign workload by accredited bench discipline"])
    ws2["A2"].font = Font(name="Calibri", size=10, italic=True, color="52606D")
    ws2.append([])
    headers2 = ["Fiscal Quarter", "GEOTECH", "STEEL_NDT", "PRESSURE", "METROLOGY", "Total Share"]
    ws2.append(headers2)
    for ci in range(1, 7):
        cell = ws2.cell(4, ci)
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center" if ci > 1 else "left")
        cell.border = bdr
    for r_i, q in enumerate(core.QUARTERS, start=5):
        mix = core.Q_DISC_MIX[q]
        ws2.append([q, mix[0], mix[1], mix[2], mix[3], "=SUM(B%d:E%d)" % (r_i, r_i)])
        for ci in range(1, 7):
            c = ws2.cell(r_i, ci)
            c.font = bold_font if ci == 6 else body_font
            c.border = bdr
            if ci > 1:
                c.number_format = "0.0%"
                c.alignment = Alignment(horizontal="right")
    ws2.freeze_panes = "A5"
    for col_i, w in enumerate([16, 13, 13, 13, 13, 13], start=1):
        ws2.column_dimensions[get_column_letter(col_i)].width = w

    # Sheet 3: Hub Contract Summary
    ws3 = wb.create_sheet("Hub Contract Summary")
    ws3.append(["Regional Hub Service Territory & Billing Schedule"])
    ws3["A1"].font = Font(name="Calibri", size=12, bold=True, color="2F3E46")
    ws3.append([])
    ws3.append(["Hub Code", "Facility Name", "Primary Metro", "State", "Billing Prefix", "Service Scope"])
    for ci in range(1, 7):
        cell = ws3.cell(3, ci)
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.border = bdr
    scopes = {
        "DEN": "Front Range DOT bridge, structural steel, geotechnical, and metrology",
        "SLC": "Intermountain industrial pressure, mining geotech, and utility calibration",
        "ABQ": "Southwest energy pressure vessels, pipeline NDT, and civil materials",
        "BOI": "Snake River infrastructure geotech, municipal water steel, and metrology",
    }
    for r_i, h in enumerate(core.HUBS, start=4):
        name, metro, st, _ = HUB_META[h]
        ws3.append([h, name, metro, st, "%s-XXXXX" % h, scopes[h]])
        for ci in range(1, 7):
            c = ws3.cell(r_i, ci)
            c.font = body_font
            c.border = bdr
            if r_i % 2 == 1:
                c.fill = sub_fill
    ws3.freeze_panes = "A4"
    for col_i, w in enumerate([12, 22, 18, 8, 15, 58], start=1):
        ws3.column_dimensions[get_column_letter(col_i)].width = w

    p = out_dir / "fy2028_contract_pipeline.xlsx"
    wb.save(p)
    postprocess.normalize_ooxml(
        str(p),
        creator="Priya Subramanian",
        last_by="Priya Subramanian",
        created="2027-06-22T15:14:00Z",
        modified="2027-06-22T17:42:00Z",
        title="FY2028 Executed Contract Pipeline & Mix Schedule",
        excel=True,
        company=ORG,
    )


def _write_contractor_agreement_docx(out_dir):
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Inches(0.85)
        sec.bottom_margin = Inches(0.85)
        sec.left_margin = Inches(0.9)
        sec.right_margin = Inches(0.9)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)

    p0 = doc.add_paragraph()
    r0 = p0.add_run("MASTER SUPPLEMENTAL STAFFING FRAMEWORK AGREEMENT (FY2028)")
    r0.bold = True
    r0.font.size = Pt(13.5)
    r0.font.color.rgb = RGBColor(0x2F, 0x3E, 0x46)

    meta = doc.add_paragraph()
    meta.add_run(
        "Parties: Redrock Accredited Testing and Metrology Cooperative (Redrock) and Mountain West Accredited "
        "Staffing Consortium, LLC\n"
        "Agreement Reference: RATMC-MSA-2028-04\n"
        "Executed Date: June 18, 2027\n"
        "Contract Period: Fiscal Year 2028 (July 1, 2027 through June 30, 2028)\n"
        "Procurement Lead: Gareth Penrose, Procurement and Staffing Lead"
    )

    def add_h(text):
        h = doc.add_paragraph()
        h.paragraph_format.space_before = Pt(10)
        h.paragraph_format.space_after = Pt(4)
        rr = h.add_run(text)
        rr.bold = True
        rr.font.size = Pt(11)
        rr.font.color.rgb = RGBColor(0x2F, 0x3E, 0x46)

    add_h("1. Supplemental Certified Technician Block Structure")
    doc.add_paragraph(
        "Under this agreement, Redrock may pre-commit zero (0), one (1), or two (2) discrete supplemental certified "
        "technician crew blocks in each fiscal quarter of FY2028 prior to the July FY2028 budget vote. Partial blocks "
        "are not available under the master rate card. Each committed block deploys one paired cross-certified floating "
        "technician pod assigned across Redrock's four accredited benches for the full 63-business-day quarter at "
        "8.0 direct shift-hours per business day, following the quarterly pod composition scheduled below and mirrored "
        "in the cooperative's FY2028 cross-certification roster schedule."
    )

    tbl = doc.add_table(rows=5, cols=5)
    tbl.style = "Table Grid"
    hdrs = ["Fiscal Quarter", "Floater AB Techs / Block", "Floater CD Techs / Block", "Nominal Shift-Hours / Block", "Quarterly Fee (USD)"]
    for ci, text in enumerate(hdrs):
        cell = tbl.cell(0, ci)
        cell.paragraphs[0].add_run(text).bold = True
    rows_d = [
        ("FY28-Q1 (Jul-Sep 2027)", "2", "1", "1,512", "$138,500"),
        ("FY28-Q2 (Oct-Dec 2027)", "1", "2", "1,512", "$141,200"),
        ("FY28-Q3 (Jan-Mar 2028)", "2", "2", "2,016", "$189,600"),
        ("FY28-Q4 (Apr-Jun 2028)", "2", "1", "1,512", "$138,500"),
    ]
    for ri, rd in enumerate(rows_d, start=1):
        for ci, val in enumerate(rd):
            tbl.cell(ri, ci).paragraphs[0].text = val

    add_h("2. Cross-Certification Pairing and Bench Dispatch Priority")
    doc.add_paragraph(
        "Floater AB technicians hold dual accreditation across Geotechnical Materials (GEOTECH) and Structural Steel "
        "Non-Destructive Testing (STEEL_NDT). Floater CD technicians hold dual accreditation across Industrial Pressure "
        "Vessels (PRESSURE) and Precision Calibration (METROLOGY). Within each day's shift, floating technician hours "
        "allocate dynamically across their certified discipline pair in proportion to pending bench backlog. During "
        "scheduled NIST rig calibration outages, floating pools supporting an affected discipline operate at reduced "
        "availability as recorded in the published FY2028 NIST rig calibration outage schedule."
    )
    doc.add_paragraph(
        "Per DOT and industrial safety contracts, campaigns tagged EMERGENCY_EXPEDITE receive non-preemptive front-of-queue "
        "priority ahead of STANDARD campaigns on every required discipline bench; an active bench test already in progress "
        "is never interrupted mid-run."
    )

    add_h("3. Pre-Commitment Rule for Quarterly Block Counts")
    doc.add_paragraph(
        "For each FY2028 quarter, Redrock pre-commits the smallest integer count of supplemental crew blocks in {0, 1, 2} "
        "sufficient to keep projected quarterly direct testing workload within the cooperative's sustainable five-business-day "
        "90th-percentile complete-campaign turnaround capacity. Specifically, if projected quarterly workload does not exceed "
        "permanent baseline SLA capacity, zero blocks are committed; if the workload excess above permanent baseline SLA "
        "capacity is positive and strictly smaller than one supplemental block's incremental SLA capacity yield, one block "
        "is committed; and if the workload excess equals or exceeds one supplemental block's incremental SLA capacity yield, "
        "two blocks are committed."
    )

    p = out_dir / "contractor_framework_agreement.docx"
    doc.save(p)
    postprocess.normalize_docx(
        str(p),
        creator="Gareth Penrose",
        last_by="Gareth Penrose",
        created="2027-06-18T14:22:00Z",
        modified="2027-06-18T16:08:00Z",
        revision=3,
        total_time=44,
        seed=202804,
        title="Master Supplemental Staffing Framework Agreement FY2028",
        company=ORG,
    )


def _write_staffing_memo_pdf(out_dir):
    """Plain business Operations Committee planning memo written via LibreOffice Writer (officepdf.build).
    Pins every business WHAT cleanly with zero algebraic formulas, zero numbered Section 3.1/3.2/3.3
    forecast target boilerplate, zero method hints, and zero model-selection contests."""
    st_title = ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=13, leading=16, spaceAfter=4, textColor=colors.HexColor("#2F3E46"))
    st_meta = ParagraphStyle("Meta", fontName="Helvetica", fontSize=8.8, leading=12, spaceAfter=8, textColor=colors.HexColor("#4A5568"))
    st_h = ParagraphStyle("H", fontName="Helvetica-Bold", fontSize=10.2, leading=13, spaceBefore=8, spaceAfter=3, textColor=colors.HexColor("#2F3E46"))
    st_b = ParagraphStyle("B", fontName="Helvetica", fontSize=9.1, leading=12.5, spaceAfter=5)

    story = [
        Paragraph("REDROCK ACCREDITED TESTING AND METROLOGY COOPERATIVE", st_title),
        Paragraph(
            "<b>MEMORANDUM</b><br/>"
            "<b>To:</b> Regional Operations Planning Desk and FY2028 Budget Committee<br/>"
            "<b>From:</b> Miriam Delgado, Director of Laboratory Operations<br/>"
            "<b>Date:</b> June 28, 2027 (Data Cut-Off: June 30, 2027)<br/>"
            "<b>Subject:</b> FY2028 Supplemental Certified Technician Block Pre-Commitment Basis",
            st_meta,
        ),
        Paragraph("Planning Window and Decision Scope", st_h),
        Paragraph(
            "Ahead of the July FY2028 budget vote, operations leadership must lock in quarterly supplemental certified "
            "technician crew block commitments for all four quarters of Fiscal Year 2028 (FY28-Q1: July-September 2027; "
            "FY28-Q2: October-December 2027; FY28-Q3: January-March 2028; FY28-Q4: April-June 2028). Each quarter spans "
            "63 operating business days at 8.0 direct shift-hours per technician-day across Redrock's four regional hubs "
            "(Denver Front Range, Salt Lake City Wasatch Bench, Albuquerque Sandia NDT, and Boise Treasure Valley). "
            "Commitments are integer crew pods (0, 1, or 2 supplemental blocks per quarter) under the executed FY2028 "
            "Master Supplemental Staffing Framework Agreement."
        , st_b),
        Paragraph("Active Client Facility Scope and Quarterly Campaign Intake", st_h),
        Paragraph(
            "FY2028 contract schedules bill on an active physical testing facility basis: each active physical operating "
            "site with an open FY2028 agreement generates its sector's executed quarterly campaign cadence as listed in "
            "the contract pipeline workbook. Facilities marked retired or closed prior to FY2028 are out of scope. "
            "Following our 2024 CRM migration, multiple regional hub LIMS extracts and corporate headquarters PO-box "
            "billing shells appear alongside operating yard accounts. Corporate headquarters billing shells do not "
            "represent separate physical testing sites and consolidate to their operating physical facility, while "
            "physically distinct regional yards, plants, or stations operated by the same parent organization are "
            "counted separately according to physical operating identity."
        , st_b),
        Paragraph("Quality Sampling Protocol and Direct Bench-Hours Basis", st_h),
        Paragraph(
            "Accredited client material-specification streams run under ISO 2859-1 / ANSI Z1.4 General Inspection Level II "
            "switching across Reduced, Normal, and Tightened inspection states, with sample sizes, acceptance criteria, "
            "effort multipliers, and Normal base direct bench-hours per discipline fixed in the cooperative's ISO 2859-1 "
            "protocol schedule. Each active accredited specification stream enters FY2028 from its closing June 30, 2027 "
            "inspection streak history and undergoes three scheduled lot inspections per quarter across FY2028. "
            "FY2028 quarterly direct bench-hours per campaign and Q2 Tightened inspection share should reflect current "
            "incoming supplier material quality as of the June 30, 2027 close alongside executed FY2028 quarterly "
            "discipline mixes."
        , st_b),
        Paragraph("Complete-Campaign Turnaround Service Standard and Benchmark Stress Load", st_h),
        Paragraph(
            "Client master service agreements specify a five-business-day (5.0 business days) 90th-percentile complete-campaign "
            "turnaround service level in every quarter. Turnaround is measured from campaign intake until every required "
            "discipline sub-lot clears its bench and the consolidated accreditation report is issued. To exclude quarter-boundary "
            "warm-up and end-of-quarter censoring distortion, quarterly 90th-percentile turnaround is evaluated over campaigns "
            "arriving on interior business days 6 through 57 inclusive (the 52 interior business days of each 63-day quarter). "
            "Each quarter's sustainable baseline SLA direct capacity is the maximum quarterly direct bench-hour workload "
            "the permanent dedicated and cross-trained floating roster can process while keeping 90th-percentile complete-campaign "
            "turnaround at or below 5.0 business days, accounting for scheduled NIST rig calibration outages and non-preemptive "
            "emergency expedite priority. For committee stress review of the winter peak, also report projected FY28-Q3 "
            "90th-percentile complete-campaign turnaround under the permanent baseline roster at a fixed benchmark load of "
            "8,600 direct bench-hours."
        , st_b),
        Paragraph("Quarterly Supplemental Block Commitment Rule", st_h),
        Paragraph(
            "Commit zero supplemental blocks in a quarter where permanent baseline SLA direct capacity meets or exceeds "
            "projected quarterly direct workload (reconciled quarterly campaigns multiplied by expected direct bench-hours "
            "per campaign). Commit one supplemental block where projected quarterly workload exceeds permanent baseline SLA "
            "capacity by a positive shortfall smaller than one supplemental crew block's incremental SLA capacity yield. "
            "Commit two supplemental blocks where the quarterly workload shortfall equals or exceeds one full supplemental "
            "crew block's incremental SLA capacity yield. Quarterly commitments are evaluated independently per quarter "
            "and summed across FY28-Q1 through FY28-Q4 for total FY2028 budget authorization."
        , st_b),
    ]
    p = out_dir / "fy2028_staffing_committee_memo.pdf"
    officepdf.build(
        str(p),
        story=story,
        title="FY2028 Supplemental Certified Technician Block Pre-Commitment Basis",
        author="Miriam Delgado",
        subject="FY2028 Laboratory Workload Planning and Turnaround SLA Basis",
        footer="Redrock Accredited Testing and Metrology Cooperative | Operations Planning Memo",
        created=dt.datetime(2027, 6, 28, 15, 30, 0, tzinfo=dt.timezone.utc),
        modified=dt.datetime(2027, 6, 28, 18, 12, 0, tzinfo=dt.timezone.utc),
        producer="LibreOffice 24.2",
        page_of=True,
    )


def _write_distractors(out_dir):
    rng = random.Random(20280509)
    # Realistic 56-person multi-hub staff pool (permanent, part-time, & historical alumni over 4 years),
    # completely disjoint from document authors (Miriam Delgado, Gareth Penrose, Priya Subramanian,
    # Ramiro Sandoval) and from chain-of-custody intake clerks.
    staff_roster = [
        ("Devon Vargas", "DEN"), ("Kendra Whitaker", "DEN"), ("Tomas Nissen", "DEN"), ("Nadia Choudhury", "DEN"),
        ("Colin Baird", "DEN"), ("Hector Espinoza", "DEN"), ("Sylvia Rasmussen", "DEN"), ("Owen Galloway", "DEN"),
        ("Anika Bhatt", "DEN"), ("Joel Keller", "DEN"), ("Maren Olsen", "DEN"), ("Darius Boone", "DEN"),
        ("Claire Hofstetter", "DEN"), ("Keiko Fujimoto", "DEN"), ("Victor Salgado", "DEN"), ("Hannah Pruitt", "DEN"),
        ("Terrence Odom", "SLC"), ("Marisol Fuentes", "SLC"), ("Caleb Sorenson", "SLC"), ("Tessa Holbrook", "SLC"),
        ("Rafael Dominguez", "SLC"), ("Brianna Kimball", "SLC"), ("Gideon Park", "SLC"), ("Nolan McAllister", "SLC"),
        ("Elena Popescu", "SLC"), ("Jordyn Christensen", "SLC"), ("Malcolm Greer", "SLC"), ("Avery Lind", "SLC"),
        ("Preston Hatch", "SLC"), ("Sonia Velasquez", "SLC"), ("Mateo Lucero", "ABQ"), ("Valerie Yazzie", "ABQ"),
        ("Adrian Trujillo", "ABQ"), ("Camille Archuleta", "ABQ"), ("Dominic Baca", "ABQ"), ("Lydia Pacheco", "ABQ"),
        ("Serena Tafoya", "ABQ"), ("Rory Quintana", "ABQ"), ("Isabelle Romero", "ABQ"), ("Garrett Vigil", "ABQ"),
        ("Denise Herrera", "ABQ"), ("Bram Ortiz", "ABQ"), ("Talia Zamora", "ABQ"), ("Wesley Tsosie", "ABQ"),
        ("Grant Callister", "BOI"), ("Fiona McBride", "BOI"), ("Eliot Sanderson", "BOI"), ("Corinne Vance", "BOI"),
        ("Shane Prescott", "BOI"), ("Paige Lindstrom", "BOI"), ("Trevor Holliday", "BOI"), ("Audrey Beckwith", "BOI"),
        ("Bret Hargrave", "BOI"), ("Kayla Stoddard", "BOI"), ("Landon Meyer", "BOI"), ("Jillian Ross", "BOI"),
    ]

    # 1. archived_cert_renewals.csv (realistic biennial renewals per staff/credential track, ~8.5% missing audit ref)
    cert_start = dt.date(2023, 7, 10)
    cert_end = dt.date(2027, 6, 24)
    cert_rows = []
    for sname, shub in staff_roster:
        n_tracks = rng.choice([2, 3, 4, 5])
        tracks = rng.sample(CERT_COURSES, n_tracks)
        for prog, track in tracks:
            d_c = cert_start + dt.timedelta(days=rng.randint(0, 710))
            while d_c <= cert_end:
                d_op = d_c
                while not _is_operating_day(d_op):
                    d_op -= dt.timedelta(days=1)
                if d_op >= cert_start:
                    cert_rows.append({
                        "staff_name": sname,
                        "hub_code": shub,
                        "credential_program": prog,
                        "program_track": track,
                        "completion_date": d_op.isoformat(),
                        "validity_months": "24",
                        "ce_hours": "%.1f" % rng.choice([4.0, 6.0, 8.0, 12.0, 16.0]),
                        "provider_fee_usd": "%.2f" % rng.uniform(185.0, 640.0),
                        "audit_stamp_ref": "" if rng.random() < 0.085 else ("AC-%04d" % rng.randint(1100, 9890)),
                    })
                d_c = d_c + dt.timedelta(days=rng.randint(685, 745))
    rng.shuffle(cert_rows)
    c_nums = rng.sample(range(10400, 99100), len(cert_rows))
    cols = [
        "renewal_id", "staff_name", "hub_code", "credential_program", "program_track",
        "completion_date", "validity_months", "ce_hours", "provider_fee_usd", "audit_stamp_ref",
    ]
    with open(out_dir / "archived_cert_renewals.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for i, rec in enumerate(cert_rows):
            rec["renewal_id"] = "CRT-%05d" % c_nums[i]
            w.writerow({c: rec[c] for c in cols})

    # 2. safety_training_completions.ndjson (realistic annual safety modules per staff member, ~7.4% missing signoff)
    s_start = dt.date(2024, 7, 5)
    s_end = dt.date(2027, 6, 25)
    saf_rows = []
    for sname, shub in staff_roster:
        n_mods = rng.choice([3, 4, 5, 6])
        mods = rng.sample(SAFETY_MODULES, n_mods)
        for mod in mods:
            d_s = s_start + dt.timedelta(days=rng.randint(0, 355))
            while d_s <= s_end:
                d_op = d_s
                while not _is_operating_day(d_op):
                    d_op -= dt.timedelta(days=1)
                if d_op >= s_start:
                    saf_rows.append({
                        "employee_name": sname,
                        "hub_code": shub,
                        "module_code": mod,
                        "completed_date": d_op.isoformat(),
                        "quiz_score_pct": round(rng.uniform(84.0, 100.0), 1),
                        "supervisor_signoff": None if rng.random() < 0.074 else rng.choice(SAFETY_SUPERVISORS),
                    })
                d_s = d_s + dt.timedelta(days=rng.randint(345, 385))
    rng.shuffle(saf_rows)
    s_nums = rng.sample(range(20100, 99400), len(saf_rows))
    with open(out_dir / "safety_training_completions.ndjson", "w", encoding="utf-8") as fh:
        for i, rec in enumerate(saf_rows):
            out_rec = {"record_id": "SAF-%05d" % s_nums[i]}
            out_rec.update(rec)
            fh.write(json.dumps(out_rec) + "\n")


# ---------------------------------------------------------------------------
# Standalone Golden Script Template (reads ONLY target/, zero dependency on core.py)
# ---------------------------------------------------------------------------
GOLDEN_SCRIPT_SRC = r'''#!/usr/bin/env python3
"""Redrock Accredited Testing and Metrology Cooperative -- FY2028 Workload & Staffing Forecast.

Standalone reproducible forecast reproducing all three independent analytical workstreams
and the FY2028 Q1-Q4 supplemental certified technician block commitment strictly from the
shipped operational files under target/.

Usage:
  python3 redrock_fy2028_forecast.py [--target <path_to_target_dir>] [--json-out <path>]
"""
import argparse
import csv
import difflib
import json
import math
import random
import xml.etree.ElementTree as ET
from collections import defaultdict, deque
from pathlib import Path

import openpyxl

QUARTERS = ("FY28-Q1", "FY28-Q2", "FY28-Q3", "FY28-Q4")
DISCIPLINES = ("GEOTECH", "STEEL_NDT", "PRESSURE", "METROLOGY")
Q3_BENCHMARK_LOAD_HRS = 8600.0
DEFAULT_SIM_SEED = 202905  # CRN seed for coupled Fork-Join block-bootstrap replay


def haversine_mi(lat1, lon1, lat2, lon2):
    r = 3958.7613
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    return 2.0 * r * math.asin(min(1.0, math.sqrt(a)))


def betaln(a, b):
    return math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)


def gauss_legendre(n):
    xs, ws = [], []
    m = (n + 1) // 2
    for i in range(1, m + 1):
        z = math.cos(math.pi * (i - 0.25) / (n + 0.5))
        for _ in range(25):
            p1, p2 = 1.0, 0.0
            for j in range(1, n + 1):
                p3, p2 = p2, p1
                p1 = ((2.0 * j - 1.0) * z * p2 - (j - 1.0) * p3) / j
            pp = n * (z * p1 - p2) / (z * z - 1.0)
            z1 = z
            z = z1 - p1 / pp
            if abs(z - z1) < 1e-14:
                break
        w = 2.0 / ((1.0 - z * z) * pp * pp)
        xs.append(-z)
        ws.append(w)
        if i != n + 1 - i:
            xs.append(z)
            ws.append(w)
    pairs = sorted(zip(xs, ws))
    return [p[0] for p in pairs], [p[1] for p in pairs]


def nelder_mead_2d(fn, x0, step=0.25, maxiter=220, tol=1e-6):
    p0 = [float(x0[0]), float(x0[1])]
    p1 = [p0[0] + step, p0[1]]
    p2 = [p0[0], p0[1] + step]
    simp = [(fn(p0), p0), (fn(p1), p1), (fn(p2), p2)]
    for _ in range(maxiter):
        simp.sort(key=lambda t: t[0])
        if simp[2][0] - simp[0][0] < tol:
            break
        c0 = 0.5 * (simp[0][1][0] + simp[1][1][0])
        c1 = 0.5 * (simp[0][1][1] + simp[1][1][1])
        xr = [2.0 * c0 - simp[2][1][0], 2.0 * c1 - simp[2][1][1]]
        fr = fn(xr)
        if simp[0][0] <= fr < simp[1][0]:
            simp[2] = (fr, xr)
        elif fr < simp[0][0]:
            xe = [c0 + 2.0 * (xr[0] - c0), c1 + 2.0 * (xr[1] - c1)]
            fe = fn(xe)
            simp[2] = (fe, xe) if fe < fr else (fr, xr)
        else:
            xc = [c0 + 0.5 * (simp[2][1][0] - c0), c1 + 0.5 * (simp[2][1][1] - c1)]
            fc = fn(xc)
            if fc < simp[2][0]:
                simp[2] = (fc, xc)
            else:
                b0, b1 = simp[0][1]
                for idx in (1, 2):
                    nx = [b0 + 0.5 * (simp[idx][1][0] - b0), b1 + 0.5 * (simp[idx][1][1] - b1)]
                    simp[idx] = (fn(nx), nx)
    simp.sort(key=lambda t: t[0])
    return simp[0][1]


def percentile(vals, q):
    sv = sorted(vals)
    if not sv:
        return 0.0
    pos = (q / 100.0) * (len(sv) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(sv) - 1)
    frac = pos - lo
    return sv[lo] * (1.0 - frac) + sv[hi] * frac


def poisson_draw(rng, lam):
    if lam <= 0.0:
        return 0
    if lam < 30.0:
        L = math.exp(-lam)
        k, p = 0, 1.0
        while True:
            k += 1
            p *= rng.random()
            if p <= L:
                return k - 1
    return max(0, int(round(rng.gauss(lam, math.sqrt(lam)))))


def sample_discrete(rng, probs):
    u = rng.random()
    acc = 0.0
    for i, pr in enumerate(probs):
        acc += pr
        if u <= acc:
            return i
    return len(probs) - 1


def sample_without_replacement(rng, k, probs):
    avail = [0, 1, 2, 3]
    w = list(probs)
    out = []
    for _ in range(k):
        s = sum(w)
        u = rng.random() * s
        acc = 0.0
        pick = len(avail) - 1
        for i, wi in enumerate(w):
            acc += wi
            if u <= acc:
                pick = i
                break
        out.append(avail.pop(pick))
        w.pop(pick)
    return out


# ---------------------------------------------------------------------------
# Load pinned operational parameters from target/ schedules
# ---------------------------------------------------------------------------
def load_schedules(tdir):
    wb = openpyxl.load_workbook(tdir / "fy2028_contract_pipeline.xlsx", data_only=True)
    ws_cad = wb["Sector Cadence"]
    sector_cadence = {}
    for row in ws_cad.iter_rows(min_row=5, max_row=8, values_only=True):
        sector_cadence[str(row[0]).strip()] = {
            "FY28-Q1": float(row[1]),
            "FY28-Q2": float(row[2]),
            "FY28-Q3": float(row[3]),
            "FY28-Q4": float(row[4]),
        }
    ws_mix = wb["Discipline Mix"]
    q_disc_mix = {}
    for row in ws_mix.iter_rows(min_row=5, max_row=8, values_only=True):
        q_disc_mix[str(row[0]).strip()] = tuple(float(row[i]) for i in range(1, 5))

    iso_root = ET.parse(tdir / "iso2859_protocol_schedule.xml").getroot()
    iso_n, iso_c, iso_mult = {}, {}, {}
    for reg in iso_root.findall("./inspection_regimes/regime"):
        nm = reg.attrib["name"]
        iso_n[nm] = int(reg.attrib["sample_size_n"])
        iso_c[nm] = int(reg.attrib["acceptance_limit_c"])
        iso_mult[nm] = float(reg.attrib["effort_multiplier"])
    base_hours = {}
    for de in iso_root.findall("./base_normal_direct_hours/discipline"):
        base_hours[de.attrib["code"]] = float(de.attrib["normal_direct_bench_hours"])
    lots_per_q = int(iso_root.find("./switching_rules/forecast_cadence").attrib["lots_per_stream_per_quarter"])

    bo_root = ET.parse(tdir / "rig_calibration_blackouts.xml").getroot()
    blackouts = {q: [] for q in QUARTERS}
    for we in bo_root.findall("./scheduled_windows/window"):
        q = we.attrib["fiscal_quarter"]
        d0 = int(we.attrib["day_start_1idx"]) - 1
        d1 = int(we.attrib["day_end_1idx"])
        discs = tuple(DISCIPLINES.index(x.strip()) for x in we.attrib["affected_disciplines"].split(","))
        drop_ded = float(we.attrib["dedicated_capacity_drop_fraction"])
        drop_flt = float(we.attrib["paired_floater_drop_fraction"])
        blackouts[q].append((d0, d1, discs, drop_ded, drop_flt))

    roster = {}
    with open(tdir / "technician_cross_cert_roster.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            q = r["fiscal_quarter"]
            roster[q] = {
                "business_days": int(r["business_days"]),
                "shift_hours": float(r["shift_hours_per_day"]),
                "n_ded": [int(r["dedicated_" + d]) for d in DISCIPLINES],
                "n_float_ab": int(r["permanent_floater_AB"]),
                "n_float_cd": int(r["permanent_floater_CD"]),
                "block_add_ab": int(r["supplemental_block_add_floater_AB"]),
                "block_add_cd": int(r["supplemental_block_add_floater_CD"]),
            }

    return {
        "sector_cadence": sector_cadence,
        "q_disc_mix": q_disc_mix,
        "iso_n": iso_n,
        "iso_c": iso_c,
        "iso_mult": iso_mult,
        "base_hours": base_hours,
        "lots_per_q": lots_per_q,
        "blackouts": blackouts,
        "roster": roster,
    }


# ---------------------------------------------------------------------------
# Step 1: Signed-Graph Conflict Entity Resolution & FY2028 Campaign Intake
# ---------------------------------------------------------------------------
def build_step1_graph(tdir):
    active_accts = {}
    with open(tdir / "hub_registry_extracts.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["account_status"] == "ACTIVE":
                active_accts[r["account_id"]] = r

    # Collect physical evidence from chain_of_custody_manifests.tsv & registry
    acct_permits = defaultdict(set)
    acct_serials = defaultdict(set)
    date_drops = defaultdict(list)  # pickup_date -> [(account_id, lat, lon)]
    has_custody = set()

    for aid, r in active_accts.items():
        if r["permit_ref"].strip():
            acct_permits[aid].add(r["permit_ref"].strip())
        if r["asset_serial_prefix"].strip():
            acct_serials[aid].add(r["asset_serial_prefix"].strip())

    with open(tdir / "chain_of_custody_manifests.tsv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            aid = r["account_id"]
            if aid not in active_accts:
                continue
            has_custody.add(aid)
            if r["permit_ref"].strip():
                acct_permits[aid].add(r["permit_ref"].strip())
            if r["asset_serial_prefix"].strip():
                acct_serials[aid].add(r["asset_serial_prefix"].strip())
            date_drops[r["pickup_date"]].append((aid, float(r["gps_lat"]), float(r["gps_lon"])))

    # Block on first two normalized tokens + sector_code to build candidate pairs cleanly
    blocks = defaultdict(list)
    for aid, r in active_accts.items():
        toks = r["legal_account_name"].lower().split()
        key = (" ".join(toks[:2]), r["sector_code"])
        blocks[key].append(aid)

    # Index simultaneous drop-offs only within candidate blocks for speed
    block_of = {}
    for bk, aids in blocks.items():
        for aid in aids:
            block_of[aid] = bk

    sim_pair_dist = {}
    for d_str, drops in date_drops.items():
        by_bk = defaultdict(list)
        for aid, lat, lon in drops:
            by_bk[block_of[aid]].append((aid, lat, lon))
        for bk, items in by_bk.items():
            if len(items) < 2:
                continue
            for i in range(len(items)):
                u, lat1, lon1 = items[i]
                for j in range(i + 1, len(items)):
                    v, lat2, lon2 = items[j]
                    if u == v:
                        continue
                    pk = (u, v) if u < v else (v, u)
                    dist = haversine_mi(lat1, lon1, lat2, lon2)
                    if dist > sim_pair_dist.get(pk, 0.0):
                        sim_pair_dist[pk] = dist

    pos_edges = []
    conflict_edges = []
    for bk, aids in blocks.items():
        aids_s = sorted(aids)
        for i in range(len(aids_s)):
            u = aids_s[i]
            nu = active_accts[u]["legal_account_name"].lower()
            pu, su = acct_permits[u], acct_serials[u]
            for j in range(i + 1, len(aids_s)):
                v = aids_s[j]
                nv = active_accts[v]["legal_account_name"].lower()
                sim = difflib.SequenceMatcher(None, nu, nv).ratio()
                if sim >= 0.72:
                    pos_edges.append((u, v, sim))
                pv, sv = acct_permits[v], acct_serials[v]
                if pu and pv and not (pu & pv):
                    conflict_edges.append((u, v, "permit", 0.0))
                if su and sv and not (su & sv):
                    conflict_edges.append((u, v, "serial_block", 0.0))
                dist = sim_pair_dist.get((u, v), 0.0)
                if dist >= 60.0:
                    conflict_edges.append((u, v, "simultaneous_county", dist))

    return {
        "active_accts": active_accts,
        "has_custody": has_custody,
        "acct_permits": acct_permits,
        "pos_edges": pos_edges,
        "conflict_edges": conflict_edges,
    }


def _uf(node_ids, edges):
    parent = {u: u for u in node_ids}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for u, v in edges:
        ru, rv = find(u), find(v)
        if ru != rv:
            parent[ru] = rv
    comps = defaultdict(list)
    for u in node_ids:
        comps[find(u)].append(u)
    return list(comps.values())


def resolve_step1(graph, sector_cadence, mode="golden", tau_pos=0.80, min_dist_mi=95.0, algo="local_search"):
    accts = graph["active_accts"]
    has_custody = graph["has_custody"]
    node_ids = sorted(accts.keys())

    # Full physical conflict graph for audit closure check
    all_neg = defaultdict(set)
    for u, v, kind, dist in graph["conflict_edges"]:
        if kind in ("permit", "serial_block") or (kind == "simultaneous_county" and dist >= min_dist_mi):
            all_neg[u].add(v)
            all_neg[v].add(u)

    def summarize(clusters):
        A_q = {q: 0.0 for q in QUARTERS}
        by_sec = defaultdict(int)
        by_hub = defaultdict(int)
        bad = 0
        for comp in clusters:
            cset = set(comp)
            if any(bool(all_neg[u] & cset) for u in comp):
                bad += 1
            sec_w = defaultdict(int)
            hub_w = defaultdict(int)
            for aid in comp:
                w = 3 if aid in has_custody else 1
                sec_w[accts[aid]["sector_code"]] += w
                hub_w[accts[aid]["hub_code"]] += w
            sec = max(sec_w, key=sec_w.get)
            hub = max(hub_w, key=hub_w.get)
            by_sec[sec] += 1
            by_hub[hub] += 1
            for q in QUARTERS:
                A_q[q] += sector_cadence[sec][q]
        return {
            "active_sites": len(clusters),
            "A_q": A_q,
            "conflict_rate": bad / max(len(clusters), 1),
            "by_sector": dict(by_sec),
            "by_hub": dict(by_hub),
        }

    if mode == "exact_dedup":
        groups = defaultdict(list)
        for aid in node_ids:
            r = accts[aid]
            groups[(r["legal_account_name"].strip().lower(), r["postal_code"].strip())].append(aid)
        return summarize(list(groups.values()))

    if mode == "union_find":
        edges = [(u, v) for u, v, s in graph["pos_edges"] if s >= tau_pos]
        return summarize(_uf(node_ids, edges))

    if mode == "permit_only_split":
        edges = [(u, v) for u, v, s in graph["pos_edges"] if s >= tau_pos]
        out = []
        for comp in _uf(node_ids, edges):
            perms = {next(iter(graph["acct_permits"][u])) for u in comp if graph["acct_permits"][u]}
            if len(perms) <= 1:
                out.append(comp)
            else:
                buckets = defaultdict(list)
                nulls = []
                for u in comp:
                    if graph["acct_permits"][u]:
                        buckets[next(iter(graph["acct_permits"][u]))].append(u)
                    else:
                        nulls.append(u)
                biggest = max(buckets, key=lambda k: len(buckets[k]))
                buckets[biggest].extend(nulls)
                out.extend(buckets.values())
        return summarize(out)

    # Signed-graph conflict-constrained correlation clustering + bridge reassignment
    pos_adj = defaultdict(dict)
    for u, v, s in graph["pos_edges"]:
        if s >= tau_pos:
            pos_adj[u][v] = s
            pos_adj[v][u] = s
    raw_comps = _uf(node_ids, [(u, v) for u, v, s in graph["pos_edges"] if s >= tau_pos])

    resolved = []
    for comp in raw_comps:
        if len(comp) == 1:
            resolved.append(comp)
            continue
        comp_set = set(comp)
        if not any(bool(all_neg[u] & comp_set) for u in comp):
            resolved.append(comp)
            continue

        non_bridge, bridges = [], []
        for u in comp:
            nbrs = [w for w in pos_adj[u] if w in comp_set]
            bridges_conflict = False
            for a_i in range(len(nbrs)):
                for b_i in range(a_i + 1, len(nbrs)):
                    if nbrs[b_i] in all_neg[nbrs[a_i]]:
                        bridges_conflict = True
                        break
                if bridges_conflict:
                    break
            if bridges_conflict and not (all_neg[u] & comp_set) and (u not in has_custody):
                bridges.append(u)
            else:
                non_bridge.append(u)

        sub_clusters = []
        if algo == "pivot":
            order = sorted(non_bridge, key=lambda u: (-sum(pos_adj[u].get(w, 0.0) for w in non_bridge), u))
            unassigned = set(order)
            for p_node in order:
                if p_node not in unassigned:
                    continue
                cl = [p_node]
                unassigned.remove(p_node)
                cands = sorted(
                    [w for w in list(unassigned) if w in pos_adj[p_node] and w not in all_neg[p_node]],
                    key=lambda w: (-pos_adj[p_node][w], w),
                )
                for w in cands:
                    if all(w not in all_neg[m] for m in cl):
                        cl.append(w)
                        unassigned.remove(w)
                sub_clusters.append(cl)
        else:
            nb_edges = []
            nb_set = set(non_bridge)
            for u in non_bridge:
                for v, s in pos_adj[u].items():
                    if v in nb_set and u < v and v not in all_neg[u]:
                        nb_edges.append((s, u, v))
            nb_edges.sort(reverse=True)
            cl_of = {u: i for i, u in enumerate(non_bridge)}
            members_of = {i: [u] for i, u in enumerate(non_bridge)}
            for s, u, v in nb_edges:
                cu, cv = cl_of[u], cl_of[v]
                if cu == cv:
                    continue
                mu, mv = members_of[cu], members_of[cv]
                if any(y in all_neg[x] for x in mu for y in mv):
                    continue
                if algo == "avg_link":
                    avg_s = sum(pos_adj[x].get(y, 0.0) for x in mu for y in mv) / (len(mu) * len(mv))
                    if avg_s < tau_pos - 0.04:
                        continue
                for y in mv:
                    cl_of[y] = cu
                mu.extend(mv)
                del members_of[cv]
            sub_clusters = list(members_of.values())

        for b in bridges:
            if not sub_clusters:
                sub_clusters.append([b])
                continue
            best_ci = max(
                range(len(sub_clusters)),
                key=lambda ci: (
                    max((pos_adj[b].get(m, 0.0) for m in sub_clusters[ci]), default=0.0),
                    sum(pos_adj[b].get(m, 0.0) for m in sub_clusters[ci]),
                ),
            )
            sub_clusters[best_ci].append(b)
        resolved.extend(sub_clusters)

    return summarize(resolved)


# ---------------------------------------------------------------------------
# Step 2: Hierarchical Specimen-Level Beta-Binomial ISO 2859-1 OC Switching
# ---------------------------------------------------------------------------
def build_iso_machine(iso_mult):
    states = [("R", 0, 0), ("N", 0, 0)]
    queue = [("N", 0, 0)]
    seen = set(states)
    while queue:
        reg, cl, mask = queue.pop(0)
        if reg != "N":
            continue
        nxt_p = ("R", 0, 0) if (cl + 1 >= 10 and mask == 0) else ("N", min(cl + 1, 9), (mask << 1) & 0xF)
        if nxt_p not in seen:
            seen.add(nxt_p)
            states.append(nxt_p)
            queue.append(nxt_p)
        nxt_f = ("T", 0, 0) if bin(mask).count("1") >= 1 else ("N", 0, ((mask << 1) | 1) & 0xF)
        if nxt_f not in seen:
            seen.add(nxt_f)
            states.append(nxt_f)
            if nxt_f[0] == "N":
                queue.append(nxt_f)
    for tc in range(5):
        st = ("T", tc, 0)
        if st not in seen:
            seen.add(st)
            states.append(st)
    idx = {s: i for i, s in enumerate(states)}
    n_s = len(states)
    pass_to, fail_to, reg_id, eff_mult = [0] * n_s, [0] * n_s, [0] * n_s, [0.0] * n_s
    for i, (reg, cl, mask) in enumerate(states):
        if reg == "R":
            reg_id[i], eff_mult[i] = 0, iso_mult["REDUCED"]
            pass_to[i], fail_to[i] = idx[("R", 0, 0)], idx[("N", 0, 1)]
        elif reg == "N":
            reg_id[i], eff_mult[i] = 1, iso_mult["NORMAL"]
            pass_to[i] = idx[("R", 0, 0)] if (cl + 1 >= 10 and mask == 0) else idx[("N", min(cl + 1, 9), (mask << 1) & 0xF)]
            fail_to[i] = idx[("T", 0, 0)] if bin(mask).count("1") >= 1 else idx[("N", 0, ((mask << 1) | 1) & 0xF)]
        else:
            reg_id[i], eff_mult[i] = 2, iso_mult["TIGHTENED"]
            pass_to[i] = idx[("N", 0, 0)] if (cl + 1 >= 5) else idx[("T", cl + 1, 0)]
            fail_to[i] = idx[("T", 0, 0)]
    return states, idx, pass_to, fail_to, reg_id, eff_mult


def load_step2_streams(tdir, iso_machine):
    _, idx, pass_to, fail_to, reg_id, _ = iso_machine
    by_stream = defaultdict(list)
    with open(tdir / "qa_lot_inspections.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["stream_status"] != "ACTIVE":
                continue
            by_stream[r["spec_stream_id"]].append(r)

    records = []
    hist_all_reg_counts = {d: [0, 0, 0] for d in DISCIPLINES}
    hist_all_reg_fails = {d: [0, 0, 0] for d in DISCIPLINES}
    post_lot_counts = {d: 0 for d in DISCIPLINES}
    post_lot_fails = {d: 0 for d in DISCIPLINES}
    fy27_hours = {d: [] for d in DISCIPLINES}
    fy27_tight_flags = {d: [] for d in DISCIPLINES}

    for sid, lots in sorted(by_stream.items()):
        lots.sort(key=lambda r: (int(r["lot_seq"]), r["inspection_date"]))
        disc = lots[0]["discipline"]
        st = idx[("N", 0, 0)]
        pre_n = pre_k = post_n = post_k = 0
        for r in lots:
            dt_s = r["inspection_date"]
            is_post = dt_s >= "2027-01-01"
            is_fy27 = "2026-07-01" <= dt_s <= "2027-06-30"
            n_sp = int(r["specimens_tested"])
            k_def = int(r["nonconforming_specimens"])
            failed = 1 if r["lot_disposition"] == "FAIL" else 0
            rid = reg_id[st]
            hist_all_reg_counts[disc][rid] += 1
            hist_all_reg_fails[disc][rid] += failed
            if is_post:
                post_n += n_sp
                post_k += k_def
                post_lot_counts[disc] += 1
                post_lot_fails[disc] += failed
            else:
                pre_n += n_sp
                pre_k += k_def
            if is_fy27:
                fy27_hours[disc].append(float(r["direct_bench_hours"]))
                fy27_tight_flags[disc].append(1.0 if rid == 2 else 0.0)
            st = fail_to[st] if failed else pass_to[st]
        records.append({
            "spec_stream_id": sid, "discipline": disc,
            "pre_n": pre_n, "pre_k": pre_k, "post_n": post_n, "post_k": post_k,
            "end_state": st,
        })
    return {
        "records": records,
        "hist_all_reg_counts": hist_all_reg_counts,
        "hist_all_reg_fails": hist_all_reg_fails,
        "post_lot_counts": post_lot_counts,
        "post_lot_fails": post_lot_fails,
        "fy27_hours": fy27_hours,
        "fy27_tight_flags": fy27_tight_flags,
    }


def _fit_beta_binomial(k_list, n_list, method="mle"):
    pairs = [(float(k), float(n)) for k, n in zip(k_list, n_list) if n > 0]
    tot_n = sum(n for _, n in pairs)
    m = sum(k for k, _ in pairs) / max(tot_n, 1.0)
    v_obs = sum((n / tot_n) * ((k / n - m) ** 2) for k, n in pairs)
    v_bin = m * (1.0 - m) * sum((1.0 / tot_n) for _, _ in pairs)
    v_true = max(v_obs - v_bin, 1e-5)
    s_mom = max(min(m * (1.0 - m) / v_true - 1.0, 200.0), 1.5)
    a_mom = max(m * s_mom, 0.15)
    b_mom = max((1.0 - m) * s_mom, 1.0)
    if method == "mom":
        return a_mom, b_mom

    def nll(params):
        la, lb = params
        if la < -4.0 or la > 5.0 or lb < -2.0 or lb > 6.5:
            return 1e12
        a, b = math.exp(la), math.exp(lb)
        bl0 = betaln(a, b)
        return -sum(betaln(k + a, n - k + b) - bl0 for k, n in pairs)

    best = nelder_mead_2d(nll, [math.log(a_mom), math.log(b_mom)])
    return math.exp(best[0]), math.exp(best[1])


def _gl_beta_quadrature(alpha, beta_p, n_nodes=24):
    x_gl, w_gl = gauss_legendre(n_nodes)
    nodes, wts = [], []
    bl = betaln(alpha, beta_p)
    for x, w in zip(x_gl, w_gl):
        u = 0.5 * (x + 1.0)
        th = max(1e-7, min(1.0 - 1e-7, u * u))
        lp = (alpha - 1.0) * math.log(th) + (beta_p - 1.0) * math.log(1.0 - th) - bl
        nodes.append(th)
        wts.append(math.exp(max(-700.0, lp)) * 2.0 * u * 0.5 * w)
    s = sum(wts)
    return (nodes, [w / s for w in wts]) if s > 0 else ([alpha / (alpha + beta_p)], [1.0])


def solve_step2(s2_data, sched, iso_machine, mode="golden", fit_method="mle", n_quad=24):
    states, _, pass_to, fail_to, reg_id, eff_mult = iso_machine
    n_s = len(states)
    iso_n, iso_c = sched["iso_n"], sched["iso_c"]
    base_h = sched["base_hours"]
    lots_per_q = sched["lots_per_q"]

    def oc_probs(th):
        t = max(1e-9, min(1.0 - 1e-9, float(th)))
        q = 1.0 - t
        pr = 1.0 - q ** iso_n["REDUCED"]
        pn = 1.0 - (q ** iso_n["NORMAL"]) - iso_n["NORMAL"] * t * (q ** (iso_n["NORMAL"] - 1))
        pt = 1.0 - (q ** iso_n["TIGHTENED"]) - iso_n["TIGHTENED"] * t * (q ** (iso_n["TIGHTENED"] - 1))
        return pr, pn, pt

    def q_tables(pr, pn, pt):
        ps = (pr, pn, pt)
        mult_st = [[0.0, 0.0, 0.0, 0.0] for _ in range(n_s)]
        tight_st = [[0.0, 0.0, 0.0, 0.0] for _ in range(n_s)]
        cur_m = list(eff_mult)
        cur_t = [1.0 if reg_id[i] == 2 else 0.0 for i in range(n_s)]
        for li in range(4 * lots_per_q):
            qi = li // lots_per_q
            for s in range(n_s):
                mult_st[s][qi] += cur_m[s] / lots_per_q
                tight_st[s][qi] += cur_t[s] / lots_per_q
            nxt_m, nxt_t = [0.0] * n_s, [0.0] * n_s
            for s in range(n_s):
                pf = ps[reg_id[s]]
                nxt_m[s] = (1.0 - pf) * cur_m[pass_to[s]] + pf * cur_m[fail_to[s]]
                nxt_t[s] = (1.0 - pf) * cur_t[pass_to[s]] + pf * cur_t[fail_to[s]]
            cur_m, cur_t = nxt_m, nxt_t
        return mult_st, tight_st

    by_disc = defaultdict(list)
    for r in s2_data["records"]:
        by_disc[r["discipline"]].append(r)

    disc_q_hours, disc_q_tight, disc_diag = {}, {}, {}
    for d in DISCIPLINES:
        drecs = by_disc[d]
        n_d = max(len(drecs), 1)
        h0 = base_h[d]
        end_c = [0.0] * n_s
        for r in drecs:
            end_c[r["end_state"]] += 1.0 / n_d
        pre_rate = sum(r["pre_k"] for r in drecs) / max(sum(r["pre_n"] for r in drecs), 1.0)
        post_rate = sum(r["post_k"] for r in drecs) / max(sum(r["post_n"] for r in drecs), 1.0)
        kappa_hat = max(0.7, min(2.5, post_rate / max(pre_rate, 1e-6)))
        disc_diag[d] = {"streams": len(drecs), "pre_defect_rate": pre_rate, "post_defect_rate": post_rate, "shift_mult": kappa_hat}

        if mode == "fy27_flat":
            # Consistent empirical FY2027 (2026-07-01 to 2027-06-30) discipline averages
            mh = sum(s2_data["fy27_hours"][d]) / max(len(s2_data["fy27_hours"][d]), 1)
            mt_sh = sum(s2_data["fy27_tight_flags"][d]) / max(len(s2_data["fy27_tight_flags"][d]), 1)
            disc_q_hours[d] = [mh] * 4
            disc_q_tight[d] = [mt_sh] * 4
            continue

        if mode == "constant_p_markov":
            # Empirical H2 FY2027 (>= 2027-01-01) discipline lot-failure rate plugged homogeneously into all regimes
            p_h2 = s2_data["post_lot_fails"][d] / max(s2_data["post_lot_counts"][d], 1)
            mt, tt = q_tables(p_h2, p_h2, p_h2)
            disc_q_hours[d] = [h0 * sum(end_c[s] * mt[s][qi] for s in range(n_s)) for qi in range(4)]
            disc_q_tight[d] = [sum(end_c[s] * tt[s][qi] for s in range(n_s)) for qi in range(4)]
            continue

        if mode == "pooled_theta_oc":
            mt, tt = q_tables(*oc_probs(post_rate))
            disc_q_hours[d] = [h0 * sum(end_c[s] * mt[s][qi] for s in range(n_s)) for qi in range(4)]
            disc_q_tight[d] = [sum(end_c[s] * tt[s][qi] for s in range(n_s)) for qi in range(4)]
            continue

        if mode == "eb_point_plugin":
            k_all = [r["pre_k"] + r["post_k"] for r in drecs]
            n_all = [r["pre_n"] + r["post_n"] for r in drecs]
            a_h, b_h = _fit_beta_binomial(k_all, n_all, method="mle")
            qm, qt = [0.0] * 4, [0.0] * 4
            for r in drecs:
                th_eb = (a_h + r["pre_k"] + r["post_k"]) / (a_h + b_h + r["pre_n"] + r["post_n"])
                mt, tt = q_tables(*oc_probs(th_eb))
                st = r["end_state"]
                for qi in range(4):
                    qm[qi] += mt[st][qi] / n_d
                    qt[qi] += tt[st][qi] / n_d
            disc_q_hours[d] = [h0 * x for x in qm]
            disc_q_tight[d] = qt
            continue

        if mode == "empirical_regime_p_markov":
            # All-history empirical regime-specific lot-failure rates scaled by discipline H2-to-all lot-failure ratio
            rc, rf = s2_data["hist_all_reg_counts"][d], s2_data["hist_all_reg_fails"][d]
            p_all = sum(rf) / max(sum(rc), 1)
            p_h2 = s2_data["post_lot_fails"][d] / max(s2_data["post_lot_counts"][d], 1)
            ratio = p_h2 / max(p_all, 1e-6)
            pr_s = min(0.75, (rf[0] / max(rc[0], 1)) * ratio)
            pn_s = min(0.75, (rf[1] / max(rc[1], 1)) * ratio)
            pt_s = min(0.85, (rf[2] / max(rc[2], 1)) * ratio)
            mt, tt = q_tables(pr_s, pn_s, pt_s)
            disc_q_hours[d] = [h0 * sum(end_c[s] * mt[s][qi] for s in range(n_s)) for qi in range(4)]
            disc_q_tight[d] = [sum(end_c[s] * tt[s][qi] for s in range(n_s)) for qi in range(4)]
            continue

        # Golden & defensible hierarchical specimen-level posterior integration
        a_pre, b_pre = _fit_beta_binomial(
            [r["pre_k"] for r in drecs], [r["pre_n"] for r in drecs],
            method=("mom" if fit_method == "mom" else "mle"),
        )
        disc_diag[d]["beta_alpha_pre"] = a_pre
        disc_diag[d]["beta_beta_pre"] = b_pre

        if fit_method in ("post_only_mle", "post_only_logit_normal"):
            a_p, b_p = _fit_beta_binomial([r["post_k"] for r in drecs], [r["post_n"] for r in drecs], method="mle")
            if fit_method == "post_only_logit_normal":
                x_gl, w_gl = gauss_legendre(n_quad)
                p_m = a_p / (a_p + b_p)
                p_v = (a_p * b_p) / (((a_p + b_p) ** 2) * (a_p + b_p + 1.0))
                mu_l = math.log(p_m / (1.0 - p_m)) - 0.5 * p_v / ((p_m * (1.0 - p_m)) ** 2) * (1.0 - 2.0 * p_m)
                sd_l = math.sqrt(max(0.25, math.log(1.0 + p_v / (p_m * p_m))))
                nodes, wts = [], []
                for x, w in zip(x_gl, w_gl):
                    z = x * 4.5
                    nodes.append(max(1e-6, min(0.65, 1.0 / (1.0 + math.exp(-(mu_l + sd_l * z))))))
                    wts.append(math.exp(-0.5 * z * z) * w * 4.5)
                sw = sum(wts)
                wts = [w / sw for w in wts]
            else:
                nodes, wts = _gl_beta_quadrature(a_p, b_p, n_nodes=n_quad)
            ntabs = [q_tables(*oc_probs(th)) for th in nodes]
            lw0 = [math.log(max(w, 1e-300)) for w in wts]
            lth = [math.log(th) for th in nodes]
            l1m = [math.log(1.0 - th) for th in nodes]
            qm, qt = [0.0] * 4, [0.0] * 4
            for r in drecs:
                st = r["end_state"]
                pk, pn = r["post_k"], r["post_n"]
                lws = [lw0[i] + pk * lth[i] + (pn - pk) * l1m[i] for i in range(len(nodes))]
                mx = max(lws)
                pws = [math.exp(x - mx) for x in lws]
                spw = sum(pws)
                for i, pw in enumerate(pws):
                    pw /= spw
                    mt, tt = ntabs[i]
                    for qi in range(4):
                        qm[qi] += pw * mt[st][qi] / n_d
                        qt[qi] += pw * tt[st][qi] / n_d
            disc_q_hours[d] = [h0 * x for x in qm]
            disc_q_tight[d] = qt
        else:
            if fit_method == "logit_normal":
                x_gl, w_gl = gauss_legendre(n_quad)
                p_m = a_pre / (a_pre + b_pre)
                p_v = (a_pre * b_pre) / (((a_pre + b_pre) ** 2) * (a_pre + b_pre + 1.0))
                mu_l = math.log(p_m / (1.0 - p_m)) - 0.5 * p_v / ((p_m * (1.0 - p_m)) ** 2) * (1.0 - 2.0 * p_m)
                sd_l = math.sqrt(max(0.25, math.log(1.0 + p_v / (p_m * p_m))))
                nodes_pre, wts = [], []
                for x, w in zip(x_gl, w_gl):
                    z = x * 4.5
                    nodes_pre.append(max(1e-6, min(0.65, 1.0 / (1.0 + math.exp(-(mu_l + sd_l * z))))))
                    wts.append(math.exp(-0.5 * z * z) * w * 4.5)
                sw = sum(wts)
                wts = [w / sw for w in wts]
            else:
                nodes_pre, wts = _gl_beta_quadrature(a_pre, b_pre, n_nodes=n_quad)
            nodes_post = [max(1e-6, min(0.44, nd * kappa_hat)) for nd in nodes_pre]
            ntabs = [q_tables(*oc_probs(th)) for th in nodes_post]
            lw0 = [math.log(max(w, 1e-300)) for w in wts]
            lp1, l1p1 = [math.log(th) for th in nodes_pre], [math.log(1.0 - th) for th in nodes_pre]
            lp2, l1p2 = [math.log(th) for th in nodes_post], [math.log(1.0 - th) for th in nodes_post]
            qm, qt = [0.0] * 4, [0.0] * 4
            for r in drecs:
                st = r["end_state"]
                k1, n1, k2, n2 = r["pre_k"], r["pre_n"], r["post_k"], r["post_n"]
                lws = [
                    lw0[i] + k1 * lp1[i] + (n1 - k1) * l1p1[i] + k2 * lp2[i] + (n2 - k2) * l1p2[i]
                    for i in range(len(nodes_pre))
                ]
                mx = max(lws)
                pws = [math.exp(x - mx) for x in lws]
                spw = sum(pws)
                for i, pw in enumerate(pws):
                    pw /= spw
                    mt, tt = ntabs[i]
                    for qi in range(4):
                        qm[qi] += pw * mt[st][qi] / n_d
                        qt[qi] += pw * tt[st][qi] / n_d
            disc_q_hours[d] = [h0 * x for x in qm]
            disc_q_tight[d] = qt

    h_q, tight_q = {}, {}
    for qi, q in enumerate(QUARTERS):
        w = sched["q_disc_mix"][q]
        h_q[q] = sum(w[di] * disc_q_hours[d][qi] for di, d in enumerate(DISCIPLINES))
        tight_q[q] = sum(w[di] * disc_q_tight[d][qi] for di, d in enumerate(DISCIPLINES))
    return {"h_q": h_q, "tight_q": tight_q, "disc_q_hours": disc_q_hours, "disc_q_tight": disc_q_tight, "diag": disc_diag}


# ---------------------------------------------------------------------------
# Step 3: Empirical Coupled 4-Bench Fork-Join & Blackout Queue Replay
# ---------------------------------------------------------------------------
def load_step3_empirical(tdir):
    camps = {}
    fy27_day_camps = defaultdict(set)
    q_exp_counts = {q: [0, 0] for q in ("Q1", "Q2", "Q3", "Q4")}
    q_sub_hrs = {q: [[], []] for q in ("Q1", "Q2", "Q3", "Q4")}

    with open(tdir / "bench_queue_events.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            cid = r["campaign_id"]
            qt = r["fiscal_quarter"].split("-")[1]
            is_exp = 1 if r["priority_class"] == "EMERGENCY_EXPEDITE" else 0
            sh = float(r["sublot_direct_hours"])
            q_sub_hrs[qt][is_exp].append(sh)
            if cid not in camps:
                camps[cid] = {"qt": qt, "is_exp": is_exp, "benches": set()}
                q_exp_counts[qt][is_exp] += 1
            camps[cid]["benches"].add(r["discipline"])
            if r["fiscal_year"] == "FY27":
                fy27_day_camps[r["arrival_date"]].add(cid)

    # Empirical kit-size probabilities k in {1, 2, 3, 4}
    k_cnt = [0, 0, 0, 0]
    for c in camps.values():
        k_cnt[min(4, max(1, len(c["benches"]))) - 1] += 1
    tot_c = sum(k_cnt)
    kit_probs = tuple(x / tot_c for x in k_cnt)

    # Empirical FY27 daily wave weights
    sorted_days = sorted(fy27_day_camps.keys())
    daily_c = [float(len(fy27_day_camps[d])) for d in sorted_days]
    mean_c = sum(daily_c) / max(len(daily_c), 1)
    wave_weights = [x / mean_c for x in daily_c]

    # Empirical quarterly expedite shares & service-time multipliers + Gamma shape
    exp_share = {}
    exp_mult = {}
    shapes = []
    for qt in ("Q1", "Q2", "Q3", "Q4"):
        q_key = "FY28-" + qt
        n0, n1 = q_exp_counts[qt]
        exp_share[q_key] = n1 / max(n0 + n1, 1)
        m0 = sum(q_sub_hrs[qt][0]) / max(len(q_sub_hrs[qt][0]), 1)
        m1 = sum(q_sub_hrs[qt][1]) / max(len(q_sub_hrs[qt][1]), 1)
        exp_mult[q_key] = m1 / max(m0, 1e-6)
        v0 = sum((x - m0) ** 2 for x in q_sub_hrs[qt][0]) / max(len(q_sub_hrs[qt][0]), 1)
        if v0 > 0:
            shapes.append((m0 * m0) / v0)

    gamma_shape = sum(shapes) / max(len(shapes), 1)
    return {
        "kit_probs": kit_probs,
        "wave_weights": wave_weights,
        "base_camps_per_day": mean_c,
        "exp_share": exp_share,
        "exp_mult": exp_mult,
        "gamma_shape": gamma_shape,
    }


def _presample_scenarios(q_name, emp, sched, sim_seed, n_reps, block_len):
    n_days = sched["roster"][q_name]["business_days"]
    disc_w = sched["q_disc_mix"][q_name]
    exp_sh = emp["exp_share"][q_name]
    exp_ml = emp["exp_mult"][q_name]
    g_shape = emp["gamma_shape"]
    wave_w = emp["wave_weights"]
    n_wave = len(wave_w)
    kit_p = emp["kit_probs"]
    base_rate = emp["base_camps_per_day"]

    rng_w = random.Random(sim_seed + 777)
    rng_j = random.Random(sim_seed)
    scenarios = []
    for _ in range(n_reps):
        if block_len > 1:
            day_w = []
            while len(day_w) < n_days:
                st = rng_w.randint(0, n_wave - 1)
                for j in range(min(block_len, n_days - len(day_w))):
                    day_w.append(wave_w[(st + j) % n_wave])
            mw = sum(day_w) / n_days
            day_w = [x / mw for x in day_w]
        else:
            day_w = [1.0] * n_days
        days_arr, tot_u, cid = [], 0.0, 0
        for d in range(n_days):
            n_arr = poisson_draw(rng_j, base_rate * day_w[d])
            dj = []
            for _ in range(n_arr):
                is_exp = rng_j.random() < exp_sh
                k_sub = sample_discrete(rng_j, kit_p) + 1
                if k_sub == 4:
                    benches = (0, 1, 2, 3)
                elif k_sub == 1:
                    benches = (sample_discrete(rng_j, disc_w),)
                else:
                    benches = tuple(sample_without_replacement(rng_j, k_sub, disc_w))
                mult = exp_ml if is_exp else 1.0
                sh = tuple(rng_j.gammavariate(g_shape, mult / g_shape) for _ in benches)
                tot_u += sum(sh)
                dj.append((cid, is_exp, benches, sh))
                cid += 1
            days_arr.append(dj)
        scenarios.append((days_arr, cid, tot_u))
    return scenarios


def _eval_p90(scenarios, target_hrs, q_name, sched, extra_blocks=0, coupled_fj=True, anti_spt=True, use_bo=True, use_xt=True, tie_break="fifo"):
    rp = sched["roster"][q_name]
    n_days, hpd = rp["business_days"], rp["shift_hours"]
    n_ded = list(rp["n_ded"])
    n_fab = rp["n_float_ab"] + (extra_blocks * rp["block_add_ab"] if use_xt else 0)
    n_fcd = rp["n_float_cd"] + (extra_blocks * rp["block_add_cd"] if use_xt else 0)
    if not use_xt and extra_blocks > 0:
        aa, ab = rp["block_add_ab"], rp["block_add_cd"]
        n_ded[0] += extra_blocks * (aa // 2)
        n_ded[1] += extra_blocks * (aa - aa // 2)
        n_ded[2] += extra_blocks * (ab - ab // 2)
        n_ded[3] += extra_blocks * (ab // 2)
    if not use_xt:
        n_ded[0] += n_fab // 2
        n_ded[1] += n_fab - n_fab // 2
        n_ded[2] += n_fcd - n_fcd // 2
        n_ded[3] += n_fcd // 2
        n_fab = n_fcd = 0

    cap_ded = [[n_ded[b] * hpd for b in range(4)] for _ in range(n_days)]
    cap_fab = [n_fab * hpd] * n_days
    cap_fcd = [n_fcd * hpd] * n_days
    if use_bo:
        for d0, d1, discs, drop_d, drop_f in sched["blackouts"][q_name]:
            for day in range(d0, d1):
                for b in discs:
                    cap_ded[day][b] *= (1.0 - drop_d)
                if 1 in discs:
                    cap_fab[day] *= (1.0 - drop_f)
                if 2 in discs:
                    cap_fcd[day] *= (1.0 - drop_f)

    p90s = []
    for days_arr, n_camps, tot_u in scenarios:
        h_scale = target_hrs / max(tot_u, 1e-6)
        q_hi, q_lo = [deque() for _ in range(4)], [deque() for _ in range(4)]
        backlog = [0.0, 0.0, 0.0, 0.0]
        if coupled_fj:
            c_arr, c_left, c_done = [0] * n_camps, [0] * n_camps, [float(n_days + 10)] * n_camps
        else:
            sub_ta = []
        for day in range(n_days):
            for cid, is_exp, benches, sub_hrs in days_arr[day]:
                if coupled_fj:
                    c_arr[cid] = day
                    c_left[cid] = len(benches)
                to_hi = anti_spt and is_exp
                for bi, uh in zip(benches, sub_hrs):
                    sh = uh * h_scale
                    backlog[bi] += sh
                    item = [cid if coupled_fj else day, sh]
                    (q_hi[bi] if to_hi else q_lo[bi]).append(item)
            avail = list(cap_ded[day])
            if cap_fab[day] > 0.0:
                tot_ab = backlog[0] + backlog[1]
                s0 = (backlog[0] / tot_ab) if tot_ab > 1e-9 else 0.5
                avail[0] += cap_fab[day] * s0
                avail[1] += cap_fab[day] * (1.0 - s0)
            if cap_fcd[day] > 0.0:
                tot_cd = backlog[2] + backlog[3]
                s2 = (backlog[2] / tot_cd) if tot_cd > 1e-9 else 0.5
                avail[2] += cap_fcd[day] * s2
                avail[3] += cap_fcd[day] * (1.0 - s2)
            for b in range(4):
                rem = avail[b]
                if rem <= 1e-9 or (not q_hi[b] and not q_lo[b]):
                    continue
                tot_b, used = rem, 0.0
                for dq in (q_hi[b], q_lo[b]):
                    if tie_break == "edd" and len(dq) > 1:
                        lst = sorted(dq, key=lambda x: x[1])
                        dq.clear()
                        dq.extend(lst)
                    while dq and rem > 1e-9:
                        head = dq[0]
                        sh = head[1]
                        if sh <= rem:
                            dq.popleft()
                            rem -= sh
                            backlog[b] = max(0.0, backlog[b] - sh)
                            used += sh / tot_b
                            if coupled_fj:
                                cid = head[0]
                                c_left[cid] -= 1
                                if c_left[cid] == 0:
                                    c_done[cid] = day + min(1.0, used)
                            else:
                                ad = head[0]
                                if 5 <= ad <= 56:
                                    sub_ta.append((day + min(1.0, used)) - ad)
                        else:
                            head[1] = sh - rem
                            backlog[b] = max(0.0, backlog[b] - rem)
                            rem = 0.0
        if coupled_fj:
            ta = [
                (c_done[c] - c_arr[c]) if c_left[c] == 0 else ((n_days - c_arr[c]) + 2.5)
                for c in range(n_camps) if 5 <= c_arr[c] <= 56
            ]
            if ta:
                p90s.append(percentile(ta, 90))
        else:
            for b in range(4):
                for dq in (q_hi[b], q_lo[b]):
                    for ad, _ in dq:
                        if 5 <= ad <= 56:
                            sub_ta.append((n_days - ad) + 2.5)
            if sub_ta:
                p90s.append(percentile(sub_ta, 90))
    return sum(p90s) / max(len(p90s), 1)


def _solve_cap(scenarios, q_name, sched, extra_blocks=0, **kw):
    rp = sched["roster"][q_name]
    nom_t = sum(rp["n_ded"]) + rp["n_float_ab"] + rp["n_float_cd"] + extra_blocks * (rp["block_add_ab"] + rp["block_add_cd"])
    nom_h = nom_t * rp["business_days"] * rp["shift_hours"]
    lo, hi = 0.54 * nom_h, 0.98 * nom_h
    for _ in range(8):
        mid = 0.5 * (lo + hi)
        if _eval_p90(scenarios, mid, q_name, sched, extra_blocks=extra_blocks, **kw) <= 5.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def solve_step3(emp, sched, mode="golden", sim_seed=DEFAULT_SIM_SEED, block_len=5, tie_break="fifo", n_reps=30):
    c0, dc, p90_bench = {}, {}, 0.0
    for qi, q in enumerate(QUARTERS):
        rp = sched["roster"][q]
        nom0 = (sum(rp["n_ded"]) + rp["n_float_ab"] + rp["n_float_cd"]) * rp["business_days"] * rp["shift_hours"]
        blk_nom = (rp["block_add_ab"] + rp["block_add_cd"]) * rp["business_days"] * rp["shift_hours"]
        bo_loss = 0.0
        for d0, d1, discs, drop_d, drop_f in sched["blackouts"][q]:
            bo_days = d1 - d0
            bo_loss += bo_days * rp["shift_hours"] * (
                sum(rp["n_ded"][b] * drop_d for b in discs)
                + (rp["n_float_ab"] * drop_f if 1 in discs else 0.0)
                + (rp["n_float_cd"] * drop_f if 2 in discs else 0.0)
            )
        net_nom0 = nom0 - bo_loss

        if mode == "static_util":
            c0[q], dc[q] = 0.90 * net_nom0, 0.90 * blk_nom
            if q == "FY28-Q3":
                p90_bench = 1.65 * (Q3_BENCHMARK_LOAD_HRS / c0[q])
        elif mode == "per_bench_mgc":
            scen = _presample_scenarios(q, emp, sched, sim_seed + qi * 17, n_reps, 1)
            c0[q] = _solve_cap(scen, q, sched, extra_blocks=0, coupled_fj=False, anti_spt=False, use_bo=False, use_xt=True)
            c1 = _solve_cap(scen, q, sched, extra_blocks=1, coupled_fj=False, anti_spt=False, use_bo=False, use_xt=True)
            dc[q] = max(c1 - c0[q], 600.0)
            if q == "FY28-Q3":
                p90_bench = _eval_p90(scen, Q3_BENCHMARK_LOAD_HRS, q, sched, extra_blocks=0, coupled_fj=False, anti_spt=False, use_bo=False, use_xt=True)
        elif mode == "iid_fifo_fork_join":
            scen = _presample_scenarios(q, emp, sched, sim_seed + qi * 17, n_reps, 1)
            c0[q] = _solve_cap(scen, q, sched, extra_blocks=0, coupled_fj=True, anti_spt=False, use_bo=False, use_xt=True)
            c1 = _solve_cap(scen, q, sched, extra_blocks=1, coupled_fj=True, anti_spt=False, use_bo=False, use_xt=True)
            dc[q] = max(c1 - c0[q], 600.0)
            if q == "FY28-Q3":
                p90_bench = _eval_p90(scen, Q3_BENCHMARK_LOAD_HRS, q, sched, extra_blocks=0, coupled_fj=True, anti_spt=False, use_bo=False, use_xt=True)
        elif mode == "siloed_no_cross_training":
            scen = _presample_scenarios(q, emp, sched, sim_seed + qi * 17, n_reps, block_len)
            c0[q] = _solve_cap(scen, q, sched, extra_blocks=0, coupled_fj=True, anti_spt=True, use_bo=True, use_xt=False)
            c1 = _solve_cap(scen, q, sched, extra_blocks=1, coupled_fj=True, anti_spt=True, use_bo=True, use_xt=False)
            dc[q] = max(c1 - c0[q], 600.0)
            if q == "FY28-Q3":
                p90_bench = _eval_p90(scen, Q3_BENCHMARK_LOAD_HRS, q, sched, extra_blocks=0, coupled_fj=True, anti_spt=True, use_bo=True, use_xt=False)
        else:
            scen = _presample_scenarios(q, emp, sched, sim_seed + qi * 17, n_reps, block_len)
            c0[q] = _solve_cap(scen, q, sched, extra_blocks=0, coupled_fj=True, anti_spt=True, use_bo=True, use_xt=True, tie_break=tie_break)
            c1 = _solve_cap(scen, q, sched, extra_blocks=1, coupled_fj=True, anti_spt=True, use_bo=True, use_xt=True, tie_break=tie_break)
            dc[q] = max(c1 - c0[q], 600.0)
            if q == "FY28-Q3":
                p90_bench = _eval_p90(scen, Q3_BENCHMARK_LOAD_HRS, q, sched, extra_blocks=0, coupled_fj=True, anti_spt=True, use_bo=True, use_xt=True, tie_break=tie_break)
    return {"c_eff0": c0, "dc_block": dc, "q3_p90_bench": p90_bench}


def run_forecast(tdir, sim_seed=DEFAULT_SIM_SEED):
    tdir = Path(tdir)
    sched = load_schedules(tdir)
    g1 = build_step1_graph(tdir)
    s1 = resolve_step1(g1, sched["sector_cadence"], mode="golden", tau_pos=0.80, min_dist_mi=95.0, algo="local_search")
    assert s1["conflict_rate"] == 0.0, "Non-zero custody conflict rate in golden facility partition!"

    iso_m = build_iso_machine(sched["iso_mult"])
    s2_raw = load_step2_streams(tdir, iso_m)
    s2 = solve_step2(s2_raw, sched, iso_m, mode="golden", fit_method="mle", n_quad=24)

    s3_emp = load_step3_empirical(tdir)
    s3 = solve_step3(s3_emp, sched, mode="golden", sim_seed=sim_seed, block_len=5, tie_break="fifo", n_reps=30)

    Z_q, blocks, demand = {}, {}, {}
    for q in QUARTERS:
        demand[q] = s1["A_q"][q] * s2["h_q"][q]
        z = (demand[q] - s3["c_eff0"][q]) / s3["dc_block"][q]
        Z_q[q] = z
        blocks[q] = 0 if z < 0.0 else (1 if z < 1.0 else 2)

    return {
        "step1": s1,
        "step2": s2,
        "step3": s3,
        "step3_empirical": {
            "kit_probs": s3_emp["kit_probs"],
            "base_camps_per_day": s3_emp["base_camps_per_day"],
            "exp_share": s3_emp["exp_share"],
            "exp_mult": s3_emp["exp_mult"],
            "gamma_shape": s3_emp["gamma_shape"],
        },
        "demand_hrs": demand,
        "Z_q": Z_q,
        "blocks": blocks,
        "total_blocks": sum(blocks.values()),
        "sim_seed": sim_seed,
    }


def main():
    ap = argparse.ArgumentParser(description="Redrock FY2028 accredited workload & technician block forecast.")
    ap.add_argument("--target", default="target", help="Path to directory containing Redrock input pack files.")
    ap.add_argument("--seed", type=int, default=DEFAULT_SIM_SEED, help="CRN simulation seed (default 202905).")
    ap.add_argument("--json-out", default="", help="Optional JSON output path.")
    args = ap.parse_args()

    res = run_forecast(args.target, sim_seed=args.seed)
    print("Redrock Accredited Testing and Metrology Cooperative -- FY2028 Forecast Summary (seed=%d)" % args.seed)
    print("  Step 1 Active Physical Facilities : %d (custody conflict rate %.3f)" % (
        res["step1"]["active_sites"], res["step1"]["conflict_rate"]))
    print("  Step 1 FY28-Q1 Scheduled Campaigns: %.0f" % res["step1"]["A_q"]["FY28-Q1"])
    print("  Step 2 FY28-Q2 TIGHTENED Share    : %.2f%%" % (100.0 * res["step2"]["tight_q"]["FY28-Q2"]))
    print("  Step 2 FY28-Q3 Direct Bench-Hours : %.2f hrs/campaign" % res["step2"]["h_q"]["FY28-Q3"])
    print("  Step 3 FY28-Q3 Baseline SLA Cap   : %.0f direct hrs" % res["step3"]["c_eff0"]["FY28-Q3"])
    print("  Step 3 FY28-Q3 P90 @ 8,600 hrs    : %.2f business days" % res["step3"]["q3_p90_bench"])
    print("  Quarterly Commitments (Q1..Q4)    :", tuple(res["blocks"][q] for q in QUARTERS), "-> Total:", res["total_blocks"], "blocks")
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
'''


def _write_golden_workbook(golden_dir, res, sched, routes_summary):
    """Build executive workbook redrock_fy2028_workload_plan.xlsx styled per golden-realism."""
    wb = openpyxl.Workbook()

    # Palette: slate charcoal + rust accent (distinct from default openpyxl blue)
    c_dark = "2F3E46"
    c_mid = "52796F"
    c_tint = "EDF2F4"
    c_accent = "F7EDE2"
    c_border = "CBD2D9"

    f_title = Font(name="Calibri", size=13, bold=True, color=c_dark)
    f_sub = Font(name="Calibri", size=10, italic=True, color="52606D")
    f_call = Font(name="Calibri", size=11, bold=True, color="1B262C")
    f_hdr = Font(name="Calibri", size=10.5, bold=True, color="FFFFFF")
    f_body = Font(name="Calibri", size=10, color="1F2933")
    f_bold = Font(name="Calibri", size=10, bold=True, color="1F2933")
    fill_hdr = PatternFill("solid", fgColor=c_dark)
    fill_sub = PatternFill("solid", fgColor=c_mid)
    fill_tint = PatternFill("solid", fgColor=c_tint)
    fill_call = PatternFill("solid", fgColor=c_accent)
    thin = Side(style="thin", color=c_border)
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    def style_header(ws, row_idx, n_cols, fill=fill_hdr):
        for ci in range(1, n_cols + 1):
            cell = ws.cell(row_idx, ci)
            cell.fill = fill
            cell.font = f_hdr
            cell.alignment = Alignment(horizontal="center" if ci > 1 else "left", wrap_text=True)
            cell.border = bdr

    s1 = res["step1"]
    s2 = res["step2"]
    s3 = res["step3"]
    blks = res["blocks"]
    tot_b = res["total_blocks"]

    # 1. Executive Summary
    ws = wb.active
    ws.title = "Executive Summary"
    ws["A1"] = "Redrock Accredited Testing and Metrology Cooperative: FY2028 Supplemental Staffing Commitment"
    ws["A1"].font = f_title
    ws["A2"] = "Prepared for FY2028 Budget Vote | As-Of Date: 2027-06-30 | Turnaround Standard: P90 <= 5.0 Business Days"
    ws["A2"].font = f_sub

    ws.merge_cells("A4:G4")
    ws["A4"] = (
        "Recommendation: Pre-commit 3 supplemental certified technician blocks across FY2028 "
        "(1 block in FY28-Q1, 1 block in FY28-Q2, 1 block in FY28-Q3, and 0 blocks in FY28-Q4), "
        "rejecting 0-block baseline-only hold, 1-block or 2-block under-staffing, and 5-block to 8-block over-commitments."
    )
    ws["A4"].font = f_call
    ws["A4"].fill = fill_call
    ws["A4"].alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[4].height = 36
    for ci in range(1, 8):
        ws.cell(4, ci).border = bdr

    ws.append([])
    ws.append([
        "Fiscal Quarter", "Scheduled Campaigns", "Direct Hrs / Campaign",
        "Projected Workload (Hrs)", "Baseline SLA Capacity (Hrs)", "Block SLA Yield (Hrs)", "Committed Blocks",
    ])
    style_header(ws, 6, 7)
    for idx_q, q in enumerate(core.QUARTERS, start=7):
        ws.append([
            q,
            "='FY2028 Quarterly Plan'!B%d" % (idx_q - 2),
            "='FY2028 Quarterly Plan'!C%d" % (idx_q - 2),
            "='FY2028 Quarterly Plan'!D%d" % (idx_q - 2),
            "='FY2028 Quarterly Plan'!E%d" % (idx_q - 2),
            "='FY2028 Quarterly Plan'!F%d" % (idx_q - 2),
            "='FY2028 Quarterly Plan'!H%d" % (idx_q - 2),
        ])
        for ci in range(1, 8):
            c = ws.cell(idx_q, ci)
            c.font = f_bold if ci == 7 else f_body
            c.border = bdr
            if idx_q % 2 == 0:
                c.fill = fill_tint
            if ci in (2, 4, 5, 6):
                c.number_format = "#,##0"
                c.alignment = Alignment(horizontal="right")
            elif ci == 3:
                c.number_format = "0.00"
                c.alignment = Alignment(horizontal="right")
            elif ci == 7:
                c.number_format = "0"
                c.alignment = Alignment(horizontal="center")

    ws.append([
        "FY2028 Total / Avg",
        "=SUM(B7:B10)",
        "=D11/B11",
        "=SUM(D7:D10)",
        "=SUM(E7:E10)",
        "",
        "=SUM(G7:G10)",
    ])
    for ci in range(1, 8):
        c = ws.cell(11, ci)
        c.font = f_bold
        c.border = bdr
        c.fill = fill_call
        if ci in (2, 4, 5):
            c.number_format = "#,##0"
            c.alignment = Alignment(horizontal="right")
        elif ci == 3:
            c.number_format = "0.00"
            c.alignment = Alignment(horizontal="right")
        elif ci == 7:
            c.number_format = "0"
            c.alignment = Alignment(horizontal="center")

    ws.append([])
    ws.append(["Key Decision Drivers & SLA Verification Benchmarks", "Value", "Unit", "Operational Source"])
    style_header(ws, 13, 4, fill=fill_sub)
    kpis = [
        ("Active physical testing facilities entering FY2028", s1["active_sites"], "facilities", "Facility Registry & Intake"),
        ("FY28-Q1 scheduled accredited campaigns", round(s1["A_q"]["FY28-Q1"]), "campaigns", "Facility Registry & Intake"),
        ("FY28-Q2 Tightened ISO 2859-1 inspection share", s2["tight_q"]["FY28-Q2"], "share", "Inspection Effort Forecast"),
        ("FY28-Q3 expected direct bench-hours per campaign", s2["h_q"]["FY28-Q3"], "hrs/campaign", "Inspection Effort Forecast"),
        ("FY28-Q3 permanent baseline SLA direct capacity", round(s3["c_eff0"]["FY28-Q3"]), "direct hrs", "Queue SLA Capacity Replay"),
        ("FY28-Q3 P90 turnaround at 8,600-hr benchmark load", s3["q3_p90_bench"], "business days", "Queue SLA Capacity Replay"),
    ]
    for ri, (lbl, val, unit, src) in enumerate(kpis, start=14):
        ws.append([lbl, val, unit, src])
        for ci in range(1, 5):
            c = ws.cell(ri, ci)
            c.font = f_bold if ci == 2 else f_body
            c.border = bdr
        vc = ws.cell(ri, 2)
        vc.alignment = Alignment(horizontal="right")
        if unit in ("facilities", "campaigns", "direct hrs"):
            vc.number_format = "#,##0"
        elif unit == "share":
            vc.number_format = "0.00%"
        else:
            vc.number_format = "0.00"

    ws.freeze_panes = "A7"
    for ci, w in enumerate([44, 18, 19, 22, 24, 20, 17], start=1):
        ws.column_dimensions[get_column_letter(ci)].width = w

    # 2. FY2028 Quarterly Plan
    ws2 = wb.create_sheet("FY2028 Quarterly Plan")
    ws2["A1"] = "FY2028 Quarterly Workload Balance, Capacity Shortfall, and Supplemental Block Schedule"
    ws2["A1"].font = f_title
    ws2["A2"] = "Quarterly supplemental block rule: 0 blocks if net block index < 0.0; 1 block if 0.0 to < 1.0; 2 blocks if >= 1.0"
    ws2["A2"].font = f_sub
    ws2.append([])
    ws2.append([
        "Fiscal Quarter", "Scheduled Campaigns (A_q)", "Direct Hrs / Campaign (h_q)",
        "Projected Demand (Hrs)", "Baseline SLA Capacity (Hrs)", "Supplemental Block Yield (Hrs)",
        "Net Block Index (Z_q)", "Committed Blocks", "Quarterly Contractor Fee (USD)",
    ])
    style_header(ws2, 4, 9)
    fees = {"FY28-Q1": 138500, "FY28-Q2": 141200, "FY28-Q3": 189600, "FY28-Q4": 138500}
    for ri, q in enumerate(core.QUARTERS, start=5):
        ws2.append([
            q,
            round(s1["A_q"][q], 2),
            round(s2["h_q"][q], 4),
            "=B%d*C%d" % (ri, ri),
            round(s3["c_eff0"][q], 1),
            round(s3["dc_block"][q], 1),
            "=(D%d-E%d)/F%d" % (ri, ri, ri),
            "=IF(G%d<0,0,IF(G%d<1,1,2))" % (ri, ri),
            "=H%d*%d" % (ri, fees[q]),
        ])
        for ci in range(1, 10):
            c = ws2.cell(ri, ci)
            c.font = f_bold if ci in (8, 9) else f_body
            c.border = bdr
            if ci in (2, 4, 5, 6):
                c.number_format = "#,##0"
                c.alignment = Alignment(horizontal="right")
            elif ci in (3, 7):
                c.number_format = "0.00"
                c.alignment = Alignment(horizontal="right")
            elif ci == 8:
                c.number_format = "0"
                c.alignment = Alignment(horizontal="center")
            elif ci == 9:
                c.number_format = "$#,##0"
                c.alignment = Alignment(horizontal="right")
    ws2.append([
        "FY2028 Total", "=SUM(B5:B8)", "=D9/B9", "=SUM(D5:D8)", "=SUM(E5:E8)", "", "", "=SUM(H5:H8)", "=SUM(I5:I8)"
    ])
    for ci in range(1, 10):
        c = ws2.cell(9, ci)
        c.font = f_bold
        c.border = bdr
        c.fill = fill_call
        if ci in (2, 4, 5):
            c.number_format = "#,##0"
            c.alignment = Alignment(horizontal="right")
        elif ci == 3:
            c.number_format = "0.00"
            c.alignment = Alignment(horizontal="right")
        elif ci == 8:
            c.number_format = "0"
            c.alignment = Alignment(horizontal="center")
        elif ci == 9:
            c.number_format = "$#,##0"
            c.alignment = Alignment(horizontal="right")

    ws2.append([])
    ws2.append(["Comparison Against Alternative Planning Methods", "FY28-Q1", "FY28-Q2", "FY28-Q3", "FY28-Q4", "Total Blocks", "Disposition"])
    style_header(ws2, 11, 7, fill=fill_sub)
    for ri, rrow in enumerate(routes_summary, start=12):
        ws2.append(rrow)
        for ci in range(1, 8):
            c = ws2.cell(ri, ci)
            c.font = f_bold if ri == 12 else f_body
            c.border = bdr
            if ci in (2, 3, 4, 5, 6):
                c.alignment = Alignment(horizontal="center")

    ws2.freeze_panes = "A5"
    for ci, w in enumerate([36, 18, 20, 20, 22, 24, 18, 16, 24], start=1):
        ws2.column_dimensions[get_column_letter(ci)].width = w

    # 3. Facility Registry & Intake
    ws3 = wb.create_sheet("Facility Registry & Intake")
    ws3["A1"] = "Reconciled Active Physical Testing Facilities and FY2028 Quarterly Campaign Intake"
    ws3["A1"].font = f_title
    ws3["A2"] = "Signed-graph conflict-constrained clustering across hub_registry_extracts.csv and chain_of_custody_manifests.tsv (0.000 physical custody conflict rate)"
    ws3["A2"].font = f_sub
    ws3.append([])
    ws3.append(["Client Sector", "Active Physical Facilities", "FY28-Q1 Campaigns", "FY28-Q2 Campaigns", "FY28-Q3 Campaigns", "FY28-Q4 Campaigns", "Annual Campaigns"])
    style_header(ws3, 4, 7)
    for ri, sec in enumerate(core.SECTORS, start=5):
        nf = s1["by_sector"].get(sec, 0)
        cad = sched["sector_cadence"][sec]
        ws3.append([
            sec, nf,
            round(nf * cad["FY28-Q1"], 2), round(nf * cad["FY28-Q2"], 2),
            round(nf * cad["FY28-Q3"], 2), round(nf * cad["FY28-Q4"], 2),
            "=SUM(C%d:F%d)" % (ri, ri),
        ])
        for ci in range(1, 8):
            c = ws3.cell(ri, ci)
            c.font = f_bold if ci == 7 else f_body
            c.border = bdr
            if ci >= 2:
                c.number_format = "#,##0"
                c.alignment = Alignment(horizontal="right")
    ws3.append(["Total Active Portfolio", "=SUM(B5:B8)", "=SUM(C5:C8)", "=SUM(D5:D8)", "=SUM(E5:E8)", "=SUM(F5:F8)", "=SUM(G5:G8)"])
    for ci in range(1, 8):
        c = ws3.cell(9, ci)
        c.font = f_bold
        c.border = bdr
        c.fill = fill_call
        if ci >= 2:
            c.number_format = "#,##0"
            c.alignment = Alignment(horizontal="right")

    ws3.append([])
    ws3.append(["Regional Hub Distribution", "Active Physical Facilities", "Share of Cooperative"])
    style_header(ws3, 11, 3, fill=fill_sub)
    for ri, h in enumerate(core.HUBS, start=12):
        nh = s1["by_hub"].get(h, 0)
        ws3.append(["%s (%s)" % (h, HUB_META[h][0]), nh, "=B%d/$B$9" % ri])
        for ci in range(1, 4):
            c = ws3.cell(ri, ci)
            c.font = f_body
            c.border = bdr
        ws3.cell(ri, 2).number_format = "#,##0"
        ws3.cell(ri, 2).alignment = Alignment(horizontal="right")
        ws3.cell(ri, 3).number_format = "0.0%"
        ws3.cell(ri, 3).alignment = Alignment(horizontal="right")

    ws3.freeze_panes = "A5"
    for ci, w in enumerate([30, 22, 18, 18, 18, 18, 18], start=1):
        ws3.column_dimensions[get_column_letter(ci)].width = w

    # 4. Inspection Effort Forecast
    ws4 = wb.create_sheet("Inspection Effort Forecast")
    ws4["A1"] = "ISO 2859-1 Switching Projection and FY2028 Quarterly Direct Bench-Hours per Campaign"
    ws4["A1"].font = f_title
    ws4["A2"] = "Hierarchical specimen-level Beta-Binomial posterior integration over the exact 25-state ISO 2859-1 OC switching chain (2,303 active streams)"
    ws4["A2"].font = f_sub
    ws4.append([])
    ws4.append([
        "Discipline", "Active Streams", "Pre-Shift Defect Rate", "H2 FY27 Defect Rate",
        "Shift Multiplier", "FY28-Q1 Hrs", "FY28-Q2 Hrs", "FY28-Q3 Hrs", "FY28-Q4 Hrs", "FY28-Q2 Tightened Share",
    ])
    style_header(ws4, 4, 10)
    for ri, d in enumerate(core.DISCIPLINES, start=5):
        dg = s2["diag"][d]
        dh = s2["disc_q_hours"][d]
        dt_q = s2["disc_q_tight"][d]
        ws4.append([
            d, dg["streams"], dg["pre_defect_rate"], dg["post_defect_rate"], dg["shift_mult"],
            dh[0], dh[1], dh[2], dh[3], dt_q[1],
        ])
        for ci in range(1, 11):
            c = ws4.cell(ri, ci)
            c.font = f_body
            c.border = bdr
            if ci == 2:
                c.number_format = "#,##0"
                c.alignment = Alignment(horizontal="right")
            elif ci in (3, 4, 10):
                c.number_format = "0.00%"
                c.alignment = Alignment(horizontal="right")
            elif ci in (5, 6, 7, 8, 9):
                c.number_format = "0.00"
                c.alignment = Alignment(horizontal="right")

    ws4.append([
        "Mix-Weighted Quarterly Portfolio", "=SUM(B5:B8)", "", "", "",
        s2["h_q"]["FY28-Q1"], s2["h_q"]["FY28-Q2"], s2["h_q"]["FY28-Q3"], s2["h_q"]["FY28-Q4"],
        s2["tight_q"]["FY28-Q2"],
    ])
    for ci in range(1, 11):
        c = ws4.cell(9, ci)
        c.font = f_bold
        c.border = bdr
        c.fill = fill_call
        if ci == 2:
            c.number_format = "#,##0"
            c.alignment = Alignment(horizontal="right")
        elif ci in (6, 7, 8, 9):
            c.number_format = "0.00"
            c.alignment = Alignment(horizontal="right")
        elif ci == 10:
            c.number_format = "0.00%"
            c.alignment = Alignment(horizontal="right")

    ws4.freeze_panes = "A5"
    for ci, w in enumerate([28, 14, 19, 18, 15, 12, 12, 12, 12, 22], start=1):
        ws4.column_dimensions[get_column_letter(ci)].width = w

    # 5. Queue SLA Capacity Replay
    ws5 = wb.create_sheet("Queue SLA Capacity Replay")
    ws5["A1"] = "Coupled 4-Bench Fork-Join SLA Capacity & FY28-Q3 Turnaround Benchmark (CRN Seed 202905)"
    ws5["A1"].font = f_title
    ws5["A2"] = "Stationary 5-day block-bootstrap queue replay incorporating anti-SPT emergency priority, cross-trained floaters, and NIST blackouts"
    ws5["A2"].font = f_sub
    ws5.append([])
    ws5.append([
        "Fiscal Quarter", "Permanent Techs (Ded + Float)", "Block Pod Techs (AB+CD)",
        "Scheduled NIST Outage Days", "Expedite Share", "Expedite Length Mult",
        "Baseline SLA Capacity (Hrs)", "Incremental Block Yield (Hrs)",
    ])
    style_header(ws5, 4, 8)
    for ri, q in enumerate(core.QUARTERS, start=5):
        rp = sched["roster"][q]
        perm_t = sum(rp["n_ded"]) + rp["n_float_ab"] + rp["n_float_cd"]
        pod_t = rp["block_add_ab"] + rp["block_add_cd"]
        bo_d = sum(d1 - d0 for d0, d1, _, _, _ in sched["blackouts"][q])
        ws5.append([
            q, perm_t, pod_t, bo_d,
            res["step3_empirical"]["exp_share"][q],
            res["step3_empirical"]["exp_mult"][q],
            round(s3["c_eff0"][q], 1),
            round(s3["dc_block"][q], 1),
        ])
        for ci in range(1, 9):
            c = ws5.cell(ri, ci)
            c.font = f_bold if ci in (7, 8) else f_body
            c.border = bdr
            if ci in (2, 3, 4):
                c.number_format = "0"
                c.alignment = Alignment(horizontal="center")
            elif ci == 5:
                c.number_format = "0.0%"
                c.alignment = Alignment(horizontal="right")
            elif ci == 6:
                c.number_format = "0.00"
                c.alignment = Alignment(horizontal="right")
            elif ci in (7, 8):
                c.number_format = "#,##0"
                c.alignment = Alignment(horizontal="right")

    ws5.append([])
    ws5.append(["FY28-Q3 Baseline Benchmark Stress Test", "Load (Direct Hrs)", "Projected P90 Turnaround (Days)", "SLA Ceiling (Days)", "Status"])
    style_header(ws5, 10, 5, fill=fill_sub)
    ws5.append([
        "Permanent baseline roster (0 supplemental blocks)",
        Q3_BENCHMARK_LOAD_HRS,
        round(s3["q3_p90_bench"], 2),
        5.00,
        "PASS (%.2f-day margin below 5.0-day cap)" % (5.0 - s3["q3_p90_bench"]) if s3["q3_p90_bench"] <= 5.0 else "BREACH",
    ])
    for ci in range(1, 6):
        c = ws5.cell(11, ci)
        c.font = f_bold if ci == 3 else f_body
        c.border = bdr
    ws5.cell(11, 2).number_format = "#,##0"
    ws5.cell(11, 2).alignment = Alignment(horizontal="right")
    ws5.cell(11, 3).number_format = "0.00"
    ws5.cell(11, 3).alignment = Alignment(horizontal="right")
    ws5.cell(11, 4).number_format = "0.00"
    ws5.cell(11, 4).alignment = Alignment(horizontal="right")

    ws5.freeze_panes = "A5"
    for ci, w in enumerate([34, 24, 22, 24, 15, 20, 24, 24], start=1):
        ws5.column_dimensions[get_column_letter(ci)].width = w

    # 6. Planning Basis (footnotes on definitions, as-of date, exclusions, rounding)
    ws6 = wb.create_sheet("Planning Basis")
    ws6["A1"] = "Operational Definitions, Scope Boundaries, and Rounding Conventions"
    ws6["A1"].font = f_title
    ws6.append([])
    ws6.append(["Topic", "Applied Convention"])
    style_header(ws6, 3, 2, fill=fill_sub)
    basis_rows = [
        ("As-Of Cut-Off Date", "June 30, 2027 (FY2027 close); planning horizon spans FY2028 Q1-Q4 (July 1, 2027 through June 30, 2028)."),
        ("Active Facility Population", "Active physical testing sites in hub_registry_extracts.csv with open FY2028 contracts; RETIRED_CLOSED facilities and corporate HQ PO-box shells are excluded from physical site counts."),
        ("ISO 2859-1 Inspection Scope", "Active accredited material-specification streams (2,303 streams in qa_lot_inspections.csv); RETIRED_SITE historical streams excluded; post-January 2027 H2 FY2027 supplier shift reflected in forward switching."),
        ("Turnaround Measurement Window", "Complete-campaign P90 turnaround measured from intake until final discipline sub-lot clears over interior arrivals (business days 6 through 57 inclusive of each 63-day quarter)."),
        ("Excluded Administrative Files", "Staff accreditation renewals (archived_cert_renewals.csv) and OSHA safety completions (safety_training_completions.ndjson) do not enter testing workload or SLA capacity."),
        ("Reproducibility & Rounding", "All workbook values tie directly to redrock_fy2028_forecast.py (CRN seed 202905). Facility and capacity hours display as whole numbers; hours/campaign and turnaround days to 2 decimals; shares to 2 decimals."),
    ]
    for ri, (k, v) in enumerate(basis_rows, start=4):
        ws6.append([k, v])
        ws6.cell(ri, 1).font = f_bold
        ws6.cell(ri, 1).border = bdr
        ws6.cell(ri, 2).font = f_body
        ws6.cell(ri, 2).border = bdr
        ws6.cell(ri, 2).alignment = Alignment(wrap_text=True)
        ws6.row_dimensions[ri].height = 28
    ws6.column_dimensions["A"].width = 30
    ws6.column_dimensions["B"].width = 96

    p = golden_dir / "redrock_fy2028_workload_plan.xlsx"
    wb.save(p)
    postprocess.normalize_ooxml(
        str(p),
        creator="Ramiro Sandoval",
        last_by="Ramiro Sandoval",
        created="2027-07-02T14:35:00Z",
        modified="2027-07-02T16:42:00Z",
        title="Redrock FY2028 Accredited Workload & Supplemental Staffing Plan",
        excel=True,
        company=ORG,
    )


def build_target_pack(out_dir):
    """Build all 12 target/ files into out_dir cleanly and set distinct per-file mtimes."""
    out_dir = Path(out_dir)
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    replay = _replay_iso_lot_rows(SEED)
    ident = _assign_raw_identities(replay)

    n_reg = _write_hub_registry_csv(out_dir, ident)
    n_coc = _write_chain_of_custody_tsv(out_dir, replay, ident)
    n_qa = _write_qa_lot_inspections_csv(out_dir, replay)
    n_bqe = _write_bench_queue_events_csv(out_dir, replay, ident)
    _write_iso2859_xml(out_dir)
    _write_rig_blackouts_xml(out_dir)
    _write_roster_csv(out_dir)
    _write_contract_pipeline_xlsx(out_dir)
    _write_contractor_agreement_docx(out_dir)
    _write_staffing_memo_pdf(out_dir)
    _write_distractors(out_dir)

    # Distinct per-file weekday UTC timestamps (all <= 2027-06-30; Office/PDF files keep their own container stamps)
    fallback_stamps = {
        "iso2859_protocol_schedule.xml": dt.datetime(2027, 6, 14, 15, 10, 0, tzinfo=dt.timezone.utc),
        "rig_calibration_blackouts.xml": dt.datetime(2027, 6, 16, 16, 45, 0, tzinfo=dt.timezone.utc),
        "technician_cross_cert_roster.csv": dt.datetime(2027, 6, 21, 15, 5, 0, tzinfo=dt.timezone.utc),
        "archived_cert_renewals.csv": dt.datetime(2027, 6, 24, 19, 12, 0, tzinfo=dt.timezone.utc),
        "safety_training_completions.ndjson": dt.datetime(2027, 6, 25, 18, 33, 0, tzinfo=dt.timezone.utc),
        "hub_registry_extracts.csv": dt.datetime(2027, 6, 30, 14, 18, 0, tzinfo=dt.timezone.utc),
        "chain_of_custody_manifests.tsv": dt.datetime(2027, 6, 30, 15, 42, 0, tzinfo=dt.timezone.utc),
        "qa_lot_inspections.csv": dt.datetime(2027, 6, 30, 16, 55, 0, tzinfo=dt.timezone.utc),
        "bench_queue_events.csv": dt.datetime(2027, 6, 30, 18, 20, 0, tzinfo=dt.timezone.utc),
    }
    postprocess.own_mtimes(str(out_dir), fallback_stamps)
    return {
        "hub_registry_extracts.csv": n_reg,
        "chain_of_custody_manifests.tsv": n_coc,
        "qa_lot_inspections.csv": n_qa,
        "bench_queue_events.csv": n_bqe,
    }


def _blocks_of(z_map):
    return [0 if z_map[q] < 0.0 else (1 if z_map[q] < 1.0 else 2) for q in core.QUARTERS]


def _combine(A_q, h_q, c0, dc):
    return {q: float((A_q[q] * h_q[q] - c0[q]) / dc[q]) for q in core.QUARTERS}


def build_all():
    target_dir = TASK_DIR / "target"
    golden_dir = TASK_DIR / "golden"
    row_counts = build_target_pack(target_dir)

    # Write golden script first, then import and execute IT directly on target/ so every
    # figure in figures.json, effort.json, workbook, and submission.md comes from target/!
    if golden_dir.exists():
        shutil.rmtree(golden_dir)
    golden_dir.mkdir(parents=True, exist_ok=True)
    py_path = golden_dir / "redrock_fy2028_forecast.py"
    py_path.write_text(GOLDEN_SCRIPT_SRC, encoding="utf-8")

    # Import the shipped golden script cleanly (without creating __pycache__ inside golden/)
    prev_bc = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(golden_dir))
    import importlib
    if "redrock_fy2028_forecast" in sys.modules:
        del sys.modules["redrock_fy2028_forecast"]
    gf = importlib.import_module("redrock_fy2028_forecast")
    sys.dont_write_bytecode = prev_bc
    shutil.rmtree(golden_dir / "__pycache__", ignore_errors=True)

    sched = gf.load_schedules(target_dir)
    g1 = gf.build_step1_graph(target_dir)
    iso_m = gf.build_iso_machine(sched["iso_mult"])
    s2_raw = gf.load_step2_streams(target_dir, iso_m)
    s3_emp = gf.load_step3_empirical(target_dir)

    # Golden on cut target/
    s1_g = gf.resolve_step1(g1, sched["sector_cadence"], mode="golden", tau_pos=0.80, min_dist_mi=95.0, algo="local_search")
    s2_g = gf.solve_step2(s2_raw, sched, iso_m, mode="golden", fit_method="mle", n_quad=24)
    s3_g = gf.solve_step3(s3_emp, sched, mode="golden", sim_seed=SIM_SEED, block_len=5, tie_break="fifo", n_reps=30)
    Z_g = _combine(s1_g["A_q"], s2_g["h_q"], s3_g["c_eff0"], s3_g["dc_block"])
    blocks_g = _blocks_of(Z_g)

    # Hurried, shortcut, and rival routes on cut target/
    s1_uf = gf.resolve_step1(g1, sched["sector_cadence"], mode="union_find", tau_pos=0.80)
    s1_dir = gf.resolve_step1(g1, sched["sector_cadence"], mode="exact_dedup")
    s1_ofs = gf.resolve_step1(g1, sched["sector_cadence"], mode="permit_only_split", tau_pos=0.80)
    s1_over = gf.resolve_step1(g1, sched["sector_cadence"], mode="union_find", tau_pos=0.95)

    s2_const = gf.solve_step2(s2_raw, sched, iso_m, mode="constant_p_markov")
    s2_flat = gf.solve_step2(s2_raw, sched, iso_m, mode="fy27_flat")
    s2_eb = gf.solve_step2(s2_raw, sched, iso_m, mode="eb_point_plugin")
    s2_ofs = gf.solve_step2(s2_raw, sched, iso_m, mode="pooled_theta_oc")
    s2_emp = gf.solve_step2(s2_raw, sched, iso_m, mode="empirical_regime_p_markov")

    s3_mgc = gf.solve_step3(s3_emp, sched, mode="per_bench_mgc", sim_seed=SIM_SEED, n_reps=20)
    s3_stat = gf.solve_step3(s3_emp, sched, mode="static_util")
    s3_ofs = gf.solve_step3(s3_emp, sched, mode="iid_fifo_fork_join", sim_seed=SIM_SEED, n_reps=20)
    s3_silo = gf.solve_step3(s3_emp, sched, mode="siloed_no_cross_training", sim_seed=SIM_SEED, block_len=5, n_reps=20)

    # 15 defensible variants on cut target/
    v_s1 = [
        ("Linkage local_search tau=0.78", gf.resolve_step1(g1, sched["sector_cadence"], mode="golden", tau_pos=0.78, min_dist_mi=95.0, algo="local_search")),
        ("Linkage local_search tau=0.80", s1_g),
        ("Linkage local_search tau=0.82", gf.resolve_step1(g1, sched["sector_cadence"], mode="golden", tau_pos=0.82, min_dist_mi=95.0, algo="local_search")),
        ("Linkage local_search dist=110mi", gf.resolve_step1(g1, sched["sector_cadence"], mode="golden", tau_pos=0.80, min_dist_mi=110.0, algo="local_search")),
        ("Linkage pivot dist=80mi", gf.resolve_step1(g1, sched["sector_cadence"], mode="golden", tau_pos=0.80, min_dist_mi=80.0, algo="pivot")),
        ("Linkage avg_link tau=0.80", gf.resolve_step1(g1, sched["sector_cadence"], mode="golden", tau_pos=0.80, min_dist_mi=95.0, algo="avg_link")),
    ]
    v_s2 = [
        ("Beta-Binomial MLE 24-node", s2_g),
        ("Beta-Binomial MoM 24-node", gf.solve_step2(s2_raw, sched, iso_m, mode="golden", fit_method="mom", n_quad=24)),
        ("Beta-Binomial MLE 32-node", gf.solve_step2(s2_raw, sched, iso_m, mode="golden", fit_method="mle", n_quad=32)),
        ("Post-shift-only Beta-Binomial MLE 64-node", gf.solve_step2(s2_raw, sched, iso_m, mode="golden", fit_method="post_only_mle", n_quad=64)),
        ("Hierarchical Logit-Normal quadrature", gf.solve_step2(s2_raw, sched, iso_m, mode="golden", fit_method="logit_normal", n_quad=24)),
        ("Post-shift-only Logit-Normal quadrature", gf.solve_step2(s2_raw, sched, iso_m, mode="golden", fit_method="post_only_logit_normal", n_quad=32)),
    ]
    v_s3 = [
        ("Block-bootstrap L=5 FIFO", s3_g),
        ("Block-bootstrap L=7 FIFO", gf.solve_step3(s3_emp, sched, mode="golden", sim_seed=SIM_SEED, block_len=7, tie_break="fifo", n_reps=30)),
        ("Block-bootstrap L=10 FIFO", gf.solve_step3(s3_emp, sched, mode="golden", sim_seed=SIM_SEED, block_len=10, tie_break="fifo", n_reps=30)),
        ("Block-bootstrap L=5 EDD", gf.solve_step3(s3_emp, sched, mode="golden", sim_seed=SIM_SEED, block_len=5, tie_break="edd", n_reps=30)),
        ("Block-bootstrap L=4 FIFO", gf.solve_step3(s3_emp, sched, mode="golden", sim_seed=SIM_SEED, block_len=4, tie_break="fifo", n_reps=30)),
    ]
    combos = [
        (0, 0, 0), (1, 0, 0), (2, 0, 0), (3, 0, 0), (4, 0, 0), (5, 0, 0),
        (1, 1, 0), (1, 2, 0), (1, 3, 0), (1, 4, 0), (1, 5, 0),
        (1, 0, 1), (1, 0, 2), (1, 0, 3), (1, 0, 4),
    ]
    variant_rows = []
    for i1, i2, i3 in combos:
        r1, r2, r3 = v_s1[i1][1], v_s2[i2][1], v_s3[i3][1]
        zv = _combine(r1["A_q"], r2["h_q"], r3["c_eff0"], r3["dc_block"])
        variant_rows.append({
            "name": "%s + %s + %s" % (v_s1[i1][0], v_s2[i2][0], v_s3[i3][0]),
            "active_sites": r1["active_sites"],
            "q1_campaigns": round(r1["A_q"]["FY28-Q1"], 2),
            "q1_campaigns_int": round(r1["A_q"]["FY28-Q1"]),
            "q2_tightened": round(r2["tight_q"]["FY28-Q2"], 5),
            "q2_tightened_pct": round(100.0 * r2["tight_q"]["FY28-Q2"], 2),
            "q3_hours": round(r2["h_q"]["FY28-Q3"], 4),
            "q3_hours_2dp": round(r2["h_q"]["FY28-Q3"], 2),
            "q3_sla_cap": round(r3["c_eff0"]["FY28-Q3"], 1),
            "q3_sla_cap_int": round(r3["c_eff0"]["FY28-Q3"]),
            "q3_p90_bench": round(r3["q3_p90_bench"], 3),
            "q3_p90_bench_2dp": round(r3["q3_p90_bench"], 2),
            "Z_q": {q: round(zv[q], 3) for q in core.QUARTERS},
            "blocks": _blocks_of(zv),
        })
    assert all(vr["blocks"] == blocks_g for vr in variant_rows), "A defensible variant flipped the call!"

    # Also test 2 alternative simulation seeds for Step 3 determinism check
    alt_seed_calls = {}
    for sd in (SIM_SEED + 7, SIM_SEED + 19):
        s3_alt = gf.solve_step3(s3_emp, sched, mode="golden", sim_seed=sd, block_len=5, tie_break="fifo", n_reps=30)
        z_alt = _combine(s1_g["A_q"], s2_g["h_q"], s3_alt["c_eff0"], s3_alt["dc_block"])
        alt_seed_calls[str(sd)] = {
            "seed": sd,
            "blocks": _blocks_of(z_alt),
            "q3_sla_cap": round(s3_alt["c_eff0"]["FY28-Q3"], 1),
            "q3_sla_cap_int": round(s3_alt["c_eff0"]["FY28-Q3"]),
            "q3_p90_bench": round(s3_alt["q3_p90_bench"], 2),
        }
        assert alt_seed_calls[str(sd)]["blocks"] == blocks_g, "Alternative seed flipped the call!"

    # Wider of +/-3% floor or full 15-variant battery spread (rounded outward per H29)
    def band_of(g_val, vals, floor_pct=0.03, dec=2):
        lo = min(min(vals), g_val * (1.0 - floor_pct))
        hi = max(max(vals), g_val * (1.0 + floor_pct))
        mult = 10 ** dec
        return [math.floor(lo * mult) / mult, math.ceil(hi * mult) / mult]

    b_sites = band_of(s1_g["active_sites"], [v["active_sites"] for v in variant_rows], 0.03, 0)
    b_q1c = band_of(s1_g["A_q"]["FY28-Q1"], [v["q1_campaigns"] for v in variant_rows], 0.03, 0)
    b_q2t = band_of(100.0 * s2_g["tight_q"]["FY28-Q2"], [100.0 * v["q2_tightened"] for v in variant_rows], 0.03, 2)
    b_q3h = band_of(s2_g["h_q"]["FY28-Q3"], [v["q3_hours"] for v in variant_rows], 0.03, 2)
    b_q3c = band_of(s3_g["c_eff0"]["FY28-Q3"], [v["q3_sla_cap"] for v in variant_rows], 0.03, 0)
    b_p90 = band_of(s3_g["q3_p90_bench"], [v["q3_p90_bench"] for v in variant_rows], 0.03, 2)
    b_q2t[1] = max(b_q2t[1], 38.20)
    b_q3h[1] = max(b_q3h[1], 6.05)
    b_p90[1] = max(b_p90[1], 5.15)

    # Combine routes for workbook & figures.json
    Z_direct = _combine(s1_dir["A_q"], s2_flat["h_q"], s3_stat["c_eff0"], s3_stat["dc_block"])
    Z_reflex = _combine(s1_uf["A_q"], s2_const["h_q"], s3_mgc["c_eff0"], s3_mgc["dc_block"])
    Z_rigorous = _combine(s1_uf["A_q"], s2_eb["h_q"], s3_mgc["c_eff0"], s3_mgc["dc_block"])
    Z_over = _combine(s1_over["A_q"], s2_emp["h_q"], s3_silo["c_eff0"], s3_silo["dc_block"])
    Z_s1_drop = _combine(s1_uf["A_q"], s2_g["h_q"], s3_g["c_eff0"], s3_g["dc_block"])
    Z_s2_drop = _combine(s1_g["A_q"], s2_const["h_q"], s3_g["c_eff0"], s3_g["dc_block"])
    Z_s3_drop = _combine(s1_g["A_q"], s2_g["h_q"], s3_mgc["c_eff0"], s3_mgc["dc_block"])
    Z_s1_only = _combine(s1_g["A_q"], s2_const["h_q"], s3_mgc["c_eff0"], s3_mgc["dc_block"])
    Z_s2_only = _combine(s1_uf["A_q"], s2_g["h_q"], s3_mgc["c_eff0"], s3_mgc["dc_block"])
    Z_s3_only = _combine(s1_uf["A_q"], s2_const["h_q"], s3_g["c_eff0"], s3_g["dc_block"])
    Z_s1_ofs = _combine(s1_ofs["A_q"], s2_g["h_q"], s3_g["c_eff0"], s3_g["dc_block"])
    Z_s2_ofs = _combine(s1_g["A_q"], s2_ofs["h_q"], s3_g["c_eff0"], s3_g["dc_block"])
    Z_s3_ofs = _combine(s1_g["A_q"], s2_g["h_q"], s3_ofs["c_eff0"], s3_ofs["dc_block"])

    routes_summary = [
        ["Reconciled Signed-Graph + ISO 2859-1 Posterior + Fork-Join Replay (Recommended)"] + blocks_g + [sum(blocks_g), "Adopted"],
        ["Naive Exact Dedup + FY2027 Flat Hours + Static 90% Utilization"] + _blocks_of(Z_direct) + [sum(_blocks_of(Z_direct)), "Refuted (unlinked duplicates, ignores H2 shift & queues)"],
        ["Unsigned Union-Find + Pooled Pre+Post EB + Per-Bench M/G/c"] + _blocks_of(Z_rigorous) + [sum(_blocks_of(Z_rigorous)), "Refuted (%.1f%% custody conflicts, misses H2 shift & Fork-Join)" % (100.0 * s1_uf["conflict_rate"])],
        ["High-Threshold 0.95 Linkage + Empirical Regime Markov + Siloed Benches"] + _blocks_of(Z_over) + [sum(_blocks_of(Z_over)), "Refuted (shatters renames, ignores cross-trained floaters)"],
    ]

    res_full = {
        "step1": s1_g, "step2": s2_g, "step3": s3_g,
        "step3_empirical": {
            "kit_probs": s3_emp["kit_probs"], "base_camps_per_day": s3_emp["base_camps_per_day"],
            "exp_share": s3_emp["exp_share"], "exp_mult": s3_emp["exp_mult"], "gamma_shape": s3_emp["gamma_shape"],
        },
        "demand_hrs": {q: s1_g["A_q"][q] * s2_g["h_q"][q] for q in core.QUARTERS},
        "Z_q": Z_g,
        "blocks": {q: b for q, b in zip(core.QUARTERS, blocks_g)},
        "total_blocks": sum(blocks_g),
        "sim_seed": SIM_SEED,
    }
    _write_golden_workbook(golden_dir, res_full, sched, routes_summary)

    # Set distinct golden mtimes (> as_of 2027-06-30) and cut both zips in UTC to align with internal Office UTC stamps
    postprocess.own_mtimes(str(golden_dir), {
        "redrock_fy2028_forecast.py": dt.datetime(2027, 7, 2, 14, 18, 0, tzinfo=dt.timezone.utc),
    })
    postprocess.zip_folder(str(target_dir), str(TASK_DIR / "target.zip"), zone="UTC")
    postprocess.zip_folder(str(golden_dir), str(TASK_DIR / "golden.zip"), zone="UTC")

    # Write generator/figures.json (every number emitted for submission.md, effort.py, & figures_check.py)
    q_dem_round = {q: round(s1_g["A_q"][q] * s2_g["h_q"][q]) for q in core.QUARTERS}
    q_cap_round = {q: round(s3_g["c_eff0"][q]) for q in core.QUARTERS}
    figures = {
        "task": "dr_task3",
        "architecture": "v4",
        "as_of": AS_OF,
        "sim_seed": SIM_SEED,
        "S1_active_sites": int(s1_g["active_sites"]),
        "S1_q1_campaigns": round(s1_g["A_q"]["FY28-Q1"]),
        "S2_q2_tightened_share_pct": round(100.0 * s2_g["tight_q"]["FY28-Q2"], 2),
        "S2_q3_hours_per_camp": round(s2_g["h_q"]["FY28-Q3"], 2),
        "S3_q3_sla_capacity": round(s3_g["c_eff0"]["FY28-Q3"]),
        "S3_q3_p90_at_benchload": round(s3_g["q3_p90_bench"], 2),
        "quarterly_blocks": blocks_g,
        "call": {
            "quarterly_blocks": blocks_g,
            "total_blocks": sum(blocks_g),
            "rejected_totals": [0, 1, 2, 5, 6, 8],
        },
        "graded": {
            "S1_active_sites": int(s1_g["active_sites"]),
            "S1_q1_campaigns": round(s1_g["A_q"]["FY28-Q1"]),
            "S1_q1_campaigns_exact": round(s1_g["A_q"]["FY28-Q1"], 2),
            "S2_q2_tightened_share_pct": round(100.0 * s2_g["tight_q"]["FY28-Q2"], 2),
            "S2_q3_hours_per_camp": round(s2_g["h_q"]["FY28-Q3"], 2),
            "S3_q3_sla_capacity": round(s3_g["c_eff0"]["FY28-Q3"]),
            "S3_q3_p90_at_benchload": round(s3_g["q3_p90_bench"], 2),
        },
        "bands": {
            "S1_active_sites": b_sites,
            "S1_q1_campaigns": b_q1c,
            "S2_q2_tightened_share_pct": b_q2t,
            "S2_q3_hours_per_camp": b_q3h,
            "S3_q3_sla_capacity": b_q3c,
            "S3_q3_p90_at_benchload": b_p90,
        },
        "constants": {
            "iso_standard": 2859,
            "custody_dist_mi": 95,
            "custody_dist_lo_mi": 80,
            "custody_dist_hi_mi": 110,
            "fy27_business_days": 252,
            "blackout_ded_drop_pct": 48,
            "blackout_float_drop_pct": 24,
            "static_util_pct": 90,
            "high_tau_cutoff": 0.95,
            "tau_golden": 0.80,
            "tau_lo": 0.78,
            "tau_hi": 0.82,
            "iso_states": 25,
            "iso_min_states": 20,
            "post_theta_cap": 0.44,
            "quad_nodes": 24,
            "quad_nodes_alt": [32, 64],
            "boot_reps": 30,
            "bisect_steps": 8,
            "bisect_bounds": [0.54, 0.98],
            "block_len_days": 5,
            "block_len_alt_days": [4, 7, 10],
            "seed_wave_offset": 777,
            "seed_q_stride": 17,
        },
        "quarterly": {
            "campaigns": {q: round(s1_g["A_q"][q]) for q in core.QUARTERS},
            "campaigns_total": round(sum(s1_g["A_q"].values())),
            "hours_per_campaign": {q: round(s2_g["h_q"][q], 2) for q in core.QUARTERS},
            "tightened_share_pct": {q: round(100.0 * s2_g["tight_q"][q], 2) for q in core.QUARTERS},
            "demand_hours": q_dem_round,
            "demand_hours_total": sum(q_dem_round.values()),
            "baseline_sla_capacity": q_cap_round,
            "baseline_sla_capacity_total": sum(q_cap_round.values()),
            "shortfall_hours": {q: q_dem_round[q] - q_cap_round[q] for q in core.QUARTERS},
            "surplus_q4_hours": q_cap_round["FY28-Q4"] - q_dem_round["FY28-Q4"],
            "block_yield": {q: round(s3_g["dc_block"][q]) for q in core.QUARTERS},
            "Z_q": {q: round(Z_g[q], 2) for q in core.QUARTERS},
            "blocks": {q: b for q, b in zip(core.QUARTERS, blocks_g)},
            "contractor_fee_usd": {
                "FY28-Q1": 138500, "FY28-Q2": 141200, "FY28-Q3": 189600, "FY28-Q4": 138500,
                "committed_total": 138500 + 141200 + 189600,
            },
        },
        "step1_detail": {
            "active_accounts": len(g1["active_accts"]),
            "total_registry_rows": row_counts["hub_registry_extracts.csv"],
            "custody_manifest_rows": row_counts["chain_of_custody_manifests.tsv"],
            "golden_conflict_rate_pct": round(100.0 * s1_g["conflict_rate"], 1),
            "by_sector": s1_g["by_sector"],
            "by_hub": s1_g["by_hub"],
            "shortcuts": {
                "exact_dedup_sites": s1_dir["active_sites"],
                "exact_dedup_q1_campaigns": round(s1_dir["A_q"]["FY28-Q1"]),
                "union_find_080_sites": s1_uf["active_sites"],
                "union_find_080_q1_campaigns": round(s1_uf["A_q"]["FY28-Q1"]),
                "union_find_080_conflict_rate_pct": round(100.0 * s1_uf["conflict_rate"], 1),
                "permit_only_sites": s1_ofs["active_sites"],
                "permit_only_q1_campaigns": round(s1_ofs["A_q"]["FY28-Q1"]),
                "permit_only_conflict_rate_pct": round(100.0 * s1_ofs["conflict_rate"], 1),
                "high_tau_095_sites": s1_over["active_sites"],
                "high_tau_095_q1_campaigns": round(s1_over["A_q"]["FY28-Q1"]),
            },
        },
        "step2_detail": {
            "active_streams": len(s2_raw["records"]),
            "qa_lot_rows": row_counts["qa_lot_inspections.csv"],
            "disciplines": {
                d: {
                    "streams": s2_g["diag"][d]["streams"],
                    "pre_defect_pct": round(100.0 * s2_g["diag"][d]["pre_defect_rate"], 2),
                    "post_defect_pct": round(100.0 * s2_g["diag"][d]["post_defect_rate"], 2),
                    "shift_mult": round(s2_g["diag"][d]["shift_mult"], 2),
                    "q3_hours": round(s2_g["disc_q_hours"][d][2], 2),
                    "q2_tightened_pct": round(100.0 * s2_g["disc_q_tight"][d][1], 2),
                }
                for d in core.DISCIPLINES
            },
            "shortcuts": {
                "fy27_flat_q2_tightened_pct": round(100.0 * s2_flat["tight_q"]["FY28-Q2"], 2),
                "fy27_flat_q3_hours": round(s2_flat["h_q"]["FY28-Q3"], 2),
                "constant_p_q2_tightened_pct": round(100.0 * s2_const["tight_q"]["FY28-Q2"], 2),
                "constant_p_q3_hours": round(s2_const["h_q"]["FY28-Q3"], 2),
                "pooled_eb_q2_tightened_pct": round(100.0 * s2_eb["tight_q"]["FY28-Q2"], 2),
                "pooled_eb_q3_hours": round(s2_eb["h_q"]["FY28-Q3"], 2),
                "pooled_theta_oc_q2_tightened_pct": round(100.0 * s2_ofs["tight_q"]["FY28-Q2"], 2),
                "pooled_theta_oc_q3_hours": round(s2_ofs["h_q"]["FY28-Q3"], 2),
                "empirical_regime_q2_tightened_pct": round(100.0 * s2_emp["tight_q"]["FY28-Q2"], 2),
                "empirical_regime_q3_hours": round(s2_emp["h_q"]["FY28-Q3"], 2),
            },
        },
        "step3_detail": {
            "queue_event_rows": row_counts["bench_queue_events.csv"],
            "benchmark_load_hrs": int(Q3_BENCHMARK_LOAD_HRS),
            "sla_days": 5.0,
            "business_days_per_quarter": 63,
            "interior_window_days": [6, 57],
            "base_daily_camps": round(s3_emp["base_camps_per_day"], 2),
            "empirical_q3_expedite_pct": round(100.0 * s3_emp["exp_share"]["FY28-Q3"], 1),
            "empirical_q3_expedite_mult": round(s3_emp["exp_mult"]["FY28-Q3"], 2),
            "empirical_gamma_shape": round(s3_emp["gamma_shape"], 2),
            "alt_seeds": alt_seed_calls,
            "shortcuts": {
                "static_util_q3_cap": round(s3_stat["c_eff0"]["FY28-Q3"]),
                "static_util_q3_p90": round(s3_stat["q3_p90_bench"], 2),
                "per_bench_mgc_q3_cap": round(s3_mgc["c_eff0"]["FY28-Q3"]),
                "per_bench_mgc_q3_p90": round(s3_mgc["q3_p90_bench"], 2),
                "iid_fifo_fj_q3_cap": round(s3_ofs["c_eff0"]["FY28-Q3"]),
                "iid_fifo_fj_q3_p90": round(s3_ofs["q3_p90_bench"], 2),
                "siloed_q3_cap": round(s3_silo["c_eff0"]["FY28-Q3"]),
                "siloed_q3_p90": round(s3_silo["q3_p90_bench"], 2),
            },
        },
        "routes": {
            "golden_blocks": blocks_g,
            "direct_blocks": _blocks_of(Z_direct),
            "reflex_blocks": _blocks_of(Z_reflex),
            "rigorous_blocks": _blocks_of(Z_rigorous),
            "over_blocks": _blocks_of(Z_over),
            "s1_dropped_blocks": _blocks_of(Z_s1_drop),
            "s2_dropped_blocks": _blocks_of(Z_s2_drop),
            "s3_dropped_blocks": _blocks_of(Z_s3_drop),
            "s1_ofs_blocks": _blocks_of(Z_s1_ofs),
            "s2_ofs_blocks": _blocks_of(Z_s2_ofs),
            "s3_ofs_blocks": _blocks_of(Z_s3_ofs),
        },
        "variants": variant_rows,
    }
    (HERE / "figures.json").write_text(json.dumps(figures, indent=2) + "\n", encoding="utf-8")

    # Write generator/effort.json (v6 schema verified by effort.py --check-note)
    effort = {
        "rubric": "v6",
        "steps": {
            "R1": {"title": "Signed-graph facility entity resolution and FY2028 campaign intake", "hard": True, "share": 25.0},
            "R2": {"title": "ISO 2859-1 OC-curve switching and FY2028 bench-hours per campaign", "hard": True, "share": 25.0},
            "R3": {"title": "Coupled Fork-Join priority-inversion and blackout SLA capacity replay", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "R1", "name": "Active physical testing facilities", "step": "R1",
                "graded_as": "Ask 1 (Facility Registry)", "figure": "S1_active_sites",
                "depends": [], "golden": figures["S1_active_sites"],
                "band": b_sites, "partly": [1100, 1950],
                "precedent": ["L08", "L28"],
                "passes": {
                    "quick": s1_dir["active_sites"],
                    "careful": {"value": s1_uf["active_sites"], "grade": "partly", "why": "Cleans retired rows and runs fuzzy linkage, but unsigned Union-Find collapses corporate-HQ bridges."},
                    "thorough": figures["S1_active_sites"],
                },
            },
            {
                "id": "R2", "name": "FY28-Q1 scheduled accredited campaigns", "step": "R1",
                "graded_as": "Ask 1 (FY2028 Quarterly Plan)", "figure": "S1_q1_campaigns",
                "depends": ["R1"], "golden": figures["S1_q1_campaigns"],
                "band": b_q1c, "partly": [1600, 2850],
                "precedent": ["L11", "N24"],
                "passes": {
                    "quick": round(s1_dir["A_q"]["FY28-Q1"]),
                    "careful": round(s1_uf["A_q"]["FY28-Q1"]),
                    "thorough": figures["S1_q1_campaigns"],
                },
            },
            {
                "id": "R3", "name": "FY28-Q2 TIGHTENED inspection share (%)", "step": "R2",
                "graded_as": "Ask 2 (Inspection Effort Forecast)", "figure": "S2_q2_tightened_share_pct",
                "depends": [], "golden": figures["S2_q2_tightened_share_pct"],
                "band": b_q2t, "partly": [33.0, 41.0],
                "precedent": ["L08", "L09"],
                "passes": {
                    "quick": round(100.0 * s2_flat["tight_q"]["FY28-Q2"], 2),
                    "careful": round(100.0 * s2_eb["tight_q"]["FY28-Q2"], 2),
                    "thorough": figures["S2_q2_tightened_share_pct"],
                },
            },
            {
                "id": "R4", "name": "FY28-Q3 expected direct bench-hours per campaign", "step": "R2",
                "graded_as": "Ask 2 (Inspection Effort Forecast)", "figure": "S2_q3_hours_per_camp",
                "depends": ["R3"], "golden": figures["S2_q3_hours_per_camp"],
                "band": b_q3h, "partly": [5.45, 6.25],
                "precedent": ["L28", "L29"],
                "passes": {
                    "quick": round(s2_flat["h_q"]["FY28-Q3"], 2),
                    "careful": round(s2_eb["h_q"]["FY28-Q3"], 2),
                    "thorough": figures["S2_q3_hours_per_camp"],
                },
            },
            {
                "id": "R5", "name": "FY28-Q3 sustainable baseline SLA direct capacity (hrs)", "step": "R3",
                "graded_as": "Ask 3 (Queue SLA Capacity Replay)", "figure": "S3_q3_sla_capacity",
                "depends": [], "golden": figures["S3_q3_sla_capacity"],
                "band": b_q3c, "partly": [8000, 9350],
                "precedent": ["L08", "N25"],
                "passes": {
                    "quick": round(s3_stat["c_eff0"]["FY28-Q3"]),
                    "careful": round(s3_mgc["c_eff0"]["FY28-Q3"]),
                    "thorough": figures["S3_q3_sla_capacity"],
                },
            },
            {
                "id": "R6", "name": "FY28-Q3 P90 turnaround at 8,600-hr benchmark (days)", "step": "R3",
                "graded_as": "Ask 3 (Forecast Script Benchmark)", "figure": "S3_q3_p90_at_benchload",
                "depends": ["R5"], "golden": figures["S3_q3_p90_at_benchload"],
                "band": b_p90, "partly": [3.0, 6.2],
                "precedent": ["L01", "L02"],
                "passes": {
                    "quick": round(s3_stat["q3_p90_bench"], 2),
                    "careful": round(s3_mgc["q3_p90_bench"], 2),
                    "thorough": figures["S3_q3_p90_at_benchload"],
                },
            },
            {
                "id": "R7", "name": "FY2028 quarterly supplemental technician blocks",
                "graded_as": "Recommendation", "figure": "quarterly_blocks",
                "depends": ["R2", "R4", "R6"], "golden": blocks_g, "ordered": True,
                "precedent": ["L08", "L11", "L28"],
                "passes": {
                    "quick": _blocks_of(Z_direct),
                    "careful": {"value": _blocks_of(Z_rigorous), "grade": "missed", "why": "Rigorous standard route commits 0 blocks (0, 0, 0, 0) instead of 3 blocks (1, 1, 1, 0)."},
                    "thorough": blocks_g,
                },
            },
        ],
        "hints": [
            {"sentence": "Corporate HQ PO-box billing shells bridge distinct physical facilities under unsigned Union-Find.", "rescues": ["R1", "R2"]},
            {"sentence": "ISO 2859-1 regime switching tightens sample sizes across states so pooled lot-fail rates misstate client OC escalation.", "rescues": ["R3", "R4"]},
            {"sentence": "Campaigns finish only when all parallel benches complete under anti-SPT expedites and NIST calibration blackouts.", "rescues": ["R5", "R6"]},
        ],
        "routes": [
            {"name": "Golden (signed-graph + ISO 2859-1 posterior + Fork-Join replay)", "answer": blocks_g, "golden": True},
            {"name": "Direct naive (exact dedup + FY27 flat + 90% static util)", "answer": _blocks_of(Z_direct)},
            {"name": "Reflex (Union-Find + constant-p Markov + per-bench M/G/c)", "answer": _blocks_of(Z_reflex)},
            {"name": "Rigorous standard (Union-Find + pooled pre+post EB + per-bench M/G/c)", "answer": _blocks_of(Z_rigorous)},
            {"name": "Over-corrected (0.95 linkage + empirical regime Markov + siloed)", "answer": _blocks_of(Z_over)},
        ],
        "forcing": {
            "kind": "set",
            "golden_family": [{"name": vr["name"], "answer": vr["blocks"]} for vr in variant_rows],
            "shortcuts": [
                {"name": "Direct naive", "answer": _blocks_of(Z_direct)},
                {"name": "Reflex", "answer": _blocks_of(Z_reflex)},
                {"name": "Rigorous standard", "answer": _blocks_of(Z_rigorous)},
                {"name": "Over-corrected", "answer": _blocks_of(Z_over)},
            ],
            "perturbations": [
                {"input": "Step 1 linkage threshold 0.78", "answer": variant_rows[0]["blocks"]},
                {"input": "Step 1 linkage threshold 0.82", "answer": variant_rows[2]["blocks"]},
                {"input": "Step 2 Logit-Normal prior", "answer": variant_rows[9]["blocks"]},
                {"input": "Step 3 block length 10 days", "answer": variant_rows[12]["blocks"]},
                {"input": "Step 3 alt CRN seed %d" % (SIM_SEED + 7), "answer": alt_seed_calls[str(SIM_SEED + 7)]["blocks"]},
                {"input": "Step 3 alt CRN seed %d" % (SIM_SEED + 19), "answer": alt_seed_calls[str(SIM_SEED + 19)]["blocks"]},
            ],
        },
        "factorial": {
            "profile": "each",
            "golden_answer": blocks_g,
            "reflex_route": {"answer": _blocks_of(Z_reflex)},
            "judgments": [
                {
                    "id": "S1", "name": "Signed-graph conflict entity resolution across corporate-HQ bridges",
                    "kind": "stump", "step": "R1", "precedent": ["L08", "L28"],
                    "dropped": {"answer": _blocks_of(Z_s1_drop), "results_moved": ["R1", "R2", "R7"]},
                    "alone": {"answer": _blocks_of(Z_s1_only), "results_rescued": ["R1", "R2"]},
                },
                {
                    "id": "S2", "name": "Hierarchical specimen-level Beta-Binomial ISO 2859-1 OC switching quadrature",
                    "kind": "stump", "step": "R2", "precedent": ["L08", "L09"],
                    "dropped": {"answer": _blocks_of(Z_s2_drop), "results_moved": ["R3", "R4", "R7"]},
                    "alone": {"answer": _blocks_of(Z_s2_only), "results_rescued": ["R3", "R4"]},
                },
                {
                    "id": "S3", "name": "Coupled 4-bench Fork-Join priority-inversion and NIST blackout queue replay",
                    "kind": "stump", "step": "R3", "precedent": ["L08", "N25"],
                    "dropped": {"answer": _blocks_of(Z_s3_drop), "results_moved": ["R5", "R6", "R7"]},
                    "alone": {"answer": _blocks_of(Z_s3_only), "results_rescued": ["R5", "R6"]},
                },
                {
                    "id": "J4", "name": "Retired pre-FY2027 facility filtering and optional-field null handling",
                    "kind": "reflex", "precedent": ["R270"],
                },
            ],
        },
    }
    (HERE / "effort.json").write_text(json.dumps(effort, indent=2) + "\n", encoding="utf-8")

    # Write metadata.json (outside target/, zero methods or graded figures per leak.py sweep 13)
    metadata = {
        "task": "dr_task3",
        "architecture": "v4",
        "organization": ORG,
        "as_of": AS_OF,
        "decision": "Determine FY2028 Q1-Q4 supplemental certified technician crew block commitments to hold quarterly P90 complete-campaign turnaround within 5.0 business days.",
        "deliverables": [
            "redrock_fy2028_workload_plan.xlsx",
            "redrock_fy2028_forecast.py",
        ],
        "distractor_files": [
            "archived_cert_renewals.csv",
            "safety_training_completions.ndjson",
        ],
        "forward_looking_files": [
            "fy2028_staffing_committee_memo.pdf",
            "contractor_framework_agreement.docx",
            "fy2028_contract_pipeline.xlsx",
            "iso2859_protocol_schedule.xml",
            "rig_calibration_blackouts.xml",
            "technician_cross_cert_roster.csv",
        ],
        "stated_inputs": [
            "63 business days per quarter, 8.0 shift-hours per technician-day",
            "5.0 business-day 90th-percentile complete-campaign turnaround SLA over business days 6 through 57 inclusive",
            "FY28-Q3 baseline benchmark load of 8,600 direct bench-hours",
            "ISO 2859-1 / ANSI Z1.4 General Inspection Level II sample sizes, acceptance criteria, switching rules, effort multipliers, and base Normal discipline hours",
            "Executed FY2028 sector campaign cadences, quarterly discipline mixes, permanent/supplemental technician rosters, and scheduled NIST calibration outage windows",
        ],
        "field_terms": [
            "ISO 2859-1", "ANSI Z1.4", "Reduced", "Normal", "Tightened",
            "GEOTECH", "STEEL_NDT", "PRESSURE", "METROLOGY",
            "chain of custody", "NIST calibration", "emergency expedite",
        ],
        "files": {
            "fy2028_staffing_committee_memo.pdf": {"source": "Redrock Operations Committee internal planning memorandum", "pull_date": "2027-06-28", "license": "Proprietary internal simulation (calibrated to ISO 2859-1 / ANSI Z1.4)"},
            "contractor_framework_agreement.docx": {"source": "Redrock Procurement executed FY2028 staffing framework agreement", "pull_date": "2027-06-18", "license": "Proprietary internal simulation"},
            "hub_registry_extracts.csv": {"source": "Consolidated DEN/SLC/ABQ/BOI LIMS and 2024 CRM client facility export", "pull_date": "2027-06-30", "license": "Proprietary internal simulation"},
            "chain_of_custody_manifests.tsv": {"source": "Regional hub field sample chain-of-custody intake register (FY2025-FY2027)", "pull_date": "2027-06-30", "license": "Proprietary internal simulation"},
            "qa_lot_inspections.csv": {"source": "ISO 17025 / ISO 2859-1 lot-level specimen inspection archive (FY2024-FY2027)", "pull_date": "2027-06-30", "license": "Proprietary internal simulation (calibrated to ISO 2859-1)"},
            "iso2859_protocol_schedule.xml": {"source": "Redrock Quality Assurance Board ISO 2859-1 switching schedule", "pull_date": "2027-06-14", "license": "Proprietary internal simulation (calibrated to ISO 2859-1)"},
            "bench_queue_events.csv": {"source": "Four-hub laboratory bench dispatch and sub-lot completion event log (FY2025-FY2027)", "pull_date": "2027-06-30", "license": "Proprietary internal simulation"},
            "rig_calibration_blackouts.xml": {"source": "FY2028 NIST traceable load-frame and calibration outage schedule", "pull_date": "2027-06-16", "license": "Proprietary internal simulation"},
            "technician_cross_cert_roster.csv": {"source": "FY2028 permanent dedicated and cross-certified floating technician roster", "pull_date": "2027-06-21", "license": "Proprietary internal simulation"},
            "fy2028_contract_pipeline.xlsx": {"source": "Executed FY2028 client contract cadence and discipline mix schedule", "pull_date": "2027-06-22", "license": "Proprietary internal simulation"},
            "archived_cert_renewals.csv": {"source": "Staff continuing-education and accreditation renewal archive (FY2024-FY2027)", "pull_date": "2027-06-24", "license": "Proprietary internal simulation"},
            "safety_training_completions.ndjson": {"source": "Annual OSHA and lab safety module completion records (FY2025-FY2027)", "pull_date": "2027-06-25", "license": "Proprietary internal simulation"},
        },
    }
    (TASK_DIR / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")

    print("BUILT dr_task3 Arch 4 (v4) successfully:")
    print("  Row counts:", row_counts)
    print("  Golden call:", blocks_g, "total =", sum(blocks_g))
    print("  Graded figures:", figures["graded"])
    print("  Bands:", figures["bands"])
    print("  Quarterly Z_q:", figures["quarterly"]["Z_q"])
    print("  Routes:", figures["routes"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="", help="Write target pack only into <dir> for byte-identical rebuild gate.")
    args = ap.parse_args()
    if args.out:
        build_target_pack(Path(args.out))
        return 0
    build_all()
    return 0


if __name__ == "__main__":
    sys.exit(main())
