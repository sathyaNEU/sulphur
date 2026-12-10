#!/usr/bin/env python3
"""Generate all 12 tabular/spreadsheet files in ag_task12/target/ for Waitemata Mutual Bank (v4, Seed 4127).

All simulated micro-records come directly from frozen core.simulate_world(core.SEED).
Zero structural model parameters, zero pre-computed spread/spillover/pre-emption flags,
zero 2027 forecasts, and zero method hints are ever written into any shipped file.
"""
import csv
import datetime as dt
import math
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

ORG = "Waitemata Mutual Bank Ltd"
AS_OF_DATE = dt.date(2026, 12, 31)

# Non-alphabetical, non-ranked legacy pre-2024 core-banking regional codes (migrated 2024-01-01)
LEGACY_MAP = {
    "CANT-LOGI": "WMB-R1",
    "AUCK-TECH": "WMB-R2",
    "BOPL-HORT": "WMB-R3",
    "TARA-ENERGY": "WMB-R4",
    "HAWK-FOOD": "WMB-R5",
    "WAIK-DAIRY": "WMB-R6",
}

REGION_NZ = {
    "WAIK-DAIRY": "Waikato",
    "BOPL-HORT": "Bay of Plenty",
    "HAWK-FOOD": "Hawke's Bay",
    "CANT-LOGI": "Canterbury",
    "AUCK-TECH": "Auckland",
    "TARA-ENERGY": "Taranaki",
}

NZ_HOLIDAYS = {(1, 1), (1, 2), (2, 6), (4, 25), (12, 25), (12, 26)}

NAVY = "1B365D"
SLATE = "3B5978"
SUBTOTAL = "E8EEF5"
BORDER_THIN = Side(style="thin", color="C5CFD9")
BORDER = Border(left=BORDER_THIN, right=BORDER_THIN, top=BORDER_THIN, bottom=BORDER_THIN)


def _is_nz_bday(d):
    return d.weekday() < 5 and (d.month, d.day) not in NZ_HOLIDAYS


def _month_bdays(year, month):
    d = dt.date(year, month, 1)
    out = []
    while d.month == month:
        if _is_nz_bday(d):
            out.append(d)
        d += dt.timedelta(days=1)
    return out


def _year_bdays(year):
    out = []
    for m in range(1, 13):
        out.extend(_month_bdays(year, m))
    return out


def _nearest_bday(d, cap_date=AS_OF_DATE):
    if d > cap_date:
        d = cap_date
    cur = d
    while not _is_nz_bday(cur):
        cur -= dt.timedelta(days=1)
    return cur


def _write_csv(path, fieldnames, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def _style_sheet(ws, title, subtitle, headers, col_widths, n_rows):
    ws.views.sheetView[0].showGridLines = True
    ws.cell(1, 1, title).font = Font(name="Calibri", size=13, bold=True, color=NAVY)
    ws.cell(2, 1, subtitle).font = Font(name="Calibri", size=10, italic=True, color="4A5568")
    for ci, h in enumerate(headers, start=1):
        c = ws.cell(4, ci, h)
        c.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=NAVY)
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = BORDER
        ws.column_dimensions[get_column_letter(ci)].width = col_widths[ci - 1]
    for ri in range(5, 5 + n_rows):
        for ci in range(1, len(headers) + 1):
            ws.cell(ri, ci).border = BORDER
            ws.cell(ri, ci).font = Font(name="Calibri", size=10)


