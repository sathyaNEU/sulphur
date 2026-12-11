#!/usr/bin/env python3
"""Generate Finnish Municipal Statistics and Register Office (ag_task2 v2) input pack files in target/.

Reads exact structural simulations from core.py (SEED = 2021 with decoupled per-step RNGs)
and emits 12 data/spreadsheet files (docs.py writes 3 LibreOffice Writer PDFs for 15 total
files: 12 usable + 3 unlabelled distractors). All Excel workbooks are normalized via
postprocess.normalize_ooxml with distinct Europe/Helsinki timestamps <= 2026-12-31.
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

ORG = "Finnish Municipal Statistics and Register Office"
NAVY = "102A43"
ZEBRA = "F0F4F8"
BORDER_CLR = "CBD5E1"
THIN = Side(style="thin", color=BORDER_CLR)
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

LEGACY_MAP = {
    "UUSI-HEL": ("FI-D1", "Uusimaa Statistical Area 1"),
    "PIRK-TAM": ("FI-D2", "Tampere-Pirkanmaa Statistical Area 2"),
    "VARS-TUR": ("FI-D3", "Turku-Southwest Statistical Area 3"),
    "POHJ-OUL": ("FI-D4", "Oulu-Ostrobothnia Statistical Area 4"),
    "KESK-JYV": ("FI-D5", "Jyvaskyla-Central Statistical Area 5"),
    "LAPL-ROV": ("FI-D6", "Rovaniemi-Lapland Statistical Area 6"),
}

Q_END_DATES = {
    (2024, 1): dt.date(2024, 3, 29), (2024, 2): dt.date(2024, 6, 28),
    (2024, 3): dt.date(2024, 9, 30), (2024, 4): dt.date(2024, 12, 31),
    (2025, 1): dt.date(2025, 3, 31), (2025, 2): dt.date(2025, 6, 30),
    (2025, 3): dt.date(2025, 9, 30), (2025, 4): dt.date(2025, 12, 31),
    (2026, 1): dt.date(2026, 3, 31), (2026, 2): dt.date(2026, 6, 30),
    (2026, 3): dt.date(2026, 9, 30), (2026, 4): dt.date(2026, 12, 31),
}

FERRY_ROUTES = [
    ("Korpo-Houtskar Crossing", "M/S Stella", 118),
    ("Pargas-Nagu Main Line", "M/S Elektra", 390),
    ("Velkua-Teersalo Shuttle", "M/S Kivimo", 142),
    ("Iniö-Kustavi Outer Link", "M/S Aura", 96),
    ("Hailuoto-Oulunsalo Strait", "M/S Merisilta", 265),
    ("Saimaa Kylaniemi Crossing", "M/S Nestori", 124),
]

SALT_DEPOTS = [
    ("Kehatie Ring Depot Vantaa", "Southern Maintenance Zone"),
    ("Lempäälä Highway Yard", "Pirkanmaa Maintenance Zone"),
    ("Raisio Ring Road Depot", "Southwest Maintenance Zone"),
    ("Kempele Trunk Road Yard", "Oulu Maintenance Zone"),
    ("Vaajakoski Interchange Depot", "Central Finland Zone"),
    ("Kemi-Tornio Arterial Yard", "Lapland South Zone"),
    ("Kuopio Kallansillat Depot", "Savo Maintenance Zone"),
    ("Seinajoki Ostrobothnia Yard", "West Arterial Zone"),
]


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
    d1 = core.generate_step1_data(core.SEED + 101)
    d2 = core.generate_step2_data(core.SEED + 202)
    d3 = core.generate_step3_data(core.SEED + 303)

    rng_mess = np.random.default_rng(core.SEED + 808)

    # 1. district_code_crosswalk.csv
    with open(os.path.join(out_dir, "district_code_crosswalk.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["legacy_district_code", "canonical_district_code", "district_name", "legacy_statistical_area", "cutover_date"])
        for r in core.REGIONS:
            leg_code, leg_name = LEGACY_MAP[r]
            w.writerow([leg_code, r, core.REGION_NAMES[r], leg_name, "2025-01-01"])

    # 2. equalization_district_plan_2027.xlsx (6 APPROVED_2027 + 2 DRAFT_2026)
    wb_plan = openpyxl.Workbook()
    ws_p = wb_plan.active
    ws_p.title = "District_Equalization_Plan"
    plan_rows = []
    for idx, r in enumerate(core.REGIONS, start=1):
        plan_rows.append([
            f"EQP-2027-0{idx}", r, core.REGION_NAMES[r], "APPROVED_2027",
            float(core.FUND_EUR_M), float(core.LINE_T1), float(core.LINE_T2), "2026-12-14",
        ])
    plan_rows.append(["EQP-2026-D01", "UUSI-HEL", core.REGION_NAMES["UUSI-HEL"], "DRAFT_2026", 280.0, 115.0, 80.0, "2026-06-19"])
    plan_rows.append(["EQP-2026-D02", "POHJ-OUL", core.REGION_NAMES["POHJ-OUL"], "DRAFT_2026", 280.0, 115.0, 80.0, "2026-06-19"])
    _style_sheet(
        ws_p,
        ["schedule_id", "district_code", "district_name", "status",
         "equalization_fund_eur_m", "tier1_expansion_cutoff_k_fte", "tier2_standard_cutoff_k_fte", "approved_date"],
        plan_rows,
        num_fmts=[None, None, None, None, "0.00", "0.00", "0.00", None],
        widths=[15, 14, 24, 15, 24, 26, 26, 15],
    )
    _save_xlsx(
        wb_plan, os.path.join(out_dir, "equalization_district_plan_2027.xlsx"),
        creator="Liisa Niskanen",
        created="2026-12-12T09:10:00Z",
        modified="2026-12-14T14:22:00Z",
    )

    # 3. household_frame_2027.xlsx (12 APPROVED_2027 + 2 DRAFT_2026)
    wb_hh = openpyxl.Workbook()
    ws_hh = wb_hh.active
    ws_hh.title = "Household_Frame_2027"
    hh_rows = []
    hid = 1
    for r in core.REGIONS:
        for st in ("METRO_CORE", "REGIONAL_RURAL"):
            hh_rows.append([
                f"HHF-2027-{hid:02d}", r, core.REGION_NAMES[r], st, "APPROVED_2027",
                float(d2["pop_frame_2027"][r][st]), "2026-12-16",
            ])
            hid += 1
    hh_rows.append(["HHF-2026-D01", "POHJ-OUL", core.REGION_NAMES["POHJ-OUL"], "REGIONAL_RURAL", "DRAFT_2026", 204.5, "2026-07-08"])
    hh_rows.append(["HHF-2026-D02", "UUSI-HEL", core.REGION_NAMES["UUSI-HEL"], "METRO_CORE", "DRAFT_2026", 229.0, "2026-07-08"])
    _style_sheet(
        ws_hh,
        ["frame_row_id", "district_code", "district_name", "urbanicity_stratum", "status",
         "working_age_households_k_2027", "published_date"],
        hh_rows,
        num_fmts=[None, None, None, None, None, "0.0", None],
        widths=[15, 14, 24, 18, 15, 28, 15],
    )
    _save_xlsx(
        wb_hh, os.path.join(out_dir, "household_frame_2027.xlsx"),
        creator="Antti Liukkonen",
        created="2026-12-15T08:40:00Z",
        modified="2026-12-16T13:18:00Z",
    )

    # 4. incomes_register_payroll_2024_2026.csv (2,650 employers x 3 years = 7,950 + 140 dups)
    pay_rows = []
    pid = 1
    for e in d1["employers"]:
        for yr, fte_k in ((2024, "fte_2024"), (2025, "fte_2025"), (2026, "fte_2026")):
            fd = e[f"filing_district_{yr}"]
            fd_out = LEGACY_MAP[fd][0] if yr < 2025 else fd
            d_end = dt.date(yr, 12, 31)
            slash = bool(rng_mess.random() < 0.27)
            pay_rows.append([
                f"PAY-{pid:06d}", e["employer_id"], yr, _fmt_date(d_end, slash),
                e["sector"], e["payroll_channel"], fd_out, f"{e[fte_k]:.2f}",
            ])
            pid += 1
    dup_p = rng_mess.choice(len(pay_rows), size=140, replace=False)
    for di in dup_p:
        pay_rows.append(list(pay_rows[int(di)]))
    perm_p = rng_mess.permutation(len(pay_rows))
    with open(os.path.join(out_dir, "incomes_register_payroll_2024_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "payroll_obs_id", "employer_id", "tax_year", "filing_date",
            "industry_sector", "payroll_channel", "filing_district_code", "annual_active_fte",
        ])
        for pi_i in perm_p:
            w.writerow(pay_rows[int(pi_i)])

    # 5. workplace_establishment_directory_2024_2026.csv (~10,500 sites + 85 exact site_id replays)
    site_rows = []
    for s in d1["sites"]:
        upd_d = dt.date(2026, int(rng_mess.integers(1, 13)), int(rng_mess.integers(1, 28)))
        if s["site_status"] == "CLOSED":
            upd_d = dt.date(int(rng_mess.choice([2022, 2023, 2024])), int(rng_mess.integers(1, 13)), int(rng_mess.integers(1, 28)))
        slash = bool(rng_mess.random() < 0.25)
        site_rows.append([
            s["site_id"], s["employer_id"], s["site_district"], s["site_role"],
            s["site_status"], f"{s['floor_sqm']:.1f}", _fmt_date(upd_d, slash),
        ])
    dup_s = rng_mess.choice(len(site_rows), size=85, replace=False)
    for di in dup_s:
        site_rows.append(list(site_rows[int(di)]))
    perm_s = rng_mess.permutation(len(site_rows))
    with open(os.path.join(out_dir, "workplace_establishment_directory_2024_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "site_id", "employer_id", "site_district_code", "site_role",
            "site_status", "floor_area_sqm", "status_updated_date",
        ])
        for pi_i in perm_s:
            w.writerow(site_rows[int(pi_i)])

    # 6. site_workforce_reconciliation_2025_2026.csv (616 multi-site firms, shuffled)
    recon_rows = []
    for idx_r, rc in enumerate(d1["recon"], start=1):
        aud_d = dt.date(2026, int(rng_mess.integers(3, 12)), int(rng_mess.integers(1, 28)))
        slash = bool(rng_mess.random() < 0.24)
        recon_rows.append([
            f"RCN-{idx_r:06d}", rc["employer_id"], rc["site_id"], rc["site_district"],
            rc["site_role"], rc["site_status"], f"{rc['floor_sqm']:.1f}",
            _fmt_date(aud_d, slash), f"{rc['verified_fte_2026']:.2f}",
        ])
    perm_rc = rng_mess.permutation(len(recon_rows))
    with open(os.path.join(out_dir, "site_workforce_reconciliation_2025_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "recon_obs_id", "employer_id", "site_id", "site_district_code",
            "site_role", "site_status", "floor_area_sqm", "audit_date", "verified_fte_2026",
        ])
        for pi_i in perm_rc:
            w.writerow(recon_rows[int(pi_i)])

    # 7. micro_labour_panel_survey_2024_2026.csv (LARGE CSV #1: 28,800 + 210 dups = 29,010 rows)
    s2_rows = []
    for (seg_id, yr, qtr, q_idx, r, st, mode, wave, n_hh, y_act) in d2["rows"]:
        r_out = LEGACY_MAP[r][0] if yr < 2025 else r
        qd = Q_END_DATES[(yr, qtr)]
        slash = bool(rng_mess.random() < 0.26)
        s2_rows.append([
            f"EA-{seg_id:06d}", yr, qtr, _fmt_date(qd, slash),
            r_out, st, mode, wave, n_hh, y_act,
        ])
    dup_2 = rng_mess.choice(len(s2_rows), size=210, replace=False)
    for di in dup_2:
        s2_rows.append(list(s2_rows[int(di)]))
    perm_2 = rng_mess.permutation(len(s2_rows))
    with open(os.path.join(out_dir, "micro_labour_panel_survey_2024_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "segment_obs_id", "survey_year", "survey_quarter", "quarter_end_date",
            "district_code", "urbanicity_stratum", "collection_mode", "rotation_wave",
            "households_interviewed", "active_micro_fte_count",
        ])
        for pi_i in perm_2:
            w.writerow(s2_rows[int(pi_i)])

    # 8. municipal_treasury_headcount_totals_2024_2026.csv (288 complete quarterly frame cells)
    tr_rows = []
    for idx_t, (yr, qtr, r, g, tot_fte) in enumerate(d3["frame_rows"], start=1):
        r_out = LEGACY_MAP[r][0] if yr < 2025 else r
        qd = Q_END_DATES[(yr, qtr)]
        slash = bool(rng_mess.random() < 0.22)
        tr_rows.append([
            f"TRS-{idx_t:04d}", yr, qtr, _fmt_date(qd, slash), r_out, g, f"{tot_fte:.2f}",
        ])
    with open(os.path.join(out_dir, "municipal_treasury_headcount_totals_2024_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "treasury_cell_id", "fiscal_year", "fiscal_quarter", "quarter_end_date",
            "district_code", "institution_group", "total_public_fte",
        ])
        for row in tr_rows:
            w.writerow(row)

    # 9. public_hr_detailed_subregister_2024_2026.csv (LARGE CSV #2: ~16k-19k + 160 dups)
    hr_rows = []
    for idx_h, (aid, yr, qtr, r, g, sz, c_fte, t_fte, ct_fte) in enumerate(d3["subreg_rows"], start=1):
        r_out = LEGACY_MAP[r][0] if yr < 2025 else r
        qd = Q_END_DATES[(yr, qtr)]
        slash = bool(rng_mess.random() < 0.26)
        hr_rows.append([
            f"EHR-{idx_h:06d}", aid, yr, qtr, _fmt_date(qd, slash),
            r_out, g, f"{sz:.2f}", f"{c_fte:.2f}", f"{t_fte:.2f}", f"{ct_fte:.2f}",
        ])
    dup_3 = rng_mess.choice(len(hr_rows), size=160, replace=False)
    for di in dup_3:
        hr_rows.append(list(hr_rows[int(di)]))
    perm_3 = rng_mess.permutation(len(hr_rows))
    with open(os.path.join(out_dir, "public_hr_detailed_subregister_2024_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([
            "ehr_obs_id", "agency_id", "fiscal_year", "fiscal_quarter", "quarter_end_date",
            "district_code", "institution_group", "agency_total_fte",
            "core_statutory_fte", "fixed_term_project_fte", "external_contractor_fte",
        ])
        for pi_i in perm_3:
            w.writerow(hr_rows[int(pi_i)])

    # 10. historical_register_monitoring_summary_2024_2026.xlsx (neutral alphabetical published monitoring KPIs)
    wb_mon = openpyxl.Workbook()
    ws_m = wb_mon.active
    ws_m.title = "Register_Monitoring_Summary"
    mon_rows = []
    for r in sorted(core.REGIONS):
        raw_pay_26 = sum(e["fte_2026"] for e in d1["employers"] if e["filing_district_2026"] == r) / 1000.0
        s2_n26 = sum(row[8] for row in d2["rows"] if row[1] == 2026 and row[4] == r)
        s2_y26 = sum(row[9] for row in d2["rows"] if row[1] == 2026 and row[4] == r)
        raw_rate_1k = 1000.0 * s2_y26 / max(s2_n26, 1)
        raw_ehr_26 = sum(row[6] for row in d3["subreg_rows"] if row[1] == 2026 and row[3] == r) / 4000.0
        mon_rows.append([r, core.REGION_NAMES[r], round(raw_pay_26, 2), round(raw_rate_1k, 2), round(raw_ehr_26, 2)])
    _style_sheet(
        ws_m,
        ["district_code", "district_name",
         "filed_2026_corporate_payroll_k_fte", "observed_2026_micro_survey_rate_per_1k_hh",
         "onboarded_2026_ehr_core_k_fte"],
        mon_rows,
        num_fmts=[None, None, "0.00", "0.00", "0.00"],
        widths=[14, 24, 34, 38, 30],
    )
    _save_xlsx(
        wb_mon, os.path.join(out_dir, "historical_register_monitoring_summary_2024_2026.xlsx"),
        creator="Samu Ikonen",
        created="2026-12-18T10:05:00Z",
        modified="2026-12-20T15:30:00Z",
    )

    # 11. DISTRACTOR CSV: municipal_winter_road_salt_tonnage_2026.csv (seasonal winter/shoulder months only)
    with open(os.path.join(out_dir, "municipal_winter_road_salt_tonnage_2026.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["depot_log_id", "service_month", "highway_depot", "maintenance_zone", "road_salt_tonnes", "liquid_brine_litres", "plow_route_km"])
        rid_s = 1
        winter_weights = {1: 1.35, 2: 1.25, 3: 0.95, 4: 0.35, 10: 0.25, 11: 0.85, 12: 1.20}
        for mo, mult in winter_weights.items():
            for dep, zone in SALT_DEPOTS:
                salt_t = round(mult * float(rng_mess.uniform(180.0, 440.0)), 1)
                brine_l = int(round(salt_t * float(rng_mess.uniform(140.0, 220.0))))
                plow_km = int(round(mult * float(rng_mess.uniform(2800.0, 6400.0))))
                w.writerow([f"WRS-2026-{rid_s:04d}", f"2026-{mo:02d}", dep, zone, f"{salt_t:.1f}", brine_l, plow_km])
                rid_s += 1

    # 12. DISTRACTOR XLSX: archipelago_commuter_ferry_fuel_2026.xlsx (stable route vessels)
    wb_fr = openpyxl.Workbook()
    ws_fr = wb_fr.active
    ws_fr.title = "Ferry_Operations_2026"
    fr_rows = []
    for mo in range(1, 13):
        seas = 1.28 if mo in (6, 7, 8) else (0.86 if mo in (1, 2, 11, 12) else 1.0)
        for route, vessel, base_trips in FERRY_ROUTES:
            trips = int(round(base_trips * seas * float(rng_mess.uniform(0.96, 1.04))))
            pax = int(round(trips * float(rng_mess.uniform(18.0, 44.0)) * seas))
            fuel_l = round(trips * float(rng_mess.uniform(62.0, 115.0)), 1)
            cost_eur = round(fuel_l * float(rng_mess.uniform(1.42, 1.66)), 2)
            fr_rows.append([f"2026-{mo:02d}", route, vessel, trips, pax, fuel_l, cost_eur])
    _style_sheet(
        ws_fr,
        ["service_month", "ferry_route", "primary_vessel", "scheduled_crossings", "passengers_carried", "marine_diesel_litres", "fuel_spend_eur"],
        fr_rows,
        num_fmts=[None, None, None, "#,##0", "#,##0", "#,##0.0", "#,##0.00"],
        widths=[14, 28, 16, 20, 18, 22, 18],
    )
    _save_xlsx(
        wb_fr, os.path.join(out_dir, "archipelago_commuter_ferry_fuel_2026.xlsx"),
        creator="Eveliina Savolainen",
        created="2026-12-06T09:15:00Z",
        modified="2026-12-08T14:40:00Z",
    )


if __name__ == "__main__":
    generate_pack(os.path.join(TASK_DIR, "target"))
    print("Generated 12 data/spreadsheet files in ag_task2/target/.")
