#!/usr/bin/env python3
"""Generate Moreton Bay Metropolitan Transport and Infrastructure Commission (ag_task4 v2) input pack files.

Reads exact structural simulations from core.py (SEED = 4021) and writes 13 data/spreadsheet files
(docs.py writes 3 LibreOffice Writer PDFs for 16 total files: 13 usable + 3 unlabelled distractors).
All Excel workbooks are normalized via postprocess.normalize_ooxml with distinct Australia/Brisbane
timestamps <= 2026-12-31.
"""
import csv
import datetime as dt
import os
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import postprocess  # noqa: E402

ORG = "Moreton Bay Metropolitan Transport and Infrastructure Commission"
NAVY = "1A365D"
ZEBRA = "F7FAFC"
BORDER_CLR = "CBD5E1"
THIN = Side(style="thin", color=BORDER_CLR)
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

ROAD_NAMES = {
    "REDC-PEN": (
        ["Anzac Ave", "Houghton Hwy", "Redcliffe Pde", "Elizabeth Ave", "Klingner Rd",
         "Duffield Rd", "Oxley Ave", "Scarborough Rd", "Boardman Rd", "Maine Rd"],
        ["MacDonnell Rd", "Victoria Ave", "Snook St", "Beaconsfield St", "Sutton St",
         "Marine Pde", "Ashmole Rd", "Hornibrook Esp", "Prince Edward Pde", "Margate Pde"],
    ),
    "WYNN-PRT": (
        ["Wynnum Rd", "Lytton Rd", "Port of Brisbane Mwy", "Old Cleveland Rd", "Manly Rd",
         "Tingalpa Rd", "New Cleveland Rd", "Wondall Rd", "Pritchard St", "Bayside Tce"],
        ["Preston Rd", "Radford Rd", "Lindum Rd", "Kianawah Rd", "Wynnum North Rd",
         "Oceana Tce", "Clara St", "Florence St", "Berrima St", "Cedar St"],
    ),
    "SPRI-GRW": (
        ["Centenary Hwy", "Sinnathamby Blvd", "Springfield Greenbank Art", "Augusta Pkwy", "Southern Cross Cct",
         "Springfield Pkwy", "Grande Ave", "Brookwater Dr", "Eden Station Dr", "Jones Rd"],
        ["Health Care Dr", "Wellness Way", "Parkland Dr", "Summit Dr", "Panorama Dr",
         "Promenade Falls", "Lakes Entrance Dr", "Ash Ave", "Birch St", "Camellia Ave"],
    ),
    "IPSW-COR": (
        ["Ipswich Mwy", "Brisbane Rd", "Limestone St", "Warwick Rd", "Cunningham Hwy",
         "Redbank Plains Rd", "Old Logan Rd", "Kruger Pde", "Brisbane Tce", "Goodna Rd"],
        ["South St", "Ellenborough St", "Thorn St", "Chubb St", "Glebe Rd",
         "Booval St", "Station Rd Booval", "Queen St", "Bertha St", "Woogaroo St"],
    ),
    "LOGA-HUB": (
        ["Logan Rd", "Kingston Rd", "Wembley Rd", "Compton Rd", "Pacific Mwy Service",
         "Beenleigh Rd", "Browns Plains Rd", "Chambers Flat Rd", "Paradise Rd", "Slacks Creek Rd"],
        ["Ewing Rd", "Jacaranda Ave", "Station Rd Woodridge", "Blackwood Rd", "Kurrajong Rd",
         "Defiance Rd", "Carmody St", "Railway Pde", "Mabel St", "Civic Pde"],
    ),
    "CABA-INT": (
        ["Morayfield Rd", "Caboolture River Rd", "Bribie Island Rd", "Beerburrum Rd", "King St",
         "Lower King St", "Pumicestone Rd", "Deception Bay Rd", "Old Bay Rd", "Bellmere Rd"],
        ["Graham Rd", "Walkers Rd", "Torrens Rd", "Michael Ave", "William St",
         "George St", "Elliott St", "Riverview St", "Alta Rd", "Petersen Rd"],
    ),
}