def generate_pack(target_dir):
    os.makedirs(target_dir, exist_ok=True)
    s1_data, s1_2027, s2_data, s2_2027, s3_data = core.simulate_world(core.SEED)
    rng = np.random.default_rng(core.SEED + 991)

    # Precompute NZ business-day calendars (m_idx 0..59 -> 2021-01..2025-12 matured 12m cohorts)
    m_bdays = {}
    for m_idx in range(60):
        yr = 2021 + m_idx // 12
        mo = 1 + m_idx % 12
        m_bdays[m_idx] = _month_bdays(yr, mo)
    y_bdays = {yr: _year_bdays(yr) for yr in range(2020, 2027)}

    # ------------------------------------------------------------------
    # 1. regional_book_crosswalk.csv
    # ------------------------------------------------------------------
    cw_rows = []
    for bk in sorted(core.BOOKS, key=lambda b: LEGACY_MAP[b]):
        cw_rows.append({
            "legacy_book_code": LEGACY_MAP[bk],
            "canonical_book_code": bk,
            "book_name": core.PROPOSAL_META[bk]["name"],
            "nz_region": REGION_NZ[bk],
            "migration_effective_date": "2024-01-01",
            "status": "ACTIVE",
        })
    _write_csv(
        os.path.join(target_dir, "regional_book_crosswalk.csv"),
        ["legacy_book_code", "canonical_book_code", "book_name", "nz_region", "migration_effective_date", "status"],
        cw_rows,
    )

    # ------------------------------------------------------------------
    # 2. rbnz_sector_wholesale_benchmarks_2021_2026.csv (432 rows: 72 months x 6 books)
    # ------------------------------------------------------------------
    sector_adds = [0.25, 0.35, 0.30, 0.55, 0.45, 0.65]
    bm_rows = []
    ocr_59 = 4.60 + 3.65 * math.exp(-0.5 * ((59.0 - 24.0) / 14.0) ** 2) + 0.55
    for m_idx in range(72):
        yr = 2021 + m_idx // 12
        mo = 1 + m_idx % 12
        ym = f"{yr:04d}-{mo:02d}"
        if m_idx < 60:
            ocr = 4.60 + 3.65 * math.exp(-0.5 * ((m_idx - 24.0) / 14.0) ** 2) + 0.55 * (m_idx / 59.0)
        else:
            # 2026 calendar-year path converging to Dec-2026 benchmark
            ocr = ocr_59 + 0.14 * math.sin(math.pi * (mo / 12.0))
        for bi, bk in enumerate(core.BOOKS):
            sec = sector_adds[bi]
            bm_rows.append({
                "year_month": ym,
                "book_code": bk,
                "rbnz_ocr_base_pct": f"{ocr:.4f}",
                "sector_funding_margin_pct": f"{sec:.4f}",
                "wholesale_benchmark_pct": f"{ocr + sec:.4f}",
            })
    _write_csv(
        os.path.join(target_dir, "rbnz_sector_wholesale_benchmarks_2021_2026.csv"),
        ["year_month", "book_code", "rbnz_ocr_base_pct", "sector_funding_margin_pct", "wholesale_benchmark_pct"],
        bm_rows,
    )

    # ------------------------------------------------------------------
    # 3. sme_credit_offer_outcomes_2021_2025.csv (36,000 clean + 240 exact dups; all 12m windows matured by 2026-12-31)
    # ------------------------------------------------------------------
    n_s1 = len(s1_data["book"])
    s1_order = rng.permutation(n_s1)
    s1_clean_rows = []
    s1_annual_ctrl = {yr: {"offers": 0, "takers": 0, "defaults_all": 0, "defaults_tk": 0} for yr in range(2021, 2026)}
    for seq_i, idx in enumerate(s1_order, start=1):
        bi = int(s1_data["book"][idx])
        bk = core.BOOKS[bi]
        m_idx = int(s1_data["month"][idx])
        yr = 2021 + m_idx // 12
        bdays = m_bdays[m_idx]
        odate = bdays[int(rng.integers(0, len(bdays)))]
        bk_out = LEGACY_MAP[bk] if yr < 2024 else bk
        acc = int(s1_data["accepted"][idx])
        dft = int(s1_data["default"][idx])
        s1_annual_ctrl[yr]["offers"] += 1
        s1_annual_ctrl[yr]["takers"] += acc
        s1_annual_ctrl[yr]["defaults_all"] += dft
        if acc == 1:
            s1_annual_ctrl[yr]["defaults_tk"] += dft
        s1_clean_rows.append({
            "offer_id": f"OFF-{yr}-{seq_i:06d}",
            "book_code": bk_out,
            "offer_date": odate.isoformat(),
            "bureau_score": f"{float(s1_data['score'][idx]):.2f}",
            "debt_ebitda": f"{float(s1_data['dscr_lev'][idx]):.3f}",
            "offered_rate_pct": f"{float(s1_data['offered_rate'][idx]):.4f}",
            "offer_status": "ACCEPTED" if acc == 1 else "DECLINED",
            "bureau_12m_outcome": "DEFAULT" if dft == 1 else "PERFORMING",
        })
    # Sort chronologically by offer_date then offer_id, then interleave 240 exact replay duplicates
    s1_clean_rows.sort(key=lambda r: (r["offer_date"], r["offer_id"]))
    dup_idx_s1 = np.sort(rng.choice(len(s1_clean_rows), size=240, replace=False))
    s1_out_rows = []
    dup_set_s1 = set(int(k) for k in dup_idx_s1)
    for i, row in enumerate(s1_clean_rows):
        s1_out_rows.append(row)
        if i in dup_set_s1:
            s1_out_rows.append(dict(row))
    _write_csv(
        os.path.join(target_dir, "sme_credit_offer_outcomes_2021_2025.csv"),
        ["offer_id", "book_code", "offer_date", "bureau_score", "debt_ebitda",
         "offered_rate_pct", "offer_status", "bureau_12m_outcome"],
        s1_out_rows,
    )

    # ------------------------------------------------------------------
    # 4. target_cohort_applicants_2027.csv (9,600 rows, 1,600 per book)
    # ------------------------------------------------------------------
    t1_rows = []
    app_seq = 1
    for bk in core.BOOKS:
        c = s1_2027[bk]
        for j in range(len(c["score"])):
            t1_rows.append({
                "applicant_id": f"APP-2027-{app_seq:05d}",
                "book_code": bk,
                "bureau_score": f"{float(c['score'][j]):.2f}",
                "debt_ebitda": f"{float(c['dscr_lev'][j]):.3f}",
            })
            app_seq += 1
    _write_csv(
        os.path.join(target_dir, "target_cohort_applicants_2027.csv"),
        ["applicant_id", "book_code", "bureau_score", "debt_ebitda"],
        t1_rows,
    )

    # ------------------------------------------------------------------
    # 5 & 6. primary_overdraft_drawdowns_2022_2026.csv (7,200 + 180 dups)
    #        linked_subfacility_drawdowns_2022_2026.csv (7,200 rows)
    # ------------------------------------------------------------------
    n_s2 = len(s2_data["book"])
    s2_order = rng.permutation(n_s2)
    od_clean_rows = []
    sub_rows = []
    fac_types_rng = rng.random(n_s2)
    for seq_i, idx in enumerate(s2_order, start=1):
        bi = int(s2_data["book"][idx])
        bk = core.BOOKS[bi]
        yr = int(s2_data["year"][idx])
        bdays = y_bdays[yr]
        ddate = bdays[int(rng.integers(0, len(bdays)))]
        bk_out = LEGACY_MAP[bk] if yr < 2024 else bk
        ob_id = f"OBL-{yr}-{seq_i:05d}"
        lod = float(s2_data["lod_k"][idx])
        u0 = float(s2_data["u0"][idx])
        od_drawn = lod * float(s2_data["od_ratio"][idx])
        rsub = float(s2_data["rsub"][idx])
        sub_lim = lod * rsub
        sub_drawn = lod * float(s2_data["anc_ratio"][idx])
        if sub_lim <= 1e-4:
            ftype = "NONE"
        elif fac_types_rng[idx] < 0.62:
            ftype = "TRADE_FINANCE"
        else:
            ftype = "COMMERCIAL_CARD"

        od_clean_rows.append({
            "drawdown_record_id": f"OD-{yr}-{seq_i:06d}",
            "obligor_id": ob_id,
            "book_code": bk_out,
            "default_date": ddate.isoformat(),
            "primary_limit_nzd_k": f"{lod:.3f}",
            "baseline_util_12m": f"{u0:.5f}",
            "primary_drawn_at_default_nzd_k": f"{od_drawn:.3f}",
        })
        sub_rows.append({
            "subfacility_id": f"SUB-{yr}-{seq_i:06d}",
            "obligor_id": ob_id,
            "facility_type": ftype,
            "subfacility_limit_nzd_k": f"{sub_lim:.3f}",
            "subfacility_drawn_at_default_nzd_k": f"{sub_drawn:.3f}",
        })

    od_clean_rows.sort(key=lambda r: (r["default_date"], r["drawdown_record_id"]))
    sub_rows.sort(key=lambda r: r["subfacility_id"])
    dup_idx_s2 = set(int(k) for k in np.sort(rng.choice(len(od_clean_rows), size=180, replace=False)))
    od_out_rows = []
    for i, row in enumerate(od_clean_rows):
        od_out_rows.append(row)
        if i in dup_idx_s2:
            od_out_rows.append(dict(row))
    _write_csv(
        os.path.join(target_dir, "primary_overdraft_drawdowns_2022_2026.csv"),
        ["drawdown_record_id", "obligor_id", "book_code", "default_date",
         "primary_limit_nzd_k", "baseline_util_12m", "primary_drawn_at_default_nzd_k"],
        od_out_rows,
    )
    _write_csv(
        os.path.join(target_dir, "linked_subfacility_drawdowns_2022_2026.csv"),
        ["subfacility_id", "obligor_id", "facility_type", "subfacility_limit_nzd_k", "subfacility_drawn_at_default_nzd_k"],
        sub_rows,
    )

    # ------------------------------------------------------------------
    # 7. target_cohort_facility_profile_2027.csv (3,000 rows, 500 per book)
    # ------------------------------------------------------------------
    t2_rows = []
    acc_seq = 1
    for bk in core.BOOKS:
        c = s2_2027[bk]
        for j in range(len(c["u0"])):
            lod = float(c["lod_k"][j])
            sub_lim = lod * float(c["rsub"][j])
            t2_rows.append({
                "account_id": f"FAC-2027-{acc_seq:05d}",
                "book_code": bk,
                "primary_limit_nzd_k": f"{lod:.3f}",
                "baseline_util_12m": f"{float(c['u0'][j]):.5f}",
                "subfacility_limit_nzd_k": f"{sub_lim:.3f}",
            })
            acc_seq += 1
    _write_csv(
        os.path.join(target_dir, "target_cohort_facility_profile_2027.csv"),
        ["account_id", "book_code", "primary_limit_nzd_k", "baseline_util_12m", "subfacility_limit_nzd_k"],
        t2_rows,
    )

    # ------------------------------------------------------------------
    # 8. sme_workout_resolutions_2020_2026.csv (13,200 rows; large messy CSV #2)
    # ------------------------------------------------------------------
    n_s3 = len(s3_data["book"])
    s3_order = rng.permutation(n_s3)
    ev_label = {0: "IN_WORKOUT", 1: "CURED", 2: "RECEIVERSHIP_LIQ", 3: "CROWN_BUYOUT"}
    epoch_s3 = dt.date(2020, 1, 1)
    wk_rows = []
    for seq_i, idx in enumerate(s3_order, start=1):
        bi = int(s3_data["book"][idx])
        bk = core.BOOKS[bi]
        def_m = float(s3_data["def_month"][idx])
        tm = float(s3_data["time_m"][idx])
        ev = int(s3_data["event"][idx])
        ead_k = float(s3_data["ead_k"][idx])
        lgd_val = float(s3_data["lgd_pct"][idx])

        d_days = int(round(def_m * 30.4375))
        def_date = _nearest_bday(epoch_s3 + dt.timedelta(days=d_days), cap_date=dt.date(2026, 11, 20))
        if def_date < dt.date(2020, 1, 3):
            def_date = dt.date(2020, 1, 3)
        bk_out = LEGACY_MAP[bk] if def_date.year < 2024 else bk

        if ev == 0:
            res_str = ""
            lgd_str = ""
        else:
            dur_days = max(1, int(round(tm * 30.4375)))
            res_date = def_date + dt.timedelta(days=dur_days)
            if res_date > AS_OF_DATE:
                res_date = AS_OF_DATE
            res_date = _nearest_bday(res_date, cap_date=AS_OF_DATE)
            if res_date <= def_date:
                res_date = def_date + dt.timedelta(days=1)
                while not _is_nz_bday(res_date) and res_date < AS_OF_DATE:
                    res_date += dt.timedelta(days=1)
                if res_date > AS_OF_DATE:
                    res_date = AS_OF_DATE
            res_str = res_date.isoformat()
            lgd_str = f"{lgd_val:.2f}"

        wk_rows.append({
            "workout_id": f"WKT-{def_date.year}-{seq_i:06d}",
            "book_code": bk_out,
            "default_date": def_date.isoformat(),
            "resolution_date": res_str,
            "status": ev_label[ev],
            "ead_nzd_k": f"{ead_k:.2f}",
            "realized_lgd_pct": lgd_str,
        })
    wk_rows.sort(key=lambda r: (r["default_date"], r["workout_id"]))
    _write_csv(
        os.path.join(target_dir, "sme_workout_resolutions_2020_2026.csv"),
        ["workout_id", "book_code", "default_date", "resolution_date", "status", "ead_nzd_k", "realized_lgd_pct"],
        wk_rows,
    )

    # ------------------------------------------------------------------
    # 9. retail_term_deposit_rollovers_2026.csv (Distractor #1, 576 rows)
    # ------------------------------------------------------------------
    td_rows = []
    td_tiers = ["TD_3M_RETAIL", "TD_6M_RETAIL", "TD_12M_RETAIL", "TD_18M_RETAIL", "TD_24M_RETAIL", "PIE_12M_RETAIL"]
    td_branches = ["AUCK-CBD", "AUCK-NORTH", "HAMILTON", "TAURANGA", "NAPIER", "CHRISTCHURCH", "NEW-PLYMOUTH", "DUNEDIN"]
    td_seq = 1
    for mo in range(1, 13):
        ym = f"2026-{mo:02d}"
        for br in td_branches:
            for tier in td_tiers:
                mat_nzd = float(rng.uniform(420.0, 2900.0))
                roll_share = float(rng.uniform(0.58, 0.84))
                rate = float(rng.uniform(4.45, 5.85))
                td_rows.append({
                    "rollover_batch_id": f"RTD-2026-{td_seq:04d}",
                    "year_month": ym,
                    "retail_branch_hub": br,
                    "deposit_product_tier": tier,
                    "maturing_balance_nzd_k": f"{mat_nzd:.2f}",
                    "rolled_balance_nzd_k": f"{mat_nzd * roll_share:.2f}",
                    "rollover_rate_pct": f"{rate:.2f}",
                })
                td_seq += 1
    _write_csv(
        os.path.join(target_dir, "retail_term_deposit_rollovers_2026.csv"),
        ["rollover_batch_id", "year_month", "retail_branch_hub", "deposit_product_tier",
         "maturing_balance_nzd_k", "rolled_balance_nzd_k", "rollover_rate_pct"],
        td_rows,
    )

    # ------------------------------------------------------------------
    # 10. expansion_proposals_2027.xlsx (6 BINDING_2027 + 2 DRAFT_2026 + Pricing Grid)
    # ------------------------------------------------------------------
    wb_p = openpyxl.Workbook()
    ws_p1 = wb_p.active
    ws_p1.title = "Binding_2027_Proposals"
    prop_rows = [
        ("PROP-2027-01", "WAIK-DAIRY", core.PROPOSAL_META["WAIK-DAIRY"]["name"], "Waikato", 120.0, 3.74, 15.0, "BINDING_2027", "2026-12-16"),
        ("PROP-2027-02", "BOPL-HORT", core.PROPOSAL_META["BOPL-HORT"]["name"], "Bay of Plenty", 120.0, 2.54, 38.0, "BINDING_2027", "2026-12-16"),
        ("PROP-2027-03", "HAWK-FOOD", core.PROPOSAL_META["HAWK-FOOD"]["name"], "Hawke's Bay", 120.0, 2.36, 30.0, "BINDING_2027", "2026-12-16"),
        ("PROP-2027-04", "CANT-LOGI", core.PROPOSAL_META["CANT-LOGI"]["name"], "Canterbury", 120.0, 5.30, 118.0, "BINDING_2027", "2026-12-16"),
        ("PROP-2027-05", "AUCK-TECH", core.PROPOSAL_META["AUCK-TECH"]["name"], "Auckland", 120.0, 7.70, 70.0, "BINDING_2027", "2026-12-16"),
        ("PROP-2027-06", "TARA-ENERGY", core.PROPOSAL_META["TARA-ENERGY"]["name"], "Taranaki", 120.0, 5.45, 62.0, "BINDING_2027", "2026-12-16"),
        ("PROP-2026-D1", "CANT-LOGI", core.PROPOSAL_META["CANT-LOGI"]["name"], "Canterbury", 120.0, 6.10, 92.0, "DRAFT_2026", "2026-10-14"),
        ("PROP-2026-D2", "AUCK-TECH", core.PROPOSAL_META["AUCK-TECH"]["name"], "Auckland", 120.0, 8.25, 55.0, "DRAFT_2026", "2026-10-14"),
    ]
    p_hdr = [
        "proposal_id", "book_code", "book_name", "nz_region",
        "allocation_nzd_m", "pre_ecl_margin_pct", "offer_spread_2027_bps",
        "schedule_status", "filing_date",
    ]
    _style_sheet(
        ws_p1,
        "Waitemata Mutual Bank Ltd - 2027 Flagship Regional SME Expansion Proposals",
        "Indivisible NZD 120.0M primary revolving-limit allocation schedule | Policy WMB-CAP-2027 (Active rows: BINDING_2027)",
        p_hdr, [15, 14, 30, 16, 17, 19, 21, 16, 13], len(prop_rows),
    )
    for ri, row in enumerate(prop_rows, start=5):
        for ci, val in enumerate(row, start=1):
            c = ws_p1.cell(ri, ci, val)
            if ci == 5:
                c.number_format = "0.0"
            elif ci == 6:
                c.number_format = "0.00"
            elif ci == 7:
                c.number_format = "0.0"

    ws_p2 = wb_p.create_sheet("Pricing_Grid_Schedule")
    grid_rows = [
        ("Prime Tier (700+)", 700, 850, 0.00, "Zero risk-tier add-on above RBNZ sector benchmark"),
        ("Standard Tier (650-699)", 650, 699, 0.425, "Continuous linear schedule: 0.85% per 100 bureau points below 700"),
        ("Near-Prime Tier (600-649)", 600, 649, 0.850, "Continuous linear schedule: 0.85% per 100 bureau points below 700"),
        ("Sub-Core Tier (550-599)", 550, 599, 1.275, "Continuous linear schedule: 0.85% per 100 bureau points below 700"),
        ("Watch Tier (510-549)", 510, 549, 1.615, "Continuous linear schedule: 0.85% per 100 bureau points below 700"),
    ]
    _style_sheet(
        ws_p2,
        "Waitemata Mutual Bank Ltd - Published SME Risk-Tier Pricing Add-On Schedule",
        "Exact pricing rule: risk_tier_addon_pct = 0.85 * max(0, (700 - bureau_score) / 100); offered_rate_pct = wholesale_benchmark_pct + risk_tier_addon_pct + spread_bps / 100",
        ["risk_tier_band", "bureau_score_min", "bureau_score_max", "illustrative_floor_addon_pct", "published_pricing_rule"],
        [26, 18, 18, 26, 62], len(grid_rows),
    )
    for ri, row in enumerate(grid_rows, start=5):
        for ci, val in enumerate(row, start=1):
            c = ws_p2.cell(ri, ci, val)
            if ci == 4:
                c.number_format = "0.000"

    p_path = os.path.join(target_dir, "expansion_proposals_2027.xlsx")
    wb_p.save(p_path)
    postprocess.normalize_ooxml(
        p_path, "Tanya Fairhall", "Jessica Francis",
        "2026-12-16T02:14:00Z", "2026-12-17T03:40:00Z",
        excel=True, company=ORG,
    )

    # ------------------------------------------------------------------
    # 11. historical_book_credit_summary_2020_2026.xlsx (exact historical controls)
    # ------------------------------------------------------------------
    wb_h = openpyxl.Workbook()
    ws_h1 = wb_h.active
    ws_h1.title = "Book_Historical_Controls"
    h_hdr = [
        "book_code", "book_name", "offers_2021_2025", "takers_2021_2025",
        "offered_pool_12m_default_pct", "taker_12m_default_pct",
        "defaulted_obligors_2022_2026", "hist_primary_ead_pct", "hist_combined_ead_pct",
        "closed_workouts_2020_2026", "non_buyout_closed_lgd_pct", "all_closed_lgd_pct",
    ]
    h_rows = []
    for bi, bk in enumerate(core.BOOKS):
        m1 = s1_data["book"] == bi
        m1_tk = m1 & (s1_data["accepted"] == 1)
        m2 = s2_data["book"] == bi
        m3 = s3_data["book"] == bi
        m3_cl = m3 & (s3_data["event"] > 0)
        m3_nb = m3 & ((s3_data["event"] == 1) | (s3_data["event"] == 2))
        nb_lgd = float(np.sum(s3_data["lgd_pct"][m3_nb] * s3_data["ead_k"][m3_nb]) / np.sum(s3_data["ead_k"][m3_nb]))
        all_lgd = float(np.sum(s3_data["lgd_pct"][m3_cl] * s3_data["ead_k"][m3_cl]) / np.sum(s3_data["ead_k"][m3_cl]))
        h_rows.append((
            bk, core.PROPOSAL_META[bk]["name"],
            int(m1.sum()), int(m1_tk.sum()),
            round(100.0 * float(s1_data["default"][m1].mean()), 4),
            round(100.0 * float(s1_data["default"][m1_tk].mean()), 4),
            int(m2.sum()),
            round(100.0 * float(s2_data["od_ratio"][m2].mean()), 4),
            round(float(s2_data["ead_mult_pct"][m2].mean()), 4),
            int(m3_cl.sum()),
            round(nb_lgd, 4),
            round(all_lgd, 4),
        ))
    _style_sheet(
        ws_h1,
        "Waitemata Mutual Bank Ltd - Historical Regional SME Credit Control Summary (2020-2026)",
        "Financial Control reconciliation of deduplicated credit archives through 31 Dec 2026 (matured 2021-2025 offers; closed LGDs EAD-weighted)",
        h_hdr, [14, 30, 17, 17, 24, 21, 24, 20, 21, 22, 23, 19], len(h_rows),
    )
    for ri, row in enumerate(h_rows, start=5):
        for ci, val in enumerate(row, start=1):
            c = ws_h1.cell(ri, ci, val)
            if ci in (3, 4, 7, 10):
                c.number_format = "#,##0"
            elif ci in (5, 6, 8, 9, 11, 12):
                c.number_format = "0.00"

    ws_h2 = wb_h.create_sheet("Annual_Offer_Controls")
    ann_rows = []
    for yr in range(2021, 2026):
        d = s1_annual_ctrl[yr]
        ann_rows.append((
            yr, d["offers"], d["takers"],
            round(100.0 * d["takers"] / d["offers"], 2),
            d["defaults_all"], d["defaults_tk"],
        ))
    _style_sheet(
        ws_h2,
        "Annual SME Credit-Line Offer & Matured 12-Month Bureau Default Controls (2021-2025)",
        "Deduplicated matured offer cohorts reconciled to Waitemata Credit Administration General Ledger (12-month windows closed by 31 Dec 2026)",
        ["offer_year", "dedup_offers", "accepted_takers", "acceptance_rate_pct", "bureau_defaults_all", "bureau_defaults_takers"],
        [13, 16, 17, 20, 21, 23], len(ann_rows),
    )
    for ri, row in enumerate(ann_rows, start=5):
        for ci, val in enumerate(row, start=1):
            c = ws_h2.cell(ri, ci, val)
            if ci in (2, 3, 5, 6):
                c.number_format = "#,##0"
            elif ci == 4:
                c.number_format = "0.00"

    h_path = os.path.join(target_dir, "historical_book_credit_summary_2020_2026.xlsx")
    wb_h.save(h_path)
    postprocess.normalize_ooxml(
        h_path, "Tanya Fairhall", "Philip O'Brien",
        "2026-12-28T20:10:00Z", "2026-12-29T01:42:00Z",
        excel=True, company=ORG,
    )

    # ------------------------------------------------------------------
    # 12. branch_atm_cash_replenishments_2026.xlsx (Distractor #2)
    # ------------------------------------------------------------------
    wb_a = openpyxl.Workbook()
    ws_a = wb_a.active
    ws_a.title = "ATM_Replenishment_2026"
    atm_towns = [
        ("ATM-AKL-01", "Auckland Queen St"), ("ATM-AKL-02", "Takapuna"), ("ATM-HAM-01", "Hamilton Victoria St"),
        ("ATM-TGA-01", "Tauranga Strand"), ("ATM-ROT-01", "Rotorua Central"), ("ATM-NAP-01", "Napier Emerson St"),
        ("ATM-NPL-01", "New Plymouth Devon St"), ("ATM-CHC-01", "Christchurch Riccarton"),
        ("ATM-CHC-02", "Christchurch Cashel"), ("ATM-TIM-01", "Timaru Stafford St"),
        ("ATM-DUN-01", "Dunedin George St"), ("ATM-INV-01", "Invercargill Dee St"),
    ]
    atm_rows = []
    for tid, loc in atm_towns:
        for q in ("2026-Q1", "2026-Q2", "2026-Q3", "2026-Q4"):
            fills = int(rng.integers(14, 38))
            cash_k = round(float(rng.uniform(310.0, 1480.0)), 1)
            uptime = round(float(rng.uniform(98.4, 99.95)), 2)
            atm_rows.append((tid, loc, q, fills, cash_k, uptime))
    _style_sheet(
        ws_a,
        "Waitemata Mutual Bank Ltd - Retail Branch ATM Cash Replenishment Log (2026)",
        "Quarterly armoured-carrier cassette loads and ATM terminal availability (Retail Branch Operations)",
        ["terminal_id", "branch_location", "quarter", "cassette_loads", "cash_loaded_nzd_k", "terminal_uptime_pct"],
        [14, 24, 12, 16, 19, 20], len(atm_rows),
    )
    for ri, row in enumerate(atm_rows, start=5):
        for ci, val in enumerate(row, start=1):
            c = ws_a.cell(ri, ci, val)
            if ci == 4:
                c.number_format = "#,##0"
            elif ci == 5:
                c.number_format = "#,##0.0"
            elif ci == 6:
                c.number_format = "0.00"
    a_path = os.path.join(target_dir, "branch_atm_cash_replenishments_2026.xlsx")
    wb_a.save(a_path)
    postprocess.normalize_ooxml(
        a_path, "James Coley", "James Coley",
        "2026-12-27T21:15:00Z", "2026-12-28T00:50:00Z",
        excel=True, company=ORG,
    )

    print(f"Generated 12 tabular/spreadsheet files in {target_dir}.")


if __name__ == "__main__":
    generate_pack(os.path.join(TASK_DIR, "target"))
