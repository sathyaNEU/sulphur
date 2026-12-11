#!/usr/bin/env python3
"""Generate the 12 data/spreadsheet/distractor files for ag_task3 v2 (IRVEP Portugal) under target/."""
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

LIS = ZoneInfo("Europe/Lisbon")

LEGACY_CODES = {
    "NORT-POR": "ARS-01",
    "CENT-COI": "ARS-02",
    "LISB-TEJ": "ARS-03",
    "ALEN-EVO": "ARS-04",
    "ALGA-FAR": "ARS-05",
    "BEIR-VIS": "ARS-06",
}

DISTRICT_META = {
    "NORT-POR": ("Norte-Porto", "Porto", "ARS Norte", "SClinico-Core v4.2", dt.date(2020, 1, 1)),
    "CENT-COI": ("Centro-Coimbra", "Coimbra", "ARS Centro", "SClinico-Core v4.2", dt.date(2022, 1, 1)),
    "LISB-TEJ": ("Lisboa-Tejo", "Lisboa", "ARS Lisboa e Vale do Tejo", "SClinico-Core v4.2", dt.date(2020, 1, 1)),
    "ALEN-EVO": ("Alentejo-Evora", "Evora", "ARS Alentejo", "SClinico-Core v4.2", dt.date(2022, 1, 1)),
    "ALGA-FAR": ("Algarve-Faro", "Faro", "ARS Algarve", "SClinico-Core v4.2 (migrated from MedSul)", dt.date(2025, 7, 1)),
    "BEIR-VIS": ("Beira-Viseu", "Viseu", "ARS Beira Interior", "SClinico-Core v4.2", dt.date(2020, 1, 1)),
}

NAVY = "1B365D"
SLATE = "475569"
ICE = "EDF2F8"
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
        company="Instituto Regional de Vigilancia Epidemiologica de Portugal",
    )