DISTANT_ROADS = [
    "Bruce Hwy Burpengary", "Mt Lindesay Hwy Jimboomba", "Samford Rd Ferny Grove", "Waterworks Rd The Gap",
    "Old Northern Rd Albany Creek", "Gympie Arterial Bald Hills", "Moggill Rd Kenmore", "Beaudesert Rd Acacia Ridge",
    "Sandgate Rd Boondall", "Nudgee Rd Hendra", "South Pine Rd Strathpine", "Eatons Crossing Rd Cashmere",
    "Bunya Rd Everton Hills", "Rode Rd Wavell Heights", "Cavendish Rd Coorparoo", "Loganlea Rd Meadowbrook",
    "Boundary Rd Coopers Plains", "Ripley Rd Flinders View", "Oakey Flat Rd Narangba", "Bribie Access Bongaree",
    "Mount Cotton Rd Capalaba", "Cleveland Redland Bay Rd", "Algester Rd Calamvale", "Learoyd Rd Willawong",
]

LEGACY_SHIRE = {
    "REDC-PEN": "Redcliffe Peninsula Shire",
    "WYNN-PRT": "Brisbane Bayside East District",
    "SPRI-GRW": "Greater Springfield Growth Zone",
    "IPSW-COR": "Ipswich Central Corridor Shire",
    "LOGA-HUB": "Logan Metro Central District",
    "CABA-INT": "Caboolture North Shire",
}

WAVE_CODES = ["2024-H1", "2024-H2", "2025-H1", "2025-H2", "2026-H1", "2026-H2"]
WAVE_DATES = [
    dt.date(2024, 6, 28), dt.date(2024, 12, 31),
    dt.date(2025, 6, 30), dt.date(2025, 12, 31),
    dt.date(2026, 6, 30), dt.date(2026, 12, 31),
]
SIGNAL_VENDORS = ["SCATS-QLD", "STREAMS-TMR", "SIEMENS-SITRAFFIC"]
CCTV_CREWS = ["SEQ-CAM-01", "SEQ-CAM-02", "SEQ-CAM-03", "SEQ-CAM-04", "SEQ-CAM-05", "SEQ-CAM-06"]
PIPE_MATS = ["RCP_CLASS4", "RCP_CLASS3", "CORRUGATED_STEEL", "BOX_CONCRETE"]

FERRY_TERMINALS = [
    "North Quay", "South Bank", "QUT Gardens Point", "Riverside", "Holman Street",
    "Howard Smith Wharves", "Sydney Street", "Mowbray Park", "New Farm Park", "Hawthorne",
    "Bulimba", "Teneriffe", "Bretts Wharf", "Apollo Road", "Northshore Hamilton",
    "West End", "Guyatt Park", "UQ St Lucia",
]
LIGHTING_DISTRICTS = [
    "Brisbane Northside", "Brisbane Southside", "Bayside East", "Moreton Coast",
    "Western Corridor", "Logan South", "Caboolture Rural", "Redlands Coastal",
]


def _yr_to_date(yr):
    days = int(round((float(yr) - 1997.0) * 365.25))
    d = dt.date(1997, 1, 1) + dt.timedelta(days=days)
    if d < dt.date(1997, 1, 2):
        return dt.date(1997, 1, 2)
    if d > dt.date(2026, 12, 30):
        return dt.date(2026, 12, 30)
    return d


def _fmt_date(d, slash=False):
    return d.strftime("%d/%m/%Y") if slash else d.strftime("%Y-%m-%d")


def _style_sheet(ws, headers, rows, num_fmts=None, widths=None):
    fill_h = PatternFill("solid", fgColor=NAVY)
    for ci, h in enumerate(headers, start=1):
        c = ws.cell(row=1, column=ci, value=h)
        c.fill = fill_h
        c.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BOX
    ws.row_dimensions[1].height = 24
    for ri, row in enumerate(rows, start=2):
        bg = PatternFill("solid", fgColor=ZEBRA if ri % 2 == 1 else "FFFFFF")
        for ci, val in enumerate(row, start=1):
            c = ws.cell(row=ri, column=ci, value=val)
            c.fill = bg
            c.font = Font(name="Calibri", size=10, color="111827")
            c.border = BOX
            if num_fmts and ci - 1 < len(num_fmts) and num_fmts[ci - 1]:
                c.number_format = num_fmts[ci - 1]
            c.alignment = Alignment(horizontal="right" if isinstance(val, (int, float)) else "left", vertical="center")
        ws.row_dimensions[ri].height = 19
    if widths:
        for ci, w in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(ci)].width = w
    ws.freeze_panes = "A2"


