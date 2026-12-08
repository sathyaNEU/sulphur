#!/usr/bin/env python3
"""Generate all 13 structured/spreadsheet raw operational banking files for ag_task12 v3.

Strict relational integrity & realism:
- Zero pre-computed stump features (no months_dormant, reactivated_flag, handoff_flag, cert_staleness_months, post_2025_regime).
- Distinct historical case/facility/claim ID spaces (zero pre-origination workflow timestamps, zero cross-scheme or post-refresh
  loan_id collisions against active Dec-2026 accounts in loan_guarantee_register_2026.csv).
- Business-day dates on reviews, claims, and handler workflow actions (skipping weekends and Belgian national holidays)
  while preserving exact Delta_t exposure intervals and regime boundaries.
- Realistic mid-batch interleaved duplicate replays (not sorted tail blocks).
- Uniform ISO YYYY-MM-DD dates; OOXML workbooks scrubbed via postprocess.py.
"""
import calendar
import csv
import datetime as dt
import os
import sys
from zoneinfo import ZoneInfo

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

CET = ZoneInfo("Europe/Brussels")
BASE_DATE = dt.date(2023, 12, 31)
DAYS_PER_MO = 30.4375

# Fixed Belgian public holidays (month, day)
BE_HOLIDAYS = {(1, 1), (5, 1), (7, 21), (8, 15), (11, 1), (11, 11), (12, 25)}

LEGACY_MAP = {b: core.BOOK_META[b]["legacy"] for b in core.BOOKS}
LEGACY_MAP["RUNOFF-KEM"] = "BSK-R8"

PROVINCE_MAP = {
    "LUIK-MAAS": "Liege & Meuse",
    "CHAR-SAMB": "Hainaut East",
    "GENT-LEIE": "East Flanders",
    "ANTW-NOORD": "Antwerp North",
    "LEUV-BRAB": "Flemish Brabant",
    "BRUG-KUST": "West Flanders",
    "NAMU-ARDE": "Namur & Luxembourg",
    "RUNOFF-KEM": "Antwerp Campine",
}

BOOK_NAMES = {b: core.BOOK_META[b]["name"] for b in core.BOOKS}
BOOK_NAMES["RUNOFF-KEM"] = "Kempen Legacy Runoff"

CC_CITY = {
    "CC-WALLONIA": ("Liege", "Nathalie Deckers"),
    "CC-FLANDERS-W": ("Ghent", "Magda Verbist"),
    "CC-BRABANT": ("Leuven", "Thomas Devos"),
    "CC-ANTWERP": ("Antwerp", "Wouter Maertens"),
}


def _is_biz_day(d):
    return d.weekday() < 5 and (d.month, d.day) not in BE_HOLIDAYS