def generate_pack(target_dir: str) -> dict:
    os.makedirs(target_dir, exist_ok=True)
    # Generate core mathematical panels with decoupled deterministic RNGs
    d1 = core.generate_step1_data(core.SEED + 101)
    d2 = core.generate_step2_data(core.SEED + 202)
    d3 = core.generate_step3_data(core.SEED + 303)
    rng_m = np.random.default_rng(core.SEED + 404)  # decoupled mess/shuffle/distractor RNG

    # 1. district_code_crosswalk.csv
    cw_rows = []
    for idx, d in enumerate(core.DISTRICTS, start=1):
        dname, city, legacy_org, _, _ = DISTRICT_META[d]
        cw_rows.append([
            LEGACY_CODES[d], d, dname, city, legacy_org, "2025-01-01",
            "Regional health authority code replaced by canonical IRVEP district identifier on 1 Jan 2025",
        ])
    _write_csv(
        os.path.join(target_dir, "district_code_crosswalk.csv"),
        ["legacy_district_code", "canonical_district_code", "district_name", "hub_city",
         "former_authority", "cutover_date", "mapping_note"],
        cw_rows,
    )

    # 2. surveillance_district_roster_2027.xlsx (6 ACTIVE_2027 + 2 DRAFT_2026)
    roster_rows = []
    for idx, d in enumerate(core.DISTRICTS, start=1):
        dname, city, _, _, _ = DISTRICT_META[d]
        roster_rows.append([
            f"IRV-2027-{idx:02d}", d, dname, city, "ACTIVE_2027",
            int(d1["n_clinics"]), round(float(d2["pop_100k"][d]), 2), 90, "2026-12-31",
            "Approved 2027 winter-spring surveillance catchment schedule",
        ])
    # Two superseded DRAFT_2026 rows
    roster_rows.append([
        "IRV-2026-D01", "LISB-TEJ", "Lisboa-Tejo", "Lisboa", "DRAFT_2026",
        22, 1.48, 85, "2026-09-15", "Superseded preliminary September 2026 draft catchment schedule",
    ])
    roster_rows.append([
        "IRV-2026-D02", "BEIR-VIS", "Beira-Viseu", "Viseu", "DRAFT_2026",
        20, 1.05, 85, "2026-09-15", "Superseded preliminary September 2026 draft catchment schedule",
    ])
    _save_styled_xlsx(
        os.path.join(target_dir, "surveillance_district_roster_2027.xlsx"),
        "District_Roster_2027",
        ["roster_id", "district_code", "district_name", "hub_city", "status",
         "sentinel_clinics_active", "enrolled_catchment_pop_100k", "stage2_activation_line",
         "effective_date", "schedule_note"],
        roster_rows,
        [15, 14, 18, 13, 14, 22, 26, 22, 14, 48],
        author="Bernardo Faria",
        created=dt.datetime(2026, 12, 18, 10, 22, 14, tzinfo=LIS),
        num_fmts={6: "#,##0", 7: "0.00", 8: "0"},
    )

    # 3. interdistrict_referral_flow_matrix_2026.csv
    W = d1["W"]
    flow_rows = []
    for i, dest in enumerate(core.DISTRICTS):
        for j, orig in enumerate(core.DISTRICTS):
            w_val = float(W[i, j])
            if i == j:
                ctype = "INTERNAL_SELF"
            elif w_val >= 0.40:
                ctype = "PRIMARY_RAIL_AND_TERTIARY_REFERRAL"
            elif w_val >= 0.05:
                ctype = "REGIONAL_COMMUTER_CORRIDOR"
            elif w_val > 0.0:
                ctype = "SECONDARY_INTERCHANGE"
            else:
                ctype = "NO_DIRECT_CORRIDOR"
            flow_rows.append([dest, orig, f"{w_val:.4f}", ctype, "2026-11-30"])
    _write_csv(
        os.path.join(target_dir, "interdistrict_referral_flow_matrix_2026.csv"),
        ["destination_district", "origin_district", "referral_flow_weight", "corridor_class", "calibration_date"],
        flow_rows,
    )

    # 4. clinic_weekly_syndromic_panel_2024_2026.csv (22,464 clean + 160 exact replays = 22,624, shuffled)
    Y_cl = d1["Y_clinic"]
    n_w, n_d, n_cl = Y_cl.shape
    base_wk_end = dt.date(2024, 1, 7)
    s1_rows = []
    obs_seq = 100001
    for t in range(n_w):
        yr = 2024 + (t // 52)
        ew = (t % 52) + 1
        w_end = min(base_wk_end + dt.timedelta(days=7 * t), dt.date(2026, 12, 31))
        for di, d in enumerate(core.DISTRICTS):
            d_code = LEGACY_CODES[d] if yr == 2024 else d
            for ci in range(n_cl):
                slash = bool(rng_m.random() < 0.26)
                s1_rows.append([
                    f"SYN-{obs_seq:06d}",
                    d_code,
                    f"CLN-{di * n_cl + ci + 1:03d}",
                    yr,
                    ew,
                    t,
                    _fmt_date(w_end, slash),
                    f"{float(Y_cl[t, di, ci]):.4f}",
                ])
                obs_seq += 1
    dup_idx1 = rng_m.choice(len(s1_rows), size=160, replace=False)
    for idx in dup_idx1:
        s1_rows.append(list(s1_rows[int(idx)]))
    perm1 = rng_m.permutation(len(s1_rows))
    s1_rows = [s1_rows[int(i)] for i in perm1]
    _write_csv(
        os.path.join(target_dir, "clinic_weekly_syndromic_panel_2024_2026.csv"),
        ["syndromic_obs_id", "district_code", "clinic_id", "epi_year", "epi_week",
         "week_index", "week_end_date", "excess_rate_per_100k"],
        s1_rows,
    )

    # 5. ehr_platform_cutover_log_2026.csv
    cut_rows = []
    for d in core.DISTRICTS:
        dname, _, _, vendor, cdate = DISTRICT_META[d]
        cmo = int(d2["cutover_mo"][d])
        cut_rows.append([
            d, dname, vendor, cdate.isoformat(), cmo,
            f"{float(d2['pop_100k'][d]):.2f}",
        ])
    _write_csv(
        os.path.join(target_dir, "ehr_platform_cutover_log_2026.csv"),
        ["district_code", "district_name", "ehr_platform", "cutover_date",
         "cutover_month_index", "enrolled_catchment_pop_100k"],
        cut_rows,
    )

    # 6. ehr_patient_encounter_history_2020_2026.csv (clean + 100 exact replays, shuffled)
    syndrome_groups = ["RESP_ACUTE_UPPER", "RESP_LOWER_BRONCH", "GASTRO_ENTERIC", "FEBRILE_VIRAL"]
    s2_rows = []
    enc_seq = 500001
    for (pid, d, tier, mo) in d2["encounters"]:
        yr = 2020 + (mo // 12)
        m_of_yr = (mo % 12) + 1
        max_day = 28 if m_of_yr == 2 else (30 if m_of_yr in (4, 6, 9, 11) else 31)
        day = int(rng_m.integers(1, max_day + 1))
        edate = dt.date(yr, m_of_yr, day)
        d_code = LEGACY_CODES[d] if yr <= 2024 else d
        slash = bool(rng_m.random() < 0.25)
        synd = str(syndrome_groups[int(rng_m.integers(0, len(syndrome_groups)))])
        s2_rows.append([
            f"ENC-{enc_seq:06d}",
            pid,
            d_code,
            tier,
            _fmt_date(edate, slash),
            int(mo),
            synd,
        ])
        enc_seq += 1
    dup_idx2 = rng_m.choice(len(s2_rows), size=100, replace=False)
    for idx in dup_idx2:
        s2_rows.append(list(s2_rows[int(idx)]))
    perm2 = rng_m.permutation(len(s2_rows))
    s2_rows = [s2_rows[int(i)] for i in perm2]
    _write_csv(
        os.path.join(target_dir, "ehr_patient_encounter_history_2020_2026.csv"),
        ["encounter_id", "patient_id", "district_code", "clinical_risk_tier",
         "encounter_date", "month_index", "icd_syndrome_group"],
        s2_rows,
    )

    # 7. sentinel_exposure_surveillance_2024_2026.csv (18,000 clean + 160 exact replays = 18,160, shuffled)
    main3 = d3["main"]
    s3_rows = []
    n_main = len(main3["y"])
    for i in range(n_main):
        yr = int(main3["yr"][i])
        wk = int(main3["wk"][i])
        d = str(main3["d"][i])
        tier = str(main3["tier"][i])
        d_code = LEGACY_CODES[d] if yr == 2024 else d
        sdate = min(dt.date(yr, 1, 1) + dt.timedelta(days=7 * (wk - 1) + int(rng_m.integers(0, 6))), dt.date(yr, 12, 30))
        slash = bool(rng_m.random() < 0.25)
        s3_rows.append([
            f"SNT-{200001 + i:06d}",
            d_code,
            yr,
            wk,
            _fmt_date(sdate, slash),
            tier,
            f"{float(main3['w'][i]):.5f}",
            f"{float(main3['y'][i]):.4f}",
        ])
    dup_idx3 = rng_m.choice(len(s3_rows), size=160, replace=False)
    for idx in dup_idx3:
        s3_rows.append(list(s3_rows[int(idx)]))
    perm3 = rng_m.permutation(len(s3_rows))
    s3_rows = [s3_rows[int(i)] for i in perm3]
    _write_csv(
        os.path.join(target_dir, "sentinel_exposure_surveillance_2024_2026.csv"),
        ["sentinel_obs_id", "district_code", "calendar_year", "epi_week",
         "sample_date", "assay_platform", "sentinel_reading", "observed_excess_incidence"],
        s3_rows,
    )

    # 8. paired_assay_qc_panel_2025_2026.csv (2,400 clean + 40 exact replays = 2,440, shuffled)
    rep3 = d3["rep"]
    rep_rows = []
    n_rep = len(rep3["y"])
    for i in range(n_rep):
        yr = int(rep3["yr"][i])
        wk = int(rep3["wk"][i])
        d = str(rep3["d"][i])
        tier = str(rep3["tier"][i])
        sdate = min(dt.date(yr, 1, 1) + dt.timedelta(days=7 * (wk - 1) + int(rng_m.integers(0, 6))), dt.date(yr, 12, 30))
        slash = bool(rng_m.random() < 0.24)
        rep_rows.append([
            f"REP-{800001 + i:06d}",
            d,
            yr,
            wk,
            _fmt_date(sdate, slash),
            tier,
            f"{float(rep3['w1'][i]):.5f}",
            f"{float(rep3['w2'][i]):.5f}",
            f"{float(rep3['y'][i]):.4f}",
        ])
    dup_idx4 = rng_m.choice(len(rep_rows), size=40, replace=False)
    for idx in dup_idx4:
        rep_rows.append(list(rep_rows[int(idx)]))
    perm4 = rng_m.permutation(len(rep_rows))
    rep_rows = [rep_rows[int(i)] for i in perm4]
    _write_csv(
        os.path.join(target_dir, "paired_assay_qc_panel_2025_2026.csv"),
        ["replicate_pair_id", "district_code", "calendar_year", "epi_week",
         "sample_date", "assay_platform", "reading_split_a", "reading_split_b",
         "observed_excess_incidence"],
        rep_rows,
    )

    # 9. environmental_outlook_2027.xlsx (6 ACTIVE_2027 + 2 DRAFT_2026)
    out_rows = []
    for idx, d in enumerate(core.DISTRICTS, start=1):
        dname = core.DISTRICT_NAMES[d]
        out_rows.append([
            f"ENV-2027-{idx:02d}", d, dname, "ACTIVE_2027",
            round(float(d3["outlook_2027"][d]), 3), "2026-12-20",
            "Approved 2027 winter-spring standardized environmental sentinel load outlook",
        ])
    out_rows.append([
        "ENV-2026-D01", "ALEN-EVO", "Alentejo-Evora", "DRAFT_2026",
        0.550, "2026-09-10", "Superseded September 2026 preliminary outlook draft",
    ])
    out_rows.append([
        "ENV-2026-D02", "ALGA-FAR", "Algarve-Faro", "DRAFT_2026",
        0.920, "2026-09-10", "Superseded September 2026 preliminary outlook draft",
    ])
    _save_styled_xlsx(
        os.path.join(target_dir, "environmental_outlook_2027.xlsx"),
        "Environmental_Outlook_2027",
        ["outlook_id", "district_code", "district_name", "status",
         "outlook_sentinel_load_2027", "forecast_as_of", "outlook_note"],
        out_rows,
        [15, 14, 18, 14, 26, 15, 52],
        author="Sara Correia",
        created=dt.datetime(2026, 12, 22, 14, 18, 32, tzinfo=LIS),
        num_fmts={5: "0.000"},
    )

    # 10. historical_surveillance_bulletin_2024_2026.xlsx (exact observed clinic-panel means, alphabetical)
    bul_rows = []
    pat_seen: dict[str, tuple[str, list[int]]] = {}
    for (pid, d, _, mo) in d2["encounters"]:
        pat_seen.setdefault(pid, (d, []))[1].append(mo)
    for d in sorted(core.DISTRICTS):
        di = core.DISTRICTS.index(d)
        obs_24 = float(np.mean(Y_cl[0:52, di, :]))
        obs_25 = float(np.mean(Y_cl[52:104, di, :]))
        obs_26 = float(np.mean(Y_cl[104:156, di, :]))
        ehr_26_all = sum(1 for _, (dd, mos) in pat_seen.items() if dd == d and any(72 <= m <= 83 for m in mos))
        md = main3["d"] == d
        mean_sent_w = float(np.mean(main3["w"][md]))
        mean_sent_y = float(np.mean(main3["y"][md]))
        bul_rows.append([
            d, core.DISTRICT_NAMES[d],
            round(obs_24, 2), round(obs_25, 2), round(obs_26, 2),
            int(ehr_26_all), round(mean_sent_w, 3), round(mean_sent_y, 2),
        ])
    _save_styled_xlsx(
        os.path.join(target_dir, "historical_surveillance_bulletin_2024_2026.xlsx"),
        "Surveillance_Bulletin_2024_2026",
        ["district_code", "district_name", "observed_syndromic_mean_2024", "observed_syndromic_mean_2025",
         "observed_syndromic_mean_2026", "total_2026_ehr_patients_seen",
         "mean_sentinel_reading_24_26", "mean_observed_sentinel_inc_24_26"],
        bul_rows,
        [14, 18, 26, 26, 26, 26, 26, 28],
        author="Edgar Paiva",
        created=dt.datetime(2026, 12, 29, 11, 40, 18, tzinfo=LIS),
        num_fmts={3: "0.00", 4: "0.00", 5: "0.00", 6: "#,##0", 7: "0.000", 8: "0.00"},
    )

    # 11. Distractor CSV: hospital_canteen_procurement_2026.csv (240 chronological rows, matched supplier categories)
    sup_cat = [
        ("Mercado do Bolhao Lda", "FRESH_PRODUCE"),
        ("Frutas do Ribatejo SA", "FRESH_PRODUCE"),
        ("Padaria Beira Alta Lda", "BAKERY_GRAIN"),
        ("Lacticinios do Minho SA", "DAIRY_EGGS"),
        ("Azeites Alentejanos Cooperativa", "OLIVE_OIL_DRY"),
        ("Pescado da Costa Vicentina Lda", "POULTRY_FISH"),
    ]
    canteens = ["Porto Central Canteen", "Coimbra Wing B Mess", "Lisboa Tagus Kitchen",
                "Evora Staff Dining", "Faro Regional Kitchen", "Viseu Clinic Cafeteria"]
    can_raw = []
    for i in range(240):
        mo = (i % 12) + 1
        lo_d = 2 if mo == 1 else 1
        hi_d = 23 if mo == 12 else (28 if mo == 2 else (30 if mo in (4, 6, 9, 11) else 31))
        inv_date = dt.date(2026, mo, int(rng_m.integers(lo_d, hi_d + 1)))
        cant = canteens[i % len(canteens)]
        sup, cat = sup_cat[int(rng_m.integers(0, len(sup_cat)))]
        qty = int(rng_m.integers(45, 380))
        unit_eur = float(rng_m.uniform(1.80, 9.40))
        can_raw.append((inv_date, cant, sup, cat, qty, unit_eur))
    can_raw.sort(key=lambda x: (x[0], x[1]))
    can_rows = [
        [
            f"CNT-2026-{i + 1:04d}", inv_date.isoformat(), cant, sup, cat,
            qty, f"{unit_eur:.2f}", f"{qty * unit_eur:.2f}", "PAID",
        ]
        for i, (inv_date, cant, sup, cat, qty, unit_eur) in enumerate(can_raw)
    ]
    _write_csv(
        os.path.join(target_dir, "hospital_canteen_procurement_2026.csv"),
        ["invoice_id", "invoice_date", "canteen_facility", "supplier_name", "food_category",
         "units_delivered", "unit_price_eur", "invoice_total_eur", "payment_status"],
        can_rows,
    )

    # 12. Distractor XLSX: clinic_auxiliary_power_tests_2026.xlsx (72 monthly rows, staggered depot test dates)
    gen_units = [
        ("GEN-POR-01", "Porto Logistics Annex", 350),
        ("GEN-COI-02", "Coimbra Storage Wing", 280),
        ("GEN-LIS-03", "Lisboa Admin Hub", 420),
        ("GEN-EVO-04", "Evora Operations Depot", 220),
        ("GEN-FAR-05", "Faro Regional Depot", 250),
        ("GEN-VIS-06", "Viseu Technical Block", 240),
    ]
    days_2026 = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    gen_rows = []
    for mo in range(1, 13):
        cal_min = days_2026[mo - 1] * 1440
        for gi, (g_id, site_nm, kw) in enumerate(gen_units):
            test_day = 10 + ((gi * 2 + mo) % 12)
            t_date = dt.date(2026, mo, min(test_day, days_2026[mo - 1]))
            run_min = int(rng_m.integers(45, 75))
            fuel_l = round(run_min * kw * 0.0042 + float(rng_m.uniform(1.0, 4.0)), 1)
            outage_min = int(rng_m.choice([0, 0, 0, 0, 12, 18, 25]))
            avail = round(100.0 * (cal_min - outage_min) / cal_min, 3)
            gen_rows.append([
                f"2026-{mo:02d}", t_date.isoformat(), g_id, site_nm, kw,
                cal_min, run_min, fuel_l, outage_min, avail, "PASS",
            ])
    _save_styled_xlsx(
        os.path.join(target_dir, "clinic_auxiliary_power_tests_2026.xlsx"),
        "Generator_Load_Tests_2026",
        ["billing_month", "test_date", "generator_id", "facility_name", "rated_kva",
         "calendar_month_minutes", "load_test_minutes", "diesel_burned_litres",
         "scheduled_maint_minutes", "availability_pct", "inspection_result"],
        gen_rows,
        [14, 13, 14, 24, 12, 22, 18, 20, 22, 16, 17],
        author="Helena Sousa",
        created=dt.datetime(2026, 12, 27, 15, 34, 22, tzinfo=LIS),
        num_fmts={5: "#,##0", 6: "#,##0", 7: "#,##0", 8: "0.0", 9: "#,##0", 10: "0.000"},
    )

    return {
        "s1_rows": len(s1_rows),
        "s2_rows": len(s2_rows),
        "s3_rows": len(s3_rows),
        "rep_rows": len(rep_rows),
    }


if __name__ == "__main__":
    out = generate_pack(os.path.join(TASK_DIR, "target"))
    print("Generated ag_task3 pack:", out)
