#!/usr/bin/env python3
"""Generate all 12 data files (3 XLSX + 9 CSV) for ag_task2 v3 directly from core.simulate_world(SEED).

Zero house-template tells:
  - No crosswalk CSV, no DRAFT_2026, no *_plan_2027.xlsx, no hyphenated XXXX-YYY codes, no numeric _flag columns.
  - Layer 1 mess: exact primary-key duplicate replays (~0.4% on the two large CSVs + 2026 sub-register),
    mixed ISO (YYYY-MM-DD) and Danish (DD/MM/YYYY) dates, 1 superseded PRELIMINARY_2025 sheet,
    unit scale parity (thousands vs exact units), and 2 tabular distractors (district heating + coastal ferries).
  - All historical dates <= 2026-12-30; all OOXML workbooks normalized via postprocess.normalize_ooxml.
"""
import csv
import datetime as dt
import os
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO = os.path.dirname(TASK_DIR)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers"))

import core  # noqa: E402
import postprocess  # noqa: E402

ORG = "Jutland and Islands Labour Register Office"


def _fmt_date(d_obj, use_dk_slash):
    if use_dk_slash:
        return d_obj.strftime("%d/%m/%Y")
    return d_obj.strftime("%Y-%m-%d")


def _style_xlsx_sheet(ws, headers, widths):
    hdr_fill = PatternFill("solid", fgColor="1B365D")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1A202C")
    for ci, h in enumerate(headers, 1):
        c = ws.cell(row=1, column=ci, value=h)
        c.fill = hdr_fill
        c.font = hdr_font
        c.alignment = Alignment(horizontal="center", vertical="center")
    for r in range(2, ws.max_row + 1):
        for ci in range(1, len(headers) + 1):
            ws.cell(row=r, column=ci).font = body_font
    for ci, w in enumerate(widths, 1):
        col_letter = openpyxl.utils.get_column_letter(ci)
        ws.column_dimensions[col_letter].width = w
    ws.freeze_panes = "A2"