def _ym_from_idx(m_idx):
    y = 2024 + (m_idx // 12)
    mo = (m_idx % 12) + 1
    return int(y), int(mo)


def _month_end_str(m_idx):
    y, mo = _ym_from_idx(m_idx)
    last_d = calendar.monthrange(y, mo)[1]
    return f"{y:04d}-{mo:02d}-{last_d:02d}"


def _biz_days_in_month(m_idx, lo_day=1, hi_day=31):
    y, mo = _ym_from_idx(m_idx)
    last_d = calendar.monthrange(y, mo)[1]
    hi = min(hi_day, last_d)
    days = [d for d in range(max(1, lo_day), hi + 1) if _is_biz_day(dt.date(y, mo, d))]
    if not days:
        days = [min(lo_day, last_d)]
    return y, mo, days


def _date_in_month(m_idx, day):
    y, mo = _ym_from_idx(m_idx)
    last_d = calendar.monthrange(y, mo)[1]
    d = max(1, min(int(day), last_d))
    return f"{y:04d}-{mo:02d}-{d:02d}"


def _date_from_cont_m(m_float, cap_asof=True):
    d = BASE_DATE + dt.timedelta(days=int(round(float(m_float) * DAYS_PER_MO)))
    if cap_asof and d > dt.date(2026, 12, 31):
        d = dt.date(2026, 12, 31)
    return d


def _jitter_pair_to_bizday(d0, d1, rng, m_int):
    """Shift both (d0, d1) by the exact same integer days so d1 lands on a realistic business day
    spanning days 1..31 while preserving Delta_t = (d1 - d0) identically and never crossing the Jul-2025 break."""
    # Keep jitter small near break boundary (m=18, 19) so regime split stays exact
    max_shift = 5 if m_int in (18, 19) else 12
    cand = []
    for sh in range(-max_shift, max_shift + 1):
        nd1 = d1 + dt.timedelta(days=sh)
        if nd1 > dt.date(2026, 12, 30) or nd1 < dt.date(2024, 1, 2):
            continue
        # Never cross 2025-07-31 break boundary when jittering
        brk = dt.date(2025, 7, 31)
        if (d1 <= brk and nd1 > brk) or (d1 > brk and nd1 <= brk):
            continue
        if _is_biz_day(nd1):
            cand.append(sh)
    sh = int(cand[int(rng.integers(0, len(cand)))]) if cand else 0
    return (d0 + dt.timedelta(days=sh)).isoformat(), (d1 + dt.timedelta(days=sh)).isoformat()


def _interleave_duplicates(rows, n_dups, rng):
    """Insert exact duplicate replay rows inside realistic local batch blocks (never a sorted tail block)."""
    n_clean = len(rows)
    pick_idx = sorted(int(i) for i in rng.choice(n_clean, size=n_dups, replace=False))
    # Map insertion position -> list of duplicated rows (placed 8..65 rows after original row)
    inserts = {}
    for idx in pick_idx:
        pos = min(n_clean - 1, idx + int(rng.integers(8, 66)))
        inserts.setdefault(pos, []).append(list(rows[idx]))
    out = []
    for i, r in enumerate(rows):
        out.append(r)
        if i in inserts:
            out.extend(inserts[i])
    return out


def _write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def _style_sheet(ws, col_widths, num_fmts=None):
    hdr_fill = PatternFill("solid", fgColor="1F3A5F")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="111827")
    for c_idx, cell in enumerate(ws[1], 1):
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="left", vertical="center")
    for row in ws.iter_rows(min_row=2):
        for c_idx, cell in enumerate(row, 1):
            cell.font = body_font
            if num_fmts and c_idx in num_fmts:
                cell.number_format = num_fmts[c_idx]
    for c_idx, w in enumerate(col_widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(c_idx)].width = w
    ws.freeze_panes = "A2"


