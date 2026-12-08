#!/usr/bin/env python3
"""Generate the 12 tabular/JSON/XLSX operational and distractor files for ag_task12 v2 directly from core.py."""
import csv
import datetime as dt
import json
import os
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts"))

import core  # noqa: E402
import postprocess  # noqa: E402

# Finnish public holidays 2021-2026 (so zero judicial/registry/payment postings land on holidays)
FI_HOLIDAYS = {
    (1, 1), (1, 6), (5, 1), (12, 6), (12, 24), (12, 25), (12, 26),
    # Easter & Ascension & Midsummer 2021-2026
    (4, 2), (4, 5), (5, 13), (6, 25), (6, 26),  # 2021
    (4, 15), (4, 18), (5, 26), (6, 24),         # 2022
    (4, 7), (4, 10), (5, 18), (6, 23),          # 2023
    (3, 29), (4, 1), (5, 9), (6, 21), (6, 22),  # 2024
    (4, 18), (4, 21), (5, 29), (6, 20),         # 2025
    (4, 3), (4, 6), (5, 14), (6, 19),           # 2026
}


def _bizday(d):
    while d.weekday() >= 5 or (d.month, d.day) in FI_HOLIDAYS:
        d += dt.timedelta(days=1)
    if d > dt.date(2026, 10, 30):
        d = dt.date(2026, 10, 30)
    return d


def _fmt_date(d):
    return d.strftime("%d-%m-%Y") if d.year < 2024 else d.strftime("%Y-%m-%d")


def _ym(idx_from_2022_01):
    y = 2022 + (idx_from_2022_01 // 12)
    m = (idx_from_2022_01 % 12) + 1
    return y, m


def _ytunnus(num):
    """Valid 7-digit + check-digit Finnish Y-tunnus string."""
    s = f"{num:07d}"
    w = [7, 9, 10, 5, 8, 4, 2]
    rem = sum(int(ch) * wt for ch, wt in zip(s, w)) % 11
    chk = 0 if rem == 0 else (11 - rem if rem >= 2 else 0)
    return f"{s}-{chk}"


def _write_csv(path, headers, rows, delimiter=","):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=delimiter)
        w.writerow(headers)
        w.writerows(rows)


