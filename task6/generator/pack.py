#!/usr/bin/env python3
"""task6/generator/pack.py -- Architecture 19 data pack writer (Vasteras Keramik och Fiber AB).
Generates 9 structured/data files in task6/target/ directly from core.generate_world(SEED):
  - qualification_spec_2027.json
  - metrology_register.sqlite
  - thin_section_microscopy_2026.csv (94,000 rows)
  - busbar_rack_trip_log_2026.csv (89,100 rows)
  - seam_optical_scans_2026.tsv (~170,000 rows)
  - seam_extrusion_strips_2026.csv (1,420 rows)
  - kiln_sintering_energy_tariff_2026.xlsx (distractor #1)
  - raw_powder_batch_assay_certs_2026.json (distractor #2)
  - iso_17025_lab_accreditation_schedule.txt (distractor #3)
"""
import csv
import datetime as dt
import json
import os
import sqlite3
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO_DIR = os.path.dirname(TASK_DIR)
WRITERS = os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

import core as CORE       # noqa: E402
import postprocess as PP  # noqa: E402
import world as WD        # noqa: E402


OBJECTIVES = [
    ("OLY-BX53-10X", "Olympus BX53M", "10x Plan Fluor", 0.650, "2026-01-12"),
    ("OLY-BX53-20X", "Olympus BX53M", "20x Plan Fluor", 0.325, "2026-01-12"),
    ("ZEISS-AXIO-10X", "Zeiss Axio Imager M2m", "10x EC Epiplan", 0.640, "2026-03-04"),
    ("ZEISS-AXIO-20X", "Zeiss Axio Imager M2m", "20x EC Epiplan", 0.320, "2026-03-04"),
]

CONTROLLERS = [
    ("ABB-PLC-V2", "hours", 1.0, "2023-06-01", "Legacy AC500 busbar endurance counter logging elapsed hours"),
    ("ABB-PLC-V3", "minutes", 60.0, "2025-07-01", "Upgraded AC500-eCo busbar endurance counter logging elapsed minutes"),
]


def _write_spec_json(out_dir):
    payload = {
        "organization": WD.ORG,
        "standard": WD.STANDARD_CODE,
        "archive_freeze_date": WD.AS_OF,
        "specifications": [
            {
                "revision_id": "VKF-2027-REV0",
                "status": "PROVISIONAL_DRAFT_2026-09-14",
                "ratification_date": "2026-09-14",
                "superseded_by": "VKF-2027-REV1",
                "survival_floor_r_min": 0.740,
                "pore_limit_um": 55.0,
                "bushing_early_horizon_hours": 360.0,
                "seam_delamination_limit_mm": 40.0,
                "collar_exposure_length_m": 0.110,
                "candidate_formulations": list(WD.CANDIDATES),
                "notes": "Preliminary engineering committee draft prior to autumn Nordic utility review.",
            },
            {
                "revision_id": "VKF-2027-REV1",
                "status": "RATIFIED_2026-12-15",
                "ratification_date": "2026-12-15",
                "superseded_by": None,
                "survival_floor_r_min": CORE.R_MIN,
                "pore_limit_um": CORE.C_PORE_UM,
                "bushing_early_horizon_hours": CORE.TAU_EARLY_H,
                "seam_delamination_limit_mm": CORE.C_SEAM_MM,
                "collar_exposure_length_m": CORE.L_COLLAR_M,
                "candidate_formulations": list(WD.CANDIDATES),
                "calibration_reference_material": WD.REF_LOT,
                "notes": "Ratified statutory qualification parameters for 2027 insulator type qualification.",
            },
        ],
    }
    path = os.path.join(out_dir, WD.FILES["spec_json"])
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, indent=2)
        f.write("\n")


