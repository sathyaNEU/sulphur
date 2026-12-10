#!/usr/bin/env python3
"""Generate the 11 tabular/spreadsheet data files for ag_task12 v5 (Valois Credit Recouvrement SAS).

Every core record is emitted verbatim from `core.py`'s frozen SEED=5127 simulation arrays so
the blind analysis on `target/` reproduces `core.py` with zero structural drift.
Neutral Layer-1 mess (~1% duplicate extract replays, legacy VCR-R1..R6 codes on 2021-2022 rows,
incidental whitespace/case drift, mixed EUR/comma string formatting, 2 superseded DRAFT_2026 rows,
and 3 unlabelled corporate distractors) is drawn from an independent seed stream.
"""
import calendar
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

ORG = "Valois Credit Recouvrement SAS"
BASE_DATE = dt.date(2021, 1, 1)
AS_OF = dt.date(2026, 12, 31)
DAYS_PER_MONTH = (AS_OF - BASE_DATE).days / 72.0  # exactly 2190 / 72 = 30.4166666667

LEGACY_BY_REGION = {
    "BORD-NAQ": "VCR-R1",
    "LILL-HDF": "VCR-R2",
    "LYON-ARA": "VCR-R3",
    "NANT-PDL": "VCR-R4",
    "STRA-GES": "VCR-R5",
    "TOUL-OCC": "VCR-R6",
}

REGION_META = {
    "BORD-NAQ": ("Bordeaux / Nouvelle-Aquitaine", "Tribunal de Commerce de Bordeaux", dt.date(2025, 9, 1)),
    "LILL-HDF": ("Lille / Hauts-de-France", "Tribunal de Commerce de Lille Metropole", dt.date(2025, 9, 1)),
    "LYON-ARA": ("Lyon / Auvergne-Rhone-Alpes", "Tribunal de Commerce de Lyon", dt.date(2025, 9, 1)),
    "NANT-PDL": ("Nantes / Pays de la Loire", "Tribunal de Commerce de Nantes", dt.date(2025, 9, 1)),
    "STRA-GES": ("Strasbourg / Grand Est", "Tribunal Judiciaire de Strasbourg (Chambre Commerciale)", dt.date(2025, 10, 1)),
    "TOUL-OCC": ("Toulouse / Occitanie", "Tribunal de Commerce de Toulouse", dt.date(2025, 8, 1)),
}

SECTORS = ["MANUFACTURING", "WHOLESALE", "CONSTRUCTION", "SERVICES"]
TIERS = ["TIER_A", "TIER_B", "TIER_C"]
CASE_TYPES = ["ORDER_TO_PAY", "ASSET_SEIZURE", "CONTESTED_COURT"]
FINAL_STATUS = {0: "OPEN", 1: "CURED", 2: "WRITTEN_OFF"}


def _add_months(d, months):
    y = d.year + (d.month - 1 + months) // 12
    m = (d.month - 1 + months) % 12 + 1
    day = min(d.day, calendar.monthrange(y, m)[1])
    return dt.date(y, m, day)


def _sub_months(d, months):
    return _add_months(d, -months)


def _month_to_date(m_val):
    days = int(round(float(m_val) * DAYS_PER_MONTH))
    d = BASE_DATE + dt.timedelta(days=max(0, days))
    return min(d, AS_OF)


def _nonconst_ids(rng, prefix, n, start=104200):
    steps = rng.integers(3, 19, size=n)
    nums = start + np.cumsum(steps)
    perm = rng.permutation(n)
    return [f"{prefix}-{int(nums[p])}" for p in perm]


def _fmt_region(rng, rname, rec_date):
    if rec_date.year <= 2022:
        code = LEGACY_BY_REGION[rname]
        u = rng.uniform()
        if u < 0.004:
            return f" {code.lower()} "
        if u < 0.009:
            return f"{code} "
        return code
    if rng.uniform() < 0.004:
        return f" {rname}"
    return rname


def _fmt_money(rng, val, nd=2):
    u = rng.uniform()
    if u < 0.012:
        return f"EUR {val:,.{nd}f}"
    if u < 0.022 and abs(val) >= 1000.0:
        return f"{val:,.{nd}f}"
    return f"{val:.{nd}f}"


def _style_header(ws, row_idx, ncols):
    fill = PatternFill("solid", fgColor="1B365D")
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    thin = Side(style="thin", color="D0D7DE")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
    ws.row_dimensions[row_idx].height = 24


def _autofit(ws, min_w=11, max_w=42):
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        best = min_w
        for cell in col:
            if cell.value is not None:
                best = max(best, len(str(cell.value)) + 3)
        ws.column_dimensions[col_letter].width = min(max_w, best)


