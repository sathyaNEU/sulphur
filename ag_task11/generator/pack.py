#!/usr/bin/env python3
"""Generate the 12 data files (5 CSV + 7 XLSX) for ag_task11 v3 (Solterra Iberica Spain) from core.py DGP."""
from __future__ import annotations

import calendar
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

REGIONS = core.REGIONS
REGION_NAMES = core.REGION_NAMES
SKUS = core.SKUS
ORG = "Solterra Iberica de Bebidas S.A."
LEGACY_MAP = {
    "MADR-CEN": "ES-R1",
    "BARC-CAT": "ES-R2",
    "VALE-LEV": "ES-R3",
    "SEVI-AND": "ES-R4",
    "BILB-EUS": "ES-R5",
    "VIGO-GAL": "ES-R6",
}
HUBS = {
    "MADR-CEN": "Madrid (Alcobendas)",
    "BARC-CAT": "Barcelona (Hospitalet)",
    "VALE-LEV": "Valencia (Paterna)",
    "SEVI-AND": "Seville (Dos Hermanas)",
    "BILB-EUS": "Bilbao (Barakaldo)",
    "VIGO-GAL": "Vigo (Porrino)",
}
STORE_COUNTS = {
    "MADR-CEN": 420,
    "BARC-CAT": 385,
    "VALE-LEV": 290,
    "SEVI-AND": 310,
    "BILB-EUS": 245,
    "VIGO-GAL": 215,
}
CUTOVER_DATE = dt.date(2025, 1, 1)


def _fmt_date(d: dt.date, rng: np.random.Generator) -> str:
    if rng.random() < 0.22:
        return d.strftime("%d/%m/%Y")
    return d.strftime("%Y-%m-%d")


def _encode_reg(r: str, d: dt.date) -> str:
    return LEGACY_MAP[r] if d < CUTOVER_DATE else r


