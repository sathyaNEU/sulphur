#!/usr/bin/env python3
"""Generate the 12 data/spreadsheet/distractor files for ag_task8 v2 (DRPDN Denmark) under target/."""
from __future__ import annotations

import csv
import datetime as dt
import os
import sys
from zoneinfo import ZoneInfo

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

CPH = ZoneInfo("Europe/Copenhagen")

LEGACY_CODES = {
    "KOBE-HOV": "DK-R1",
    "AARH-MID": "DK-R2",
    "ODEN-SYD": "DK-R3",
    "AALB-NOR": "DK-R4",
    "ROSK-SJA": "DK-R5",
    "ESBJ-VES": "DK-R6",
}

REGION_META = {
    "KOBE-HOV": ("Copenhagen Capital Region", "Copenhagen", "Region Hovedstaden Dispensing Board", 68),
    "AARH-MID": ("Aarhus Central Jutland Region", "Aarhus", "Region Midtjylland Dispensing Board", 54),
    "ODEN-SYD": ("Odense Southern Denmark Region", "Odense", "Region Syddanmark Dispensing Board", 48),
    "AALB-NOR": ("Aalborg North Jutland Region", "Aalborg", "Region Nordjylland Dispensing Board", 41),
    "ROSK-SJA": ("Roskilde Zealand Region", "Roskilde", "Region Sjaelland Dispensing Board", 44),
    "ESBJ-VES": ("Esbjerg West Coast Region", "Esbjerg", "Vestjylland Dispensing Board", 39),
}

POLICY_DATES = {
    "KOBE-HOV": "NONE_SCHEDULED",
    "AARH-MID": "2025-07-01",
    "ODEN-SYD": "NONE_SCHEDULED",
    "AALB-NOR": "2027-04-01",
    "ROSK-SJA": "2025-01-01",
    "ESBJ-VES": "2026-07-01",
}

NAVY = "1B365D"
ZEBRA = "F8FAFC"
BORDER_C = "CBD5E1"
THIN = Side(style="thin", color=BORDER_C)
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def _fmt_date(d: dt.date, slash: bool) -> str:
    return d.strftime("%d/%m/%Y") if slash else d.isoformat()


def _write_csv(path: str, headers: list[str], rows: list[list]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)


def _save_styled_xlsx(path: str, sheet_title: str, headers: list[str], rows: list[list],
                      col_widths: list[int], author: str, created: dt.datetime,
                      num_fmts: dict[int, str] | None = None) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sheet_title
    ws.views.sheetView[0].showGridLines = True
    hdr_fill = PatternFill("solid", fgColor=NAVY)
    z_fill = PatternFill("solid", fgColor=ZEBRA)
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1E293B")

    for ci, h in enumerate(headers, start=1):
        c = ws.cell(row=1, column=ci, value=h)
        c.fill = hdr_fill
        c.font = hdr_font
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BOX
    ws.row_dimensions[1].height = 24

    for ri, row in enumerate(rows, start=2):
        for ci, val in enumerate(row, start=1):
            c = ws.cell(row=ri, column=ci, value=val)
            c.font = body_font
            c.border = BOX
            if ri % 2 == 1:
                c.fill = z_fill
            if num_fmts and ci in num_fmts:
                c.number_format = num_fmts[ci]
            if isinstance(val, (int, float)):
                c.alignment = Alignment(horizontal="right", vertical="center")
            else:
                c.alignment = Alignment(horizontal="left", vertical="center")
        ws.row_dimensions[ri].height = 19

    for ci, w in enumerate(col_widths, start=1):
        ws.column_dimensions[get_column_letter(ci)].width = w
    ws.freeze_panes = "A2"
    wb.save(path)
    iso_ts = created.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    postprocess.normalize_ooxml(
        path,
        creator=author,
        last_by=author,
        created=iso_ts,
        modified=iso_ts,
        title=sheet_title.replace("_", " "),
        excel=True,
        company="Danish Regional Pharmacovigilance and Dispensing Network",
    )


def _month_end_day(yr: int, mo: int) -> int:
    if mo == 2:
        return 29 if (yr % 4 == 0 and (yr % 100 != 0 or yr % 400 == 0)) else 28
    return 30 if mo in (4, 6, 9, 11) else 31