def generate_pack(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    world = core.simulate_world(core.SEED)
    rng = np.random.default_rng(core.SEED + 77)

    # Build authentic employer Y-tunnus codes for the 560 historical batch employers (80 per pool)
    emp_yt = []
    used_nums = set()
    cur_num = 1810400
    for ei in range(world["garn"]["n_emp"]):
        while True:
            cur_num += int(rng.integers(17, 131))
            s = f"{cur_num:07d}"
            rem = sum(int(ch) * wt for ch, wt in zip(s, [7, 9, 10, 5, 8, 4, 2])) % 11
            if rem != 1 and cur_num not in used_nums:
                used_nums.add(cur_num)
                emp_yt.append(_ytunnus(cur_num))
                break

    # ------------------------------------------------------------------
    # 1. DELINQUENT ACCOUNT LEDGER 2022-2026 (~26,000 rows, 10 snapshots)
    # ------------------------------------------------------------------
    snap_dates = [
        dt.date(2022, 6, 30), dt.date(2022, 12, 30),
        dt.date(2023, 6, 30), dt.date(2023, 12, 29),
        dt.date(2024, 6, 28), dt.date(2024, 12, 31),
        dt.date(2025, 6, 30), dt.date(2025, 12, 31),
        dt.date(2026, 6, 30), dt.date(2026, 10, 30),
    ]
    # Note: active cutoff date is 2026-10-31 (Saturday -> operational ledger close stamped 2026-10-31)
    snap_dates[-1] = dt.date(2026, 10, 31)

    ledger_rows = []
    deed_rows = []
    docket_rows = []

    ldg_seq = 1
    deed_seq = 1
    dkt_seq = 1
    active_meta_for_excel = {}

    for pi, p in enumerate(core.POOLS):
        ap = world["active"][p]
        pm = core.POOL_META[p]
        p_emp_ids = [ei for ei in range(world["garn"]["n_emp"]) if world["garn"]["emp_pool_idx"][ei] == pi]
        active_meta_for_excel[p] = {
            "n_active": int(ap["n"]),
            "ead_eur_m": round(float(np.sum(ap["ead"])) / 1000.0, 4),
        }

        for i in range(ap["n"]):
            acc_id = f"ACC-{p[:3]}-{i+1:04d}"
            bor_id = f"BOR-{p[:3]}-{i+1:04d}"
            par_id = f"PAR-ACT-{p[:3]}-{i+1:04d}"
            cls_name = core.ASSET_CLASSES[int(ap["cls"][i])]
            sec_name = core.SECTORS[int(ap["sec"][i])]
            ead = float(ap["ead"][i])
            v_app = float(ap["v_app"][i])
            p_prior = float(ap["p_prior"][i])
            wage = float(ap["wage"][i])
            other_ord = float(ap["other_ord"][i])
            etuoik = float(ap["etuoik"][i])
            # Assign employer matching sector where available
            sec_emps = [ei for ei in p_emp_ids if world["garn"]["emp_sec"][ei] == int(ap["sec"][i])]
            emp_code = emp_yt[int(rng.choice(sec_emps if sec_emps else p_emp_ids))]

            # Mortgage deeds for active account parcel
            if p_prior > 0.0:
                if p_prior > 40.0 and rng.random() < 0.42:
                    # Two prior external bearer deeds summing EXACTLY to p_prior
                    f1 = round(p_prior * float(rng.uniform(0.38, 0.62)), 2)
                    f2 = round(p_prior - f1, 2)
                    savo_rank = 3
                    d1 = _bizday(dt.date(2021, 2, 1) + dt.timedelta(days=int(rng.integers(0, 700))))
                    d2 = _bizday(d1 + dt.timedelta(days=int(rng.integers(30, 320))))
                    d3 = _bizday(d2 + dt.timedelta(days=int(rng.integers(30, 360))))
                    deed_rows.append([f"DEED-{deed_seq:06d}", par_id, 1, "EXTERNAL_CREDITOR", f"{f1:.2f}", _fmt_date(d1), f"{v_app:.2f}"])
                    deed_seq += 1
                    deed_rows.append([f"DEED-{deed_seq:06d}", par_id, 2, "EXTERNAL_CREDITOR", f"{f2:.2f}", _fmt_date(d2), f"{v_app:.2f}"])
                    deed_seq += 1
                    deed_rows.append([f"DEED-{deed_seq:06d}", par_id, 3, "SAVO_KARJALA", f"{round(ead * 1.15, 2):.2f}", _fmt_date(d3), f"{v_app:.2f}"])
                    deed_seq += 1
                else:
                    savo_rank = 2
                    d1 = _bizday(dt.date(2021, 2, 1) + dt.timedelta(days=int(rng.integers(0, 820))))
                    d2 = _bizday(d1 + dt.timedelta(days=int(rng.integers(30, 420))))
                    deed_rows.append([f"DEED-{deed_seq:06d}", par_id, 1, "EXTERNAL_CREDITOR", f"{p_prior:.2f}", _fmt_date(d1), f"{v_app:.2f}"])
                    deed_seq += 1
                    deed_rows.append([f"DEED-{deed_seq:06d}", par_id, 2, "SAVO_KARJALA", f"{round(ead * 1.15, 2):.2f}", _fmt_date(d2), f"{v_app:.2f}"])
                    deed_seq += 1
            else:
                savo_rank = 1
                d1 = _bizday(dt.date(2021, 3, 1) + dt.timedelta(days=int(rng.integers(0, 1200))))
                deed_rows.append([f"DEED-{deed_seq:06d}", par_id, 1, "SAVO_KARJALA", f"{round(ead * 1.15, 2):.2f}", _fmt_date(d1), f"{v_app:.2f}"])
                deed_seq += 1

            # 10 semi-annual ledger snapshots per account (9 HISTORY_SNAPSHOT + 1 ACTIVE_DISTRESSED)
            for si, sd in enumerate(snap_dates):
                is_act = (si == len(snap_dates) - 1)
                pcode_str = pm["legacy"] if sd.year < 2024 else p
                status_str = "ACTIVE_DISTRESSED" if is_act else "HISTORY_SNAPSHOT"
                ead_s = ead if is_act else round(ead * float(rng.uniform(0.92, 1.12)), 2)
                dpd = int(rng.integers(120, 480)) if is_act else int(rng.integers(30, 260))
                ledger_rows.append([
                    f"LDG-{ldg_seq:06d}", acc_id, bor_id, pcode_str, par_id, cls_name,
                    savo_rank, _fmt_date(sd), status_str, f"{wage:.2f}", emp_code, sec_name, dpd, f"{ead_s:.2f}",
                ])
                ldg_seq += 1

            # Active Oct-2026 creditor docket snapshot for this active distressed borrower
            docket_rows.append([
                f"DKT-{dkt_seq:06d}", bor_id, emp_code, p, sec_name, f"{wage:.2f}",
                "2026-Q4", "2026-10-31", "ACTIVE_BOOK",
                f"{ead:.2f}", f"{other_ord:.2f}", f"{etuoik:.2f}",
            ])
            dkt_seq += 1

    # ------------------------------------------------------------------
    # 2. CLOSED MULTI-LOAN SETTLEMENT BUNDLES & MANIFEST + DEEDS (S1)
    # ------------------------------------------------------------------
    b = world["bundles"]
    bundle_rows = []
    manifest_rows = []
    man_seq = 1

    # Pre-build bundle dates & pool codes
    b_dates = []
    for bi in range(b["n_bundles"]):
        y, m = _ym(int(b["b_month"][bi]))
        day = int(rng.integers(3, 27))
        cd = _bizday(dt.date(y, m, min(day, 28)))
        b_dates.append(cd)
        p = core.POOLS[int(b["b_pool_idx"][bi])]
        p_str = core.POOL_META[p]["legacy"] if cd.year < 2024 else p
        bundle_rows.append([
            f"BND-{bi+1:05d}", p_str, _fmt_date(cd), int(b["b_sizes"][bi]),
            f"{b['b_total_ead'][bi]:.2f}", f"{b['b_obs_cash'][bi]:.2f}",
        ])

    for li in range(len(b["bl_ead"])):
        bi = int(b["b_id"][li])
        cd = b_dates[bi]
        p = core.POOLS[int(b["b_pool_idx"][bi])]
        p_str = core.POOL_META[p]["legacy"] if cd.year < 2024 else p
        par_id = f"PAR-CLD-{li+1:06d}"
        cls_name = core.ASSET_CLASSES[int(b["bl_cls"][li])]
        ead = float(b["bl_ead"][li])
        v_app = float(b["bl_v"][li])
        p_prior = float(b["bl_p_prior"][li])

        if p_prior > 0.0:
            if p_prior > 45.0 and rng.random() < 0.35:
                f1 = round(p_prior * float(rng.uniform(0.35, 0.65)), 2)
                f2 = round(p_prior - f1, 2)
                savo_rank = 3
                d1 = _bizday(dt.date(2021, 1, 15) + dt.timedelta(days=int(rng.integers(0, 420))))
                d2 = _bizday(d1 + dt.timedelta(days=int(rng.integers(20, 240))))
                d3 = _bizday(d2 + dt.timedelta(days=int(rng.integers(20, 240))))
                deed_rows.append([f"DEED-{deed_seq:06d}", par_id, 1, "EXTERNAL_CREDITOR", f"{f1:.2f}", _fmt_date(d1), f"{v_app:.2f}"])
                deed_seq += 1
                deed_rows.append([f"DEED-{deed_seq:06d}", par_id, 2, "EXTERNAL_CREDITOR", f"{f2:.2f}", _fmt_date(d2), f"{v_app:.2f}"])
                deed_seq += 1
                deed_rows.append([f"DEED-{deed_seq:06d}", par_id, 3, "SAVO_KARJALA", f"{round(ead * 1.15, 2):.2f}", _fmt_date(d3), f"{v_app:.2f}"])
                deed_seq += 1
            else:
                savo_rank = 2
                d1 = _bizday(dt.date(2021, 1, 15) + dt.timedelta(days=int(rng.integers(0, 500))))
                d2 = _bizday(d1 + dt.timedelta(days=int(rng.integers(20, 280))))
                deed_rows.append([f"DEED-{deed_seq:06d}", par_id, 1, "EXTERNAL_CREDITOR", f"{p_prior:.2f}", _fmt_date(d1), f"{v_app:.2f}"])
                deed_seq += 1
                deed_rows.append([f"DEED-{deed_seq:06d}", par_id, 2, "SAVO_KARJALA", f"{round(ead * 1.15, 2):.2f}", _fmt_date(d2), f"{v_app:.2f}"])
                deed_seq += 1
        else:
            savo_rank = 1
            d1 = _bizday(dt.date(2021, 2, 1) + dt.timedelta(days=int(rng.integers(0, 800))))
            deed_rows.append([f"DEED-{deed_seq:06d}", par_id, 1, "SAVO_KARJALA", f"{round(ead * 1.15, 2):.2f}", _fmt_date(d1), f"{v_app:.2f}"])
            deed_seq += 1

        manifest_rows.append([
            f"MAN-{man_seq:06d}", f"BND-{bi+1:05d}", f"CLD-{li+1:06d}", p_str, par_id, cls_name, savo_rank, f"{ead:.2f}",
        ])
        man_seq += 1

    # ------------------------------------------------------------------
    # 3. POOLED EMPLOYER GARNISHMENT BATCHES & WORKER QUARTERLY DOCKETS (S2)
    # ------------------------------------------------------------------
    g = world["garn"]
    garn_batch_rows = []
    gb_seq = 1
    for m in range(g["n_gmonths"]):
        y = 2024 + (m // 12)
        mo = (m % 12) + 1
        ym_str = f"{y:04d}-{mo:02d}"
        for ei in range(g["n_emp"]):
            p = core.POOLS[int(g["emp_pool_idx"][ei])]
            sec_name = core.SECTORS[int(g["emp_sec"][ei])]
            garn_batch_rows.append([
                f"GRB-{gb_seq:06d}", emp_yt[ei], p, sec_name, ym_str,
                int(g["emp_nw"][ei]), f"{g['batch_remit'][m, ei]:.2f}",
            ])
            gb_seq += 1

    # Quarterly worker docket snapshots (12 quarters: 2024-Q1..2026-Q4)
    q_labels = [
        ("2024-Q1", "2024-02-15"), ("2024-Q2", "2024-05-15"), ("2024-Q3", "2024-08-15"), ("2024-Q4", "2024-11-15"),
        ("2025-Q1", "2025-02-14"), ("2025-Q2", "2025-05-15"), ("2025-Q3", "2025-08-15"), ("2025-Q4", "2025-11-14"),
        ("2026-Q1", "2026-02-16"), ("2026-Q2", "2026-05-15"), ("2026-Q3", "2026-08-14"), ("2026-Q4", "2026-10-15"),
    ]
    for q in range(g["n_q"]):
        qlab, qdt = q_labels[q]
        for wi in range(len(g["w_emp"])):
            ei = int(g["w_emp"][wi])
            p = core.POOLS[int(g["w_pool"][wi])]
            sec_name = core.SECTORS[int(g["w_sec"][wi])]
            docket_rows.append([
                f"DKT-{dkt_seq:06d}", f"WRK-{wi+1:05d}", emp_yt[ei], p, sec_name,
                f"{g['w_wage'][wi]:.2f}", qlab, qdt, "GARNISHMENT_PANEL",
                f"{g['w_ead'][wi]:.2f}", f"{g['w_other_q'][q, wi]:.2f}", f"{g['w_etuoik_q'][q, wi]:.2f}",
            ])
            dkt_seq += 1

    # ------------------------------------------------------------------
    # 4. DISTRICT-COURT MONTHLY DOCKETS & STATUTORY FEE LEDGER (S3)
    # ------------------------------------------------------------------
    court_docket_rows = []
    fee_ledger_rows = []
    fee_seq = 1
    for p in core.POOLS:
        pm = core.POOL_META[p]
        c = world["courts"][p]
        for m in range(len(c["arr"])):
            y, mo = _ym(m)
            ym_str = f"{y:04d}-{mo:02d}"
            ccode = pm["legacy_court"] if y < 2024 else pm["court"]
            arr = int(c["arr"][m])
            a2b = int(c["a2b"][m])
            bout = int(c["bout"][m])
            qtot = int(c["qtot"][m])
            court_docket_rows.append([ym_str, ccode, arr, bout, qtot])

            # Split monthly WRIT_INTAKE (arr), AUCTION_ORDER (a2b), and ADMIN_COPY counts across 3 realistic billing cycles/month
            def _split3(tot):
                a1 = tot // 3
                a2 = (tot - a1) // 2
                a3 = tot - a1 - a2
                return [a1, a2, a3]

            w_parts = _split3(arr)
            a_parts = _split3(a2b)
            adm_tot = int(rng.integers(18, 48))
            m_parts = _split3(adm_tot)
            cycle_days = [8, 17, 25]
            for ci, day in enumerate(cycle_days):
                inv_dt = _bizday(dt.date(y, mo, day))
                if inv_dt.month != mo:
                    inv_dt = dt.date(y, mo, day - 3)
                for ftype, unit_eur, cnt in [
                    ("WRIT_INTAKE", 270, w_parts[ci]),
                    ("AUCTION_ORDER", 540, a_parts[ci]),
                    ("ADMIN_COPY", 45, m_parts[ci]),
                ]:
                    if cnt > 0:
                        fee_ledger_rows.append([
                            f"FEE-{fee_seq:06d}", ccode, _fmt_date(inv_dt), ftype, cnt, unit_eur, cnt * unit_eur,
                        ])
                        fee_seq += 1

    # Write all operational tabular files
    _write_csv(
        os.path.join(out_dir, "delinquent_account_ledger_2022_2026.csv"),
        [
            "ledger_row_id", "account_id", "borrower_id", "pool_code", "parcel_id", "asset_class",
            "savo_deed_rank", "snapshot_date", "account_status", "orig_monthly_net_wage_eur",
            "employer_ytunnus", "employer_sector", "days_past_due", "ead_eur_k",
        ],
        ledger_rows,
    )
    _write_csv(
        os.path.join(out_dir, "kiinteistorekisteri_mortgage_deeds_2021_2026.csv"),
        [
            "deed_id", "parcel_id", "deed_rank", "deed_holder_type",
            "deed_face_eur_k", "registration_date", "appraised_parcel_value_eur_k",
        ],
        deed_rows,
    )
    _write_csv(
        os.path.join(out_dir, "settlement_bundle_ledger_2022_2026.csv"),
        ["bundle_id", "pool_code", "close_date", "n_loans_in_bundle", "bundle_gross_ead_eur_k", "bundle_net_cash_eur_k"],
        bundle_rows,
    )
    _write_csv(
        os.path.join(out_dir, "closed_bundle_loan_schedule_2022_2026.csv"),
        ["schedule_row_id", "bundle_id", "closed_loan_id", "pool_code", "parcel_id", "asset_class", "savo_deed_rank", "ead_eur_k"],
        manifest_rows,
    )
    _write_csv(
        os.path.join(out_dir, "employer_garnishment_batches_2024_2026.csv"),
        ["batch_id", "employer_ytunnus", "pool_code", "employer_sector", "remittance_month", "garnished_employee_count", "batch_remitted_eur"],
        garn_batch_rows,
    )
    _write_csv(
        os.path.join(out_dir, "ulosotto_creditor_docket_2024_2026.csv"),
        [
            "docket_row_id", "borrower_id", "employer_ytunnus", "pool_code", "employer_sector",
            "orig_monthly_net_wage_eur", "docket_quarter", "snapshot_date", "record_scope",
            "savo_claim_eur_k", "other_ordinary_claims_eur_k", "super_priority_monthly_eur",
        ],
        docket_rows,
    )
    _write_csv(
        os.path.join(out_dir, "district_court_monthly_dockets_2022_2026.csv"),
        ["month_ym", "court_district_code", "new_writs_filed", "final_auctions_settled", "month_end_total_pending_dockets"],
        court_docket_rows,
    )
    _write_csv(
        os.path.join(out_dir, "court_statutory_fee_ledger_2022_2026.tsv"),
        ["fee_invoice_id", "court_district_code", "invoice_date", "fee_type", "case_count", "unit_fee_eur", "invoice_total_eur"],
        fee_ledger_rows,
        delimiter="\t",
    )

    # ------------------------------------------------------------------
    # 5. REGIONAL CREDIT POOL MASTER WORKBOOK (3 visible tabs, strictly alphabetical)
    # ------------------------------------------------------------------
    wb = openpyxl.Workbook()
    ws1 = wb.active
    ws1.title = "Credit_Pool_Register"
    hdr_fill = PatternFill("solid", fgColor="1E3A5F")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10)
    thin = Side(style="thin", color="CBD5E1")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    h1 = [
        "pool_code", "pool_name", "region", "court_district_code",
        "register_status", "effective_year", "active_accounts_oct2026",
        "active_ead_eur_m", "monthly_discount_rate",
    ]
    ws1.append(h1)
    for p in core.POOLS:
        pm = core.POOL_META[p]
        am = active_meta_for_excel[p]
        ws1.append([
            p, pm["name"], pm["region"], pm["court"],
            "ACTIVE", 2027, am["n_active"], am["ead_eur_m"], core.MONTHLY_R,
        ])
    # 4 superseded DRAFT_2026 rows (explicitly excluded by SKO-2027-03 Sec 1.1)
    for p in ["JOEN-KARJ", "KUOP-SAVO", "PORI-SATA", "TAMP-PIRK"]:
        pm = core.POOL_META[p]
        am = active_meta_for_excel[p]
        ws1.append([
            p, pm["name"], pm["region"], pm["court"],
            "DRAFT_2026", 2026, am["n_active"] - 22, round(am["ead_eur_m"] * 0.94, 4), 0.004,
        ])

    ws2 = wb.create_sheet("Pool_Court_Crosswalk")
    ws2.append(["legacy_pool_code", "canonical_pool_code", "legacy_court_code", "canonical_court_code", "cutover_date"])
    for p in core.POOLS:
        pm = core.POOL_META[p]
        ws2.append([pm["legacy"], p, pm["legacy_court"], pm["court"], "2024-01-01"])

    ws3 = wb.create_sheet("District_Court_Census_2021")
    ws3.append([
        "court_district_code", "court_name", "census_date",
        "stage_a_pending_cases", "stage_b_pending_cases", "total_pending_cases",
        "writ_intake_fee_eur", "auction_order_fee_eur",
    ])
    for p in core.POOLS:
        pm = core.POOL_META[p]
        c = world["courts"][p]
        ws3.append([
            pm["court"], pm["court_name"], "2021-12-31",
            int(c["qa_init"]), int(c["qb_init"]), int(c["qa_init"] + c["qb_init"]),
            270, 540,
        ])

    for ws in wb.worksheets:
        for ci in range(1, ws.max_column + 1):
            cell = ws.cell(1, ci)
            cell.fill = hdr_fill
            cell.font = hdr_font
            cell.alignment = Alignment(horizontal="center")
        for r in range(2, ws.max_row + 1):
            for ci in range(1, ws.max_column + 1):
                c_obj = ws.cell(r, ci)
                c_obj.font = body_font
                c_obj.border = bdr
        for col in ws.columns:
            w = max(len(str(x.value or "")) for x in col) + 3
            ws.column_dimensions[col[0].column_letter].width = min(max(w, 12), 34)

    xlsx_path = os.path.join(out_dir, "regional_credit_pool_master.xlsx")
    wb.save(xlsx_path)
    postprocess.normalize_ooxml(
        xlsx_path, "Sanna Virtanen", "Laura Heikkinen",
        "2026-10-20T09:15:00Z", "2026-10-28T14:40:00Z",
        title="Savo-Karjala Osuusluotto Regional Credit Pool Master",
        excel=True, company="Savo-Karjala Osuusluotto",
    )

    # ------------------------------------------------------------------
    # 6. THREE REALISTIC NON-CREDIT COOPERATIVE DISTRACTORS (Finnish bizdays only)
    # ------------------------------------------------------------------
    atm_rows = []
    branches = ["Kuopio Kauppakatu", "Joensuu Torikatu", "Tampere Hameenkatu", "Jyvaskyla Kauppakatu", "Pori Yrjonkatu", "Vaasa Hovioikeudenpuistikko", "Kouvola Manski"]
    for i in range(95):
        sd = _bizday(dt.date(2026, 1, 8) + dt.timedelta(days=int(rng.integers(0, 290))))
        amt = int(rng.choice([25000, 35000, 45000, 60000, 80000]))
        fee = round(145.0 + 0.0018 * amt + float(rng.normal(0, 12.0)), 2)
        atm_rows.append([f"ATM-2026-{i+1:04d}", branches[i % len(branches)], sd.strftime("%Y-%m-%d"), amt, f"{fee:.2f}", "COMPLETED"])
    _write_csv(
        os.path.join(out_dir, "branch_atm_cash_servicing_2026.csv"),
        ["service_id", "branch_name", "service_date", "cash_replenished_eur", "courier_fee_eur", "status"],
        atm_rows,
    )

    mtg_rows = []
    for i in range(10):
        md = _bizday(dt.date(2026, 2, 10) + dt.timedelta(days=i * 25))
        att = int(rng.integers(38, 126))
        cost = round(680.0 + 14.5 * att + float(rng.normal(0, 65.0)), 2)
        mtg_rows.append([f"MTG-2026-{i+1:02d}", branches[i % len(branches)].split()[0], f"Regional Member Assembly Q{(md.month-1)//3+1}", md.strftime("%Y-%m-%d"), att, f"{cost:.2f}"])
    _write_csv(
        os.path.join(out_dir, "member_shareholder_meetings_2026.csv"),
        ["meeting_id", "branch_chapter", "event_name", "meeting_date", "members_present", "venue_cost_eur"],
        mtg_rows,
    )

    it_payload = {
        "reporting_entity": "Savo-Karjala Osuusluotto HQ IT Administration",
        "fiscal_year": 2026,
        "as_of_date": "2026-10-28",
        "software_subscriptions": [
            {"license_id": "IT-2026-01", "vendor": "NordicOffice Suite Oy", "category": "Workplace Productivity", "seats": 340, "annual_fee_eur": 48960.0, "renewal_date": "2027-03-31"},
            {"license_id": "IT-2026-02", "vendor": "SuomiSign Trust AB", "category": "Digital Signatures", "seats": 210, "annual_fee_eur": 19320.0, "renewal_date": "2027-06-30"},
            {"license_id": "IT-2026-03", "vendor": "PohjolaNet Security Oy", "category": "Endpoint Firewall", "seats": 365, "annual_fee_eur": 31025.0, "renewal_date": "2027-01-31"},
            {"license_id": "IT-2026-04", "vendor": "KeskusPrint Managed Services", "category": "Branch Multifunction Fleet", "seats": 48, "annual_fee_eur": 15840.0, "renewal_date": "2027-04-30"},
        ],
    }
    with open(os.path.join(out_dir, "headquarters_it_licenses_2026.json"), "w", encoding="utf-8") as f:
        json.dump(it_payload, f, indent=2)

    print(
        f"Generated ag_task12 v2 pack: ledger={len(ledger_rows)}, deeds={len(deed_rows)}, "
        f"bundles={len(bundle_rows)}, manifest={len(manifest_rows)}, garn_batches={len(garn_batch_rows)}, "
        f"dockets={len(docket_rows)}, court_mo={len(court_docket_rows)}, fees={len(fee_ledger_rows)} + XLSX + 3 distractors."
    )


if __name__ == "__main__":
    generate_pack(os.path.join(os.path.dirname(HERE), "target"))