def _save_xlsx(wb, path, creator, created, modified, last_by=None):
    wb.save(path)
    postprocess.normalize_ooxml(
        path,
        creator=creator,
        last_by=last_by or creator,
        created=created,
        modified=modified,
        excel=True,
        company=ORG,
    )


def generate_pack(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    rng = np.random.default_rng(core.SEED)
    d1 = core.generate_step1(rng)
    d2 = core.generate_step2(rng)
    d3 = core.generate_step3(rng)

    rng_mess = np.random.default_rng(core.SEED + 404)
    week_mondays = [dt.date(2023, 1, 2) + dt.timedelta(days=7 * w) for w in range(d1["n_weeks"])]

    # Build authentic link codes and road names for all 144 links
    link_meta = []
    art_cnt = {p: 0 for p in core.PRECINCTS}
    feed_cnt = {p: 0 for p in core.PRECINCTS}
    dist_i = 0
    for l in d1["links"]:
        p = core.PRECINCTS[l["precinct"]]
        ptag = p.split("-")[0]
        if l["role"] == "ARTERIAL":
            k = art_cnt[p]
            art_cnt[p] += 1
            code = f"LNK-{ptag}-A{k + 1:02d}"
            rname = ROAD_NAMES[p][0][k]
        elif l["role"] == "ADJACENT_FEEDER":
            k = feed_cnt[p]
            feed_cnt[p] += 1
            code = f"LNK-{ptag}-F{k + 1:02d}"
            rname = ROAD_NAMES[p][1][k]
        elif l["role"] == "DISTANT_ART":
            code = f"LNK-REG-DA{dist_i + 1:02d}"
            rname = DISTANT_ROADS[dist_i]
            dist_i += 1
        else:
            code = f"LNK-REG-DF{dist_i + 1:02d}"
            rname = DISTANT_ROADS[dist_i]
            dist_i += 1
        link_meta.append((code, rname))

    # 1. precinct_code_crosswalk.csv
    with open(os.path.join(out_dir, "precinct_code_crosswalk.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["legacy_precinct_code", "canonical_precinct_code", "corridor_name", "legacy_shire_name", "cutover_date"])
        for p in core.PRECINCTS:
            sp = core.PRECINCT_SPECS[p]
            w.writerow([sp["legacy"], p, sp["name"], LEGACY_SHIRE[p], "2025-01-01"])

    # 2. road_network_adjacency_2026.csv
    with open(os.path.join(out_dir, "road_network_adjacency_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "link_code", "road_name", "precinct_code", "link_role", "paired_link_code",
            "length_km", "free_flow_min_per_km", "capacity_veh_per_hr",
            "forecast_2027_base_veh_per_hr", "forecast_2027_commuters_k_per_hr",
        ])
        for i, l in enumerate(d1["links"]):
            code, rname = link_meta[i]
            pcode = core.PRECINCTS[l["precinct"]]
            paired = link_meta[l["paired_id"]][0] if l["paired_id"] >= 0 else ""
            w.writerow([
                code, rname, pcode, l["role"], paired,
                f"{l['len_km']:.4f}", f"{l['t0_min_km']:.4f}", f"{l['cap_veh']:.2f}",
                f"{l['veh_2027']:.2f}", f"{l['comm_k_2027']:.4f}",
            ])

    # 3. signal_priority_rollout_log_2023_2026.csv
    with open(os.path.join(out_dir, "signal_priority_rollout_log_2023_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["rollout_id", "link_code", "precinct_code", "activation_week_index", "activation_date", "signal_controller_vendor"])
        rid = 1
        for i, l in enumerate(d1["links"]):
            if l["role"] == "ARTERIAL" and l["act_week"] < d1["n_weeks"]:
                p = core.PRECINCTS[l["precinct"]]
                act_d = week_mondays[l["act_week"]]
                p_out = core.PRECINCT_SPECS[p]["legacy"] if act_d.year < 2025 else p
                slash = bool(rng_mess.random() < 0.30)
                w.writerow([
                    f"SIG-2023-{rid:03d}", link_meta[i][0], p_out,
                    l["act_week"], _fmt_date(act_d, slash), SIGNAL_VENDORS[(rid - 1) % len(SIGNAL_VENDORS)],
                ])
                rid += 1

    # 4. corridor_link_travel_times_2023_2026.csv (29,952 unique + 150 exact duplicate replays)
    s1_rows = []
    n_obs1 = len(d1["week"])
    for idx in range(n_obs1):
        li = int(d1["link_id"][idx])
        wk = int(d1["week"][idx])
        yr = int(d1["year"][idx])
        p = core.PRECINCTS[int(d1["precinct"][idx])]
        p_out = core.PRECINCT_SPECS[p]["legacy"] if yr < 2025 else p
        slash = bool(rng_mess.random() < 0.28)
        s1_rows.append([
            f"OBS-{idx + 1:06d}",
            _fmt_date(week_mondays[wk], slash),
            wk,
            yr,
            link_meta[li][0],
            p_out,
            f"{d1['veh'][idx]:.2f}",
            f"{d1['tt_min_km'][idx]:.4f}",
        ])
    dup1_idx = rng_mess.choice(n_obs1, size=150, replace=False)
    for di in dup1_idx:
        s1_rows.append(list(s1_rows[int(di)]))
    perm1 = rng_mess.permutation(len(s1_rows))
    with open(os.path.join(out_dir, "corridor_link_travel_times_2023_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "obs_id", "week_start_date", "week_index", "calendar_year",
            "link_code", "precinct_code", "observed_veh_per_hr", "observed_travel_time_min_per_km",
        ])
        for pi_idx in perm1:
            w.writerow(s1_rows[int(pi_idx)])

    # 5. commercial_mobility_rebate_pilot_2024_2026.csv (36,000 unique + 160 exact duplicate replays)
    n_parcels = 6000
    parcel_ids = []
    p_prec_base = d2["precinct"][::6]
    p_counts = {p: 0 for p in core.PRECINCTS}
    for pi_i in range(n_parcels):
        p = core.PRECINCTS[int(p_prec_base[pi_i])]
        p_counts[p] += 1
        parcel_ids.append(f"QLD-{p[:2]}-{10000 + p_counts[p]:05d}")

    s2_rows = []
    n_obs2 = len(d2["pid"])
    for idx in range(n_obs2):
        pid_i = int(d2["pid"][idx])
        wv = int(d2["wave"][idx])
        yr = int(d2["year"][idx])
        p = core.PRECINCTS[int(d2["precinct"][idx])]
        p_out = core.PRECINCT_SPECS[p]["legacy"] if yr < 2025 else p
        slash = bool(rng_mess.random() < 0.25)
        s2_rows.append([
            f"MOB-{idx + 1:06d}",
            parcel_ids[pid_i],
            WAVE_CODES[wv],
            _fmt_date(WAVE_DATES[wv], slash),
            yr,
            p_out,
            core.S2_SECTORS[int(d2["sec"][idx])],
            f"{d2['dist'][idx]:.3f}",
            int(round(d2["emp"][idx])),
            f"{d2['Z'][idx]:.0f}",
            "ENROLLED" if d2["D"][idx] > 0.5 else "NOT_ENROLLED",
            f"{d2['y'][idx]:.2f}",
        ])
    dup2_idx = rng_mess.choice(n_obs2, size=160, replace=False)
    for di in dup2_idx:
        s2_rows.append(list(s2_rows[int(di)]))
    perm2 = rng_mess.permutation(len(s2_rows))
    with open(os.path.join(out_dir, "commercial_mobility_rebate_pilot_2024_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "record_id", "parcel_id", "wave_code", "wave_end_date", "calendar_year",
            "precinct_code", "commercial_sector", "rail_station_dist_km", "employees_count",
            "assigned_trial_rebate_aud", "enrollment_status", "peak_car_trips_per_emp_yr",
        ])
        for pi_idx in perm2:
            w.writerow(s2_rows[int(pi_idx)])

    # 6. precinct_rebate_schedule_2027.xlsx (Precinct_Rebate_Terms + Parcel_Employment_2027)
    wb_reb = openpyxl.Workbook()
    ws_terms = wb_reb.active
    ws_terms.title = "Precinct_Rebate_Terms"
    term_rows = []
    for idx, p in enumerate(core.PRECINCTS, start=1):
        sp = core.PRECINCT_SPECS[p]
        term_rows.append([
            f"REB-2027-0{idx}", p, sp["name"], "PROPOSED_2027",
            float(sp["rebate_2027"]), int(sp["emp_2027"]), 24.0, "2026-12-10",
        ])
    # 2 superseded DRAFT_2026 rows
    term_rows.append(["REB-2026-D01", "LOGA-HUB", core.PRECINCT_SPECS["LOGA-HUB"]["name"], "DRAFT_2026", 850.0, 11800, 24.0, "2026-08-19"])
    term_rows.append(["REB-2026-D02", "WYNN-PRT", core.PRECINCT_SPECS["WYNN-PRT"]["name"], "DRAFT_2026", 1100.0, 24000, 24.0, "2026-08-19"])
    _style_sheet(
        ws_terms,
        ["schedule_id", "precinct_code", "corridor_name", "status", "proposed_2027_rebate_aud",
         "planned_2027_employees", "trip_social_value_aud", "issue_date"],
        term_rows,
        num_fmts=[None, None, None, None, "#,##0", "#,##0", "0.00", None],
        widths=[15, 13, 38, 15, 22, 20, 19, 13],
    )

    ws_par = wb_reb.create_sheet("Parcel_Employment_2027")
    par_rows = []
    for pi, p in enumerate(core.PRECINCTS):
        sc = d2["sched_2027"][p]
        p_mask = np.where(p_prec_base == pi)[0]
        assert len(p_mask) == len(sc["emp"])
        for j, pid_i in enumerate(p_mask):
            par_rows.append([
                parcel_ids[int(pid_i)],
                p,
                core.S2_SECTORS[int(sc["sec"][j])],
                round(float(sc["dist"][j]), 3),
                round(float(sc["emp"][j]), 4),
            ])
    _style_sheet(
        ws_par,
        ["parcel_id", "precinct_code", "commercial_sector", "rail_station_dist_km", "planned_2027_fte_employees"],
        par_rows,
        num_fmts=[None, None, None, "0.000", "0.0000"],
        widths=[16, 14, 18, 20, 24],
    )
    _save_xlsx(
        wb_reb, os.path.join(out_dir, "precinct_rebate_schedule_2027.xlsx"),
        creator="Kayla Dean",
        created="2026-12-10T01:12:00Z",
        modified="2026-12-11T04:48:00Z",
    )

    # 7. subsurface_culvert_register_2026.csv + 8. cadastral_construction_archive_1997_2026.csv + 9. culvert_cctv_inspection_log_2021_2026.csv
    reg_rows = []
    cad_rows = []
    cctv_rows = []
    insp_id_counter = 1
    for r in d3["records"]:
        cid = f"MB-CUL-{r['asset_id'] + 1:05d}"
        p = core.PRECINCTS[r["precinct"]]
        soil = core.S3_SOILS[r["soil"]]
        inst_d = _yr_to_date(r["inst_yr"])
        cmms_d = dt.date(2021, 1, 1) if r["inst_yr"] <= core.S3_CMMS_MIGRATION_YR else inst_d
        diam = int(rng_mess.choice([600, 750, 900, 1050, 1200, 1500]))
        status_26 = "DECOMMISSIONED_FAILED" if r["failed"] == 1 else "ACTIVE_INTACT"
        reg_rows.append([
            cid, p, soil, cmms_d.strftime("%Y-%m-%d"), diam,
            f"{r['rep_cost_k'] * 1000.0:.2f}", status_26,
        ])
        lot_no = 100 + (r["asset_id"] * 37) % 899
        rp_no = 12000 + (r["asset_id"] * 13) % 77999
        cad_rows.append([
            cid, inst_d.strftime("%Y-%m-%d"), f"Lot {lot_no} / RP{rp_no}",
            LEGACY_SHIRE[p], PIPE_MATS[r["asset_id"] % len(PIPE_MATS)],
        ])

        # Convert inspection fractional years to strictly increasing dates > cmms_d and <= 2026-12-30
        prev_d = cmms_d
        n_ins = len(r["insp_dates"])
        for j, t_ins in enumerate(r["insp_dates"]):
            ins_d = _yr_to_date(t_ins)
            if ins_d <= prev_d:
                ins_d = min(dt.date(2026, 12, 30), prev_d + dt.timedelta(days=14))
            prev_d = ins_d
            is_fail_here = (r["failed"] == 1) and (j == n_ins - 1)
            cond = "FAILED_COLLAPSE_RISK" if is_fail_here else "INTACT"
            p_out = core.PRECINCT_SPECS[p]["legacy"] if ins_d.year < 2025 else p
            slash = bool(rng_mess.random() < 0.26)
            silt = int(rng_mess.integers(15, 220))
            cctv_rows.append([
                f"CCTV-{insp_id_counter:06d}", cid, p_out, _fmt_date(ins_d, slash),
                CCTV_CREWS[(insp_id_counter - 1) % len(CCTV_CREWS)], cond, silt,
            ])
            insp_id_counter += 1

    with open(os.path.join(out_dir, "subsurface_culvert_register_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["culvert_id", "precinct_code", "soil_zone", "cmms_entry_date", "pipe_diameter_mm", "replacement_cost_aud", "status_2026_12_31"])
        w.writerows(reg_rows)

    with open(os.path.join(out_dir, "cadastral_construction_archive_1997_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["culvert_id", "original_install_date", "cadastral_lot_plan", "original_shire", "lining_material"])
        w.writerows(cad_rows)

    # Add 110 exact duplicate CCTV export replays and shuffle
    dup3_idx = rng_mess.choice(len(cctv_rows), size=110, replace=False)
    for di in dup3_idx:
        cctv_rows.append(list(cctv_rows[int(di)]))
    perm3 = rng_mess.permutation(len(cctv_rows))
    with open(os.path.join(out_dir, "culvert_cctv_inspection_log_2021_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["inspection_id", "culvert_id", "precinct_code", "inspection_date", "camera_crew_code", "condition_finding", "silt_depth_mm"])
        for pi_idx in perm3:
            w.writerow(cctv_rows[int(pi_idx)])

    # 10. capital_upgrade_proposals_2027.xlsx (6 PROPOSED_2027 + 2 superseded DRAFT_2026)
    wb_prop = openpyxl.Workbook()
    ws_prop = wb_prop.active
    ws_prop.title = "Capital_Proposals_2027"
    prop_rows = []
    for idx, p in enumerate(core.PRECINCTS, start=1):
        sp = core.PRECINCT_SPECS[p]
        prop_rows.append([
            f"MBM-2027-P0{idx}", p, sp["name"], "PROPOSED_2027",
            float(sp["capex_m"]), float(core.MIN_NET_FLOOR_AUD_M), float(core.CAP_BUDGET_AUD_M),
            float(core.VOT_AUD_PER_HR), float(core.PEAK_HRS_PER_YR), float(core.S1_FEED_OCC), "2026-12-12",
        ])
    prop_rows.append(["MBM-2026-D01", "REDC-PEN", core.PRECINCT_SPECS["REDC-PEN"]["name"], "DRAFT_2026", 69.5, 15.0, 175.0, 30.0, 480.0, 1.24, "2026-07-22"])
    prop_rows.append(["MBM-2026-D02", "IPSW-COR", core.PRECINCT_SPECS["IPSW-COR"]["name"], "DRAFT_2026", 54.0, 15.0, 175.0, 30.0, 480.0, 1.24, "2026-07-22"])
    _style_sheet(
        ws_prop,
        ["proposal_id", "precinct_code", "corridor_name", "status", "capital_cost_aud_m",
         "net_value_hurdle_aud_m", "budget_envelope_aud_m", "vot_aud_per_person_hr",
         "annual_peak_hours", "feeder_veh_occupancy", "prepared_date"],
        prop_rows,
        num_fmts=[None, None, None, None, "0.0", "0.00", "0.0", "0.00", "0", "0.00", None],
        widths=[15, 13, 38, 15, 18, 20, 20, 19, 17, 19, 14],
    )
    _save_xlsx(
        wb_prop, os.path.join(out_dir, "capital_upgrade_proposals_2027.xlsx"),
        creator="Lydia Davis",
        created="2026-12-12T02:05:00Z",
        modified="2026-12-14T05:16:00Z",
    )

    # 11. historical_corridor_appraisal_summary_2024_2026.xlsx (neutral alphabetical/code historical desk summary)
    wb_hist = openpyxl.Workbook()
    ws_h = wb_hist.active
    ws_h.title = "Historical_Desk_Summary"
    hist_rows = []
    for pi, p in enumerate(sorted(core.PRECINCTS)):
        p_idx = core.PRECINCTS.index(p)
        m_art_pre = (d1["precinct"] == p_idx) & (d1["role"] == "ARTERIAL") & (d1["treated"] < 0.5)
        m_art_post = (d1["precinct"] == p_idx) & (d1["role"] == "ARTERIAL") & (d1["treated"] > 0.5)
        raw_art_drop = float(np.mean(d1["tt_min_km"][m_art_pre]) - np.mean(d1["tt_min_km"][m_art_post]))

        m_p2 = d2["precinct"] == p_idx
        raw_opt_rate = 100.0 * float(np.mean(d2["D"][m_p2]))
        raw_trip_gap = float(np.mean(d2["y"][m_p2 & (d2["D"] < 0.5)]) - np.mean(d2["y"][m_p2 & (d2["D"] > 0.5)]))

        m_p3 = d3["precinct"] == p_idx
        cmms_ann_fail = 100.0 * float(np.sum(d3["failed"][m_p3]) / max(1.0, np.sum(d3["a_cmms_R"][m_p3])))
        n_active = int(np.sum(m_p3 & (d3["failed"] == 0)))
        hist_rows.append([
            p, core.PRECINCT_SPECS[p]["name"],
            round(raw_art_drop, 3), round(raw_opt_rate, 1), round(raw_trip_gap, 1),
            n_active, round(cmms_ann_fail, 2),
        ])
    _style_sheet(
        ws_h,
        ["precinct_code", "corridor_name", "observed_arterial_tt_drop_min_km",
         "pilot_rebate_optin_pct", "raw_nonoptin_minus_optin_trips_yr",
         "active_intact_culverts_2026_12_31", "post_2021_cmms_annual_failure_pct"],
        hist_rows,
        num_fmts=[None, None, "0.000", "0.0", "0.0", "#,##0", "0.00"],
        widths=[14, 38, 28, 22, 30, 28, 30],
    )
    _save_xlsx(
        wb_hist, os.path.join(out_dir, "historical_corridor_appraisal_summary_2024_2026.xlsx"),
        creator="Richard Fleming",
        created="2026-12-15T00:40:00Z",
        modified="2026-12-16T03:22:00Z",
    )

    # 12. DISTRACTOR CSV: seq_ferry_terminal_ticketing_2026.csv (18 CityCat terminals x 12 months = 216 rows)
    with open(os.path.join(out_dir, "seq_ferry_terminal_ticketing_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["billing_month", "terminal_name", "gocard_boardings", "concession_share_pct", "fare_revenue_aud", "vessel_dockings"])
        for m in range(1, 13):
            season = 1.0 + 0.11 * np.sin(2.0 * np.pi * (m - 1) / 12.0)
            for ti, term in enumerate(FERRY_TERMINALS):
                base_b = 18000 + (ti * 2350) % 29000
                bd = int(round(base_b * season * rng_mess.uniform(0.92, 1.09)))
                conc = round(float(rng_mess.uniform(22.0, 41.0)), 1)
                rev = round(bd * rng_mess.uniform(2.65, 3.15), 2)
                docks = int(round(rng_mess.uniform(820, 1480)))
                w.writerow([f"2026-{m:02d}", term, bd, conc, f"{rev:.2f}", docks])

    # 13. DISTRACTOR XLSX: council_street_lighting_maintenance_2026.xlsx (8 districts x 12 months = 96 rows)
    wb_lit = openpyxl.Workbook()
    ws_lit = wb_lit.active
    ws_lit.title = "LED_Maintenance_2026"
    lit_rows = []
    for m in range(1, 13):
        for di, dist_nm in enumerate(LIGHTING_DISTRICTS):
            lamps = int(rng_mess.integers(42, 185))
            faults = int(rng_mess.integers(14, 68))
            resp_h = round(float(rng_mess.uniform(18.5, 44.0)), 1)
            cost_aud = round(lamps * rng_mess.uniform(310.0, 395.0) + faults * 145.0, 2)
            kwh_saved = int(round(lamps * rng_mess.uniform(190.0, 240.0)))
            lit_rows.append([f"2026-{m:02d}", dist_nm, lamps, faults, resp_h, cost_aud, kwh_saved])
    _style_sheet(
        ws_lit,
        ["month", "lighting_district", "led_luminaires_replaced", "control_box_faults",
         "median_fault_response_hrs", "maintenance_spend_aud", "estimated_annual_kwh_saved"],
        lit_rows,
        num_fmts=[None, None, "#,##0", "#,##0", "0.0", "#,##0.00", "#,##0"],
        widths=[11, 22, 22, 19, 24, 21, 25],
    )
    _save_xlsx(
        wb_lit, os.path.join(out_dir, "council_street_lighting_maintenance_2026.xlsx"),
        creator="Todd Holloway",
        created="2026-12-03T01:30:00Z",
        modified="2026-12-04T06:08:00Z",
    )


if __name__ == "__main__":
    generate_pack(os.path.join(TASK_DIR, "target"))
    print("Generated 13 data/spreadsheet files in ag_task4/target/.")
