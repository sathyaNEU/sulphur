#!/usr/bin/env python3
"""Generate the 12 data/XLSX/CSV files of ag_task7 v2 (HMHQC Switzerland) under target/."""
from __future__ import annotations

import calendar
import csv
import datetime as dt
import os
import sys
from zoneinfo import ZoneInfo

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import postprocess  # noqa: E402

ZUR = ZoneInfo("Europe/Zurich")
ORG = "Helvetic Mutual Hospital Quality Consortium"

LEGACY_MAP = {
    "ZURI-KSP": "CH-H1",
    "BERN-INS": "CH-H2",
    "BASE-UNI": "CH-H3",
    "GENV-HUG": "CH-H4",
    "VAUD-CHU": "CH-H5",
    "TICI-EOC": "CH-H6",
}

CANTONS = {
    "ZURI-KSP": "Zurich",
    "BERN-INS": "Bern",
    "BASE-UNI": "Basel-Stadt",
    "GENV-HUG": "Geneve",
    "VAUD-CHU": "Vaud",
    "TICI-EOC": "Ticino",
}

SURGICAL_BEDS = {
    "ZURI-KSP": 410,
    "BERN-INS": 365,
    "BASE-UNI": 320,
    "GENV-HUG": 345,
    "VAUD-CHU": 310,
    "TICI-EOC": 240,
}

# Swiss personas from guard.py names --geo Switzerland --seed 707
PEOPLE = [
    "Reto Schurch",
    "Giuseppina Isler",
    "Angela Wehrli",
    "Rahel Mayer",
    "Lynn Ackermann",
    "Jacqueline Ritter",
    "Hanna Stauffer",
    "Imer Bauer",
]


def _fmt_date(d: dt.date, rng: np.random.Generator, slash_p: float = 0.25) -> str:
    if rng.random() < slash_p:
        return d.strftime("%d/%m/%Y")
    return d.strftime("%Y-%m-%d")


def _write_csv(path: str, headers: list[str], rows: list[list]) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)


def _style_table(ws, header_row: int = 1, col_widths: list[int] | None = None) -> None:
    navy = PatternFill("solid", fgColor="1B365D")
    ice = PatternFill("solid", fgColor="EDF2F8")
    thin = Side(style="thin", color="CBD5E1")
    box = Border(left=thin, right=thin, top=thin, bottom=thin)
    for cell in ws[header_row]:
        cell.fill = navy
        cell.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = box
    for r in range(header_row + 1, ws.max_row + 1):
        for cell in ws[r]:
            cell.font = Font(name="Calibri", size=10, color="111827")
            cell.border = box
            if r % 2 == 1:
                cell.fill = ice
    ws.views.sheetView[0].showGridLines = True
    if col_widths:
        for i, w in enumerate(col_widths, start=1):
            ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w