def _month_end(t_idx: int) -> dt.date:
    yr = 2024 + (t_idx // 12)
    mo = (t_idx % 12) + 1
    return dt.date(yr, mo, calendar.monthrange(yr, mo)[1])


def _week_end(w_idx: int) -> dt.date:
    # 156 weeks starting Sunday 2024-01-07 -> ends 2026-12-27 (exact 52 weeks/yr!)
    yr = 2024 + (w_idx // 52)
    woy = w_idx % 52
    return dt.date(yr, 1, 7) + dt.timedelta(days=7 * woy)


def _style_xlsx(ws, headers: list[str], rows: list[list], widths: list[int] | None = None) -> None:
    hdr_fill = PatternFill("solid", fgColor="1B365D")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1E293B")
    ws.append(headers)
    for ci in range(1, len(headers) + 1):
        c = ws.cell(1, ci)
        c.fill = hdr_fill
        c.font = hdr_font
        c.alignment = Alignment(horizontal="center", vertical="center")
    for r in rows:
        ws.append(r)
    for ri in range(2, len(rows) + 2):
        for ci in range(1, len(headers) + 1):
            ws.cell(ri, ci).font = body_font
    ws.freeze_panes = "A2"
    if widths:
        for ci, w in enumerate(widths, start=1):
            ws.column_dimensions[openpyxl.utils.get_column_letter(ci)].width = w
    else:
        for ci, h in enumerate(headers, start=1):
            ws.column_dimensions[openpyxl.utils.get_column_letter(ci)].width = max(14, len(h) + 4)


def _save_xlsx(path: str, sheet_name: str, headers: list[str], rows: list[list],
               creator: str, created: dt.datetime, modified: dt.datetime, widths: list[int] | None = None) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = sheet_name
    _style_xlsx(ws, headers, rows, widths)
    wb.save(path)
    postprocess.normalize_ooxml(
        path,
        creator=creator,
        last_by=creator,
        created=created.strftime("%Y-%m-%dT%H:%M:%SZ"),
        modified=modified.strftime("%Y-%m-%dT%H:%M:%SZ"),
        company=ORG,
        excel=True,
    )


def _write_csv(path: str, headers: list[str], rows: list[list]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)


def generate_pack(target_dir: str) -> None:
    os.makedirs(target_dir, exist_ok=True)
    d1 = core.generate_step1_data(core.SEED + 101)
    d2 = core.generate_step2_data(core.SEED + 202)
    d3 = core.generate_step3_data(core.SEED + 303)
    rng_m = np.random.default_rng(core.SEED + 777)

    # 1. region_code_crosswalk.csv
    xwalk_rows = [
        [LEGACY_MAP[r], r, REGION_NAMES[r], HUBS[r], f"DIST-ES-{idx:02d}", "2025-01-01"]
        for idx, r in enumerate(REGIONS, start=1)
    ]
    _write_csv(
        os.path.join(target_dir, "region_code_crosswalk.csv"),
        ["legacy_region_code", "canonical_region_code", "region_name", "sales_hub", "distributor_code", "cutover_date"],
        xwalk_rows,
    )

    # 2. commercial_region_roster_2027.xlsx (6 ACTIVE_2027 + 2 DRAFT_2026)
    roster_rows = []
    for idx, r in enumerate(REGIONS, start=1):
        roster_rows.append([
            f"REG-2027-0{idx}", r, REGION_NAMES[r], "ACTIVE_2027", HUBS[r],
            STORE_COUNTS[r], 180.0,
        ])
    roster_rows.append(["REG-2026-D1", "MADR-CEN", REGION_NAMES["MADR-CEN"], "DRAFT_2026", HUBS["MADR-CEN"], 405, 150.0])
    roster_rows.append(["REG-2026-D2", "VIGO-GAL", REGION_NAMES["VIGO-GAL"], "DRAFT_2026", HUBS["VIGO-GAL"], 204, 120.0])
    _save_xlsx(
        os.path.join(target_dir, "commercial_region_roster_2027.xlsx"),
        "Region_Roster_2027",
        ["roster_id", "region_code", "region_name", "status", "sales_hub",
         "active_retail_stores", "authorization_threshold_eur_k"],
        roster_rows,
        creator="Prudencio Salvador",
        created=dt.datetime(2026, 12, 18, 9, 20, 0),
        modified=dt.datetime(2026, 12, 29, 15, 30, 0),
        widths=[14, 13, 30, 14, 24, 20, 28],
    )

    # 3. annual_commercial_activity_2024_2026.xlsx (purely factual store/delivery counts, alphabetically sorted)
    act_rows = []
    rng_act = np.random.default_rng(core.SEED + 881)
    for r in sorted(REGIONS):
        base_st = STORE_COUNTS[r]
        for yr in (2024, 2025, 2026):
            st_cnt = base_st - (12 if yr == 2024 else (5 if yr == 2025 else 0)) + int(rng_act.integers(-4, 5))
            deliv = int(st_cnt * rng_act.uniform(38.0, 49.0))
            merch_vis = int(st_cnt * rng_act.uniform(6.2, 8.9))
            fill_rate = round(float(rng_act.uniform(96.4, 99.1)), 2)
            act_rows.append([r, REGION_NAMES[r], yr, st_cnt, deliv, merch_vis, fill_rate])
    _save_xlsx(
        os.path.join(target_dir, "annual_commercial_activity_2024_2026.xlsx"),
        "Commercial_Activity_2024_2026",
        ["region_code", "region_name", "calendar_year", "active_retail_stores",
         "annual_pallet_deliveries", "merchandising_visits", "on_time_fill_rate_pct"],
        act_rows,
        creator="Celso Varela",
        created=dt.datetime(2026, 12, 19, 10, 45, 0),
        modified=dt.datetime(2026, 12, 30, 10, 15, 0),
        widths=[13, 30, 14, 20, 23, 21, 21],
    )

    # 4. ctv_regional_panel_2024_2026.csv (6,480 unique + 120 duplicates = 6,600 rows)
    s1_rows = []
    for idx in range(len(d1["t"])):
        t_i = int(d1["t"][idx])
        md = _month_end(t_i)
        r = str(d1["region"][idx])
        s1_rows.append([
            f"CTV-{idx + 1:05d}", _fmt_date(md, rng_m), _encode_reg(r, md),
            f"CL-{int(d1['cid'][idx]):03d}", str(d1["wave"][idx]),
            int(d1["treated"][idx]), f"{float(d1['y'][idx]):.4f}",
        ])
    dup1 = rng_m.choice(len(s1_rows), size=120, replace=False)
    for di in dup1:
        s1_rows.append(list(s1_rows[int(di)]))
    perm1 = rng_m.permutation(len(s1_rows))
    s1_rows = [s1_rows[int(i)] for i in perm1]
    _write_csv(
        os.path.join(target_dir, "ctv_regional_panel_2024_2026.csv"),
        ["ctv_obs_id", "month_end_date", "region_code", "store_cluster_id",
         "campaign_wave", "ctv_active_flag", "cluster_margin_eur_k"],
        s1_rows,
    )

    # 5. ctv_rollout_plan_2027.xlsx (6 ACTIVE_2027 + 2 DRAFT_2026)
    p27_s1 = d1["plan_2027"]
    ctv_plan_rows = []
    for idx, r in enumerate(REGIONS, start=1):
        p = p27_s1[r]
        ctv_plan_rows.append([
            f"CTVP-2027-0{idx}", r, "ACTIVE_2027", int(p["n_cl"]), int(p["age0"]), float(p["media_fee"]),
        ])
    ctv_plan_rows.append(["CTVP-2026-D1", "BARC-CAT", "DRAFT_2026", 4, 0, 60.0])
    ctv_plan_rows.append(["CTVP-2026-D2", "VIGO-GAL", "DRAFT_2026", 12, 18, 22.0])
    _save_xlsx(
        os.path.join(target_dir, "ctv_rollout_plan_2027.xlsx"),
        "CTV_Rollout_2027",
        ["plan_id", "region_code", "status", "planned_ctv_clusters_2027",
         "cohort_active_months_jan2027", "annual_ctv_media_fee_eur_k"],
        ctv_plan_rows,
        creator="Glauco Bueno",
        created=dt.datetime(2026, 12, 20, 11, 15, 0),
        modified=dt.datetime(2026, 12, 30, 11, 45, 0),
        widths=[15, 13, 14, 26, 28, 26],
    )

    # 6. weekly_sku_price_volume_2024_2026.csv (8,424 unique + 160 duplicates = 8,584 rows)
    s2_rows = []
    for idx in range(len(d2["wk"])):
        wd = _week_end(int(d2["wk"][idx]))
        assert wd.year == int(d2["yr"][idx]), f"Week date year mismatch at {d2['wk'][idx]}: {wd}"
        r = str(d2["region"][idx])
        ptag = "BUNDLE_TRIAL_2026" if int(d2["joint_test"][idx]) == 1 else "STANDARD_SINGLE_LINE"
        s2_rows.append([
            f"POS-{idx + 1:05d}", _fmt_date(wd, rng_m), _encode_reg(r, wd),
            str(d2["tier"][idx]), str(d2["sku"][idx]),
            f"{float(d2['price'][idx]):.4f}", f"{float(d2['p0_c'][idx]):.4f}",
            f"{float(d2['p1_b'][idx]):.4f}", f"{float(d2['p2_r'][idx]):.4f}",
            f"{float(d2['qty'][idx]):.5f}", ptag,
        ])
    dup2 = rng_m.choice(len(s2_rows), size=160, replace=False)
    for di in dup2:
        s2_rows.append(list(s2_rows[int(di)]))
    perm2 = rng_m.permutation(len(s2_rows))
    s2_rows = [s2_rows[int(i)] for i in perm2]
    _write_csv(
        os.path.join(target_dir, "weekly_sku_price_volume_2024_2026.csv"),
        ["pos_row_id", "week_end_date", "region_code", "store_tier", "sku_code",
         "realized_price_eur", "capsule_price_eur", "whole_bean_price_eur",
         "cold_brew_price_eur", "packs_sold_k", "promo_campaign_type"],
        s2_rows,
    )

    # 7. sku_campaign_pricing_plan_2027.xlsx (18 ACTIVE_2027 + 6 DRAFT_2026)
    p27_s2 = d2["plan_2027"]
    p0_vec = d2["p0"]
    px_rows = []
    pid = 1
    for r in REGIONS:
        for j, sk in enumerate(SKUS):
            px_rows.append([
                f"PXP-2027-{pid:02d}", r, sk, "ACTIVE_2027",
                float(p27_s2[r]["q0"][j]), round(float(p0_vec[j] * p27_s2[r]["pr"][j]), 2),
            ])
            pid += 1
    for j, sk in enumerate(SKUS):
        px_rows.append([f"PXP-2026-D{j + 1}", "VALE-LEV", sk, "DRAFT_2026", float(p27_s2["VALE-LEV"]["q0"][j]), round(float(p0_vec[j] * 0.96), 2)])
    for j, sk in enumerate(SKUS):
        px_rows.append([f"PXP-2026-D{j + 4}", "BILB-EUS", sk, "DRAFT_2026", float(p27_s2["BILB-EUS"]["q0"][j]), round(float(p0_vec[j] * 0.95), 2)])
    _save_xlsx(
        os.path.join(target_dir, "sku_campaign_pricing_plan_2027.xlsx"),
        "Pricing_Plan_2027",
        ["pricing_id", "region_code", "sku_code", "status", "baseline_12wk_packs_k", "planned_2027_price_eur"],
        px_rows,
        creator="Soledad Neira",
        created=dt.datetime(2026, 12, 21, 10, 5, 0),
        modified=dt.datetime(2026, 12, 30, 12, 30, 0),
        widths=[15, 13, 20, 14, 22, 22],
    )

    # 8. coffee_sku_cost_schedule_2027.xlsx (3 ACTIVE_2027 + 1 DRAFT_2026)
    cost_vec = d2["cost"]
    sku_rows = [
        [f"SKU-2027-0{j + 1}", sk, "ACTIVE_2027", float(p0_vec[j]), float(cost_vec[j]), "EUR/pack"]
        for j, sk in enumerate(SKUS)
    ]
    sku_rows.append(["SKU-2026-D1", "CAPSULE_ESPRESSO", "DRAFT_2026", 10.0, 3.8, "EUR/pack"])
    _save_xlsx(
        os.path.join(target_dir, "coffee_sku_cost_schedule_2027.xlsx"),
        "SKU_Cost_Schedule_2027",
        ["cost_id", "sku_code", "status", "reference_list_price_eur", "unit_variable_cost_eur", "unit_basis"],
        sku_rows,
        creator="Genoveva Campillo",
        created=dt.datetime(2026, 12, 21, 14, 15, 0),
        modified=dt.datetime(2026, 12, 30, 13, 10, 0),
        widths=[14, 20, 14, 24, 22, 14],
    )

    # 9. shopper_campaign_panel_2025_2026.csv (30,000 unique + 220 duplicates = 30,220 rows)
    s3_rows = []
    for idx in range(len(d3["yr"])):
        yr = int(d3["yr"][idx])
        day_o = int(rng_m.integers(2, 362))
        ed = dt.date(yr, 1, 1) + dt.timedelta(days=day_o)
        r = str(d3["region"][idx])
        arm_str = "TREATMENT" if int(d3["arm"][idx]) == 1 else "CONTROL"
        is_obs = int(d3["obs"][idx]) == 1
        scan_st = "SCANNED" if is_obs else "UNLABELLED"
        y_rep = str(int(d3["y_obs"][idx])) if is_obs else ""
        s3_rows.append([
            f"SHP-{idx + 1:05d}", _fmt_date(ed, rng_m), _encode_reg(r, ed),
            arm_str, f"{float(d3['x1'][idx]):.4f}", f"{float(d3['x2'][idx]):.4f}",
            scan_st, y_rep,
        ])
    dup3 = rng_m.choice(len(s3_rows), size=220, replace=False)
    for di in dup3:
        s3_rows.append(list(s3_rows[int(di)]))
    perm3 = rng_m.permutation(len(s3_rows))
    s3_rows = [s3_rows[int(i)] for i in perm3]
    _write_csv(
        os.path.join(target_dir, "shopper_campaign_panel_2025_2026.csv"),
        ["panel_record_id", "exposure_date", "region_code", "campaign_arm",
         "basket_affinity_z", "category_velocity_z", "receipt_scan_status", "reported_adopted_flag"],
        s3_rows,
    )

    # 10. digital_audience_plan_2027.xlsx (6 ACTIVE_2027 + 2 DRAFT_2026)
    p27_s3 = d3["plan_2027"]
    aud_rows = []
    for idx, r in enumerate(REGIONS, start=1):
        sc_k = float(p27_s3[r]["scale_eurk"])
        m_hh = 40.0
        hh_k = sc_k / m_hh
        aud_rows.append([f"AUD-2027-0{idx}", r, "ACTIVE_2027", round(hh_k, 3), m_hh])
    aud_rows.append(["AUD-2026-D1", "SEVI-AND", "DRAFT_2026", 6.5, 40.0])
    aud_rows.append(["AUD-2026-D2", "VIGO-GAL", "DRAFT_2026", 12.0, 40.0])
    _save_xlsx(
        os.path.join(target_dir, "digital_audience_plan_2027.xlsx"),
        "Digital_Audience_2027",
        ["audience_id", "region_code", "status", "addressable_households_k", "margin_per_adopted_hh_eur"],
        aud_rows,
        creator="Valentin Coloma",
        created=dt.datetime(2026, 12, 22, 9, 30, 0),
        modified=dt.datetime(2026, 12, 30, 14, 25, 0),
        widths=[15, 13, 14, 25, 26],
    )

    # 11. Distractor CSV: warehouse_forklift_service_2026.csv (varied monthly counts, natural dates, realistic EUR costs)
    depots = ["Alcobendas", "Hospitalet", "Paterna", "Dos Hermanas", "Barakaldo", "Porrino"]
    svc_types = [
        ("BATTERY_CELL_BALANCING", 210.0, 340.0),
        ("HYDRAULIC_HOSE_REPLACE", 165.0, 295.0),
        ("FORK_TINE_ALIGNMENT", 140.0, 240.0),
        ("BRAKE_PAD_OVERHAUL", 260.0, 410.0),
        ("ANNUAL_LOAD_CERT", 185.0, 265.0),
    ]
    rng_fk = np.random.default_rng(core.SEED + 991)
    fk_rows = []
    wo_no = 1
    for mo in range(1, 13):
        n_mo = int(rng_fk.integers(14, 24))
        max_d = 28 if mo == 2 else (30 if mo in (4, 6, 9, 11) else 31)
        for _ in range(n_mo):
            day_i = int(rng_fk.integers(1, min(max_d, 29 if mo == 12 else max_d) + 1))
            sd = dt.date(2026, mo, day_i)
            dep = depots[int(rng_fk.integers(0, len(depots)))]
            sv, lo, hi = svc_types[int(rng_fk.integers(0, len(svc_types)))]
            hrs = round(float(rng_fk.uniform(1.5, 6.5)), 1)
            cost_eur = round(float(rng_fk.uniform(lo, hi)) + hrs * 48.0, 2)
            fk_rows.append([f"FLK-2026-{wo_no:04d}", sd.strftime("%Y-%m-%d"), dep, sv, f"{hrs:.1f}", f"{cost_eur:.2f}"])
            wo_no += 1
    _write_csv(
        os.path.join(target_dir, "warehouse_forklift_service_2026.csv"),
        ["work_order_id", "service_date", "logistics_hub", "service_category", "technician_hours", "invoice_total_eur"],
        fk_rows,
    )

    # 12. Distractor XLSX: office_catering_invoices_2026.xlsx (72 monthly sales-office canteen invoices)
    staff_hc = {"Alcobendas": 68, "Hospitalet": 62, "Paterna": 44, "Dos Hermanas": 48, "Barakaldo": 39, "Porrino": 34}
    rng_cat = np.random.default_rng(core.SEED + 992)
    cat_rows = []
    for dep in depots:
        hc = staff_hc[dep]
        for mo in range(1, 13):
            wdays = 18 if mo == 8 else int(rng_cat.integers(20, 23))
            meals = int(round(hc * wdays * rng_cat.uniform(0.62, 0.78)))
            per_meal = round(float(rng_cat.uniform(7.40, 9.15)), 2)
            bill_eur = round(meals * per_meal, 2)
            cat_rows.append([f"2026-{mo:02d}", dep, hc, wdays, meals, per_meal, bill_eur])
    _save_xlsx(
        os.path.join(target_dir, "office_catering_invoices_2026.xlsx"),
        "Office_Catering_2026",
        ["billing_month", "sales_office", "office_headcount", "working_days",
         "subsidized_meals", "unit_meal_eur", "monthly_invoice_eur"],
        cat_rows,
        creator="Genoveva Campillo",
        created=dt.datetime(2026, 12, 23, 12, 10, 0),
        modified=dt.datetime(2026, 12, 30, 15, 5, 0),
        widths=[14, 16, 17, 14, 17, 15, 20],
    )


if __name__ == "__main__":
    generate_pack(os.path.join(TASK_DIR, "target"))
    print("Generated 12 CSV/XLSX files for ag_task11.")