def generate_pack(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    world = core.simulate_world(core.SEED)
    rng = np.random.default_rng(core.SEED + 501)

    # -------------------------------------------------------------------------
    # 1. book_code_crosswalk.csv
    # -------------------------------------------------------------------------
    cw_rows = []
    for b in core.ALL_BOOKS_COST:
        status = "ACTIVE_2027" if b in core.BOOKS else "LEGACY_RUNOFF"
        cw_rows.append([LEGACY_MAP[b], b, BOOK_NAMES[b], PROVINCE_MAP[b], core.BOOK_TO_CC[b], status])
    _write_csv(
        os.path.join(out_dir, "book_code_crosswalk.csv"),
        ["legacy_book_code", "canonical_book_code", "book_name", "province_cluster", "cost_center_id", "portfolio_status"],
        cw_rows,
    )

    # -------------------------------------------------------------------------
    # 2. borrower_credit_master_2026.csv & 3. account_monthly_payment_tape_2024_2026.csv
    #    & 4. monthly_book_cash_collections_2023_2026.csv
    # -------------------------------------------------------------------------
    master_rows = []
    tape_rows = []
    acct_ids_by_book = {}
    st_label = {1: "ACTIVE_PAY", 2: "ARREARS", 3: "WRITTEN_OFF_INACTIVE"}
    tape_seq = 0

    for a in world["s1_accounts"]:
        b = a["book"]
        n = a["n"]
        tag = b[:4]
        ids = [f"BSK-{tag}-{100001 + i}" for i in range(n)]
        acct_ids_by_book[b] = ids

        for i in range(n):
            aid = ids[i]
            em = int(a["entry_m"][i])
            di = int(a["d_init"][i])
            # Exact pre-tape last payment month so (entry_m - lp_m) - 1 == d_init!
            lp_m = em - di - 1
            lp_day = int(rng.integers(2, 27))
            lp_date = _date_in_month(lp_m, lp_day)
            # Chronologically consistent initial_default_date:
            # If di == 0 (delinquent active payer making partial cure payments), default preceded last payment by 1-3 mo;
            # if di >= 1 (silent defaulter), default occurred 1-2 mo after last payment (up to entry_m).
            if di == 0:
                def_m = lp_m - int(rng.integers(1, 4))
                def_date = _date_in_month(def_m, int(rng.integers(2, 27)))
            else:
                def_m = min(em, lp_m + int(rng.integers(1, min(di + 1, 3))))
                def_date = _date_in_month(def_m, int(rng.integers(2, 27)))
            orig_m = min(lp_m, def_m) - int(rng.integers(24, 68))
            orig_date = _date_in_month(orig_m, int(rng.integers(2, 27)))
            seg = "SALARIED" if bool(a["is_sal"][i]) else "SELF_EMPLOYED"
            face = f"{float(a['faces'][i]):.2f}"
            master_rows.append([aid, b, orig_date, def_date, lp_date, seg, face, "ACTIVE_DELINQUENT"])

            for t in range(36):
                if int(a["d_mat"][i, t]) < 0:
                    continue
                tape_seq += 1
                b_out = LEGACY_MAP[b] if t < 3 else b
                st = st_label[int(a["status_mat"][i, t])]
                cash = f"{float(a['paid_mat'][i, t]):.2f}"
                tape_rows.append([f"TAPE-{tape_seq:07d}", aid, b_out, _month_end_str(t), face, cash, st])

    # Interleave 180 exact duplicate batch replay rows cleanly inside local blocks
    tape_rows = _interleave_duplicates(tape_rows, 180, rng)

    _write_csv(
        os.path.join(out_dir, "borrower_credit_master_2026.csv"),
        [
            "account_id", "book_code", "origination_date", "initial_default_date",
            "last_payment_date_prior_transfer", "employment_segment", "face_balance_eur", "account_status",
        ],
        master_rows,
    )
    _write_csv(
        os.path.join(out_dir, "account_monthly_payment_tape_2024_2026.csv"),
        ["tape_id", "account_id", "book_code", "month_end_date", "face_balance_eur", "cash_received_eur", "ledger_status"],
        tape_rows,
    )

    # Monthly official cash collection summary (2023-01..2026-12; 2024-2026 reconciles to deduplicated tape to 0.00 EUR)
    monthly_cash_rows = []
    for a in world["s1_accounts"]:
        b = a["book"]
        m24_0 = float(a["paid_mat"][:, 0:6].sum() / 6.0)
        f24_0 = float(a["faces"][a["d_mat"][:, 0] >= 0].sum())
        n24_0 = int(np.sum(a["d_mat"][:, 0] >= 0))
        for m23 in range(-12, 0):
            n_est = max(50, int(round(n24_0 * rng.uniform(0.95, 1.03))))
            f_est = round(f24_0 * (n_est / max(n24_0, 1)) * rng.uniform(0.985, 1.015), 2)
            s_fac = 1.65 if (m23 % 12) in (4, 5, 10, 11) else 0.78
            c_est = round(max(1200.0, m24_0 * s_fac * rng.uniform(0.84, 1.16)), 2)
            rate = 100.0 * c_est / f_est
            monthly_cash_rows.append([b, _month_end_str(m23), n_est, f"{f_est:.2f}", f"{c_est:.2f}", f"{rate:.4f}"])
        for t in range(36):
            ok = a["d_mat"][:, t] >= 0
            n_act = int(np.sum(ok))
            f_tot = round(float(a["faces"][ok].sum()), 2)
            c_tot = round(float(a["paid_mat"][ok, t].sum()), 2)
            rate = 100.0 * c_tot / f_tot if f_tot > 0 else 0.0
            monthly_cash_rows.append([b, _month_end_str(t), n_act, f"{f_tot:.2f}", f"{c_tot:.2f}", f"{rate:.4f}"])

    _write_csv(
        os.path.join(out_dir, "monthly_book_cash_collections_2023_2026.csv"),
        ["book_code", "month_end_date", "active_accounts_eom", "active_face_balance_eur", "total_cash_collected_eur", "monthly_collection_rate_pct"],
        monthly_cash_rows,
    )

    # -------------------------------------------------------------------------
    # 5. gl_collections_expense_2024_2026.csv
    # -------------------------------------------------------------------------
    gl_rows = []
    gl_seq = 0
    for cc in sorted(core.COST_CENTERS):
        rec = world["s2_cc_gl"][cc]
        for t in range(36):
            gl_seq += 1
            gl_rows.append([
                f"GL-{gl_seq:05d}", cc, _month_end_str(t), "COLLECTIONS_OPS_AND_LEGAL",
                f"{float(rec['obs_cost'][t]):.2f}",
            ])
    _write_csv(
        os.path.join(out_dir, "gl_collections_expense_2024_2026.csv"),
        ["gl_entry_id", "cost_center_id", "month_end_date", "gl_account_group", "direct_servicing_and_legal_eur"],
        gl_rows,
    )

    # -------------------------------------------------------------------------
    # 6. workflow_event_log_2024_2026.csv (regional case-dossier ID space CASE-*, business-day events)
    # -------------------------------------------------------------------------
    cc_handlers = {}
    for cc in core.COST_CENTERS:
        tag = cc.replace("CC-", "")[:4]
        cc_handlers[cc] = [f"HND-{tag}-{k:02d}" for k in range(1, 15)] + [f"BPN-{tag}-{k:02d}" for k in range(1, 7)]

    wf_rows = []
    evt_seq = 0
    for b in core.ALL_BOOKS_COST:
        bm = world["s2_book_monthly"][b]
        cc = bm["cc"]
        h_pool = cc_handlers[cc]
        max_st = int(np.max(bm["stock"])) + 12
        # Dedicated case-management dossier IDs (covers active & historically closed center cases; zero pre-origination paradox)
        tag = "RKEM" if b == "RUNOFF-KEM" else b[:4]
        base_ids = [f"CASE-{tag}-{200001 + i}" for i in range(max_st)]
        cur_h = {aid: h_pool[int(rng.integers(0, len(h_pool)))] for aid in base_ids}

        for t in range(36):
            st_cnt = int(bm["stock"][t])
            lg_cnt = int(bm["legal"][t])
            bk_cnt = int(bm["brk"][t])
            xf_cnt = int(bm["xfer"][t])
            sm_cnt = int(bm["stmt"][t])
            rt_cnt = int(rng.poisson(max(8.0, 0.065 * st_cnt)))

            # Business days for statements (first 4 biz days) and handler actions (remaining biz days of month)
            y_m, mo_m, all_biz = _biz_days_in_month(t, 1, 31)
            stmt_days = all_biz[:3] if len(all_biz) >= 4 else all_biz[:1]
            act_days = all_biz[len(stmt_days):] if len(all_biz) > len(stmt_days) else all_biz

            active_aids = base_ids[:st_cnt]
            per_acc = {aid: [] for aid in active_aids}

            for aid in active_aids:
                per_acc[aid].append((stmt_days[int(rng.integers(0, len(stmt_days)))], 0, "MONTHLY_STATEMENT_POST", False))
            for _ in range(max(0, sm_cnt - st_cnt)):
                aid = active_aids[int(rng.integers(0, st_cnt))]
                per_acc[aid].append((act_days[int(rng.integers(0, len(act_days)))], 1, "MONTHLY_STATEMENT_POST", False))
            for _ in range(lg_cnt):
                aid = active_aids[int(rng.integers(0, st_cnt))]
                per_acc[aid].append((act_days[int(rng.integers(0, len(act_days)))], 2, "NEW_LEGAL_NOTICE", False))
            for _ in range(bk_cnt):
                aid = active_aids[int(rng.integers(0, st_cnt))]
                per_acc[aid].append((act_days[int(rng.integers(0, len(act_days)))], 3, "PROMISE_BROKEN_FOLLOWUP", False))
            for _ in range(rt_cnt):
                aid = active_aids[int(rng.integers(0, st_cnt))]
                per_acc[aid].append((act_days[int(rng.integers(0, len(act_days)))], 4, "CASE_REVIEW_UPDATE", False))
            for _ in range(xf_cnt):
                aid = active_aids[int(rng.integers(0, st_cnt))]
                per_acc[aid].append((act_days[int(rng.integers(0, len(act_days)))], 5, "CASE_REVIEW_UPDATE", True))

            b_out = LEGACY_MAP[b] if t < 3 else b
            month_xfer_check = 0
            for aid in active_aids:
                evs = per_acc[aid]
                evs.sort(key=lambda x: (x[0], x[1]))
                for day, _pri, act_code, is_xf in evs:
                    if is_xf:
                        old_h = cur_h[aid]
                        choices = [h for h in h_pool if h != old_h]
                        cur_h[aid] = choices[int(rng.integers(0, len(choices)))]
                        month_xfer_check += 1
                    evt_seq += 1
                    wf_rows.append([f"EVT-{evt_seq:07d}", aid, b_out, f"{y_m:04d}-{mo_m:02d}-{day:02d}", act_code, cur_h[aid]])
            assert month_xfer_check == xf_cnt

    # Interleave 140 exact duplicate batch replay rows inside local blocks
    wf_rows = _interleave_duplicates(wf_rows, 140, rng)

    _write_csv(
        os.path.join(out_dir, "workflow_event_log_2024_2026.csv"),
        ["event_id", "account_id", "book_code", "event_date", "action_code", "handler_id"],
        wf_rows,
    )

    # -------------------------------------------------------------------------
    # 7. collections_budget_allocation_2026.xlsx (scrubbed via postprocess)
    # -------------------------------------------------------------------------
    wb_b = openpyxl.Workbook()
    ws_map = wb_b.active
    ws_map.title = "Center_Book_Mapping"
    ws_map.append(["cost_center_id", "center_city", "operations_lead", "book_code", "book_name", "portfolio_status"])
    for b in core.ALL_BOOKS_COST:
        cc = core.BOOK_TO_CC[b]
        city, lead = CC_CITY[cc]
        st = "ACTIVE_2027" if b in core.BOOKS else "LEGACY_RUNOFF"
        ws_map.append([cc, city, lead, b, BOOK_NAMES[b], st])
    _style_sheet(ws_map, [18, 14, 20, 15, 26, 16])

    ws_st = wb_b.create_sheet("Monthly_Open_Stock_2024_2026")
    ws_st.append(["book_code", "cost_center_id", "month_end_date", "open_account_stock"])
    for b in core.ALL_BOOKS_COST:
        bm = world["s2_book_monthly"][b]
        for t in range(36):
            ws_st.append([b, bm["cc"], _month_end_str(t), int(bm["stock"][t])])
    _style_sheet(ws_st, [15, 18, 16, 20], {4: "#,##0"})

    ws_fin = wb_b.create_sheet("Finance_Budget_Allocation_2026")
    ws_fin.append([
        "book_code", "cost_center_id", "open_account_months_2026", "center_open_account_months_2026",
        "stock_allocation_share", "center_gl_expense_2026_eur", "finance_allocated_expense_2026_eur",
        "allocated_eur_per_account_month",
    ])
    for b in core.ALL_BOOKS_COST:
        bm = world["s2_book_monthly"][b]
        cc = bm["cc"]
        cc_rec = world["s2_cc_gl"][cc]
        b_st26 = int(bm["stock"][24:36].sum())
        c_st26 = int(cc_rec["stock"][24:36].sum())
        c_gl26 = round(float(cc_rec["obs_cost"][24:36].sum()), 2)
        sh = b_st26 / c_st26
        alloc = round(c_gl26 * sh, 2)
        per_am = round(c_gl26 / c_st26, 2)
        ws_fin.append([b, cc, b_st26, c_st26, round(sh, 6), c_gl26, alloc, per_am])
    _style_sheet(ws_fin, [15, 18, 24, 30, 22, 26, 32, 30], {
        3: "#,##0", 4: "#,##0", 5: "0.00%", 6: "#,##0.00", 7: "#,##0.00", 8: "#,##0.00",
    })

    ws_op = wb_b.create_sheet("Operations_Schedule_2027")
    ws_op.append([
        "book_code", "cost_center_id", "planned_open_account_months_2027", "scheduled_legal_notices_2027",
        "projected_forbearance_broken_promises_2027", "scheduled_panel_transfers_2027", "planned_monthly_statements_2027",
    ])
    for b in core.BOOKS:
        bm = world["s2_book_monthly"][b]
        ws_op.append([
            b, bm["cc"], int(bm["stock_2027"]), int(bm["legal_2027"]),
            int(bm["break_2027"]), int(bm["xfer_2027"]), int(bm["stmt_2027"]),
        ])
    _style_sheet(ws_op, [15, 18, 32, 28, 42, 30, 30], {3: "#,##0", 4: "#,##0", 5: "#,##0", 6: "#,##0", 7: "#,##0"})

    p_budget = os.path.join(out_dir, "collections_budget_allocation_2026.xlsx")
    wb_b.save(p_budget)
    postprocess.normalize_ooxml(
        p_budget,
        creator="Magda Verbist",
        last_by="Magda Verbist",
        company="Brabant-Schelde Kredietbank NV",
        created="2026-12-16T09:14:00Z",
        modified="2026-12-28T15:42:00Z",
        excel=True,
    )

    # -------------------------------------------------------------------------
    # 8. portfolio_bids_and_schedules_2027.xlsx (7 BINDING_2027 + 3 DRAFT_2026)
    # -------------------------------------------------------------------------
    wb_bid = openpyxl.Workbook()
    ws_bid = wb_bid.active
    ws_bid.title = "External_Bid_Schedule"
    ws_bid.append([
        "bid_id", "book_code", "book_name", "buyer_counterparty", "external_bid_pct_face",
        "bid_submission_date", "bid_expiry_date", "schedule_status",
    ])
    draft_books = [("LUIK-MAAS", 7.40), ("LEUV-BRAB", 7.60), ("BRUG-KUST", 9.90)]
    for idx, (b, d_bid) in enumerate(draft_books, 1):
        ws_bid.append([
            f"BID-2026-D{idx:02d}", b, BOOK_NAMES[b], "Meridian Distressed Credit Partners S.A.R.L.",
            d_bid, "2026-09-18", "2026-10-31", "DRAFT_2026",
        ])
    for idx, b in enumerate(core.BOOKS, 1):
        ws_bid.append([
            f"BID-2027-B{idx:02d}", b, BOOK_NAMES[b], "Meridian Distressed Credit Partners S.A.R.L.",
            float(core.BOOK_META[b]["bid_pct"]), "2026-12-15", "2027-01-31", "BINDING_2027",
        ])
    _style_sheet(ws_bid, [15, 14, 26, 42, 22, 20, 18, 16], {5: "0.00"})
    p_bids = os.path.join(out_dir, "portfolio_bids_and_schedules_2027.xlsx")
    wb_bid.save(p_bids)
    postprocess.normalize_ooxml(
        p_bids,
        creator="Martine Martens",
        last_by="Martine Martens",
        company="Brabant-Schelde Kredietbank NV",
        created="2026-12-15T10:28:00Z",
        modified="2026-12-22T14:10:00Z",
        excel=True,
    )

    # -------------------------------------------------------------------------
    # 9. loan_guarantee_register_2026.csv
    # -------------------------------------------------------------------------
    reg_rows = []
    for a in world["s1_accounts"]:
        b = a["book"]
        sb = world["s3_books"][b]
        ids = acct_ids_by_book[b]
        for i in range(sb["n"]):
            aid = ids[i]
            face = f"{float(a['faces'][i]):.2f}"
            if bool(sb["is_act"][i]):
                sc = core.SCHEMES[int(sb["sch_idx"][i])]
                m_ref = 36.0 - float(sb["stale_dec26"][i])
                m_fil = 36.0 + float(sb["filing_offset"][i])
                ref_dt = _date_from_cont_m(m_ref, cap_asof=True).isoformat()
                fil_dt = _date_from_cont_m(m_fil, cap_asof=False).isoformat()
                reg_rows.append([aid, b, face, sc, "ACTIVE", ref_dt, f"{float(sb['cap_eur'][i]):.2f}", fil_dt])
            else:
                reg_rows.append([aid, b, face, "NONE", "NONE_OR_LAPSED", "", "0.00", ""])

    _write_csv(
        os.path.join(out_dir, "loan_guarantee_register_2026.csv"),
        [
            "loan_id", "book_code", "face_balance_eur", "guarantor_scheme", "guarantee_status",
            "last_cert_refresh_date", "guaranteed_cover_cap_eur", "scheduled_claim_filing_date_2027",
        ],
        reg_rows,
    )

    # -------------------------------------------------------------------------
    # 10. facility_review_refresh_log_2024_2026.csv (6,800 rows, distinct FAC-* IDs, business-day jittered!)
    # -------------------------------------------------------------------------
    rv = world["s3_reviews"]
    rev_rows = []
    for i in range(len(rv["month"])):
        b = core.BOOKS[int(rv["book_idx"][i])]
        sc = core.SCHEMES[int(rv["sch_idx"][i])]
        fid = f"FAC-{b[:4]}-{400001 + i:06d}"
        m1_int = int(rv["month"][i])
        d0 = _date_from_cont_m(float(rv["prev_m"][i]), cap_asof=True)
        d1 = _date_from_cont_m(float(m1_int), cap_asof=True)
        prev_iso, rev_iso = _jitter_pair_to_bizday(d0, d1, rng, m1_int)
        st_after = "LAPSED_ON_REVIEW" if bool(rv["lapsed"][i]) else "ACTIVE"
        rev_rows.append([
            f"REV-{i + 1:06d}", fid, b, sc, prev_iso, rev_iso, "ACTIVE", st_after,
        ])
    _write_csv(
        os.path.join(out_dir, "facility_review_refresh_log_2024_2026.csv"),
        [
            "review_id", "loan_id", "book_code", "guarantor_scheme",
            "prev_refresh_date", "review_date", "status_before_review", "status_after_review",
        ],
        rev_rows,
    )

    # -------------------------------------------------------------------------
    # 11. guarantee_claims_settled_2024_2026.csv (2,400 rows, distinct CLML-* IDs, business-day jittered!)
    # -------------------------------------------------------------------------
    cl = world["s3_claims"]
    clm_rows = []
    for i in range(len(cl["month"])):
        b = core.BOOKS[int(cl["book_idx"][i])]
        sc = core.SCHEMES[int(cl["sch_idx"][i])]
        cid = f"CLML-{b[:4]}-{500001 + i:06d}"
        m1_int = int(cl["month"][i])
        d0 = _date_from_cont_m(float(cl["prev_m"][i]), cap_asof=True)
        d1 = _date_from_cont_m(float(m1_int), cap_asof=True)
        prev_iso, fil_iso = _jitter_pair_to_bizday(d0, d1, rng, m1_int)
        paid = bool(cl["paid"][i])
        st = "PAID" if paid else "REJECTED_LAPSED_CERT"
        clm_rows.append([
            f"CLM-{i + 1:06d}", cid, b, sc, prev_iso, fil_iso,
            f"{float(cl['cap'][i]):.2f}", st, f"{float(cl['payout'][i]):.2f}",
        ])
    _write_csv(
        os.path.join(out_dir, "guarantee_claims_settled_2024_2026.csv"),
        [
            "claim_id", "loan_id", "book_code", "guarantor_scheme",
            "cert_refresh_date_at_filing", "claim_filing_date", "claimed_amount_eur",
            "payout_status", "settled_payout_eur",
        ],
        clm_rows,
    )

    # -------------------------------------------------------------------------
    # 12 & 13. Unlabelled banking distractors (realistic correlations & real Belgian provinces)
    # -------------------------------------------------------------------------
    branches = [
        "BR-ANT-01", "BR-ANT-02", "BR-GNT-01", "BR-GNT-02", "BR-BRG-01", "BR-BRG-02",
        "BR-LEU-01", "BR-LEU-02", "BR-LUI-01", "BR-LUI-02", "BR-CHR-01", "BR-CHR-02",
        "BR-NAM-01", "BR-NAM-02", "BR-BRU-01", "BR-BRU-02", "BR-HAS-01", "BR-KOR-01",
    ]
    atm_rows = []
    for br in branches:
        base_refills = int(rng.integers(16, 29))
        for t in range(24, 36):
            uptime = round(float(rng.uniform(98.1, 99.94)), 2)
            refills = max(10, base_refills + int(rng.integers(-3, 4)))
            # Realistic cash per cassette refill (~EUR 17,500-20,500)
            cash_disp = round(refills * float(rng.uniform(17200.0, 20400.0)), 2)
            atm_rows.append([br, _month_end_str(t), uptime, refills, f"{cash_disp:.2f}"])
    _write_csv(
        os.path.join(out_dir, "retail_branch_atm_uptime_2026.csv"),
        ["branch_id", "month_end_date", "atm_uptime_pct", "cassette_refills", "cash_dispensed_eur"],
        atm_rows,
    )

    wb_esc = openpyxl.Workbook()
    ws_e = wb_esc.active
    ws_e.title = "Escrow_Disbursements_2026"
    ws_e.append(["province", "quarter_end_date", "performing_mortgages", "property_tax_escrow_paid_eur", "insurance_escrow_paid_eur"])
    # All 10 real Belgian provinces + Brussels-Capital Region (realistic +/-2.5% quarterly continuity)
    provs = [
        ("Antwerp", 1840), ("East Flanders", 1620), ("West Flanders", 1390), ("Flemish Brabant", 1480),
        ("Limburg", 960), ("Brussels-Capital", 1710), ("Walloon Brabant", 820), ("Hainaut", 1290),
        ("Liege", 1210), ("Namur", 740), ("Luxembourg", 510),
    ]
    for pr, base_m in provs:
        for q_idx, qm in enumerate((26, 29, 32, 35)):
            cnt = int(round(base_m * (1.0 + 0.008 * q_idx + float(rng.uniform(-0.02, 0.02)))))
            tax = round(cnt * float(rng.uniform(305.0, 345.0)), 2)
            ins = round(cnt * float(rng.uniform(138.0, 158.0)), 2)
            ws_e.append([pr, _month_end_str(qm), cnt, tax, ins])
    _style_sheet(ws_e, [18, 18, 22, 28, 26], {3: "#,##0", 4: "#,##0.00", 5: "#,##0.00"})
    p_esc = os.path.join(out_dir, "mortgage_escrow_tax_disbursements_2026.xlsx")
    wb_esc.save(p_esc)
    postprocess.normalize_ooxml(
        p_esc,
        creator="Anne Janssens",
        last_by="Anne Janssens",
        company="Brabant-Schelde Kredietbank NV",
        created="2026-12-19T08:45:00Z",
        modified="2026-12-29T10:18:00Z",
        excel=True,
    )

    print(
        f"Generated 13 clean relational data/spreadsheet files in {out_dir} "
        f"(tape={len(tape_rows):,} rows, wf={len(wf_rows):,} rows, rev={len(rev_rows):,}, clm={len(clm_rows):,})."
    )


if __name__ == "__main__":
    generate_pack(os.path.join(TASK_DIR, "target"))