def _write_csv(path, fieldnames, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def _write_mandate_schedule_xlsx(out_dir):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Mandate_Schedule_2027"
    ws.views.sheetView[0].showGridLines = True

    ws["A1"] = "VALOIS CREDIT RECOUVREMENT SAS - 2027 REGIONAL SME MANDATE CONVERSION SCHEDULE"
    ws["A1"].font = Font(name="Calibri", size=12, bold=True, color="1B365D")
    ws["A2"] = "Prepared by Syndicate Mandate Control (Benjamin Chevalier) | As-of: 2026-12-31 | Currency: EUR"
    ws["A2"].font = Font(name="Calibri", size=9.5, italic=True, color="4B5563")

    headers = [
        "mandate_id",
        "region_code",
        "jurisdiction_name",
        "schedule_status",
        "submission_date",
        "workout_flow_volume_eur_m",
        "active_plan_volume_eur_m",
        "external_dca_plan_yield_pct",
        "judicial_enforcement_volume_eur_m",
    ]
    ws.append([])
    ws.append(headers)
    _style_header(ws, 4, len(headers))

    rows = [
        ("MND-2027-01", "BORD-NAQ", REGION_META["BORD-NAQ"][0], "BINDING_2027", "2026-12-08", 41.6, 44.2, 74.20, 38.4),
        ("MND-2027-02", "LILL-HDF", REGION_META["LILL-HDF"][0], "BINDING_2027", "2026-12-08", 43.8, 39.6, 74.80, 40.2),
        ("MND-2027-03", "LYON-ARA", REGION_META["LYON-ARA"][0], "BINDING_2027", "2026-12-09", 44.5, 41.8, 74.60, 39.1),
        ("MND-2027-04", "NANT-PDL", REGION_META["NANT-PDL"][0], "BINDING_2027", "2026-12-09", 42.4, 41.2, 63.50, 47.8),
        ("MND-2027-05", "STRA-GES", REGION_META["STRA-GES"][0], "BINDING_2027", "2026-12-10", 39.4, 45.8, 66.20, 41.5),
        ("MND-2027-06", "TOUL-OCC", REGION_META["TOUL-OCC"][0], "BINDING_2027", "2026-12-10", 40.2, 39.2, 73.50, 48.2),
        ("MND-2026-D1", "LILL-HDF", REGION_META["LILL-HDF"][0], "DRAFT_2026", "2026-10-14", 46.5, 42.0, 71.10, 37.8),
        ("MND-2026-D2", "BORD-NAQ", REGION_META["BORD-NAQ"][0], "DRAFT_2026", "2026-10-19", 37.2, 40.5, 76.40, 42.6),
    ]
    thin = Side(style="thin", color="D0D7DE")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    draft_fill = PatternFill("solid", fgColor="F3F4F6")

    for r_i, row in enumerate(rows, start=5):
        for c_i, val in enumerate(row, start=1):
            cell = ws.cell(row=r_i, column=c_i, value=val)
            cell.font = Font(name="Calibri", size=10, color="6B7280" if row[3] == "DRAFT_2026" else "111827")
            cell.border = border
            if row[3] == "DRAFT_2026":
                cell.fill = draft_fill
            if c_i in (6, 7, 9):
                cell.number_format = "#,##0.0"
                cell.alignment = Alignment(horizontal="right")
            elif c_i == 8:
                cell.number_format = "0.00"
                cell.alignment = Alignment(horizontal="right")
            elif c_i in (1, 2, 4, 5):
                cell.alignment = Alignment(horizontal="center")

    ws.freeze_panes = "A5"
    _autofit(ws)

    ws2 = wb.create_sheet("Regional_Crosswalk")
    ws2["A1"] = "LEGACY CORE-SERVICING REGIONAL CODE CROSSWALK (PRE-2023 MIGRATION)"
    ws2["A1"].font = Font(name="Calibri", size=11, bold=True, color="1B365D")
    cw_headers = ["legacy_region_code", "canonical_region_code", "jurisdiction_name", "commercial_tribunal", "migration_effective_date"]
    ws2.append([])
    ws2.append(cw_headers)
    _style_header(ws2, 3, len(cw_headers))
    for r_i, rname in enumerate(core.REGIONS, start=4):
        row = [LEGACY_BY_REGION[rname], rname, REGION_META[rname][0], REGION_META[rname][1], "2023-01-01"]
        for c_i, val in enumerate(row, start=1):
            cell = ws2.cell(row=r_i, column=c_i, value=val)
            cell.font = Font(name="Calibri", size=10, color="111827")
            cell.border = border
            if c_i in (1, 2, 5):
                cell.alignment = Alignment(horizontal="center")
    ws2.freeze_panes = "A4"
    _autofit(ws2, max_w=54)

    out_path = os.path.join(out_dir, "mandate_conversion_schedule_2027.xlsx")
    wb.save(out_path)
    postprocess.normalize_ooxml(
        out_path,
        creator="Benjamin Chevalier",
        last_by="Louis Guilbert",
        created="2026-12-08T10:15:00Z",
        modified="2026-12-10T16:48:00Z",
        excel=True,
        company=ORG,
    )


def _write_archive1(out_dir, s1, rng_pack):
    n = len(s1["region"])
    acct_ids = _nonconst_ids(rng_pack, "WKT", n, start=201400)

    workout_rows = []
    docket_rows = []
    rej_candidates = []

    for i in range(n):
        rname = core.REGIONS[int(s1["region"][i])]
        mo = float(s1["max_obs"][i])
        st = int(s1["status"][i])
        rf = int(s1["restruct_flag"][i])
        ex_m = float(s1["exit_m"][i])
        enr_m = float(s1["enroll_m"][i]) if rf == 1 else float("nan")
        rec_pct = float(s1["recov_pct"][i])
        prin_k = round(float(s1["principal_k"][i]), 2)

        # Keep def_date 100% consistent with 24m maturity boundary (2024-12-31)
        def_date = _month_to_date(s1["def_m"][i])
        if mo >= core.S1_HORIZON - 1e-6:
            if def_date > dt.date(2024, 12, 31):
                def_date = dt.date(2024, 12, 31)
        else:
            if def_date <= dt.date(2024, 12, 31):
                def_date = dt.date(2025, 1, 2)

        close_date = None
        if st in (1, 2):
            ex_days = max(2, int(round(ex_m * DAYS_PER_MONTH)))
            close_date = min(AS_OF, def_date + dt.timedelta(days=ex_days))
            if close_date <= def_date:
                close_date = min(AS_OF, def_date + dt.timedelta(days=2))
            if rf == 1 and close_date <= def_date + dt.timedelta(days=1):
                if def_date > BASE_DATE + dt.timedelta(days=2):
                    def_date = def_date - dt.timedelta(days=2)
                else:
                    close_date = def_date + dt.timedelta(days=2)

        comm_date = None
        if rf == 1:
            enr_days = max(1, int(round(enr_m * DAYS_PER_MONTH)))
            max_comm = (close_date - dt.timedelta(days=1)) if close_date is not None else AS_OF
            comm_date = def_date + dt.timedelta(days=enr_days)
            if comm_date > max_comm:
                comm_date = max_comm
            if comm_date <= def_date:
                comm_date = min(max_comm, def_date + dt.timedelta(days=1))

        if math.isfinite(rec_pct):
            gross_rec_k = round(prin_k * rec_pct / 100.0, 3)
            rec_str = _fmt_money(rng_pack, gross_rec_k, 3)
        else:
            rec_str = ""

        row = {
            "workout_account_id": acct_ids[i],
            "region_code": _fmt_region(rng_pack, rname, def_date),
            "default_date": def_date.isoformat(),
            "close_date": close_date.isoformat() if close_date is not None else "",
            "final_status": FINAL_STATUS[st],
            "principal_eur_k": _fmt_money(rng_pack, prin_k, 2),
            "gross_recovery_eur_k": rec_str,
            "bureau_score": f"{float(s1['bureau_score'][i]):.1f}",
            "collateral_ratio": f"{float(s1['coll_ratio'][i]):.4f}",
            "sector": SECTORS[int(s1["sector"][i])],
            "workout_track": "CONSENSUAL_RESTRUCTURING" if rf == 1 else "STANDARD_RECOVERY",
        }
        workout_rows.append(row)

        if rf == 1:
            lead = int(rng_pack.integers(4, 19))
            app_date = max(def_date, comm_date - dt.timedelta(days=lead))
            tenor = int(rng_pack.choice([24, 36, 48, 60], p=[0.28, 0.36, 0.22, 0.14]))
            docket_rows.append({
                "docket_id": "",
                "workout_account_id": acct_ids[i],
                "region_code": _fmt_region(rng_pack, rname, app_date),
                "application_date": app_date.isoformat(),
                "committee_date": comm_date.isoformat(),
                "decision_status": "APPROVED",
                "plan_tenor_months": str(tenor),
            })
        else:
            # Eligible for realistic REJECTED or WITHDRAWN committee docket
            cap_end = (close_date - dt.timedelta(days=5)) if close_date is not None else AS_OF
            span_days = (cap_end - def_date).days
            if span_days >= 28:
                rej_candidates.append((i, acct_ids[i], rname, def_date, cap_end, span_days))

    # Sample realistic REJECTED (~2,650) and WITHDRAWN (~1,850) committee dockets on STANDARD_RECOVERY accounts
    n_nonapp = min(len(rej_candidates), 4500)
    pick_idx = rng_pack.choice(len(rej_candidates), size=n_nonapp, replace=False)
    for k_i, ci in enumerate(pick_idx):
        _, aid, rname, def_date, cap_end, span_days = rej_candidates[int(ci)]
        max_wait = min(span_days - 2, 240)
        wait_days = int(rng_pack.integers(14, max(15, max_wait)))
        c_dt = min(cap_end, def_date + dt.timedelta(days=wait_days))
        lead = int(rng_pack.integers(5, 22))
        a_dt = max(def_date, c_dt - dt.timedelta(days=lead))
        d_stat = "REJECTED" if k_i < 2650 else "WITHDRAWN"
        docket_rows.append({
            "docket_id": "",
            "workout_account_id": aid,
            "region_code": _fmt_region(rng_pack, rname, a_dt),
            "application_date": a_dt.isoformat(),
            "committee_date": c_dt.isoformat(),
            "decision_status": d_stat,
            "plan_tenor_months": "",
        })

    # Assign non-constant docket IDs
    d_ids = _nonconst_ids(rng_pack, "DCK", len(docket_rows), start=410800)
    for row, did in zip(docket_rows, d_ids):
        row["docket_id"] = did

    # Inject exact full-row duplicate extract replays (~1.15% workouts, ~1.05% dockets)
    dup_w_idx = rng_pack.choice(len(workout_rows), size=312, replace=False)
    for idx in dup_w_idx:
        workout_rows.append(dict(workout_rows[int(idx)]))

    dup_d_idx = rng_pack.choice(len(docket_rows), size=194, replace=False)
    for idx in dup_d_idx:
        docket_rows.append(dict(docket_rows[int(idx)]))

    workout_rows.sort(key=lambda r: (r["default_date"], r["workout_account_id"]))
    docket_rows.sort(key=lambda r: (r["committee_date"], r["docket_id"]))

    _write_csv(
        os.path.join(out_dir, "sme_workout_outcomes_2021_2026.csv"),
        [
            "workout_account_id", "region_code", "default_date", "close_date", "final_status",
            "principal_eur_k", "gross_recovery_eur_k", "bureau_score", "collateral_ratio",
            "sector", "workout_track",
        ],
        workout_rows,
    )
    _write_csv(
        os.path.join(out_dir, "restructuring_committee_dockets_2021_2026.csv"),
        [
            "docket_id", "workout_account_id", "region_code", "application_date",
            "committee_date", "decision_status", "plan_tenor_months",
        ],
        docket_rows,
    )


def _write_archive2(out_dir, s2, rng_pack):
    n = len(s2["region"])
    plan_ids = _nonconst_ids(rng_pack, "ARR", n, start=512000)
    sectors_arr = rng_pack.choice(SECTORS, size=n, p=[0.27, 0.25, 0.23, 0.25])

    orig_dates = []
    orig_rows = []

    for i in range(n):
        rname = core.REGIONS[int(s2["region"][i])]
        tn = int(s2["tenor"][i])
        unm = int(s2["unmatured"][i])
        od = _month_to_date(s2["orig_m"][i])
        if od > dt.date(2026, 12, 1):
            od = dt.date(2026, 12, 1)

        # Guarantee 100% calendar-month maturity parity with core.py unmatured flag (eliminates boundary fork!)
        mat_d = _add_months(od, tn)
        if unm == 1 and mat_d <= AS_OF:
            od = _sub_months(AS_OF, tn) + dt.timedelta(days=3)
        elif unm == 0 and mat_d > AS_OF:
            od = _sub_months(AS_OF, tn) - dt.timedelta(days=3)
        orig_dates.append(od)

        sched_eur = round(float(s2["sched_mo"][i]) * 1000.0, 2)
        init_bal = round(sched_eur * tn * float(rng_pack.uniform(0.955, 1.045)), 2)

        orig_rows.append({
            "arrangement_plan_id": plan_ids[i],
            "region_code": _fmt_region(rng_pack, rname, od),
            "origination_date": od.isoformat(),
            "plan_tenor_months": str(tn),
            "initial_balance_eur": _fmt_money(rng_pack, init_bal, 2),
            "monthly_installment_eur": _fmt_money(rng_pack, sched_eur, 2),
            "borrower_tier": TIERS[int(s2["tier"][i])],
            "sector": str(sectors_arr[i]),
        })

    # Reconstruct active Dec-2026 survivor payment tape spanning 2024-01 through 2026-12:
    # For 2026-01..2026-12 reuse core.py's exact pay_ratio draws; for 2024-01..2025-12 draw from the
    # exact same stationary core.py paying-ratio equation so every active plan carries full 2024-2026 history.
    act_all = np.where(s2["active_dec26"] == 1)[0]
    pay_rows = []
    core_ptr = 0
    for ai in act_all:
        ri = int(s2["region"][ai])
        rname = core.REGIONS[ri]
        p = core.S2_PARAMS[rname]
        ti = int(s2["tier"][ai])
        a0 = float(s2["age_dec26"][ai])
        od = orig_dates[ai]
        sched_eur = round(float(s2["sched_mo"][ai]) * 1000.0, 2)

        n_core = min(12, max(1, int(math.floor(a0))))
        core_ratios = s2["pay_ratio"][core_ptr:core_ptr + n_core]
        core_ptr += n_core

        # Determine earliest eligible snapshot month >= 2024-01 and >= month after origination (or 2026-12 if Dec-2026)
        n_full = min(36, max(1, int(math.floor(a0))))
        for k_back in range(n_full):
            snap_idx = 71 - k_back  # 71 -> 2026-12, 36 -> 2024-01
            sy = 2021 + (snap_idx // 12)
            sm = (snap_idx % 12) + 1
            if sy < 2024:
                continue
            snap_month_end = dt.date(sy, sm, calendar.monthrange(sy, sm)[1])
            if snap_month_end <= od and k_back > 0:
                continue

            if k_back < n_core:
                obs_r = float(core_ratios[k_back])
            else:
                a_pt = max(0.5, a0 - k_back - 0.5)
                cal_mo = (11 - k_back) % 12
                mu_r = (
                    p["pay_base"]
                    + core.S2_PAY_AGE_SLOPE * a_pt
                    + core.S2_PAY_TIER_EFF[ti]
                    + core.S2_MONTH_SEAS[cal_mo]
                )
                obs_r = float(np.clip(mu_r + rng_pack.normal(0.0, 0.048), 0.35, 1.0))

            cash_eur = round(sched_eur * obs_r, 2)
            pay_rows.append({
                "payment_id": "",
                "arrangement_plan_id": plan_ids[ai],
                "region_code": rname,
                "plan_start_date": od.isoformat(),
                "snapshot_month": f"{sy:04d}-{sm:02d}",
                "scheduled_installment_eur": _fmt_money(rng_pack, sched_eur, 2),
                "cash_collected_eur": _fmt_money(rng_pack, cash_eur, 2),
                "borrower_tier": TIERS[ti],
                "sector": str(sectors_arr[ai]),
            })

    assert core_ptr == len(s2["pay_ratio"]), "core pay_ratio pointer mismatch"

    p_ids = _nonconst_ids(rng_pack, "PMT", len(pay_rows), start=700500)
    for row, pid in zip(pay_rows, p_ids):
        row["payment_id"] = pid

    # Layer-1 exact duplicate extract replays
    dup_o_idx = rng_pack.choice(len(orig_rows), size=128, replace=False)
    for idx in dup_o_idx:
        orig_rows.append(dict(orig_rows[int(idx)]))

    dup_p_idx = rng_pack.choice(len(pay_rows), size=465, replace=False)
    for idx in dup_p_idx:
        pay_rows.append(dict(pay_rows[int(idx)]))

    orig_rows.sort(key=lambda r: (r["origination_date"], r["arrangement_plan_id"]))
    pay_rows.sort(key=lambda r: (r["snapshot_month"], r["payment_id"]))

    _write_csv(
        os.path.join(out_dir, "arrangement_origination_register_2021_2026.csv"),
        [
            "arrangement_plan_id", "region_code", "origination_date", "plan_tenor_months",
            "initial_balance_eur", "monthly_installment_eur", "borrower_tier", "sector",
        ],
        orig_rows,
    )
    _write_csv(
        os.path.join(out_dir, "active_arrangement_payments_2024_2026.csv"),
        [
            "payment_id", "arrangement_plan_id", "region_code", "plan_start_date",
            "snapshot_month", "scheduled_installment_eur", "cash_collected_eur",
            "borrower_tier", "sector",
        ],
        pay_rows,
    )


def _write_archive3(out_dir, s3, rng_pack):
    n = len(s3["region"])
    case_ids = _nonconst_ids(rng_pack, "LIT", n, start=603100)
    enf_rows = []

    for i in range(n):
        ri = int(s3["region"][i])
        rname = core.REGIONS[ri]
        ref_dt = REGION_META[rname][2]
        fm = float(s3["file_m"][i])
        post_ref = bool(s3["post_ref"][i])
        is_cl = bool(s3["is_closed"][i])

        f_dt = _month_to_date(fm)
        # Keep exact reform-date and 2026-01-01 boundary alignment with core.py
        if post_ref and f_dt < ref_dt:
            f_dt = ref_dt
        elif (not post_ref) and f_dt >= ref_dt:
            f_dt = ref_dt - dt.timedelta(days=1)

        if fm >= 60.0 and f_dt < dt.date(2026, 1, 1):
            f_dt = dt.date(2026, 1, 2)
        elif fm < 60.0 and f_dt >= dt.date(2026, 1, 1):
            f_dt = dt.date(2025, 12, 30)

        c_dt = None
        if is_cl:
            c_dt = _month_to_date(float(s3["close_m"][i]))
            if c_dt <= f_dt:
                c_dt = min(AS_OF, f_dt + dt.timedelta(days=5))
            cy_core = int(s3["close_year"][i])
            if cy_core == 2026 and c_dt < dt.date(2026, 1, 1):
                c_dt = max(dt.date(2026, 1, 2), f_dt + dt.timedelta(days=3))
            elif cy_core == 2025 and c_dt >= dt.date(2026, 1, 1):
                c_dt = dt.date(2025, 12, 30)

        prin_k = round(float(s3["principal_k"][i]), 2)
        cost_eur = round(prin_k * 1000.0 * float(s3["billed_cost_pct"][i]) / 100.0, 2)

        enf_rows.append({
            "litigation_case_id": case_ids[i],
            "region_code": _fmt_region(rng_pack, rname, f_dt),
            "filing_date": f_dt.isoformat(),
            "close_date": c_dt.isoformat() if c_dt is not None else "",
            "case_status": "CLOSED" if is_cl else "IN_LITIGATION",
            "principal_eur_k": _fmt_money(rng_pack, prin_k, 2),
            "case_type": CASE_TYPES[int(s3["ctype"][i])],
            "collateral_status": "SECURED" if int(s3["coll"][i]) == 1 else "UNSECURED",
            "billed_legal_cost_eur": _fmt_money(rng_pack, cost_eur, 2),
        })

    dup_e_idx = rng_pack.choice(len(enf_rows), size=224, replace=False)
    for idx in dup_e_idx:
        enf_rows.append(dict(enf_rows[int(idx)]))
    enf_rows.sort(key=lambda r: (r["filing_date"], r["litigation_case_id"]))

    _write_csv(
        os.path.join(out_dir, "judicial_enforcement_costs_2021_2026.csv"),
        [
            "litigation_case_id", "region_code", "filing_date", "close_date", "case_status",
            "principal_eur_k", "case_type", "collateral_status", "billed_legal_cost_eur",
        ],
        enf_rows,
    )

    # Regional commercial tribunal administrative registry log (54 neutral entries; zero multipliers/direction words)
    routine_templates = [
        ("CLERK_RECESS", "Summer judicial vacation scheduling for commercial registry chambers"),
        ("EFILING_MAINTENANCE", "Scheduled weekend upgrade of Infogreffe electronic writ submission portal"),
        ("REGISTRY_HOURS", "Updated counter intake hours for physical bailiff enforcement filings"),
        ("BAILIFF_ASSIGNMENT", "Annual territorial roster rotation for regional commissaires de justice"),
        ("ARCHIVE_RETENTION", "Updated electronic dossier retention format for commercial tribunal writs"),
        ("CHAMBER_CALENDAR", "Published semi-annual hearing calendar for commercial insolvency chambers"),
        ("PORTAL_SECURITY", "Two-factor certificate renewal notice for accredited syndicate filing agents"),
        ("STAMP_PROCEDURE", "Procedural circular on electronic registry receipt numbering for new writs"),
    ]
    reg_log = []
    # Routine notices across 2021-2026 (8 per region = 48 + 6 late-2025 tariff circulars = 54)
    routine_dates = [
        dt.date(2021, 7, 12), dt.date(2022, 3, 18), dt.date(2022, 11, 7),
        dt.date(2023, 5, 15), dt.date(2024, 2, 19), dt.date(2024, 9, 9),
        dt.date(2025, 4, 14), dt.date(2026, 6, 8),
    ]
    for ri, rname in enumerate(core.REGIONS):
        trib = REGION_META[rname][1]
        for j, base_d in enumerate(routine_dates):
            eff_d = base_d + dt.timedelta(days=int(rng_pack.integers(0, 14)))
            cat, note = routine_templates[(ri + j) % len(routine_templates)]
            reg_log.append({
                "notice_id": "",
                "region_code": _fmt_region(rng_pack, rname, eff_d),
                "tribunal_name": trib,
                "effective_date": eff_d.isoformat(),
                "notice_category": cat,
                "circular_reference": f"TC-{rname[:4]}-{eff_d.year}-{104 + 7 * j + ri}",
                "summary_note": note,
            })
        # Exact late-2025 regional filing-date tariff circular (neutral administrative wording only)
        ref_dt = REGION_META[rname][2]
        reg_log.append({
            "notice_id": "",
            "region_code": rname,
            "tribunal_name": trib,
            "effective_date": ref_dt.isoformat(),
            "notice_category": "TARIFF_SCHEDULE_UPDATE",
            "circular_reference": f"TC-{rname[:4]}-2025-TARIFF-{ri + 1:02d}",
            "summary_note": (
                "Revised regional commercial tribunal clerk fee and court-appointed appraisal tariff "
                "schedule governing new judicial enforcement filings submitted on or after effective date"
            ),
        })

    reg_log.sort(key=lambda r: (r["effective_date"], r["tribunal_name"]))
    n_ids = _nonconst_ids(rng_pack, "REG", len(reg_log), start=11200)
    for row, nid in zip(reg_log, n_ids):
        row["notice_id"] = nid

    _write_csv(
        os.path.join(out_dir, "regional_court_registry_log_2021_2026.csv"),
        [
            "notice_id", "region_code", "tribunal_name", "effective_date",
            "notice_category", "circular_reference", "summary_note",
        ],
        reg_log,
    )

    # Target 2027 enforcement roster (3,600 projected cases from core.py)
    nt = len(s3["t_reg"])
    t_ids = _nonconst_ids(rng_pack, "TGT", nt, start=820100)
    t_secs = rng_pack.choice(SECTORS, size=nt, p=[0.26, 0.25, 0.24, 0.25])
    t_perm = rng_pack.permutation(nt)
    tgt_rows = []
    for pos in t_perm:
        i = int(pos)
        rname = core.REGIONS[int(s3["t_reg"][i])]
        tgt_rows.append({
            "target_case_id": t_ids[i],
            "region_code": rname,
            "principal_eur_k": f"{float(s3['t_prin'][i]):.2f}",
            "case_type": CASE_TYPES[int(s3["t_ctype"][i])],
            "collateral_status": "SECURED" if int(s3["t_coll"][i]) == 1 else "UNSECURED",
            "sector": str(t_secs[i]),
        })

    _write_csv(
        os.path.join(out_dir, "target_2027_enforcement_roster.csv"),
        ["target_case_id", "region_code", "principal_eur_k", "case_type", "collateral_status", "sector"],
        tgt_rows,
    )


def _write_distractors(out_dir, rng_pack):
    # 1. National France SME insolvency macro series (2019-01 to 2026-12)
    macro_rows = []
    insolv = 4150.0
    euribor = -0.32
    for y in range(2019, 2027):
        for m in range(1, 13):
            if y == 2020:
                target_ins = 2850.0
            elif y == 2021:
                target_ins = 2950.0
            elif y == 2022:
                target_ins = 3720.0
            elif y == 2023:
                target_ins = 4680.0
            elif y == 2024:
                target_ins = 5390.0
            elif y == 2025:
                target_ins = 5520.0
            else:
                target_ins = 5410.0
            seas = 1.0 + 0.08 * math.sin(2.0 * math.pi * (m - 3) / 12.0) - (0.14 if m == 8 else 0.0)
            insolv = 0.65 * insolv + 0.35 * (target_ins * seas) + float(rng_pack.normal(0.0, 95.0))
            if y <= 2021:
                eur_t = -0.45
            elif y == 2022:
                eur_t = -0.30 + 2.35 * (m / 12.0)
            elif y == 2023:
                eur_t = 2.40 + 1.55 * (m / 12.0)
            elif y == 2024:
                eur_t = 3.92 - 0.95 * (m / 12.0)
            elif y == 2025:
                eur_t = 2.85 - 0.60 * (m / 12.0)
            else:
                eur_t = 2.25 + 0.05 * math.sin(m / 2.0)
            euribor = 0.4 * euribor + 0.6 * eur_t + float(rng_pack.normal(0.0, 0.04))
            spread = 2.15 + 0.18 * (insolv - 4200.0) / 1000.0 + float(rng_pack.normal(0.0, 0.07))
            macro_rows.append({
                "observation_month": f"{y:04d}-{m:02d}",
                "france_sme_insolvency_filings": str(int(round(max(1800.0, insolv)))),
                "euribor_3m_pct": f"{euribor:.2f}",
                "bdf_sme_credit_spread_pct": f"{max(1.20, spread):.2f}",
                "manufacturing_pmi": f"{np.clip(49.2 + rng_pack.normal(0.0, 2.3), 41.5, 57.8):.1f}",
            })
    _write_csv(
        os.path.join(out_dir, "france_banque_sme_insolvency_index_2019_2026.csv"),
        ["observation_month", "france_sme_insolvency_filings", "euribor_3m_pct", "bdf_sme_credit_spread_pct", "manufacturing_pmi"],
        macro_rows,
    )

    # 2. External DCA call-center SLA telemetry (2024-01 to 2026-12 across 6 regions)
    sla_rows = []
    reg_base_rpc = {"BORD-NAQ": 26.4, "LILL-HDF": 27.1, "LYON-ARA": 25.8, "NANT-PDL": 26.9, "STRA-GES": 26.1, "TOUL-OCC": 25.5}
    for y in range(2024, 2027):
        for m in range(1, 13):
            for rname in core.REGIONS:
                attempts = int(round(rng_pack.normal(14800, 1150)))
                rpc = float(np.clip(reg_base_rpc[rname] + rng_pack.normal(0.0, 1.4) - (2.1 if m == 8 else 0.0), 18.0, 34.0))
                aht = float(np.clip(284.0 + rng_pack.normal(0.0, 18.5), 210.0, 360.0))
                aband = float(np.clip(4.15 + rng_pack.normal(0.0, 0.65), 1.8, 7.5))
                sla_rows.append({
                    "reporting_month": f"{y:04d}-{m:02d}",
                    "region_code": rname,
                    "outbound_dial_attempts": str(max(9500, attempts)),
                    "right_party_contact_pct": f"{rpc:.2f}",
                    "avg_handle_seconds": f"{aht:.1f}",
                    "call_abandonment_pct": f"{aband:.2f}",
                })
    _write_csv(
        os.path.join(out_dir, "external_dca_call_center_sla_2024_2026.csv"),
        [
            "reporting_month", "region_code", "outbound_dial_attempts",
            "right_party_contact_pct", "avg_handle_seconds", "call_abandonment_pct",
        ],
        sla_rows,
    )

    # 3. Corporate HQ IT Licensing & Office Lease Budget 2027 (XLSX; zero ISO 2027 dates)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "HQ_Corporate_Budget_2027"
    ws["A1"] = "VALOIS CREDIT RECOUVREMENT SAS - PARIS HEADQUARTERS IT LICENSING & FACILITIES BUDGET (FY 2027)"
    ws["A1"].font = Font(name="Calibri", size=11.5, bold=True, color="1B365D")
    ws["A2"] = "Corporate Services & Facilities Office, 48 Rue de la Victoire, 75009 Paris | Budget Year: FY 2027"
    ws["A2"].font = Font(name="Calibri", size=9.5, italic=True, color="4B5563")

    hdrs = ["cost_center_code", "expense_category", "vendor_or_landlord", "budget_year", "annual_budget_eur_k", "allocation_basis"]
    ws.append([])
    ws.append(hdrs)
    _style_header(ws, 4, len(hdrs))
    hq_rows = [
        ("HQ-IT-101", "Core ERP & General Ledger Licenses", "Cegid Entreprise SA", 2027, 412.5, "Corporate HQ Fixed"),
        ("HQ-IT-104", "Cloud Storage & Disaster Recovery", "OVHcloud SAS", 2027, 298.0, "Corporate HQ Fixed"),
        ("HQ-IT-108", "Enterprise Cybersecurity & SOC Monitoring", "Orange Cyberdefense", 2027, 244.8, "Corporate HQ Fixed"),
        ("HQ-IT-112", "Office Productivity & Collaboration Suite", "Microsoft France SAS", 2027, 186.4, "Headcount Seat Pool"),
        ("HQ-FAC-201", "Paris Head Office Commercial Lease", "Gecina Fonciere SA", 2027, 1140.0, "Corporate HQ Fixed"),
        ("HQ-FAC-205", "Building Utilities, Cleaning & Security", "Samsic Facility Paris", 2027, 218.6, "Corporate HQ Fixed"),
        ("HQ-CORP-302", "Statutory Audit & Corporate Insurance", "Mazars / AXA Corporate", 2027, 365.0, "Corporate HQ Fixed"),
    ]
    thin = Side(style="thin", color="D0D7DE")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for r_i, row in enumerate(hq_rows, start=5):
        for c_i, val in enumerate(row, start=1):
            cell = ws.cell(row=r_i, column=c_i, value=val)
            cell.font = Font(name="Calibri", size=10, color="111827")
            cell.border = border
            if c_i == 5:
                cell.number_format = "#,##0.0"
                cell.alignment = Alignment(horizontal="right")
            elif c_i in (1, 4):
                cell.alignment = Alignment(horizontal="center")
    tot_r = 5 + len(hq_rows)
    ws.cell(row=tot_r, column=1, value="TOTAL").font = Font(name="Calibri", size=10, bold=True)
    ws.cell(row=tot_r, column=2, value="Paris HQ Corporate Overhead (FY 2027)").font = Font(name="Calibri", size=10, bold=True)
    c_tot = ws.cell(row=tot_r, column=5, value=f"=SUM(E5:E{tot_r - 1})")
    c_tot.font = Font(name="Calibri", size=10, bold=True)
    c_tot.number_format = "#,##0.0"
    for c_i in range(1, 7):
        ws.cell(row=tot_r, column=c_i).border = border
    ws.freeze_panes = "A5"
    _autofit(ws, max_w=46)

    out_path = os.path.join(out_dir, "paris_headquarters_it_licensing_budget_2027.xlsx")
    wb.save(out_path)
    postprocess.normalize_ooxml(
        out_path,
        creator="Sylvie Morin",
        last_by="Sylvie Morin",
        created="2026-12-14T11:20:00Z",
        modified="2026-12-16T15:08:00Z",
        excel=True,
        company=ORG,
    )


def generate_pack(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    rng_core = np.random.default_rng(core.SEED)
    s1 = core.simulate_step1(rng_core)
    s2 = core.simulate_step2(rng_core)
    s3 = core.simulate_step3(rng_core)

    rng_pack = np.random.default_rng(core.SEED + 701)
    _write_mandate_schedule_xlsx(out_dir)
    _write_archive1(out_dir, s1, rng_pack)
    _write_archive2(out_dir, s2, rng_pack)
    _write_archive3(out_dir, s3, rng_pack)
    _write_distractors(out_dir, rng_pack)


if __name__ == "__main__":
    generate_pack(os.path.join(TASK_DIR, "target"))
    print("PACK OK: 11 tabular/workbook files generated in target/.")