def _write_csv(path, headers, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(headers)
        w.writerows(rows)


def build_pack_data(out_dir):
    world = core.simulate_world(core.SEED)
    rng = np.random.default_rng(core.SEED + 991)

    # -------------------------------------------------------------------------
    # 1. provincial_payroll_summary_2026.xlsx (Active 2026 + superseded 2025 pilot)
    # -------------------------------------------------------------------------
    wb_pay = openpyxl.Workbook()
    ws_act = wb_pay.active
    ws_act.title = "Active_2026_Payroll"
    h_pay = ["province", "calendar_year", "status", "raw_payroll_jobs_k", "small_tier_share", "medium_tier_share", "large_tier_share"]
    for idx, p in enumerate(core.PROVINCES, 2):
        ws_act.cell(idx, 1, p)
        ws_act.cell(idx, 2, 2026)
        ws_act.cell(idx, 3, "FINAL_2026")
        ws_act.cell(idx, 4, float(core.RAW_PAYROLL_K[p])).number_format = "0.0"
        ws_act.cell(idx, 5, 0.30).number_format = "0.00"
        ws_act.cell(idx, 6, 0.35).number_format = "0.00"
        ws_act.cell(idx, 7, 0.35).number_format = "0.00"
    _style_xlsx_sheet(ws_act, h_pay, [22, 14, 14, 20, 18, 18, 18])

    ws_pil = wb_pay.create_sheet("Preliminary_2025_Pilot")
    for idx, p in enumerate(core.PROVINCES, 2):
        ws_pil.cell(idx, 1, p)
        ws_pil.cell(idx, 2, 2025)
        ws_pil.cell(idx, 3, "PRELIMINARY_2025")
        ws_pil.cell(idx, 4, round(float(core.RAW_PAYROLL_K[p]) * 0.965, 1)).number_format = "0.0"
        ws_pil.cell(idx, 5, 0.32).number_format = "0.00"
        ws_pil.cell(idx, 6, 0.34).number_format = "0.00"
        ws_pil.cell(idx, 7, 0.34).number_format = "0.00"
    _style_xlsx_sheet(ws_pil, h_pay, [22, 14, 18, 20, 18, 18, 18])
    p_pay = os.path.join(out_dir, "provincial_payroll_summary_2026.xlsx")
    wb_pay.save(p_pay)
    postprocess.normalize_ooxml(
        p_pay, creator="Inga Nissen", last_by="Ernst Gregersen",
        created="2026-12-16T08:40:00Z", modified="2026-12-28T14:18:00Z",
        excel=True, company=ORG,
    )

    # -------------------------------------------------------------------------
    # 2. provincial_household_frame_2026.xlsx
    # -------------------------------------------------------------------------
    wb_hh = openpyxl.Workbook()
    ws_hh = wb_hh.active
    ws_hh.title = "Household_Frame_2026"
    h_hh = ["province", "frame_year", "working_age_households_k", "working_age_households", "frame_cutoff_date"]
    for idx, p in enumerate(core.PROVINCES, 2):
        hk = float(core.HOUSEHOLDS_K[p])
        ws_hh.cell(idx, 1, p)
        ws_hh.cell(idx, 2, 2026)
        ws_hh.cell(idx, 3, hk).number_format = "0.0"
        ws_hh.cell(idx, 4, int(round(hk * 1000))).number_format = "#,##0"
        ws_hh.cell(idx, 5, "2026-12-31")
    _style_xlsx_sheet(ws_hh, h_hh, [22, 12, 24, 24, 18])
    p_hh = os.path.join(out_dir, "provincial_household_frame_2026.xlsx")
    wb_hh.save(p_hh)
    postprocess.normalize_ooxml(
        p_hh, creator="Hanne Klausen", last_by="Inga Nissen",
        created="2026-12-17T09:12:00Z", modified="2026-12-27T16:05:00Z",
        excel=True, company=ORG,
    )

    # -------------------------------------------------------------------------
    # 3. municipal_district_heating_tariff_2026.xlsx (Distractor 2)
    # -------------------------------------------------------------------------
    wb_dh = openpyxl.Workbook()
    ws_dh = wb_dh.active
    ws_dh.title = "District_Heating_Tariffs_2026"
    h_dh = ["municipality", "utility_operator", "variable_tariff_dkk_mwh", "fixed_capacity_dkk_yr", "connected_dwellings", "renewable_fuel_pct"]
    muni_rows = [
        ("Aarhus", "Kredslob Varme A/S", 582.5, 4210, 148200, 89.4),
        ("Copenhagen", "HOFOR Fjernvarme P/S", 614.0, 4680, 312400, 86.2),
        ("Odense", "Fjernvarme Fyn A/S", 541.8, 3890, 96500, 84.7),
        ("Aalborg", "Aalborg Varme A/S", 568.2, 4050, 88900, 81.5),
        ("Esbjerg", "DIN Forsyning Varme", 629.4, 4410, 41200, 78.3),
        ("Randers", "Verdo Varme A/S", 595.0, 4120, 34600, 83.1),
        ("Kolding", "Trefor Varme A/S", 603.7, 4340, 37800, 80.9),
        ("Horsens", "Fjernvarme Horsens", 574.1, 3970, 31400, 85.0),
        ("Vejle", "Vejle Fjernvarme", 588.6, 4180, 29700, 82.6),
        ("Roskilde", "Fors Varme A/S", 636.2, 4520, 27900, 88.0),
        ("Herning", "Verdo Herning Varme", 552.9, 3810, 25300, 91.2),
        ("Hillerod", "Hillerod Forsyning", 648.5, 4710, 22400, 87.4),
        ("Slagelse", "Envafors Varme A/S", 621.0, 4390, 19800, 79.8),
        ("Aabenraa", "Arwos Varme A/S", 579.3, 4020, 16500, 84.2),
    ]
    for idx, row in enumerate(muni_rows, 2):
        for ci, val in enumerate(row, 1):
            ws_dh.cell(idx, ci, val)
    _style_xlsx_sheet(ws_dh, h_dh, [16, 26, 22, 22, 20, 18])
    p_dh = os.path.join(out_dir, "municipal_district_heating_tariff_2026.xlsx")
    wb_dh.save(p_dh)
    postprocess.normalize_ooxml(
        p_dh, creator="Ester Petersen", last_by="Poul Holst",
        created="2026-11-24T10:05:00Z", modified="2026-12-09T15:33:00Z",
        excel=True, company=ORG,
    )

    # -------------------------------------------------------------------------
    # 4. agency_validation_screens_2026.csv (Large messy CSV #1: 48,000 + 192 replay dups)
    # -------------------------------------------------------------------------
    s1 = world["step1"]
    n1 = len(s1["prov"])
    # Random non-monotonic spell IDs (avoid sequential step pattern H37!)
    id_pool_1 = rng.choice(np.arange(100000, 999999), size=n1, replace=False)
    q_starts = {1: dt.date(2026, 1, 2), 2: dt.date(2026, 4, 1), 3: dt.date(2026, 7, 1), 4: dt.date(2026, 10, 1)}
    q_spans = {1: 88, 2: 89, 3: 90, 4: 89}  # Q4 max = 2026-12-29 <= 2026-12-30!
    s1_rows = []
    for k in range(n1):
        q = int(s1["qtr"][k])
        d_off = int(rng.integers(0, q_spans[q]))
        d_obj = q_starts[q] + dt.timedelta(days=d_off)
        slash = (rng.random() < 0.27)
        y = s1["Y"][k]
        s1_rows.append([
            f"SPL-{int(id_pool_1[k])}",
            core.PROVINCES[int(s1["prov"][k])],
            core.TIERS[int(s1["tier"][k])],
            f"Q{q}",
            _fmt_date(d_obj, slash),
            "PHANTOM" if int(y[0]) == 1 else "ACTIVE",
            "PHANTOM" if int(y[1]) == 1 else "ACTIVE",
            "PHANTOM" if int(y[2]) == 1 else "ACTIVE",
        ])
    # Exact duplicate batch replays (192 rows = 0.4%)
    dup_idx1 = rng.choice(n1, size=192, replace=False)
    for idx in dup_idx1:
        s1_rows.append(list(s1_rows[int(idx)]))
    # Deterministic realistic shuffle so provinces/tiers/replays are naturally interleaved
    perm1 = rng.permutation(len(s1_rows))
    s1_rows = [s1_rows[i] for i in perm1]
    _write_csv(
        os.path.join(out_dir, "agency_validation_screens_2026.csv"),
        ["spell_id", "province", "employer_tier", "extract_quarter", "audit_date",
         "tax_withholding_screen", "social_insurance_screen", "municipal_residency_screen"],
        s1_rows,
    )

    # -------------------------------------------------------------------------
    # 5. household_informal_diary_2025_2026.csv (Large messy CSV #2: 48,000 + 184 replay dups)
    # -------------------------------------------------------------------------
    s2 = world["step2"]
    n2 = len(s2["prov"])
    id_pool_2 = rng.choice(np.arange(100000, 999999), size=n2, replace=False)
    s2_rows = []
    for k in range(n2):
        yr = int(s2["year"][k])
        base_d = dt.date(yr, 1, 3)
        max_days = 360 if yr == 2025 else 359  # max <= 2026-12-28
        d_obj = base_d + dt.timedelta(days=int(rng.integers(0, max_days)))
        slash = (rng.random() < 0.24)
        y_fte = float(s2["y"][k])
        hrs = round(y_fte * 37.0, 4)
        s2_rows.append([
            f"HHI-{int(id_pool_2[k])}",
            core.PROVINCES[int(s2["prov"][k])],
            yr,
            _fmt_date(d_obj, slash),
            "SENT" if int(s2["z1"][k]) == 1 else "NOT_SENT",
            "INDEPENDENT_UNI" if int(s2["z2"][k]) == 1 else "STANDARD_STAFF",
            "DIARY_COMPLETED" if int(s2["d"][k]) == 1 else "STANDARD_ONLY",
            int(s2["hhsize"][k]),
            int(s2["age"][k]),
            "URBAN" if int(s2["urban"][k]) == 1 else "NON_URBAN",
            f"Q{int(s2['incq'][k])}",
            f"{hrs:.4f}",
            f"{y_fte:.6f}",
        ])
    dup_idx2 = rng.choice(n2, size=184, replace=False)
    for idx in dup_idx2:
        s2_rows.append(list(s2_rows[int(idx)]))
    perm2 = rng.permutation(len(s2_rows))
    s2_rows = [s2_rows[i] for i in perm2]
    _write_csv(
        os.path.join(out_dir, "household_informal_diary_2025_2026.csv"),
        ["interview_id", "province", "survey_year", "interview_date",
         "anonymity_letter", "enumerator_type", "diary_mode",
         "household_size", "head_age", "settlement_type", "income_quartile",
         "informal_weekly_hours", "informal_fte_equiv"],
        s2_rows,
    )

    # -------------------------------------------------------------------------
    # 6-10. Step 3 CSVs (Census 2021 joint, 2025-2026 1-way Tax Sector & Social Age,
    #       2026 & 2025 Voluntary Sub-Registers)
    # -------------------------------------------------------------------------
    s3 = world["step3"]
    c0_rows = []
    for i, p in enumerate(core.PROVINCES):
        for s_idx, sec in enumerate(core.SECTORS):
            for a_idx, age in enumerate(core.AGE_BANDS):
                c0_rows.append([2021, p, sec, age, f"{float(s3['C0_2021'][i, s_idx, a_idx]):.6f}"])
    _write_csv(
        os.path.join(out_dir, "census_2021_nonpayroll_joint.csv"),
        ["census_year", "province", "sector", "age_band", "nonpayroll_workers_k"],
        c0_rows,
    )

    sec_rows = []
    for yr, arr in [(2025, s3["T_sec_2025"]), (2026, s3["T_sec_2026"])]:
        for i, p in enumerate(core.PROVINCES):
            for s_idx, sec in enumerate(core.SECTORS):
                sec_rows.append([yr, p, sec, f"{float(arr[i, s_idx]):.6f}"])
    _write_csv(
        os.path.join(out_dir, "tax_nonpayroll_sector_marginals_2025_2026.csv"),
        ["calendar_year", "province", "sector", "complete_nonpayroll_workers_k"],
        sec_rows,
    )

    age_rows = []
    for yr, arr in [(2025, s3["T_age_2025"]), (2026, s3["T_age_2026"])]:
        for i, p in enumerate(core.PROVINCES):
            for a_idx, age in enumerate(core.AGE_BANDS):
                age_rows.append([yr, p, age, f"{float(arr[i, a_idx]):.6f}"])
    _write_csv(
        os.path.join(out_dir, "social_nonpayroll_age_marginals_2025_2026.csv"),
        ["calendar_year", "province", "age_band", "complete_nonpayroll_workers_k"],
        age_rows,
    )

    def _emit_subreg(fname, year_val, sub_rows, n_dups):
        flat = []
        for pi_idx, s_idx, a_idx, h_arr, c_arr in sub_rows:
            for hk, ck in zip(h_arr, c_arr):
                flat.append((pi_idx, s_idx, a_idx, float(hk), float(ck)))
        id_pool = rng.choice(np.arange(100000, 999999), size=len(flat), replace=False)
        out = []
        base_d = dt.date(year_val, 1, 5)
        for idx, (pi_idx, s_idx, a_idx, hk, ck) in enumerate(flat):
            d_obj = base_d + dt.timedelta(days=int(rng.integers(0, 355)))
            slash = (rng.random() < 0.22)
            out.append([
                f"NPR-{year_val % 100}-{int(id_pool[idx])}",
                year_val,
                _fmt_date(d_obj, slash),
                core.PROVINCES[pi_idx],
                core.SECTORS[s_idx],
                core.AGE_BANDS[a_idx],
                f"{hk:.6f}",
                f"{ck:.6f}",
            ])
        if n_dups > 0:
            d_idx = rng.choice(len(out), size=n_dups, replace=False)
            for di in d_idx:
                out.append(list(out[int(di)]))
        perm = rng.permutation(len(out))
        out = [out[i] for i in perm]
        _write_csv(
            os.path.join(out_dir, fname),
            ["filing_id", "calendar_year", "filing_date", "province", "sector", "age_band",
             "reported_workers_k", "primary_core_workers_k"],
            out,
        )

    _emit_subreg("voluntary_nonpayroll_subregister_2026.csv", 2026, s3["sub_rows_2026"], n_dups=72)
    _emit_subreg("voluntary_nonpayroll_subregister_2025.csv", 2025, s3["sub_rows_2025"], n_dups=0)

    # -------------------------------------------------------------------------
    # 11. danish_province_reference_2026.csv (Descriptive geographic metadata)
    # -------------------------------------------------------------------------
    ref_rows = [
        ["Copenhagen City", "DK011", "Copenhagen", "Grete Nielsen", 828.4, 179.0],
        ["Copenhagen Suburbs", "DK012", "Glostrup", "Lone Rasmussen", 574.1, 342.5],
        ["North Zealand", "DK013", "Hillerod", "Nikolai Bertelsen", 472.6, 1449.0],
        ["East Jutland", "DK042", "Aarhus", "Julius Bech", 916.8, 5841.0],
        ["South Jutland", "DK032", "Aabenraa", "Borris Johnsen", 731.2, 8777.0],
        ["North Jutland", "DK050", "Aalborg", "Vivian Lund", 594.3, 7878.0],
        ["Funen", "DK031", "Odense", "Danny Thygesen", 506.9, 3485.0],
        ["West Zealand", "DK022", "Roskilde", "Olga Danielsen", 599.2, 5783.0],
    ]
    _write_csv(
        os.path.join(out_dir, "danish_province_reference_2026.csv"),
        ["province", "nuts3_code", "regional_office_city", "field_coordinator", "resident_population_k", "land_area_sqkm"],
        ref_rows,
    )

    # -------------------------------------------------------------------------
    # 12. danish_coastal_ferry_traffic_2026.csv (Distractor 3)
    # -------------------------------------------------------------------------
    routes = [
        ("Aarhus-Odden", "Molslinjen", 340, 82000, 29500),
        ("Ronne-Ystad", "Bornholmslinjen", 260, 94000, 31200),
        ("Spodsbjerg-Tars", "Langelandslinjen", 290, 36000, 15800),
        ("Esbjerg-Fano", "Fanolinjen", 380, 48000, 14200),
        ("Kalundborg-Ballen", "Samso Rederi", 180, 22000, 8100),
        ("Frederikshavn-Laeso", "Laesofaergen", 170, 19500, 6400),
        ("Bojden-Fynshav", "Alslinjen", 220, 27500, 11400),
        ("Svendborg-Aeroskobing", "Aerofaergerne", 210, 24000, 7900),
    ]
    ferry_rows = []
    for mo in range(1, 13):
        seas = 1.0 + 0.35 * np.sin((mo - 4) * np.pi / 6.0)
        for rname, op, bs, bp, bv in routes:
            pax = int(round(bp * seas * rng.uniform(0.94, 1.06)))
            veh = int(round(bv * seas * rng.uniform(0.94, 1.06)))
            sails = int(round(bs * (0.85 + 0.15 * seas) * rng.uniform(0.96, 1.04)))
            ferry_rows.append([f"2026-{mo:02d}", rname, op, sails, pax, veh])
    _write_csv(
        os.path.join(out_dir, "danish_coastal_ferry_traffic_2026.csv"),
        ["year_month", "ferry_route", "operator", "completed_sailings", "passengers", "passenger_vehicles"],
        ferry_rows,
    )


if __name__ == "__main__":
    build_pack_data(os.path.join(TASK_DIR, "target"))