def generate_pack(target_dir: str) -> dict:
    os.makedirs(target_dir, exist_ok=True)
    rng = np.random.default_rng(7079)

    d1 = core.generate_step1_data()
    d2 = core.generate_step2_data()
    d3 = core.generate_step3_data()
    ep_denom_map = d3["ep_denom_map"]

    # 1. hospital_code_crosswalk.csv (strict 2025-01-01 cutover across ALL files)
    cw_rows = []
    for h in core.HOSPITALS:
        cw_rows.append([LEGACY_MAP[h], h, core.HOSPITAL_NAMES[h], CANTONS[h], "2025-01-01"])
    _write_csv(
        os.path.join(target_dir, "hospital_code_crosswalk.csv"),
        ["legacy_code", "canonical_hospital_code", "network_name", "canton", "cutover_date"],
        cw_rows,
    )

    # 2. hospital_network_roster_2027.xlsx (6 ACTIVE_2027 with bed-scaled denominators + 2 superseded DRAFT_2026)
    wb_ros = openpyxl.Workbook()
    ws_ros = wb_ros.active
    ws_ros.title = "Network_Roster_2027"
    ws_ros.append([
        "roster_id", "hospital_code", "network_name", "canton",
        "active_surgical_beds", "overrun_episode_denominator", "contract_cycle", "status",
    ])
    for idx, h in enumerate(core.HOSPITALS, start=1):
        ws_ros.append([
            f"ROS-2027-{idx:02d}", h, core.HOSPITAL_NAMES[h], CANTONS[h],
            SURGICAL_BEDS[h], int(ep_denom_map[h]), "2027_CONTRACT", "ACTIVE_2027",
        ])
    ws_ros.append(["ROS-2026-D1", "ZURI-KSP", core.HOSPITAL_NAMES["ZURI-KSP"], "Zurich", 398, 148, "2027_CONTRACT", "DRAFT_2026"])
    ws_ros.append(["ROS-2026-D2", "BASE-UNI", core.HOSPITAL_NAMES["BASE-UNI"], "Basel-Stadt", 308, 134, "2027_CONTRACT", "DRAFT_2026"])
    _style_table(ws_ros, 1, [15, 14, 34, 15, 20, 26, 16, 14])
    ros_path = os.path.join(target_dir, "hospital_network_roster_2027.xlsx")
    wb_ros.save(ros_path)
    postprocess.normalize_ooxml(
        ros_path, creator=PEOPLE[0], last_by=PEOPLE[1],
        created="2026-12-27T09:14:22Z", modified="2026-12-28T11:36:10Z",
        title="HMHQC Cantonal Hospital Network Roster 2027", excel=True, company=ORG,
    )

    # 3. procedure_reference_weights_2027.xlsx (2 tabs; authoritative denominator lives strictly in roster)
    wb_pw = openpyxl.Workbook()
    ws_pw = wb_pw.active
    ws_pw.title = "Procedure_Weights_2027"
    ws_pw.append(["weight_id", "procedure_class", "reference_weight", "effective_cycle", "status"])
    for idx, pr in enumerate(core.PROCS, start=1):
        ws_pw.append([f"PW-2027-0{idx}", pr, round(1.0 / 3.0, 12), "2027_CONTRACT", "ACTIVE_2027"])
    ws_pw.append(["PW-2026-D1", "CARDIAC_VALVE", 0.25, "2027_CONTRACT", "DRAFT_2026"])
    ws_pw.append(["PW-2026-D2", "ORTHO_REVISION", 0.50, "2027_CONTRACT", "DRAFT_2026"])
    ws_pw.append(["PW-2026-D3", "VASCULAR_GRAFT", 0.25, "2027_CONTRACT", "DRAFT_2026"])
    _style_table(ws_pw, 1, [14, 20, 18, 16, 14])

    ws_bp = wb_pw.create_sheet("Benchmark_Parameters_2027")
    ws_bp.append(["param_id", "parameter_name", "value", "unit", "status"])
    ws_bp.append(["BP-2027-01", "remediation_benchmark_threshold", float(core.LINE_CHF), "CHF_per_episode", "ACTIVE_2027"])
    ws_bp.append(["BP-2027-02", "reference_acuity_x_star", 0.0, "acuity_score_units", "ACTIVE_2027"])
    ws_bp.append(["BP-2026-D1", "remediation_benchmark_threshold", 29600.0, "CHF_per_episode", "DRAFT_2026"])
    _style_table(ws_bp, 1, [14, 34, 14, 22, 14])
    pw_path = os.path.join(target_dir, "procedure_reference_weights_2027.xlsx")
    wb_pw.save(pw_path)
    postprocess.normalize_ooxml(
        pw_path, creator=PEOPLE[1], last_by=PEOPLE[2],
        created="2026-12-27T14:22:08Z", modified="2026-12-28T16:08:40Z",
        title="HMHQC Procedure Reference Weights and Benchmark Parameters 2027", excel=True, company=ORG,
    )

    # 4. bundled_complication_ledger_2025_2026.csv (18,000 clean + 200 replays; 2025-2026 -> canonical codes strictly!)
    s1_rows = []
    n1 = len(d1["cost"])
    for i in range(n1):
        yr = int(d1["yr"][i])
        day_off = int(rng.integers(0, 365))
        sdate = dt.date(yr, 1, 1) + dt.timedelta(days=day_off)
        hb = str(d1["hub"][i])
        ds = str(d1["disch"][i])
        s1_rows.append([
            f"EP-{yr}-{i + 1:06d}",
            _fmt_date(sdate, rng, 0.25),
            hb,
            ds,
            str(d1["proc"][i]),
            f"{float(d1['cost'][i]):.2f}",
            "SETTLED",
        ])
    dup1_idx = rng.choice(n1, size=200, replace=False)
    for idx in dup1_idx:
        s1_rows.append(list(s1_rows[int(idx)]))
    rng.shuffle(s1_rows)
    _write_csv(
        os.path.join(target_dir, "bundled_complication_ledger_2025_2026.csv"),
        ["episode_id", "settlement_date", "staging_hub", "discharge_hospital", "procedure_class", "complication_cost_chf", "record_status"],
        s1_rows,
    )

    # 5. surgical_acuity_cost_panel_2024_2026.csv (18,000 clean + 180 replays; pre-2025 legacy codes strictly!)
    m2 = d2["main"]
    n2 = len(m2["y"])
    s2_rows = []
    for i in range(n2):
        yr, mo = int(m2["yr"][i]), int(m2["mo"][i])
        max_d = calendar.monthrange(yr, mo)[1]
        day = int(rng.integers(1, max_d + 1))
        sdate = dt.date(yr, mo, day)
        h = str(m2["h"][i])
        h_out = LEGACY_MAP[h] if yr < 2025 else h
        s2_rows.append([
            f"CAS-{yr}-{i + 1:06d}",
            _fmt_date(sdate, rng, 0.25),
            h_out,
            str(m2["ch"][i]),
            f"{float(m2['w'][i]):.4f}",
            f"{float(m2['y'][i]):.2f}",
        ])
    dup2_idx = rng.choice(n2, size=180, replace=False)
    for idx in dup2_idx:
        s2_rows.append(list(s2_rows[int(idx)]))
    rng.shuffle(s2_rows)
    _write_csv(
        os.path.join(target_dir, "surgical_acuity_cost_panel_2024_2026.csv"),
        ["case_id", "surgery_date", "hospital_code", "intake_channel", "preop_acuity_score", "surgical_episode_cost_chf"],
        s2_rows,
    )

    # 6. paired_acuity_workups_2025_2026.csv (2,200 clean + 40 replays; 2025-2026 -> canonical codes strictly!)
    r2 = d2["rep"]
    nr = len(r2["y"])
    rep_rows = []
    for i in range(nr):
        yr, mo = int(r2["yr"][i]), int(r2["mo"][i])
        max_d = calendar.monthrange(yr, mo)[1]
        day = int(rng.integers(1, max_d + 1))
        sdate = dt.date(yr, mo, day)
        h = str(r2["h"][i])
        rep_rows.append([
            f"WKP-{yr}-{i + 1:05d}",
            _fmt_date(sdate, rng, 0.25),
            h,
            str(r2["ch"][i]),
            f"{float(r2['w1'][i]):.4f}",
            f"{float(r2['w2'][i]):.4f}",
            f"{float(r2['y'][i]):.2f}",
        ])
    dupr_idx = rng.choice(nr, size=40, replace=False)
    for idx in dupr_idx:
        rep_rows.append(list(rep_rows[int(idx)]))
    rng.shuffle(rep_rows)
    _write_csv(
        os.path.join(target_dir, "paired_acuity_workups_2025_2026.csv"),
        ["workup_pair_id", "assessment_date", "hospital_code", "intake_channel", "acuity_score_a", "acuity_score_b", "surgical_episode_cost_chf"],
        rep_rows,
    )

    # 7. daily_ward_telemetry_2024_2026.csv (1,095 * 6 * 3 = 19,710 clean + 190 replays; realistic decimal rounding)
    tele = d3["tele"]
    n_days, n_h, n_u = tele.shape
    base_date = dt.date(2024, 1, 1)
    t_rows = []
    t_seq = 1
    for d_idx in range(n_days):
        cur_d = base_date + dt.timedelta(days=d_idx)
        for hi, h in enumerate(core.HOSPITALS):
            h_out = LEGACY_MAP[h] if cur_d.year < 2025 else h
            for ui, u in enumerate(core.UNITS):
                # Realistic per-unit operational telemetry precision
                fmt_val = f"{float(tele[d_idx, hi, ui]):.2f}" if ui == 0 else f"{float(tele[d_idx, hi, ui]):.1f}"
                t_rows.append([
                    f"TEL-{t_seq:06d}",
                    _fmt_date(cur_d, rng, 0.25),
                    h_out,
                    u,
                    fmt_val,
                ])
                t_seq += 1
    dupt_idx = rng.choice(len(t_rows), size=190, replace=False)
    for idx in dupt_idx:
        t_rows.append(list(t_rows[int(idx)]))
    rng.shuffle(t_rows)
    _write_csv(
        os.path.join(target_dir, "daily_ward_telemetry_2024_2026.csv"),
        ["telemetry_id", "obs_date", "hospital_code", "ward_unit", "ward_load_index"],
        t_rows,
    )

    # 8. ward_overrun_incidents_2024_2026.csv (jittered per-hospital schedule + 16 replays; NEVER writes true_origin!)
    inc_rows = []
    for (iid, yr, day_idx, h, cost_chf, signoff, _tu) in d3["incidents"]:
        cur_d = base_date + dt.timedelta(days=int(day_idx))
        h_out = LEGACY_MAP[h] if cur_d.year < 2025 else h
        inc_rows.append([
            iid,
            _fmt_date(cur_d, rng, 0.25),
            h_out,
            f"{float(cost_chf):.2f}",
            signoff,
        ])
    dupi_idx = rng.choice(len(inc_rows), size=16, replace=False)
    for idx in dupi_idx:
        inc_rows.append(list(inc_rows[int(idx)]))
    rng.shuffle(inc_rows)
    _write_csv(
        os.path.join(target_dir, "ward_overrun_incidents_2024_2026.csv"),
        ["incident_id", "discharge_date", "hospital_code", "overrun_cost_chf", "final_signoff_ward"],
        inc_rows,
    )

    # 9. transfer_agreements_register_2026.csv (inter-cantonal step-down referral protocol table)
    tr_rows = [
        ["TA-2025-01", "ZURI-KSP", "TICI-EOC", "CARDIAC_VALVE", "STEP_DOWN_RECOVERY", "ACTIVE_2027"],
        ["TA-2025-02", "ZURI-KSP", "VAUD-CHU", "VASCULAR_GRAFT", "STEP_DOWN_RECOVERY", "ACTIVE_2027"],
        ["TA-2025-03", "ZURI-KSP", "TICI-EOC", "ORTHO_REVISION", "POST_ACUTE_REHAB", "ACTIVE_2027"],
        ["TA-2025-04", "TICI-EOC", "ZURI-KSP", "ORTHO_REVISION", "TERTIARY_FOLLOWUP", "ACTIVE_2027"],
        ["TA-2025-05", "VAUD-CHU", "ZURI-KSP", "CARDIAC_VALVE", "TERTIARY_FOLLOWUP", "ACTIVE_2027"],
        ["TA-2025-06", "BERN-INS", "BASE-UNI", "VASCULAR_GRAFT", "OVERFLOW_SHARE", "ACTIVE_2027"],
        ["TA-2025-07", "BASE-UNI", "BERN-INS", "CARDIAC_VALVE", "RECIPROCAL_COVER", "ACTIVE_2027"],
        ["TA-2025-08", "GENV-HUG", "VAUD-CHU", "CARDIAC_VALVE", "ROMANDIE_POOL", "ACTIVE_2027"],
        ["TA-2025-09", "VAUD-CHU", "GENV-HUG", "ORTHO_REVISION", "ROMANDIE_POOL", "ACTIVE_2027"],
        ["TA-2024-D1", "ZURI-KSP", "BERN-INS", "CARDIAC_VALVE", "INTERIM_TRIAL", "DRAFT_2026"],
    ]
    _write_csv(
        os.path.join(target_dir, "transfer_agreements_register_2026.csv"),
        ["agreement_id", "staging_hub", "receiving_hospital", "primary_procedure", "transfer_category", "status"],
        tr_rows,
    )

    # 10. consortium_cost_bulletin_2024_2026.xlsx (purely factual hospital activity & volume summary; ZERO cost ranking!)
    wb_bul = openpyxl.Workbook()
    ws_bul = wb_bul.active
    ws_bul.title = "Network_Activity_2024_2026"
    ws_bul.append([
        "hospital_code", "network_name", "canton", "active_surgical_beds",
        "inpatient_admissions_2026", "elective_surgical_cases_2026", "mean_los_days_2026", "outpatient_visits_2026",
    ])
    act_meta = {
        "ZURI-KSP": (16420, 6180, 5.4, 48920),
        "BERN-INS": (14850, 5490, 5.2, 43110),
        "BASE-UNI": (12740, 4810, 5.6, 37640),
        "GENV-HUG": (14110, 5260, 5.8, 42480),
        "VAUD-CHU": (12390, 4640, 4.9, 36950),
        "TICI-EOC": (9480, 3510, 5.1, 28120),
    }
    for h in sorted(core.HOSPITALS):
        adm, elec, los, outp = act_meta[h]
        ws_bul.append([h, core.HOSPITAL_NAMES[h], CANTONS[h], SURGICAL_BEDS[h], adm, elec, los, outp])
    _style_table(ws_bul, 1, [14, 34, 14, 20, 24, 26, 18, 22])
    bul_path = os.path.join(target_dir, "consortium_cost_bulletin_2024_2026.xlsx")
    wb_bul.save(bul_path)
    postprocess.normalize_ooxml(
        bul_path, creator=PEOPLE[2], last_by=PEOPLE[3],
        created="2026-12-28T10:12:48Z", modified="2026-12-29T15:24:16Z",
        title="HMHQC Cantonal Network Activity Summary 2024-2026", excel=True, company=ORG,
    )

    # 11. Distractor CSV: hospital_laundry_linen_log_2026.csv (72 monthly rows, exact month-end dates & bed-scaled weight)
    lin_rows = []
    for mo in range(1, 13):
        last_day = calendar.monthrange(2026, mo)[1]
        me_str = f"2026-{mo:02d}-{last_day:02d}"
        for h in core.HOSPITALS:
            beds = SURGICAL_BEDS[h]
            kg = round(beds * float(rng.uniform(54.0, 68.0)) * (last_day / 30.0), 1)
            unit_rate = round(float(rng.uniform(2.38, 2.82)), 2)
            chf = round(kg * unit_rate, 2)
            lin_rows.append([f"LIN-2026-{mo:02d}-{h}", me_str, h, kg, chf, int(rng.integers(86, 99))])
    _write_csv(
        os.path.join(target_dir, "hospital_laundry_linen_log_2026.csv"),
        ["batch_id", "month_end", "hospital_code", "linen_weight_kg", "laundry_spend_chf", "sterile_turnaround_pct"],
        lin_rows,
    )

    # 12. Distractor XLSX: canteen_refrigeration_checks_2026.xlsx (varied check dates & 3 CALIBRATION_NOTE rows)
    wb_ref = openpyxl.Workbook()
    ws_ref = wb_ref.active
    ws_ref.title = "Cold_Room_Logs_2026"
    ws_ref.append(["check_id", "inspection_date", "hospital_code", "chiller_temp_c", "freezer_temp_c", "hygiene_status"])
    ref_records = []
    cal_notes = {(3, "BASE-UNI"), (7, "GENV-HUG"), (11, "TICI-EOC")}
    for mo in range(1, 13):
        for h in core.HOSPITALS:
            day = int(rng.integers(5, 25))
            d_str = f"2026-{mo:02d}-{day:02d}"
            is_note = (mo, h) in cal_notes
            chiller = round(float(rng.uniform(4.7, 5.2) if is_note else rng.uniform(2.1, 4.3)), 1)
            freezer = round(float(rng.uniform(-20.4, -18.2)), 1)
            status = "CALIBRATION_NOTE" if is_note else "CONFORMING"
            ref_records.append((d_str, f"CR-2026-{mo:02d}-{h}", h, chiller, freezer, status))
    ref_records.sort(key=lambda x: (x[0], x[2]))
    for d_str, cid, h, chiller, freezer, status in ref_records:
        ws_ref.append([cid, d_str, h, chiller, freezer, status])
    _style_table(ws_ref, 1, [20, 16, 15, 16, 16, 18])
    ref_path = os.path.join(target_dir, "canteen_refrigeration_checks_2026.xlsx")
    wb_ref.save(ref_path)
    postprocess.normalize_ooxml(
        ref_path, creator=PEOPLE[4], last_by=PEOPLE[5],
        created="2026-12-22T08:40:14Z", modified="2026-12-24T13:18:52Z",
        title="HMHQC Hospital Canteen Refrigeration Compliance Log 2026", excel=True, company=ORG,
    )

    return {"n_s1_raw": len(s1_rows), "n_s2_raw": len(s2_rows), "n_rep_raw": len(rep_rows), "n_tele_raw": len(t_rows), "n_inc_raw": len(inc_rows)}


if __name__ == "__main__":
    info = generate_pack(os.path.join(TASK_DIR, "target"))
    print("Generated ag_task7 pack:", info)