def _write_sqlite_and_data(out_dir, w):
    """Write metrology_register.sqlite, thin_section_microscopy_2026.csv, busbar_rack_trip_log_2026.csv,
    seam_optical_scans_2026.tsv, and seam_extrusion_strips_2026.csv with exact referential parity."""
    aux_rng = np.random.default_rng(CORE.SEED + 777)

    db_path = os.path.join(out_dir, WD.FILES["sqlite_db"])
    if os.path.exists(db_path):
        os.remove(db_path)

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("PRAGMA journal_mode=DELETE")
    cur.execute("PRAGMA page_size=4096")

    cur.execute("""
        CREATE TABLE microscope_objectives (
            microscope_id TEXT PRIMARY KEY,
            instrument_model TEXT NOT NULL,
            objective_lens TEXT NOT NULL,
            um_per_pixel REAL NOT NULL,
            last_stage_micrometer_check TEXT NOT NULL
        )
    """)
    cur.executemany(
        "INSERT INTO microscope_objectives VALUES (?, ?, ?, ?, ?)",
        OBJECTIVES,
    )

    cur.execute("""
        CREATE TABLE specimen_preparations (
            prep_id TEXT PRIMARY KEY,
            formulation TEXT NOT NULL,
            campaign_role TEXT NOT NULL,
            prep_method TEXT NOT NULL,
            section_thickness_um REAL NOT NULL,
            site_location TEXT NOT NULL,
            prepared_by TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE rack_controllers (
            controller_model TEXT PRIMARY KEY,
            logged_time_unit TEXT NOT NULL,
            unit_to_hours_divisor REAL NOT NULL,
            commissioning_date TEXT NOT NULL,
            notes TEXT NOT NULL
        )
    """)
    cur.executemany(
        "INSERT INTO rack_controllers VALUES (?, ?, ?, ?, ?)",
        CONTROLLERS,
    )

    cur.execute("""
        CREATE TABLE test_bench_registry (
            bench_id TEXT PRIMARY KEY,
            formulation TEXT NOT NULL,
            campaign_role TEXT NOT NULL,
            bank_size_m INTEGER NOT NULL,
            controller_model TEXT NOT NULL,
            nominal_voltage_kv REAL NOT NULL,
            hall_bay TEXT NOT NULL,
            FOREIGN KEY (controller_model) REFERENCES rack_controllers(controller_model)
        )
    """)

    # -------------------------------------------------------------------------
    # STEP 1: specimen_preparations + thin_section_microscopy_2026.csv (94,000 rows)
    # -------------------------------------------------------------------------
    prep_rows = []
    micro_path = os.path.join(out_dir, WD.FILES["microscopy_csv"])
    obj_ids = [o[0] for o in OBJECTIVES]
    obj_scale = {o[0]: o[3] for o in OBJECTIVES}

    s1_jobs = []
    for idx_c, name in enumerate(WD.CANDIDATES, 1):
        pid = f"PREP-2026-C{idx_c:02d}"
        meta = WD.FORMULATION_META[name]
        prep_rows.append((
            pid, name, "CANDIDATE_2027", "transmitted_thin_section",
            CORE.T_CAND_UM, meta["site"], WD.PEOPLE["petrography"],
        ))
        s1_jobs.append((pid, name, w["s1"][name], dt.date(2026, 2, 1), 300))

    prep_rows.append((
        "PREP-2025-R15", WD.REF_LOT, "CALIBRATION_REF", "transmitted_thin_section",
        CORE.T_REF_LO_UM, WD.FORMULATION_META[WD.REF_LOT]["site"], WD.PEOPLE["petrography"],
    ))
    prep_rows.append((
        "PREP-2025-R60", WD.REF_LOT, "CALIBRATION_REF", "transmitted_thin_section",
        CORE.T_REF_HI_UM, WD.FORMULATION_META[WD.REF_LOT]["site"], WD.PEOPLE["petrography"],
    ))
    s1_jobs.append(("PREP-2025-R15", WD.REF_LOT, w["s1_ref"]["t15"], dt.date(2025, 4, 1), 210))
    s1_jobs.append(("PREP-2025-R60", WD.REF_LOT, w["s1_ref"]["t60"], dt.date(2025, 4, 15), 210))

    cur.executemany("INSERT INTO specimen_preparations VALUES (?, ?, ?, ?, ?, ?, ?)", prep_rows)

    with open(micro_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow([
            "pore_obs_id", "micrograph_id", "prep_id", "formulation",
            "microscope_id", "scan_date", "apparent_diameter_px",
        ])
        obs_counter = 1
        for pid, name, d_um_arr, base_date, span_days in s1_jobs:
            n_obs = len(d_um_arr)
            # Group into ~100 pores per micrograph (~140 micrographs per candidate)
            n_mics = n_obs // 100
            mic_obj_choices = aux_rng.choice(obj_ids, size=n_mics)
            mic_day_offsets = np.sort(aux_rng.integers(0, span_days, size=n_mics))
            for k in range(n_obs):
                m_idx = min(k // 100, n_mics - 1)
                mid = f"{pid}-M{m_idx + 1:03d}"
                oid = str(mic_obj_choices[m_idx])
                sc_date = (base_date + dt.timedelta(days=int(mic_day_offsets[m_idx]))).isoformat()
                px = float(d_um_arr[k]) / obj_scale[oid]
                writer.writerow([
                    f"POR-{obs_counter:06d}", mid, pid, name, oid, sc_date, f"{px:.4f}",
                ])
                obs_counter += 1

    # -------------------------------------------------------------------------
    # STEP 2: test_bench_registry + busbar_rack_trip_log_2026.csv (89,100 rows)
    # -------------------------------------------------------------------------
    bench_rows = []
    busbar_path = os.path.join(out_dir, WD.FILES["busbar_csv"])
    ctrl_div = {c[0]: c[2] for c in CONTROLLERS}
    halls = ("Bay-East-1", "Bay-East-2", "Bay-West-1", "Bay-West-2")

    s2_jobs = []
    for idx_c, name in enumerate(WD.CANDIDATES, 1):
        s2_jobs.append((f"B26-C{idx_c}", name, "CANDIDATE_2027", CORE.M_CAND, w["s2"][name]["benches"]))
    s2_jobs.append(("B25-R2", WD.REF_LOT, "CALIBRATION_REF", CORE.M_REF_LO, w["s2_ref"]["m2"]["benches"]))
    s2_jobs.append(("B25-R6", WD.REF_LOT, "CALIBRATION_REF", CORE.M_REF_HI, w["s2_ref"]["m6"]["benches"]))

    with open(busbar_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow([
            "trip_log_id", "bench_id", "formulation", "controller_model",
            "trip_seq", "elapsed_reading",
        ])
        trip_counter = 1
        for prefix, name, role, bank_m, benches in s2_jobs:
            for b_idx, times_h in enumerate(benches, 1):
                bid = f"{prefix}-{b_idx:03d}"
                # Split benches roughly 50/50 between ABB-PLC-V2 (hours) and ABB-PLC-V3 (minutes)
                cmodel = "ABB-PLC-V3" if (b_idx % 2 == 0) else "ABB-PLC-V2"
                mult = ctrl_div[cmodel]
                hall = halls[(b_idx - 1) % len(halls)]
                bench_rows.append((bid, name, role, int(bank_m), cmodel, 145.0, hall))
                for seq_i, t_h in enumerate(times_h):
                    reading = float(t_h) * mult
                    writer.writerow([
                        f"TRP-{trip_counter:06d}", bid, name, cmodel, seq_i, f"{reading:.6f}",
                    ])
                    trip_counter += 1

    cur.executemany("INSERT INTO test_bench_registry VALUES (?, ?, ?, ?, ?, ?, ?)", bench_rows)
    conn.commit()
    cur.execute("VACUUM")
    conn.close()

    # -------------------------------------------------------------------------
    # STEP 3: seam_extrusion_strips_2026.csv + seam_optical_scans_2026.tsv
    # -------------------------------------------------------------------------
    strips_path = os.path.join(out_dir, WD.FILES["seam_strips_csv"])
    scans_path = os.path.join(out_dir, WD.FILES["seam_tsv"])

    s3_jobs = []
    for idx_c, name in enumerate(WD.CANDIDATES, 1):
        s3_jobs.append((f"STR26-C{idx_c}", name, "CANDIDATE_2026", w["s3"][name]["strips"], dt.date(2026, 3, 1), 280))
    s3_jobs.append(("STR25-RLO", WD.REF_LOT, "REF_LOW_RATE_2025", w["s3_ref"]["lo"]["strips"], dt.date(2025, 5, 1), 160))
    s3_jobs.append(("STR25-RHI", WD.REF_LOT, "REF_HIGH_RATE_2025", w["s3_ref"]["hi"]["strips"], dt.date(2025, 6, 1), 160))

    with open(strips_path, "w", encoding="utf-8", newline="") as fm, \
         open(scans_path, "w", encoding="utf-8", newline="") as fs:
        wm = csv.writer(fm, lineterminator="\n")
        wm.writerow(["strip_id", "formulation", "scan_campaign", "strip_length_mm", "scan_date", "scanner_line"])
        ws = csv.writer(fs, delimiter="\t", lineterminator="\n")
        ws.writerow(["zone_id", "strip_id", "zone_seq", "zone_start_mm", "zone_end_mm"])

        zone_counter = 1
        for prefix, name, camp, strips_list, base_date, span_days in s3_jobs:
            offsets = np.sort(aux_rng.integers(0, span_days, size=len(strips_list)))
            for s_idx, (vs, ve) in enumerate(strips_list, 1):
                sid = f"{prefix}-{s_idx:03d}"
                sdate = (base_date + dt.timedelta(days=int(offsets[s_idx - 1]))).isoformat()
                line_code = f"OPT-SCAN-{(s_idx % 2) + 1}"
                wm.writerow([sid, name, camp, f"{CORE.L_STRIP_MM:.1f}", sdate, line_code])
                for z_seq, (zs, ze) in enumerate(zip(vs, ve), 1):
                    ws.writerow([f"ZN-{zone_counter:06d}", sid, z_seq, f"{float(zs):.4f}", f"{float(ze):.4f}"])
                    zone_counter += 1


def _write_distractors(out_dir):
    """Write three authentic Swedish ceramic-manufacturing distractors (zero boilerplate tells)."""
    drng = np.random.default_rng(CORE.SEED + 999)

    # 1. Nord Pool SE3 kiln sintering electricity tariff workbook (XLSX)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "SE3 Kiln Tariffs 2026"
    ws.views.sheetView[0].showGridLines = True
    navy_fill = PatternFill("solid", fgColor="1B365D")
    sub_fill = PatternFill("solid", fgColor="E8EEF5")
    thin = Side(style="thin", color="C7D1DC")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    ws["A1"] = "Vasteras Keramik och Fiber AB - 2026 Nord Pool SE3 Kiln Sintering Electricity Schedule (SEK)"
    ws["A1"].font = Font(name="Calibri", size=12, bold=True, color="1B365D")
    ws["A2"] = f"Compiled by {WD.PEOPLE['planning']} (Production Planning) | Bidding Zone: SE3 Stockholm | Archive Close: 2026-12-31"
    ws["A2"].font = Font(name="Calibri", size=9.5, italic=True, color="4A5A6A")

    headers = [
        "Month", "Kiln Line", "Plant Site", "Mean SE3 Spot (SEK/MWh)",
        "Peak SE3 Spot (SEK/MWh)", "Sintering Consumption (MWh)", "Estimated Kiln Power Cost (SEK)"
    ]
    for col_i, h in enumerate(headers, 1):
        c = ws.cell(row=4, column=col_i, value=h)
        c.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        c.fill = navy_fill
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = bdr

    kilns = [
        ("K-1", "Vasteras Plant A", 410.0),
        ("K-2", "Vasteras Plant B", 385.0),
        ("K-3", "Linkoping Works", 460.0),
        ("K-4", "Karlstad Works", 340.0),
        ("K-5", "Linkoping Works", 395.0),
    ]
    row_i = 5
    for m_num in range(1, 13):
        month_str = f"2026-{m_num:02d}"
        season_base = 690.0 + 180.0 * np.cos(2.0 * np.pi * (m_num - 1) / 12.0)
        for k_id, site, base_mwh in kilns:
            mean_spot = round(float(season_base + drng.normal(0.0, 28.0)), 2)
            peak_spot = round(float(mean_spot * (1.55 + drng.uniform(0.08, 0.28))), 2)
            mwh = round(float(base_mwh * drng.uniform(0.92, 1.09)), 1)
            ws.cell(row=row_i, column=1, value=month_str)
            ws.cell(row=row_i, column=2, value=k_id)
            ws.cell(row=row_i, column=3, value=site)
            ws.cell(row=row_i, column=4, value=mean_spot).number_format = "#,##0.00"
            ws.cell(row=row_i, column=5, value=peak_spot).number_format = "#,##0.00"
            ws.cell(row=row_i, column=6, value=mwh).number_format = "#,##0.0"
            c_cost = ws.cell(row=row_i, column=7, value=f"=ROUND(D{row_i}*F{row_i},0)")
            c_cost.number_format = "#,##0"
            for ci in range(1, 8):
                cell = ws.cell(row=row_i, column=ci)
                cell.font = Font(name="Calibri", size=9.5)
                cell.border = bdr
                if row_i % 2 == 0:
                    cell.fill = sub_fill
            row_i += 1

    widths = [12, 12, 20, 24, 24, 26, 28]
    for ci, w_val in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(ci)].width = w_val
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0

    xlsx_path = os.path.join(out_dir, WD.FILES["tariff_xlsx"])
    wb.save(xlsx_path)
    PP.normalize_ooxml(
        xlsx_path,
        creator=WD.PEOPLE["planning"],
        last_by=WD.PEOPLE["planning"],
        created=WD.TARIFF_CREATED_UTC,
        modified=WD.TARIFF_MODIFIED_UTC,
        title="2026 Nord Pool SE3 Kiln Sintering Electricity Schedule",
        excel=True,
        company=WD.ORG,
    )

    # 2. Raw ceramic oxide powder batch assay certificates (JSON)
    suppliers = [
        ("Nordic Alumina AB", "Sundsvall", "Al2O3 Calcined Grade 99.6"),
        ("Rheinische Zirkon GmbH", "Duisburg", "3Y-TZP Yttria-Zirconia"),
        ("Skagerak Nitrid AS", "Porsgrunn", "Alpha-Si3N4 Powder"),
        ("Bergslagen Mineral AB", "Orebro", "Fused Mullite Feedstock"),
        ("Vattenfall Kemi Industri", "Stenungsund", "High-Purity MgAl2O4 Spinel"),
    ]
    certs = []
    for i in range(1, 46):
        sup, city, grade = suppliers[(i - 1) % len(suppliers)]
        day_off = int(drng.integers(0, 350))
        cdate = (dt.date(2026, 1, 5) + dt.timedelta(days=day_off)).isoformat()
        certs.append({
            "certificate_no": f"EN10204-3.1-2026-{i:03d}",
            "supplier": sup,
            "origin_city": city,
            "powder_grade": grade,
            "delivery_date": cdate,
            "lot_mass_kg": int(drng.choice([1200, 1800, 2400, 3000])),
            "oxide_purity_pct": round(float(drng.uniform(99.35, 99.88)), 3),
            "bet_surface_area_m2_g": round(float(drng.uniform(6.2, 14.8)), 2),
            "moisture_loss_on_ignition_pct": round(float(drng.uniform(0.08, 0.42)), 3),
            "iron_impurity_ppm": int(drng.integers(18, 95)),
            "incoming_qc_status": "RELEASED_TO_STORE",
        })
    p_path = os.path.join(out_dir, WD.FILES["powder_json"])
    with open(p_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump({
            "document_type": "Incoming Raw Ceramic Powder Vendor Assay Register",
            "organization": WD.ORG,
            "archive_close": WD.AS_OF,
            "certificates": certs,
        }, f, indent=2)
        f.write("\n")

    # 3. SWEDAC ISO/IEC 17025 lab accreditation audit schedule (plain text)
    lines = [
        "VASTERAS KERAMIK OCH FIBER AB",
        "SWEDAC ISO/IEC 17025 ACCREDITATION & INSTRUMENT AUDIT CALENDAR (2026)",
        f"Prepared by: {WD.PEOPLE['qa_reviewer']} (Quality Assurance, Vasteras)",
        "Accreditation No.: SWEDAC-LAB-4819  |  Scope: Ceramic Metrology & HV Endurance",
        "Archive Cut-Off: 2026-12-31",
        "-" * 78,
        "Date        Lab Section           Equipment / Scope                     Lead",
        "-" * 78,
        f"2026-01-12  Petrography Hall      Olympus BX53M stage micrometer check  {WD.PEOPLE['petrography']}",
        f"2026-03-04  Petrography Hall      Zeiss Axio M2m reticle verification   {WD.PEOPLE['petrography']}",
        f"2026-04-22  HV Endurance Hall     145 kV impulse divider calibration    {WD.PEOPLE['endurance']}",
        f"2026-06-16  Optical Seam Bay      Laser encoder pitch audit (OPT-1/2)   {WD.PEOPLE['optical_seam']}",
        f"2026-08-27  HV Endurance Hall     ABB-PLC-V2/V3 clock drift check       {WD.PEOPLE['endurance']}",
        f"2026-10-14  Central Quality Lab   SWEDAC annual surveillance audit      {WD.PEOPLE['qa_reviewer']}",
        f"2026-11-19  Production Planning   Kiln thermocouple loop review         {WD.PEOPLE['planning']}",
        f"2026-12-09  Materials Qual. Desk  Year-end traceability sign-off        {WD.PEOPLE['director']}",
        "-" * 78,
        "Cycle Status: 2026 annual surveillance cycle closed with zero open findings.",
        "Record Scope: Administrative ISO/IEC 17025 compliance scheduling register.",
        "",
    ]
    a_path = os.path.join(out_dir, WD.FILES["accred_txt"])
    with open(a_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))


def write_all_data(out_dir):
    w = CORE.generate_world(CORE.SEED)
    _write_spec_json(out_dir)
    _write_sqlite_and_data(out_dir, w)
    _write_distractors(out_dir)


if __name__ == "__main__":
    out = os.path.join(TASK_DIR, "target")
    os.makedirs(out, exist_ok=True)
    write_all_data(out)