def generate_pack(target_dir: str) -> dict:
    os.makedirs(target_dir, exist_ok=True)
    d1 = core.generate_step1_data(core.SEED + 101)
    d2 = core.generate_step2_data(core.SEED + 202)
    d3 = core.generate_step3_data(core.SEED + 303)
    rng_m = np.random.default_rng(core.SEED + 404)

    # 1. region_code_crosswalk.csv (uniform 2025-01-01 cutover)
    cw_rows = []
    for r in core.REGIONS:
        rname, city, board, _ = REGION_META[r]
        cw_rows.append([
            LEGACY_CODES[r], r, rname, city, board, "2025-01-01",
            "Legacy regional dispensing code migrated to canonical DRPDN network code on 1 Jan 2025",
        ])
    _write_csv(
        os.path.join(target_dir, "region_code_crosswalk.csv"),
        ["legacy_region_code", "canonical_region_code", "region_name", "hub_city",
         "former_dispensing_board", "cutover_date", "mapping_note"],
        cw_rows,
    )

    # 2. regional_pharmacy_roster_2027.xlsx (6 ACTIVE_2027 + 2 DRAFT_2026)
    roster_rows = []
    for idx, r in enumerate(sorted(core.REGIONS), start=1):
        rname, city, _, n_pharm = REGION_META[r]
        roster_rows.append([
            f"DRP-2027-{idx:02d}", r, rname, city, "ACTIVE_2027",
            n_pharm, 160.0, "2027-01-01",
            "Approved 2027 statutory adherence surveillance regional roster",
        ])
    roster_rows.append([
        "DRP-2026-D01", "ROSK-SJA", "Roskilde Zealand Region", "Roskilde", "DRAFT_2026",
        42, 145.0, "2026-09-20", "Superseded September 2026 preliminary draft roster",
    ])
    roster_rows.append([
        "DRP-2026-D02", "ODEN-SYD", "Odense Southern Denmark Region", "Odense", "DRAFT_2026",
        45, 145.0, "2026-09-20", "Superseded September 2026 preliminary draft roster",
    ])
    _save_styled_xlsx(
        os.path.join(target_dir, "regional_pharmacy_roster_2027.xlsx"),
        "Regional_Roster_2027",
        ["roster_id", "region_code", "region_name", "hub_city", "status",
         "participating_pharmacies", "intervention_threshold_rate", "effective_date", "schedule_note"],
        roster_rows,
        [15, 14, 28, 14, 14, 22, 24, 14, 48],
        author="Herdis Andreasen",
        created=dt.datetime(2026, 12, 16, 10, 18, 22, tzinfo=CPH),
        num_fmts={6: "#,##0", 7: "0.0"},
    )

    # 3. titration_cycle_adverse_events_2024_2026.csv (36,000 clean + 180 exact replays = 36,180, shuffled)
    s1_rows = []
    for i in range(len(d1["ev"])):
        yr = int(d1["yr"][i])
        r = str(d1["reg"][i])
        k = int(d1["cyc"][i])
        py_v = float(d1["py"][i])
        ev_v = int(d1["ev"][i])
        mo = int(rng_m.integers(1, 13))
        day = int(rng_m.integers(1, _month_end_day(yr, mo) + 1))
        odate = dt.date(yr, mo, day)
        rcode = LEGACY_CODES[r] if yr == 2024 else r
        slash = bool(rng_m.random() < 0.25)
        s1_rows.append([
            f"CYC-{300001 + i:06d}",
            rcode,
            yr,
            _fmt_date(odate, slash),
            k,
            f"{py_v:.5f}",
            ev_v,
        ])
    dup1 = rng_m.choice(len(s1_rows), size=180, replace=False)
    for idx in dup1:
        s1_rows.append(list(s1_rows[int(idx)]))
    perm1 = rng_m.permutation(len(s1_rows))
    s1_rows = [s1_rows[int(i)] for i in perm1]
    _write_csv(
        os.path.join(target_dir, "titration_cycle_adverse_events_2024_2026.csv"),
        ["cycle_obs_id", "region_code", "obs_year", "obs_date", "refill_cycle_num",
         "patient_years_exposure", "adverse_discontinuations"],
        s1_rows,
    )

    # 4. cohort_cycle_mix_plan_2027.xlsx (6 ACTIVE_2027 + 2 DRAFT_2026)
    mix_rows = []
    for idx, r in enumerate(sorted(core.REGIONS), start=1):
        mp = d1["mix_2027"][r]
        mix_rows.append([
            f"MIX-2027-{idx:02d}", r, REGION_META[r][0], "ACTIVE_2027",
            mp[0], mp[1], mp[2], mp[3], mp[4], mp[5], "2026-12-21",
        ])
    mix_rows.append([
        "MIX-2026-D01", "KOBE-HOV", REGION_META["KOBE-HOV"][0], "DRAFT_2026",
        0.25, 0.25, 0.20, 0.15, 0.10, 0.05, "2026-09-12",
    ])
    mix_rows.append([
        "MIX-2026-D02", "ROSK-SJA", REGION_META["ROSK-SJA"][0], "DRAFT_2026",
        0.10, 0.12, 0.16, 0.18, 0.22, 0.22, "2026-09-12",
    ])
    _save_styled_xlsx(
        os.path.join(target_dir, "cohort_cycle_mix_plan_2027.xlsx"),
        "Cohort_Cycle_Mix_2027",
        ["plan_id", "region_code", "region_name", "status",
         "share_cycle_1", "share_cycle_2", "share_cycle_3", "share_cycle_4",
         "share_cycle_5", "share_cycle_6", "as_of_date"],
        mix_rows,
        [15, 13, 28, 13, 14, 14, 14, 14, 14, 14, 13],
        author="Klara Poulsen",
        created=dt.datetime(2026, 12, 21, 14, 10, 44, tzinfo=CPH),
        num_fmts={5: "0.000", 6: "0.000", 7: "0.000", 8: "0.000", 9: "0.000", 10: "0.000"},
    )

    # 5. monthly_outreach_lapsing_panel_2024_2026.csv (216 clean + 12 exact replays = 228, shuffled)
    s2_rows = []
    for i, (yr, mo, r, enr_k, tms, py_mo, cnt) in enumerate(d2["rows"]):
        pdate = dt.date(int(yr), int(mo), _month_end_day(int(yr), int(mo)))
        rcode = LEGACY_CODES[r] if int(yr) == 2024 else r
        slash = bool(rng_m.random() < 0.25)
        s2_rows.append([
            f"OUT-{600001 + i:06d}",
            rcode,
            int(yr),
            int(mo),
            _fmt_date(pdate, slash),
            f"{float(enr_k):.4f}",
            int(tms),
            f"{float(py_mo):.4f}",
            int(cnt),
        ])
    dup2 = rng_m.choice(len(s2_rows), size=12, replace=False)
    for idx in dup2:
        s2_rows.append(list(s2_rows[int(idx)]))
    perm2 = rng_m.permutation(len(s2_rows))
    s2_rows = [s2_rows[int(i)] for i in perm2]
    _write_csv(
        os.path.join(target_dir, "monthly_outreach_lapsing_panel_2024_2026.csv"),
        ["panel_row_id", "region_code", "calendar_year", "calendar_month", "period_end_date",
         "enrolled_patients_k", "active_outreach_teams", "patient_years_exposure", "routine_lapses"],
        s2_rows,
    )

    # 6. clinical_outreach_activity_log_2026.csv (520 weekly team case-closure rows across 2026)
    teams_2026 = {"KOBE-HOV": 2, "AARH-MID": 2, "ODEN-SYD": 2, "AALB-NOR": 1, "ROSK-SJA": 1, "ESBJ-VES": 2}
    act_rows = []
    act_seq = 1
    base_wk = dt.date(2026, 1, 4)
    for wk in range(52):
        w_end = min(base_wk + dt.timedelta(days=7 * wk), dt.date(2026, 12, 31))
        for r in sorted(core.REGIONS):
            for ti in range(1, teams_2026[r] + 1):
                calls = int(rng_m.integers(14, 24))
                resolved = int(rng_m.poisson(140.0 / 52.0))
                act_rows.append([
                    f"ACT-2026-{act_seq:04d}", r, f"TEAM-{r[:4]}-{ti:02d}",
                    wk + 1, w_end.isoformat(), calls, min(resolved, calls),
                ])
                act_seq += 1
    _write_csv(
        os.path.join(target_dir, "clinical_outreach_activity_log_2026.csv"),
        ["activity_log_id", "region_code", "outreach_team_id", "iso_week",
         "week_end_date", "overdue_callbacks_logged", "lapses_averted_count"],
        act_rows,
    )

    # 7. outreach_staffing_plan_2027.xlsx (6 ACTIVE_2027 + 2 DRAFT_2026)
    stf_rows = []
    for idx, r in enumerate(sorted(core.REGIONS), start=1):
        pl = d2["plan_2027"][r]
        stf_rows.append([
            f"STF-2027-{idx:02d}", r, REGION_META[r][0], "ACTIVE_2027",
            round(float(pl["enr_k"]), 2), int(pl["teams"]), "2026-12-22",
            "Approved 2027 enrolled chronic panel projection and clinical outreach desk staffing",
        ])
    stf_rows.append([
        "STF-2026-D01", "ODEN-SYD", REGION_META["ODEN-SYD"][0], "DRAFT_2026",
        4.40, 2, "2026-09-18", "Superseded September 2026 preliminary staffing draft",
    ])
    stf_rows.append([
        "STF-2026-D02", "AALB-NOR", REGION_META["AALB-NOR"][0], "DRAFT_2026",
        9.10, 1, "2026-09-18", "Superseded September 2026 preliminary staffing draft",
    ])
    _save_styled_xlsx(
        os.path.join(target_dir, "outreach_staffing_plan_2027.xlsx"),
        "Outreach_Staffing_2027",
        ["staffing_plan_id", "region_code", "region_name", "status",
         "planned_enrolled_patients_k", "planned_outreach_teams", "approved_date", "plan_note"],
        stf_rows,
        [16, 13, 28, 13, 26, 22, 14, 52],
        author="Merete Holm",
        created=dt.datetime(2026, 12, 22, 11, 25, 10, tzinfo=CPH),
        num_fmts={5: "0.00", 6: "#,##0"},
    )

    # 8. formulary_renewal_discontinuations_2024_2026.csv (36,000 clean + 180 exact replays = 36,180, shuffled)
    s3_rows = []
    for i in range(len(d3["ev"])):
        yr = int(d3["yr"][i])
        mo = int(d3["mo"][i])
        r = str(d3["reg"][i])
        rmo = int(d3["ren_mo"][i])
        py_v = float(d3["py"][i])
        ev_v = int(d3["ev"][i])
        day = int(rng_m.integers(1, _month_end_day(yr, mo) + 1))
        odate = dt.date(yr, mo, day)
        rcode = LEGACY_CODES[r] if yr == 2024 else r
        slash = bool(rng_m.random() < 0.25)
        s3_rows.append([
            f"FRM-{900001 + i:06d}",
            rcode,
            yr,
            mo,
            _fmt_date(odate, slash),
            rmo,
            f"{py_v:.5f}",
            ev_v,
        ])
    dup3 = rng_m.choice(len(s3_rows), size=180, replace=False)
    for idx in dup3:
        s3_rows.append(list(s3_rows[int(idx)]))
    perm3 = rng_m.permutation(len(s3_rows))
    s3_rows = [s3_rows[int(i)] for i in perm3]
    _write_csv(
        os.path.join(target_dir, "formulary_renewal_discontinuations_2024_2026.csv"),
        ["formulary_obs_id", "region_code", "obs_year", "obs_month", "obs_date",
         "renewal_anniversary_month", "patient_years_exposure", "formulary_discontinuations"],
        s3_rows,
    )

    # 9. formulary_transition_schedule_2027.xlsx (6 ACTIVE_2027 + 2 DRAFT_2026)
    tr_rows = []
    for idx, r in enumerate(sorted(core.REGIONS), start=1):
        pdate_s = POLICY_DATES[r]
        tr_status = "BIOSIMILAR_ADOPTED" if pdate_s != "NONE_SCHEDULED" else "BRANDED_RETAINED"
        tr_rows.append([
            f"FRM-2027-{idx:02d}", r, REGION_META[r][0], "ACTIVE_2027",
            tr_status, pdate_s, "2026-12-20",
            "Approved regional biosimilar pen formulary transition effective date",
        ])
    tr_rows.append([
        "FRM-2026-D01", "AALB-NOR", REGION_META["AALB-NOR"][0], "DRAFT_2026",
        "BRANDED_RETAINED", "NONE_SCHEDULED", "2026-09-14",
        "Superseded September 2026 draft schedule prior to North Jutland biosimilar adoption",
    ])
    tr_rows.append([
        "FRM-2026-D02", "ESBJ-VES", REGION_META["ESBJ-VES"][0], "DRAFT_2026",
        "BIOSIMILAR_ADOPTED", "2027-07-01", "2026-09-14",
        "Superseded September 2026 draft schedule",
    ])
    _save_styled_xlsx(
        os.path.join(target_dir, "formulary_transition_schedule_2027.xlsx"),
        "Formulary_Transition_2027",
        ["schedule_id", "region_code", "region_name", "status",
         "formulary_regime", "transition_effective_date", "approved_date", "schedule_note"],
        tr_rows,
        [15, 13, 28, 13, 20, 24, 14, 52],
        author="Ofelia Mathiesen",
        created=dt.datetime(2026, 12, 20, 15, 12, 30, tzinfo=CPH),
    )

    # 10. annual_persistence_bulletin_2024_2026.xlsx (purely factual activity/volume bulletin; ZERO rate rankings!)
    bul_rows = []
    for r in sorted(core.REGIONS):
        r24 = [x for x in d2["rows"] if x[2] == r and x[0] == 2024]
        r25 = [x for x in d2["rows"] if x[2] == r and x[0] == 2025]
        r26 = [x for x in d2["rows"] if x[2] == r and x[0] == 2026]
        e24 = round(float(np.mean([x[3] for x in r24])) * 1000)
        e25 = round(float(np.mean([x[3] for x in r25])) * 1000)
        e26 = round(float(np.mean([x[3] for x in r26])) * 1000)
        cb26 = sum(row[5] for row in act_rows if row[1] == r)
        bul_rows.append([
            r, REGION_META[r][0], REGION_META[r][3],
            e24, e25, e26, int(round(e26 * 11.4)), int(cb26),
        ])
    _save_styled_xlsx(
        os.path.join(target_dir, "annual_persistence_bulletin_2024_2026.xlsx"),
        "Registry_Volume_Bulletin",
        ["region_code", "region_name", "active_pharmacies",
         "avg_enrolled_patients_2024", "avg_enrolled_patients_2025", "avg_enrolled_patients_2026",
         "chronic_prescriptions_2026", "outreach_callbacks_2026"],
        bul_rows,
        [13, 28, 18, 24, 24, 24, 24, 22],
        author="Simon Steffensen",
        created=dt.datetime(2026, 12, 29, 10, 48, 12, tzinfo=CPH),
        num_fmts={3: "#,##0", 4: "#,##0", 5: "#,##0", 6: "#,##0", 7: "#,##0", 8: "#,##0"},
    )

    # 11. Distractor CSV: pharmacy_packaging_supplies_2026.csv (240 chronological rows, matched supplier categories, DKK)
    sup_cat = [
        ("Nordisk Karton ApS", "DISPENSING_CARTONS"),
        ("Jysk Etiket Tryk A/S", "THERMAL_LABELS"),
        ("Fyn Emballage Industri ApS", "BLISTER_SLEEVES"),
        ("Skagen Koeleposer ApS", "INSULATED_POUCHES"),
        ("Sjaelland Kontorartikler A/S", "THERMAL_LABELS"),
        ("Vesterhav Papir og Pose ApS", "DISPENSING_CARTONS"),
    ]
    depots = ["Copenhagen Central Depot", "Aarhus East Annex", "Odense Branch Store",
              "Aalborg North Hub", "Roskilde Logistics Point", "Esbjerg Harbour Depot"]
    pkg_raw = []
    for i in range(240):
        mo = (i % 12) + 1
        lo_d = 2 if mo == 1 else 1
        hi_d = 23 if mo == 12 else _month_end_day(2026, mo)
        inv_date = dt.date(2026, mo, int(rng_m.integers(lo_d, hi_d + 1)))
        dep = depots[int(rng_m.integers(0, len(depots)))]
        sup, cat = sup_cat[int(rng_m.integers(0, len(sup_cat)))]
        qty = int(rng_m.integers(60, 420))
        unit_dkk = round(float(rng_m.uniform(18.50, 74.00)), 2)
        pstat = "PENDING" if inv_date >= dt.date(2026, 12, 18) else "SETTLED"
        pkg_raw.append((inv_date, dep, sup, cat, qty, unit_dkk, pstat))
    pkg_raw.sort(key=lambda x: (x[0], x[1]))
    pkg_rows = [
        [
            f"PKG-2026-{i + 1:04d}", inv_date.isoformat(), dep, sup, cat,
            qty, f"{unit_dkk:.2f}", f"{qty * unit_dkk:.2f}", pstat,
        ]
        for i, (inv_date, dep, sup, cat, qty, unit_dkk, pstat) in enumerate(pkg_raw)
    ]
    _write_csv(
        os.path.join(target_dir, "pharmacy_packaging_supplies_2026.csv"),
        ["invoice_id", "invoice_date", "depot_facility", "supplier_name", "supply_category",
         "packs_delivered", "unit_price_dkk", "invoice_total_dkk", "payment_status"],
        pkg_rows,
    )

    # 12. Distractor XLSX: warehouse_hvac_energy_2026.xlsx (72 monthly rows, exact calendar days, scaled kWh, staggered reading days)
    wh_sites = [
        ("WH-KOB-01", "Copenhagen Central Depot", 4200),
        ("WH-AAR-02", "Aarhus East Annex", 3350),
        ("WH-ODE-03", "Odense Branch Store", 2850),
        ("WH-AAL-04", "Aalborg North Hub", 2400),
        ("WH-ROS-05", "Roskilde Logistics Point", 2650),
        ("WH-ESB-06", "Esbjerg Harbour Depot", 2300),
    ]
    hvac_rows = []
    for mo in range(1, 13):
        days_mo = _month_end_day(2026, mo)
        seas_f = 1.0 + 0.18 * abs(mo - 6.5) / 5.5
        for si, (wid, wname, sqm) in enumerate(wh_sites):
            read_day = 22 + ((si + mo) % 6)
            rdate = dt.date(2026, mo, min(read_day, days_mo))
            kwh = round(sqm * days_mo * 0.165 * seas_f * float(rng_m.uniform(0.95, 1.05)), 1)
            tariff = round(float(rng_m.uniform(1.42, 1.78)), 2)
            cost_dkk = round(kwh * tariff, 2)
            status = "REVIEW_FILTER" if (si == 2 and mo in (4, 10)) else "NOMINAL"
            hvac_rows.append([
                f"2026-{mo:02d}", rdate.isoformat(), wid, wname, sqm,
                days_mo, kwh, tariff, cost_dkk, status,
            ])
    _save_styled_xlsx(
        os.path.join(target_dir, "warehouse_hvac_energy_2026.xlsx"),
        "Warehouse_HVAC_2026",
        ["billing_month", "meter_read_date", "warehouse_id", "facility_name", "floor_area_sqm",
         "calendar_days", "hvac_kwh", "unit_tariff_dkk", "electricity_cost_dkk", "hvac_status"],
        hvac_rows,
        [14, 15, 13, 25, 15, 14, 14, 15, 20, 15],
        author="Alf Simonsen",
        created=dt.datetime(2026, 12, 28, 16, 14, 50, tzinfo=CPH),
        num_fmts={5: "#,##0", 6: "#,##0", 7: "#,##0.0", 8: "0.00", 9: "#,##0.00"},
    )

    return {
        "s1_rows": len(s1_rows),
        "s2_rows": len(s2_rows),
        "s3_rows": len(s3_rows),
        "act_rows": len(act_rows),
    }


if __name__ == "__main__":
    out = generate_pack(os.path.join(TASK_DIR, "target"))
    print("Generated ag_task8 pack:", out)
