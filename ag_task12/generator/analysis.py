#!/usr/bin/env python3
"""Independent blind solver for ag_task12 v3 reading strictly from target/ (zero imports from core.py)."""
import csv
import datetime as dt
import os
from collections import defaultdict

import numpy as np
import openpyxl
from scipy.optimize import least_squares, linprog, minimize

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)

BASE_DATE = dt.date(2023, 12, 31)
DAYS_PER_MO = 30.4375
HURDLE_BUFFER_PP = 2.50
SCHEMES = ["VLAIO-KMO", "SOWALFIN-REG", "FED-GARANTIE"]
SCHEME_IDX = {s: i for i, s in enumerate(SCHEMES)}


def _parse_iso(s):
    y, m, d = s.split("-")
    return dt.date(int(y), int(m), int(d))


def _ym_idx(s):
    y, m, _ = s.split("-")
    return (int(y) - 2024) * 12 + (int(m) - 1)


def _cont_m(s):
    return (_parse_iso(s) - BASE_DATE).days / DAYS_PER_MO


def load_pack(target_dir=None, dedup=True):
    """Load and conform all 13 operational files strictly from target_dir."""
    tdir = target_dir or os.path.join(TASK_DIR, "target")

    # 1. Crosswalk
    legacy_map = {}
    book_to_cc = {}
    book_names = {}
    active_books = []
    all_books = []
    with open(os.path.join(tdir, "book_code_crosswalk.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            cb = r["canonical_book_code"]
            legacy_map[r["legacy_book_code"]] = cb
            legacy_map[cb] = cb
            book_to_cc[cb] = r["cost_center_id"]
            book_names[cb] = r["book_name"]
            all_books.append(cb)
            if r["portfolio_status"] == "ACTIVE_2027":
                active_books.append(cb)

    cc_to_books = defaultdict(list)
    for b in all_books:
        cc_to_books[book_to_cc[b]].append(b)

    # 2. Binding external bids (drop DRAFT_2026)
    wb_bid = openpyxl.load_workbook(os.path.join(tdir, "portfolio_bids_and_schedules_2027.xlsx"), data_only=True)
    ws_bid = wb_bid["External_Bid_Schedule"]
    hdr_b = [c.value for c in ws_bid[1]]
    bids = {}
    draft_bids_dropped = 0
    for row in ws_bid.iter_rows(min_row=2, values_only=True):
        rec = dict(zip(hdr_b, row))
        if rec["schedule_status"] == "BINDING_2027":
            bids[rec["book_code"]] = float(rec["external_bid_pct_face"])
        else:
            draft_bids_dropped += 1
    hurdles = {b: bids[b] + HURDLE_BUFFER_PP for b in active_books}

    # 3. Borrower credit master (Dec-2026 active accounts)
    acct_meta = {}
    accts_by_book = defaultdict(list)
    with open(os.path.join(tdir, "borrower_credit_master_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            aid = r["account_id"]
            b = r["book_code"]
            rec = dict(
                account_id=aid,
                book=b,
                lp_ym=_ym_idx(r["last_payment_date_prior_transfer"]),
                is_sal=(r["employment_segment"] == "SALARIED"),
                face=float(r["face_balance_eur"]),
            )
            acct_meta[aid] = rec
            accts_by_book[b].append(aid)

    # 4. Raw 36-month payment tape (dedup on tape_id, map Q1-2024 legacy codes)
    seen_tape = set()
    tape_raw = 0
    tape_dups = 0
    tape_legacy_mapped = 0
    paid_lookup = {}
    first_t_by_acct = {}
    with open(os.path.join(tdir, "account_monthly_payment_tape_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            tape_raw += 1
            tid = r["tape_id"]
            if dedup:
                if tid in seen_tape:
                    tape_dups += 1
                    continue
                seen_tape.add(tid)
            raw_b = r["book_code"]
            if raw_b.startswith("BSK-R"):
                tape_legacy_mapped += 1
            aid = r["account_id"]
            t = _ym_idx(r["month_end_date"])
            cash = float(r["cash_received_eur"])
            paid_lookup[(aid, t)] = paid_lookup.get((aid, t), 0.0) + cash
            if aid not in first_t_by_acct or t < first_t_by_acct[aid]:
                first_t_by_acct[aid] = t

    # Reconstruct exact account-month silence spells d_mat and paid_mat strictly from dates + tape
    s1_accounts = []
    for b in active_books:
        aids = accts_by_book[b]
        n = len(aids)
        faces = np.array([acct_meta[aid]["face"] for aid in aids], dtype=float)
        is_sal = np.array([acct_meta[aid]["is_sal"] for aid in aids], dtype=bool)
        paid_mat = np.zeros((n, 36), dtype=float)
        d_mat = np.full((n, 36), -1, dtype=int)
        d_dec26 = np.zeros(n, dtype=int)

        for i, aid in enumerate(aids):
            t0 = first_t_by_acct[aid]
            lp_ym = acct_meta[aid]["lp_ym"]
            d_cur = max(0, (t0 - lp_ym) - 1)
            for t in range(t0, 36):
                d_mat[i, t] = d_cur
                amt = paid_lookup.get((aid, t), 0.0)
                paid_mat[i, t] = amt
                d_cur = 0 if amt > 0.0 else d_cur + 1
            d_dec26[i] = min(d_cur, 60)

        s1_accounts.append(dict(
            book=b, n=n, aids=aids, faces=faces, is_sal=is_sal,
            paid_mat=paid_mat, d_mat=d_mat, d_dec26=d_dec26,
            face_tot=float(faces.sum()),
            cash_2026_pct=100.0 * float(paid_mat[:, 24:36].sum()) / float(faces.sum()),
        ))

    # Reconcile official monthly cash summary against deduplicated tape (2024-2026)
    max_cash_recon_diff = 0.0
    s1_by_book = {a["book"]: a for a in s1_accounts}
    with open(os.path.join(tdir, "monthly_book_cash_collections_2023_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            t = _ym_idx(r["month_end_date"])
            if 0 <= t < 36:
                b = r["book_code"]
                a = s1_by_book[b]
                tape_sum = float(a["paid_mat"][a["d_mat"][:, t] >= 0, t].sum())
                diff = abs(tape_sum - float(r["total_cash_collected_eur"]))
                if diff > max_cash_recon_diff:
                    max_cash_recon_diff = diff

    # 5. Shared-center GL expense & budget workbook
    s2_cc_gl_obs = {cc: np.zeros(36, dtype=float) for cc in cc_to_books}
    with open(os.path.join(tdir, "gl_collections_expense_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            t = _ym_idx(r["month_end_date"])
            s2_cc_gl_obs[r["cost_center_id"]][t] = float(r["direct_servicing_and_legal_eur"])

    wb_b = openpyxl.load_workbook(os.path.join(tdir, "collections_budget_allocation_2026.xlsx"), data_only=True)
    ws_st = wb_b["Monthly_Open_Stock_2024_2026"]
    hdr_st = [c.value for c in ws_st[1]]
    stock_sheet = {b: np.zeros(36, dtype=int) for b in all_books}
    for row in ws_st.iter_rows(min_row=2, values_only=True):
        rec = dict(zip(hdr_st, row))
        stock_sheet[rec["book_code"]][_ym_idx(rec["month_end_date"])] = int(rec["open_account_stock"])

    ws_fin = wb_b["Finance_Budget_Allocation_2026"]
    hdr_fin = [c.value for c in ws_fin[1]]
    finance_alloc_2026 = {}
    for row in ws_fin.iter_rows(min_row=2, values_only=True):
        rec = dict(zip(hdr_fin, row))
        finance_alloc_2026[rec["book_code"]] = dict(
            alloc_eur=float(rec["finance_allocated_expense_2026_eur"]),
            per_am=float(rec["allocated_eur_per_account_month"]),
            center_gl=float(rec["center_gl_expense_2026_eur"]),
        )

    ws_op = wb_b["Operations_Schedule_2027"]
    hdr_op = [c.value for c in ws_op[1]]
    sched_2027 = {}
    for row in ws_op.iter_rows(min_row=2, values_only=True):
        rec = dict(zip(hdr_op, row))
        sched_2027[rec["book_code"]] = dict(
            stock_2027=int(rec["planned_open_account_months_2027"]),
            legal_2027=int(rec["scheduled_legal_notices_2027"]),
            break_2027=int(rec["projected_forbearance_broken_promises_2027"]),
            xfer_2027=int(rec["scheduled_panel_transfers_2027"]),
            stmt_2027=int(rec["planned_monthly_statements_2027"]),
        )

    # 6. Raw workflow event log: deduplicate on event_id, map Q1-2024 legacy codes, reconstruct chronological handler_id handoffs!
    wf_raw = 0
    wf_dups = 0
    wf_legacy_mapped = 0
    seen_evt = set()
    legal_cnt = {b: np.zeros(36, dtype=int) for b in all_books}
    break_cnt = {b: np.zeros(36, dtype=int) for b in all_books}
    stmt_cnt = {b: np.zeros(36, dtype=int) for b in all_books}
    review_cnt = {b: np.zeros(36, dtype=int) for b in all_books}
    tot_ev_cnt = {b: np.zeros(36, dtype=int) for b in all_books}
    xfer_cnt = {b: np.zeros(36, dtype=int) for b in all_books}
    stmt_accts = {(b, t): set() for b in all_books for t in range(36)}

    # Store compact per-account events to sort chronologically by (event_date, event_id)
    acct_events = defaultdict(list)
    with open(os.path.join(tdir, "workflow_event_log_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            wf_raw += 1
            eid = r["event_id"]
            if dedup:
                if eid in seen_evt:
                    wf_dups += 1
                    continue
                seen_evt.add(eid)
            raw_b = r["book_code"]
            if raw_b.startswith("BSK-R"):
                wf_legacy_mapped += 1
            b = legacy_map[raw_b]
            ev_dt = r["event_date"]
            t = _ym_idx(ev_dt)
            act = r["action_code"]
            aid = r["account_id"]
            hid = r["handler_id"]

            tot_ev_cnt[b][t] += 1
            if act == "NEW_LEGAL_NOTICE":
                legal_cnt[b][t] += 1
            elif act == "PROMISE_BROKEN_FOLLOWUP":
                break_cnt[b][t] += 1
            elif act == "MONTHLY_STATEMENT_POST":
                stmt_cnt[b][t] += 1
                stmt_accts[(b, t)].add(aid)
            elif act == "CASE_REVIEW_UPDATE":
                review_cnt[b][t] += 1
            acct_events[aid].append((ev_dt, eid, b, t, hid))

    for aid, evs in acct_events.items():
        evs.sort(key=lambda x: (x[0], x[1]))
        prev_h = None
        for _dt, _eid, b, t, hid in evs:
            if prev_h is not None and hid != prev_h:
                xfer_cnt[b][t] += 1
            prev_h = hid

    max_stock_wf_diff = max(
        abs(len(stmt_accts[(b, t)]) - int(stock_sheet[b][t]))
        for b in all_books for t in range(36)
    )

    s2_book_monthly = {}
    for b in all_books:
        sc27 = sched_2027.get(b, {})
        face_tot = s1_by_book[b]["face_tot"] if b in s1_by_book else 0.0
        s2_book_monthly[b] = dict(
            book=b, cc=book_to_cc[b], face_tot=face_tot,
            stock=stock_sheet[b], legal=legal_cnt[b], brk=break_cnt[b],
            xfer=xfer_cnt[b], stmt=stmt_cnt[b], review=review_cnt[b], tot_ev=tot_ev_cnt[b],
            **sc27,
        )

    s2_cc_gl = {}
    for cc, bs in cc_to_books.items():
        s2_cc_gl[cc] = dict(
            cc=cc, books=bs,
            stock=sum(s2_book_monthly[b]["stock"] for b in bs),
            legal=sum(s2_book_monthly[b]["legal"] for b in bs),
            brk=sum(s2_book_monthly[b]["brk"] for b in bs),
            xfer=sum(s2_book_monthly[b]["xfer"] for b in bs),
            stmt=sum(s2_book_monthly[b]["stmt"] for b in bs),
            tot_ev=sum(s2_book_monthly[b]["tot_ev"] for b in bs),
            obs_cost=s2_cc_gl_obs[cc],
        )

    # 7. Guarantee register, periodic reviews, and settled claims
    s3_books = {}
    reg_by_book = defaultdict(list)
    with open(os.path.join(tdir, "loan_guarantee_register_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            reg_by_book[r["book_code"]].append(r)

    for b in active_books:
        rows = reg_by_book[b]
        n = len(rows)
        is_act = np.zeros(n, dtype=bool)
        sch_idx = np.zeros(n, dtype=int)
        stale_dec26 = np.zeros(n, dtype=float)
        cap_eur = np.zeros(n, dtype=float)
        filing_offset = np.zeros(n, dtype=float)
        faces_reg = np.zeros(n, dtype=float)
        for i, r in enumerate(rows):
            faces_reg[i] = float(r["face_balance_eur"])
            if r["guarantee_status"] == "ACTIVE":
                is_act[i] = True
                sch_idx[i] = SCHEME_IDX[r["guarantor_scheme"]]
                stale_dec26[i] = max(0.0, 36.0 - _cont_m(r["last_cert_refresh_date"]))
                cap_eur[i] = float(r["guaranteed_cover_cap_eur"])
                filing_offset[i] = max(0.1, _cont_m(r["scheduled_claim_filing_date_2027"]) - 36.0)
        s3_books[b] = dict(
            book=b, n=n, face_tot=float(faces_reg.sum()), is_act=is_act, sch_idx=sch_idx,
            stale_dec26=stale_dec26, cap_eur=cap_eur, filing_offset=filing_offset,
        )

    rev_sch, rev_m0, rev_m1, rev_dt, rev_lap = [], [], [], [], []
    with open(os.path.join(tdir, "facility_review_refresh_log_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            m0 = _cont_m(r["prev_refresh_date"])
            m1 = _cont_m(r["review_date"])
            rev_sch.append(SCHEME_IDX[r["guarantor_scheme"]])
            rev_m0.append(m0)
            rev_m1.append(m1)
            rev_dt.append(max(0.05, m1 - m0))
            rev_lap.append(r["status_after_review"] == "LAPSED_ON_REVIEW")
    s3_reviews = dict(
        sch_idx=np.array(rev_sch, dtype=int),
        prev_m=np.array(rev_m0, dtype=float),
        month=np.array(rev_m1, dtype=float),
        dt=np.array(rev_dt, dtype=float),
        lapsed=np.array(rev_lap, dtype=bool),
    )

    clm_sch, clm_m0, clm_m1, clm_dt, clm_cap, clm_paid, clm_pay = [], [], [], [], [], [], []
    with open(os.path.join(tdir, "guarantee_claims_settled_2024_2026.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            m0 = _cont_m(r["cert_refresh_date_at_filing"])
            m1 = _cont_m(r["claim_filing_date"])
            clm_sch.append(SCHEME_IDX[r["guarantor_scheme"]])
            clm_m0.append(m0)
            clm_m1.append(m1)
            clm_dt.append(max(0.05, m1 - m0))
            clm_cap.append(float(r["claimed_amount_eur"]))
            clm_paid.append(r["payout_status"] == "PAID")
            clm_pay.append(float(r["settled_payout_eur"]))
    s3_claims = dict(
        sch_idx=np.array(clm_sch, dtype=int),
        prev_m=np.array(clm_m0, dtype=float),
        month=np.array(clm_m1, dtype=float),
        dt=np.array(clm_dt, dtype=float),
        cap=np.array(clm_cap, dtype=float),
        paid=np.array(clm_paid, dtype=bool),
        payout=np.array(clm_pay, dtype=float),
    )

    controls = dict(
        active_books=len(active_books),
        active_accounts=len(acct_meta),
        total_face_eur=round(sum(a["face_tot"] for a in s1_accounts), 2),
        draft_bids_dropped=draft_bids_dropped,
        tape_raw_rows=tape_raw,
        tape_dups_dropped=tape_dups,
        tape_clean_rows=tape_raw - tape_dups,
        tape_legacy_mapped=tape_legacy_mapped,
        max_cash_recon_diff_eur=round(max_cash_recon_diff, 4),
        wf_raw_rows=wf_raw,
        wf_dups_dropped=wf_dups,
        wf_clean_rows=wf_raw - wf_dups,
        wf_legacy_mapped=wf_legacy_mapped,
        max_stock_wf_diff=int(max_stock_wf_diff),
        gl_rows=144,
        review_rows=len(rev_sch),
        claim_rows=len(clm_sch),
    )

    return dict(
        books=active_books,
        all_books=all_books,
        book_names=book_names,
        book_to_cc=book_to_cc,
        cc_to_books=dict(cc_to_books),
        bids=bids,
        hurdles=hurdles,
        finance_alloc_2026=finance_alloc_2026,
        s1_accounts=s1_accounts,
        s2_book_monthly=s2_book_monthly,
        s2_cc_gl=s2_cc_gl,
        s3_books=s3_books,
        s3_reviews=s3_reviews,
        s3_claims=s3_claims,
        controls=controls,
    )


def _s1_rollout(faces, is_sal, d_start, act_p, act_mu, dorm_grid, season_vec, react_mu, n_months=12, start_m=36):
    max_d = 60
    tot_eur = 0.0
    for sal_i in (0, 1):
        mask = is_sal == bool(sal_i)
        if not np.any(mask):
            continue
        w_d = np.zeros(max_d + 1, dtype=float)
        np.add.at(w_d, np.clip(d_start[mask], 0, max_d), faces[mask])
        for step in range(n_months):
            m_idx = (start_m + step) % 12
            p_pay = np.zeros(max_d + 1, dtype=float)
            s_mod = 1.0 + 0.08 * (season_vec[m_idx] - 1.0)
            p_pay[:6] = np.clip(act_p[:6] * s_mod, 0.01, 0.92)
            p_pay[6:] = np.clip(dorm_grid[sal_i, 6:] * season_vec[m_idx], 0.0003, 0.70)
            amt_mult = np.where(np.arange(max_d + 1) >= 6, react_mu, act_mu)
            tot_eur += float(np.sum(w_d * p_pay * amt_mult))
            w_next = np.zeros(max_d + 1, dtype=float)
            w_next[0] = float(np.sum(w_d * p_pay))
            stay = w_d * (1.0 - p_pay)
            w_next[1:max_d] = stay[0:max_d - 1]
            w_next[max_d] = stay[max_d - 1] + stay[max_d]
            w_d = w_next
    return tot_eur


def fit_s1(data, mode="golden", t_end=36):
    d_list, sal_list, mo_list, pay_list, frac_list, mfull_list = [], [], [], [], [], []
    for a in data["s1_accounts"]:
        dm = a["d_mat"][:, :t_end]
        pm = a["paid_mat"][:, :t_end]
        rows, cols = np.where(dm >= 0)
        d_list.append(dm[rows, cols])
        sal_list.append(a["is_sal"][rows])
        mo_list.append(cols % 12)
        mfull_list.append(cols)
        amt = pm[rows, cols]
        pay_list.append(amt > 0)
        frac_list.append(amt / a["faces"][rows])

    d_all = np.concatenate(d_list)
    sal_all = np.concatenate(sal_list)
    mo_all = np.concatenate(mo_list)
    m_full = np.concatenate(mfull_list)
    did_pay = np.concatenate(pay_list)
    frac = np.concatenate(frac_list)

    act_p = np.array([float(did_pay[d_all == k].mean()) if np.any(d_all == k) else 0.05 for k in range(6)])
    act_mu = float(frac[(d_all < 6) & did_pay].mean())
    react_mu = float(frac[(d_all >= 6) & did_pay].mean())

    dorm_mask = d_all >= 6
    mean_dorm_p = float(did_pay[dorm_mask].mean())
    season_raw = np.array([float(did_pay[dorm_mask & (mo_all == m)].mean()) / max(mean_dorm_p, 1e-6) for m in range(12)])
    season_raw /= season_raw.mean()

    if mode == "season_3tier":
        sv = np.ones(12)
        mj = dorm_mask & np.isin(mo_all, [4, 5])
        nd = dorm_mask & np.isin(mo_all, [10, 11])
        ot = dorm_mask & ~np.isin(mo_all, [4, 5, 10, 11])
        sv[[4, 5]] = did_pay[mj].mean() / mean_dorm_p
        sv[[10, 11]] = did_pay[nd].mean() / mean_dorm_p
        sv[[0, 1, 2, 3, 6, 7, 8, 9]] = did_pay[ot].mean() / mean_dorm_p
        sv /= sv.mean()
        season_vec = sv
    else:
        season_vec = season_raw

    max_d = 60
    dorm_grid = np.zeros((2, max_d + 1))
    meta = dict(act_p=act_p.tolist(), act_mu=act_mu, react_mu=react_mu, season_vec=season_vec.tolist())

    if mode in ("golden", "season_3tier", "recent_24m", "trimmed_sev"):
        use_mask = dorm_mask.copy()
        if mode == "recent_24m" and t_end >= 24:
            use_mask = use_mask & (m_full >= t_end - 24)
        if mode == "trimmed_sev":
            r_vals = frac[(d_all >= 6) & did_pay]
            lo, hi = np.percentile(r_vals, [2, 98])
            react_mu = float(r_vals[(r_vals >= lo) & (r_vals <= hi)].mean())
            meta["react_mu"] = react_mu

        obs_sal, obs_d, obs_n, obs_k, obs_s = [], [], [], [], []
        for sal_i in (0, 1):
            for dv in range(6, 46):
                mk = use_mask & (sal_all == bool(sal_i)) & (d_all == dv)
                cnt = int(mk.sum())
                if cnt >= 15:
                    obs_sal.append(sal_i)
                    obs_d.append(dv)
                    obs_n.append(cnt)
                    obs_k.append(int(did_pay[mk].sum()))
                    obs_s.append(float(season_vec[mo_all[mk]].mean()))
        obs_sal = np.array(obs_sal)
        obs_d = np.array(obs_d, dtype=float)
        obs_n = np.array(obs_n, dtype=float)
        obs_k = np.array(obs_k, dtype=float)
        obs_s = np.array(obs_s, dtype=float)

        def nll(theta):
            b0, b1, lp, lw, fl = theta
            if b0 <= 0.001 or b1 <= 0.001 or lw <= 0.12 or fl < 0.0001:
                return 1e12
            sh = np.exp(-0.5 * ((np.log(obs_d) - lp) / lw) ** 2)
            base = np.where(obs_sal == 1, b1, b0)
            p = np.clip((base * sh + fl) * obs_s, 1e-5, 0.85)
            return -float(np.sum(obs_k * np.log(p) + (obs_n - obs_k) * np.log(1.0 - p)))

        res = minimize(nll, [0.02, 0.05, np.log(13.0), 0.45, 0.003], method="Nelder-Mead", options={"maxiter": 3000})
        b0, b1, lp, lw, fl = res.x
        dv_grid = np.arange(max_d + 1, dtype=float)
        sh_grid = np.exp(-0.5 * ((np.log(np.maximum(dv_grid, 1.0)) - lp) / lw) ** 2)
        dorm_grid[0, 6:] = b0 * sh_grid[6:] + fl
        dorm_grid[1, 6:] = b1 * sh_grid[6:] + fl
        meta.update(b_self=float(b0), b_sal=float(b1), peak_d=float(np.exp(lp)), log_w=float(lw), floor=float(fl))

    elif mode == "empirical_bins":
        bins = [(6, 8), (9, 11), (12, 14), (15, 17), (18, 21), (22, 26), (27, 34), (35, 60)]
        for sal_i in (0, 1):
            for lo, hi in bins:
                mk = dorm_mask & (sal_all == bool(sal_i)) & (d_all >= lo) & (d_all <= hi)
                rate = float(did_pay[mk].mean() / max(season_vec[mo_all[mk]].mean(), 0.2)) if mk.sum() > 20 else 0.003
                dorm_grid[sal_i, lo:hi + 1] = rate

    elif mode == "gamma_kernel":
        obs_sal, obs_d, obs_n, obs_k, obs_s = [], [], [], [], []
        for sal_i in (0, 1):
            for dv in range(6, 46):
                mk = dorm_mask & (sal_all == bool(sal_i)) & (d_all == dv)
                if mk.sum() >= 15:
                    obs_sal.append(sal_i); obs_d.append(dv); obs_n.append(mk.sum())
                    obs_k.append(did_pay[mk].sum()); obs_s.append(season_vec[mo_all[mk]].mean())
        obs_sal, obs_d, obs_n, obs_k, obs_s = map(np.array, (obs_sal, obs_d, obs_n, obs_k, obs_s))
        obs_d = obs_d.astype(float)

        def nll_g(th):
            b0, b1, k_sh, scale, fl = th
            if b0 <= 0.001 or b1 <= 0.001 or k_sh <= 1.2 or scale <= 1.0 or fl < 0.0001:
                return 1e12
            mode_d = (k_sh - 1.0) * scale
            sh = ((obs_d / mode_d) ** (k_sh - 1.0)) * np.exp(-(obs_d - mode_d) / scale)
            base = np.where(obs_sal == 1, b1, b0)
            p = np.clip((base * sh + fl) * obs_s, 1e-5, 0.85)
            return -float(np.sum(obs_k * np.log(p) + (obs_n - obs_k) * np.log(1.0 - p)))

        res = minimize(nll_g, [0.02, 0.055, 6.0, 2.5, 0.003], method="Nelder-Mead", options={"maxiter": 3000})
        b0, b1, k_sh, scale, fl = res.x
        mode_d = (k_sh - 1.0) * scale
        dv_grid = np.arange(max_d + 1, dtype=float)
        sh_grid = ((np.maximum(dv_grid, 1.0) / mode_d) ** (k_sh - 1.0)) * np.exp(-(np.maximum(dv_grid, 1.0) - mode_d) / scale)
        dorm_grid[0, 6:] = b0 * sh_grid[6:] + fl
        dorm_grid[1, 6:] = b1 * sh_grid[6:] + fl

    elif mode == "poly_logit":
        mk = dorm_mask
        ld = np.log(d_all[mk].astype(float))
        X = np.column_stack([
            np.ones(mk.sum()), ld, ld**2, ld**3,
            sal_all[mk].astype(float),
            np.log(np.maximum(season_vec[mo_all[mk]], 0.1)),
        ])
        y = did_pay[mk].astype(float)

        def loss_l(beta):
            z = np.clip(X @ beta, -15, 15)
            p = 1.0 / (1.0 + np.exp(-z))
            return -float(np.sum(y * np.log(p + 1e-9) + (1.0 - y) * np.log(1.0 - p + 1e-9))) + 1e-3 * float(np.sum(beta**2))

        res = minimize(loss_l, [-5.0, 2.0, -0.5, 0.02, 1.0, 1.0], method="BFGS")
        beta = res.x
        dv = np.arange(6, max_d + 1, dtype=float)
        ldv = np.log(dv)
        for sal_i in (0, 1):
            Xg = np.column_stack([np.ones_like(dv), ldv, ldv**2, ldv**3, np.full_like(dv, float(sal_i)), np.zeros_like(dv)])
            dorm_grid[sal_i, 6:] = 1.0 / (1.0 + np.exp(-np.clip(Xg @ beta, -15, 15)))

    preds = {}
    for a in data["s1_accounts"]:
        if t_end == 36:
            d_st = a["d_dec26"]
            ok = np.ones(a["n"], dtype=bool)
            start_m = 36
        else:
            d_prev = a["d_mat"][:, t_end - 1]
            p_prev = a["paid_mat"][:, t_end - 1] > 0
            d_st = np.where(d_prev < 0, 0, np.where(p_prev, 0, d_prev + 1))
            ok = d_prev >= 0
            start_m = t_end
        eur = _s1_rollout(a["faces"][ok], a["is_sal"][ok], d_st[ok], act_p, act_mu, dorm_grid, season_vec, react_mu, 12, start_m)
        preds[a["book"]] = 100.0 * eur / float(a["faces"][ok].sum())
    return preds, meta


def eval_s1_shortcuts(data, t_end=36):
    d_list, sal_list, pay_list, frac_list = [], [], [], []
    for a in data["s1_accounts"]:
        dm = a["d_mat"][:, :t_end]
        pm = a["paid_mat"][:, :t_end]
        rows, cols = np.where(dm >= 0)
        d_list.append(dm[rows, cols])
        sal_list.append(a["is_sal"][rows])
        amt = pm[rows, cols]
        pay_list.append(amt > 0)
        frac_list.append(amt / a["faces"][rows])
    d_all = np.concatenate(d_list)
    sal_all = np.concatenate(sal_list)
    did_pay = np.concatenate(pay_list)
    frac = np.concatenate(frac_list)

    act_p = np.array([float(did_pay[d_all == k].mean()) for k in range(6)])
    act_mu = float(frac[(d_all < 6) & did_pay].mean())
    react_mu = float(frac[(d_all >= 6) & did_pay].mean())
    flat_sal_p = float(did_pay[(d_all >= 6) & sal_all].mean())
    flat_self_p = float(did_pay[(d_all >= 6) & (~sal_all)].mean())
    peak_sal_p = float(did_pay[(d_all >= 10) & (d_all <= 15) & sal_all].mean())
    peak_self_p = float(did_pay[(d_all >= 10) & (d_all <= 15) & (~sal_all)].mean())
    cut_p = float(did_pay[(d_all >= 6) & (d_all <= 18)].mean())
    ones_s = np.ones(12)

    out = {k: {} for k in ("direct", "rigorous", "over", "ofs", "cutoff")}
    for a in data["s1_accounts"]:
        b = a["book"]
        if t_end == 36:
            d_st = a["d_dec26"]
            ok = np.ones(a["n"], dtype=bool)
            out["direct"][b] = 100.0 * float(a["paid_mat"][:, 24:36].sum()) / float(a["faces"].sum())
        else:
            d_prev = a["d_mat"][:, t_end - 1]
            p_prev = a["paid_mat"][:, t_end - 1] > 0
            d_st = np.where(d_prev < 0, 0, np.where(p_prev, 0, d_prev + 1))
            ok = d_prev >= 0
            out["direct"][b] = 100.0 * float(a["paid_mat"][ok, t_end - 12:t_end].sum()) / float(a["faces"][ok].sum())

        f_ok, s_ok, d_ok = a["faces"][ok], a["is_sal"][ok], d_st[ok]
        ft = float(f_ok.sum())
        g_zero = np.zeros((2, 61))
        out["rigorous"][b] = 100.0 * _s1_rollout(f_ok, s_ok, d_ok, act_p, act_mu, g_zero, ones_s, react_mu, 12, t_end) / ft
        g_flat = np.zeros((2, 61)); g_flat[0, 6:] = flat_self_p; g_flat[1, 6:] = flat_sal_p
        out["ofs"][b] = 100.0 * _s1_rollout(f_ok, s_ok, d_ok, act_p, act_mu, g_flat, ones_s, react_mu, 12, t_end) / ft
        g_over = np.zeros((2, 61)); g_over[0, 6:] = peak_self_p * 1.35; g_over[1, 6:] = peak_sal_p * 1.35
        out["over"][b] = 100.0 * _s1_rollout(f_ok, s_ok, d_ok, act_p, act_mu, g_over, ones_s, react_mu, 12, t_end) / ft
        g_cut = np.zeros((2, 61)); g_cut[:, 6:19] = cut_p * 0.65
        out["cutoff"][b] = 100.0 * _s1_rollout(f_ok, s_ok, d_ok, act_p, act_mu, g_cut, ones_s, react_mu, 12, t_end) / ft
    return out


def fit_s2(data, mode="golden", t_end=36):
    rows_X, rows_y = [], []
    for cc in sorted(data["s2_cc_gl"]):
        rec = data["s2_cc_gl"][cc]
        if mode == "recent_24m" and t_end >= 24:
            sl = slice(12, t_end)
        elif mode == "recent_12m" and t_end >= 24:
            sl = slice(24, t_end)
        else:
            sl = slice(0, t_end)
        rows_X.append(np.column_stack([rec["stock"][sl], rec["legal"][sl], rec["brk"][sl], rec["xfer"][sl]]))
        rows_y.append(rec["obs_cost"][sl])
    X = np.vstack(rows_X)
    y = np.concatenate(rows_y)

    if mode in ("golden", "recent_24m", "recent_12m"):
        coef = least_squares(lambda p: (X @ p - y) / y, [3.0, 200.0, 120.0, 150.0], bounds=(0.0, np.inf)).x
    elif mode == "ols_nnls":
        coef = least_squares(lambda p: (X @ p - y), [3.0, 200.0, 120.0, 150.0], bounds=(0.0, np.inf)).x
    elif mode == "huber":
        coef = least_squares(lambda p: (X @ p - y) / y, [3.0, 200.0, 120.0, 150.0], bounds=(0.0, np.inf), loss="huber", f_scale=0.08).x
    elif mode == "soft_l1":
        coef = least_squares(lambda p: (X @ p - y) / y, [3.0, 200.0, 120.0, 150.0], bounds=(0.0, np.inf), loss="soft_l1", f_scale=0.08).x
    elif mode == "log_nls":
        coef = least_squares(lambda p: np.log(np.maximum(X @ p, 1.0)) - np.log(y), [3.0, 200.0, 120.0, 150.0], bounds=(0.0, np.inf)).x
    elif mode in ("lad_rel", "lad_mae"):
        # Exact non-negative L1/LAD LP: min sum w_i*(u+_i + u-_i) s.t. X*beta - u+ + u- = y, beta,u+,u- >= 0
        n_obs, k_p = X.shape
        w = (1.0 / y) if mode == "lad_rel" else np.ones(n_obs)
        c_obj = np.concatenate([np.zeros(k_p), w, w])
        A_eq = np.hstack([X, -np.eye(n_obs), np.eye(n_obs)])
        res_lp = linprog(c_obj, A_eq=A_eq, b_eq=y, bounds=(0.0, None), method="highs")
        coef = res_lp.x[:k_p]
    else:
        raise ValueError(mode)

    preds = {}
    for b in data["books"]:
        bm = data["s2_book_monthly"][b]
        x27 = np.array([bm["stock_2027"], bm["legal_2027"], bm["break_2027"], bm["xfer_2027"]], dtype=float)
        preds[b] = 100.0 * float(x27 @ coef) / bm["face_tot"]
    return preds, coef


def eval_s2_shortcuts(data, t_end=36):
    direct_cc_rate = {}
    for cc, rec in data["s2_cc_gl"].items():
        sl = slice(max(0, t_end - 12), t_end)
        direct_cc_rate[cc] = float(rec["obs_cost"][sl].sum() / rec["stock"][sl].sum())

    X_st = np.concatenate([rec["stock"][:t_end] for rec in data["s2_cc_gl"].values()])
    y_gl = np.concatenate([rec["obs_cost"][:t_end] for rec in data["s2_cc_gl"].values()])
    b_st = float(np.sum(X_st * y_gl) / np.sum(X_st**2))

    # One-fact shortcut (ofs_S2): regresses on total raw workflow events (dominated by routine statements & reviews)
    X_ev = np.concatenate([rec["tot_ev"][:t_end] for rec in data["s2_cc_gl"].values()])
    b_ev = float(np.sum(X_ev * y_gl) / np.sum(X_ev**2))

    _, coef_g = fit_s2(data, "golden", t_end=t_end)
    med_rate = float(np.median(list(direct_cc_rate.values())))

    out = {k: {} for k in ("direct", "rigorous", "over", "ofs", "cutoff")}
    for b in data["books"]:
        bm = data["s2_book_monthly"][b]
        ft = bm["face_tot"]
        out["direct"][b] = 100.0 * (direct_cc_rate[bm["cc"]] * bm["stock_2027"]) / ft
        out["rigorous"][b] = 100.0 * (b_st * bm["stock_2027"]) / ft
        # Planned 2027 total raw events incl. routine statement & file-review volume
        avg_rt_ratio = float(bm["review"].sum() / max(bm["stock"].sum(), 1))
        tot_ev_27 = bm["stmt_2027"] + bm["legal_2027"] + bm["break_2027"] + bm["xfer_2027"] + avg_rt_ratio * bm["stock_2027"]
        out["ofs"][b] = 100.0 * (b_ev * tot_ev_27) / ft
        x27 = np.array([bm["stock_2027"], bm["legal_2027"], bm["break_2027"], bm["xfer_2027"]], dtype=float)
        out["over"][b] = 100.0 * (3.2 * coef_g[0] * x27[0] + 1.55 * float(x27[1:] @ coef_g[1:])) / ft
        hi_r = direct_cc_rate[bm["cc"]] * (1.35 if direct_cc_rate[bm["cc"]] > med_rate else 0.90)
        out["cutoff"][b] = 100.0 * (hi_r * bm["stock_2027"]) / ft
    return out, (direct_cc_rate, b_st, b_ev)


def fit_s3(data, mode="golden"):
    rv = data["s3_reviews"]
    cl = data["s3_claims"]
    sev_vals = cl["payout"][cl["paid"]] / cl["cap"][cl["paid"]]
    if mode == "trimmed_sev":
        lo, hi = np.percentile(sev_vals, [5, 95])
        sev_hat = float(sev_vals[(sev_vals >= lo) & (sev_vals <= hi)].mean())
    else:
        sev_hat = float(sev_vals.mean())

    # Single common July 1 2025 break = 18.0 continuous months since 2023-12-31
    if mode in ("common_jul25", "joint_common_jul25", "claims_common_jul25"):
        bm_grid = [18.0]
    elif mode in ("golden", "joint_rev_clm", "weibull_post", "trimmed_sev"):
        bm_grid = [17.0, 18.0, 19.0, 20.0, 21.0]
    else:
        bm_grid = [19.0]
    lam_pre_hat, lam_post_hat, weib_k, bm_sel = {}, {}, {}, {}

    for si, sc in enumerate(SCHEMES):
        m_r = rv["sch_idx"] == si
        m0_r, m1_r, y_r = rv["prev_m"][m_r], rv["month"][m_r], rv["lapsed"][m_r].astype(float)
        if mode in ("joint_rev_clm", "joint_common_jul25"):
            m_c = cl["sch_idx"] == si
            m0 = np.concatenate([m0_r, cl["prev_m"][m_c]])
            m1 = np.concatenate([m1_r, cl["month"][m_c]])
            y = np.concatenate([y_r, (~cl["paid"][m_c]).astype(float)])
        elif mode in ("claims_only", "claims_common_jul25"):
            m_c = cl["sch_idx"] == si
            m0, m1, y = cl["prev_m"][m_c], cl["month"][m_c], (~cl["paid"][m_c]).astype(float)
        elif mode == "post_break_only":
            sel = m0_r >= 18.0
            m0, m1, y = m0_r[sel], m1_r[sel], y_r[sel]
        elif mode == "post_2026_only":
            sel = m0_r >= 24.0
            m0, m1, y = m0_r[sel], m1_r[sel], y_r[sel]
        else:
            m0, m1, y = m0_r, m1_r, y_r

        if mode in ("post_break_only", "post_2026_only"):
            dt_v = np.maximum(m1 - m0, 0.1)
            res = minimize(
                lambda z: -float(np.sum(y * np.log(1.0 - np.exp(-np.exp(z[0]) * dt_v) + 1e-12)
                                        + (1.0 - y) * (-np.exp(z[0]) * dt_v))),
                [np.log(0.05)], method="BFGS",
            )
            lp = float(np.exp(res.x[0]))
            lam_pre_hat[sc], lam_post_hat[sc], weib_k[sc], bm_sel[sc] = lp, lp, 1.0, 19.0
        elif mode == "weibull_post":
            bm_f = 19.0
            dt1 = np.maximum(0.0, np.minimum(m1, bm_f) - m0)
            dt2 = np.maximum(0.0, m1 - np.maximum(m0, bm_f))
            def nll_w(th):
                l1, l2, kw = np.exp(th[0]), np.exp(th[1]), np.clip(th[2], 0.75, 1.35)
                ch = l1 * dt1 + (l2 * dt2) ** kw
                p_l = np.clip(1.0 - np.exp(-ch), 1e-9, 1.0 - 1e-9)
                return -float(np.sum(y * np.log(p_l) + (1.0 - y) * np.log(1.0 - p_l))) + 2.0 * (kw - 1.0)**2
            r = minimize(nll_w, [np.log(0.02), np.log(0.06), 1.0], method="Nelder-Mead")
            lam_pre_hat[sc] = float(np.exp(r.x[0]))
            lam_post_hat[sc] = float(np.exp(r.x[1]))
            weib_k[sc] = float(np.clip(r.x[2], 0.75, 1.35))
            bm_sel[sc] = bm_f
        else:
            best = (1e18, 0.02, 0.06, 19.0)
            for bm in bm_grid:
                bm_f = float(bm)
                dt1 = np.maximum(0.0, np.minimum(m1, bm_f) - m0)
                dt2 = np.maximum(0.0, m1 - np.maximum(m0, bm_f))
                def nll_2(th):
                    l1, l2 = np.exp(th[0]), np.exp(th[1])
                    ch = l1 * dt1 + l2 * dt2
                    p_l = np.clip(1.0 - np.exp(-ch), 1e-9, 1.0 - 1e-9)
                    return -float(np.sum(y * np.log(p_l) + (1.0 - y) * np.log(1.0 - p_l)))
                r = minimize(nll_2, [np.log(0.02), np.log(0.05)], method="BFGS")
                if r.fun < best[0]:
                    best = (r.fun, float(np.exp(r.x[0])), float(np.exp(r.x[1])), bm_f)
            lam_pre_hat[sc], lam_post_hat[sc], weib_k[sc], bm_sel[sc] = best[1], best[2], 1.0, best[3]

    if mode in ("claims_logit_2026", "reviews_logit_2026", "reviews_exp_2026", "claims_exp_2026"):
        def _fit_logit26(dt_a, surv_a):
            Xl = np.column_stack([np.ones_like(dt_a), dt_a])
            def _nll(b):
                z = np.clip(Xl @ b, -20.0, 20.0)
                p = 1.0 / (1.0 + np.exp(-z))
                return -float(np.sum(surv_a * np.log(p + 1e-12) + (1.0 - surv_a) * np.log(1.0 - p + 1e-12)))
            return minimize(_nll, [2.0, -0.1], method="BFGS").x

        def _fit_exp26(dt_a, surv_a):
            def _nll(z):
                lam = np.exp(z[0])
                p = np.clip(np.exp(-lam * dt_a), 1e-12, 1.0 - 1e-12)
                return -float(np.sum(surv_a * np.log(p) + (1.0 - surv_a) * np.log(1.0 - p)))
            return float(np.exp(minimize(_nll, [np.log(0.05)], method="BFGS").x[0]))

        params26 = {}
        for si, sc in enumerate(SCHEMES):
            if mode.startswith("claims"):
                mk = (cl["sch_idx"] == si) & (cl["month"] >= 24.0)
                dt_a, surv_a = cl["dt"][mk], cl["paid"][mk].astype(float)
            else:
                mk = (rv["sch_idx"] == si) & (rv["month"] >= 24.0)
                dt_a, surv_a = rv["dt"][mk], (~rv["lapsed"][mk]).astype(float)
            params26[sc] = _fit_logit26(dt_a, surv_a) if "logit" in mode else _fit_exp26(dt_a, surv_a)

        mean_lag = float(np.mean(np.concatenate([sb["filing_offset"][sb["is_act"]] for sb in data["s3_books"].values()])))
        preds = {}
        for b in data["books"]:
            sb = data["s3_books"][b]
            tot = 0.0
            for i in range(sb["n"]):
                if not sb["is_act"][i]:
                    continue
                sc = SCHEMES[sb["sch_idx"][i]]
                dt_tot = sb["stale_dec26"][i] + sb["filing_offset"][i]
                if "logit" in mode:
                    b0, b1 = params26[sc]
                    p_surv = 1.0 / (1.0 + np.exp(-np.clip(b0 + b1 * dt_tot, -20.0, 20.0)))
                else:
                    p_surv = float(np.exp(-params26[sc] * dt_tot))
                tot += sb["cap_eur"][i] * p_surv * sev_hat
            preds[b] = 100.0 * tot / sb["face_tot"]
        return preds, dict(sev=sev_hat, mean_lag=mean_lag, mode26=mode)

    mean_lag = float(np.mean(np.concatenate([sb["filing_offset"][sb["is_act"]] for sb in data["s3_books"].values()])))
    preds = {}
    for b in data["books"]:
        sb = data["s3_books"][b]
        tot = 0.0
        for i in range(sb["n"]):
            if not sb["is_act"][i]:
                continue
            sc = SCHEMES[sb["sch_idx"][i]]
            bm_use = bm_sel[sc] if mode in ("common_jul25", "joint_common_jul25", "claims_common_jul25") else 19.0
            m0 = 36.0 - sb["stale_dec26"][i]
            m1 = 36.0 + (mean_lag if mode == "mean_lag" else sb["filing_offset"][i])
            dt1 = max(0.0, min(m1, bm_use) - m0)
            dt2 = max(0.0, m1 - max(m0, bm_use))
            ch = lam_pre_hat[sc] * dt1 + (lam_post_hat[sc] * dt2) ** weib_k[sc]
            tot += sb["cap_eur"][i] * np.exp(-ch) * sev_hat
        preds[b] = 100.0 * tot / sb["face_tot"]
    return preds, dict(lam_pre=lam_pre_hat, lam_post=lam_post_hat, sev=sev_hat, bm_sel=bm_sel, mean_lag=mean_lag)


def eval_s3_shortcuts(data):
    rv = data["s3_reviews"]
    cl = data["s3_claims"]
    sev_paid = float((cl["payout"][cl["paid"]] / cl["cap"][cl["paid"]]).mean())
    overall_appr = float(cl["paid"].mean())
    scheme_raw_surv = {sc: float(1.0 - rv["lapsed"][rv["sch_idx"] == i].mean()) for i, sc in enumerate(SCHEMES)}
    post_m = rv["month"] >= 19.0
    scheme_post_surv = {sc: float(1.0 - rv["lapsed"][(rv["sch_idx"] == i) & post_m].mean()) for i, sc in enumerate(SCHEMES)}

    out = {k: {} for k in ("direct", "rigorous", "over", "ofs", "cutoff")}
    for b in data["books"]:
        sb = data["s3_books"][b]
        ft = sb["face_tot"]
        cap = sb["cap_eur"]
        act = sb["is_act"]
        out["direct"][b] = 100.0 * float(cap[act].sum() * sev_paid) / ft
        tot_rig = tot_ofs = tot_over = tot_cut = 0.0
        for i in range(sb["n"]):
            if not act[i]:
                continue
            sc = SCHEMES[sb["sch_idx"][i]]
            tot_rig += cap[i] * scheme_raw_surv[sc] * sev_paid
            tot_ofs += cap[i] * scheme_post_surv[sc] * sev_paid
            tot_over += cap[i] * 0.14 * sev_paid
            tot_cut += cap[i] * (overall_appr if sb["stale_dec26"][i] < 12.0 else 0.0) * sev_paid
        out["rigorous"][b] = 100.0 * tot_rig / ft
        out["ofs"][b] = 100.0 * tot_ofs / ft
        out["over"][b] = 100.0 * tot_over / ft
        out["cutoff"][b] = 100.0 * tot_cut / ft
    return out


def compute_falsification(data):
    books = data["books"]
    actual_2026 = {}
    for a in data["s1_accounts"]:
        ok = a["d_mat"][:, 23] >= 0
        actual_2026[a["book"]] = 100.0 * float(a["paid_mat"][ok, 24:36].sum()) / float(a["faces"][ok].sum())
    p1_g, _ = fit_s1(data, "golden", t_end=24)
    p1_sh = eval_s1_shortcuts(data, t_end=24)

    def mae_b(pred):
        return float(np.mean([abs(pred[b] - actual_2026[b]) for b in books]))

    f1 = dict(golden=mae_b(p1_g), **{k: mae_b(p1_sh[k]) for k in ("direct", "rigorous", "ofs", "cutoff", "over")})

    _, coef24 = fit_s2(data, "golden", t_end=24)
    _, (dir_r24, b_st24, b_ev24) = eval_s2_shortcuts(data, t_end=24)
    med_r24 = float(np.median(list(dir_r24.values())))
    e_map = {k: [] for k in ("golden", "direct", "rigorous", "ofs", "cutoff", "over")}
    for cc, rec in data["s2_cc_gl"].items():
        y26 = rec["obs_cost"][24:36]
        X26 = np.column_stack([rec["stock"][24:36], rec["legal"][24:36], rec["brk"][24:36], rec["xfer"][24:36]])
        ev26 = rec["tot_ev"][24:36]
        e_map["golden"].append(np.abs(X26 @ coef24 - y26) / y26 * 100.0)
        e_map["direct"].append(np.abs(dir_r24[cc] * rec["stock"][24:36] - y26) / y26 * 100.0)
        e_map["rigorous"].append(np.abs(b_st24 * rec["stock"][24:36] - y26) / y26 * 100.0)
        e_map["ofs"].append(np.abs(b_ev24 * ev26 - y26) / y26 * 100.0)
        hi_r = dir_r24[cc] * (1.35 if dir_r24[cc] > med_r24 else 0.90)
        e_map["cutoff"].append(np.abs(hi_r * rec["stock"][24:36] - y26) / y26 * 100.0)
        ov_p = 3.2 * coef24[0] * X26[:, 0] + 1.55 * (X26[:, 1:] @ coef24[1:])
        e_map["over"].append(np.abs(ov_p - y26) / y26 * 100.0)
    f2 = {k: float(np.mean(np.concatenate(v))) for k, v in e_map.items()}

    _, p3 = fit_s3(data, "golden")
    cl = data["s3_claims"]
    rv = data["s3_reviews"]
    m26 = cl["month"] >= 24.0
    bins = [(0.0, 5.0), (5.0, 10.0), (10.0, 15.0), (15.0, 25.0)]
    scheme_raw_surv = {sc: float(1.0 - rv["lapsed"][rv["sch_idx"] == i].mean()) for i, sc in enumerate(SCHEMES)}
    post_m = rv["month"] >= 19.0
    scheme_post_surv = {sc: float(1.0 - rv["lapsed"][(rv["sch_idx"] == i) & post_m].mean()) for i, sc in enumerate(SCHEMES)}
    overall_appr = float(cl["paid"].mean())

    sq = {k: [] for k in ("golden", "direct", "rigorous", "ofs", "cutoff", "over")}
    bm_use = 19.0
    for si, sc in enumerate(SCHEMES):
        for lo, hi in bins:
            mk = m26 & (cl["sch_idx"] == si) & (cl["dt"] >= lo) & (cl["dt"] < hi)
            if mk.sum() < 8:
                continue
            obs_r = 100.0 * float(cl["paid"][mk].mean())
            m0 = cl["prev_m"][mk]
            m1 = cl["month"][mk]
            dt1 = np.maximum(0.0, np.minimum(m1, bm_use) - m0)
            dt2 = np.maximum(0.0, m1 - np.maximum(m0, bm_use))
            pg = 100.0 * float(np.mean(np.exp(-(p3["lam_pre"][sc] * dt1 + p3["lam_post"][sc] * dt2))))
            sq["golden"].append((pg - obs_r) ** 2)
            sq["direct"].append((100.0 - obs_r) ** 2)
            sq["rigorous"].append((100.0 * scheme_raw_surv[sc] - obs_r) ** 2)
            sq["ofs"].append((100.0 * scheme_post_surv[sc] - obs_r) ** 2)
            pc = 100.0 * float(np.mean(np.where(cl["dt"][mk] < 12.0, overall_appr, 0.0)))
            sq["cutoff"].append((pc - obs_r) ** 2)
            sq["over"].append((14.0 - obs_r) ** 2)
    f3 = {k: float(np.sqrt(np.mean(v))) for k, v in sq.items()}

    def comp(k):
        return (f1[k] / f1["golden"] + f2[k] / f2["golden"] + f3[k] / f3["golden"]) / 3.0

    return dict(f1=f1, f2=f2, f3=f3, composite={k: comp(k) for k in f1}, actual_2026=actual_2026)


def combine_books(books, c1, c2, c3):
    return {b: float(c1[b] + c3[b] - c2[b]) for b in books}


def call_of(books, net_map, hurdles):
    return {b: ("Retain" if net_map[b] >= hurdles[b] else "Sell") for b in books}


def solve_all(target_dir=None, dedup=True):
    data = load_pack(target_dir, dedup=dedup)
    books = data["books"]
    hurdles = data["hurdles"]

    s1_gold, s1_meta = fit_s1(data, "golden")
    s2_gold, s2_coef = fit_s2(data, "golden")
    s3_gold, s3_meta = fit_s3(data, "golden")

    s1_sh = eval_s1_shortcuts(data)
    s2_sh, s2_sh_meta = eval_s2_shortcuts(data)
    s3_sh = eval_s3_shortcuts(data)

    s1_modes = ["golden", "season_3tier", "empirical_bins", "gamma_kernel", "poly_logit", "recent_24m", "trimmed_sev"]
    s2_modes = ["golden", "ols_nnls", "huber", "soft_l1", "log_nls", "recent_24m", "recent_12m", "lad_rel", "lad_mae"]
    s3_modes = [
        "golden", "joint_rev_clm", "claims_only", "post_break_only", "post_2026_only",
        "common_jul25", "joint_common_jul25", "claims_common_jul25",
        "weibull_post", "trimmed_sev", "mean_lag",
        "claims_logit_2026", "reviews_logit_2026", "reviews_exp_2026", "claims_exp_2026",
    ]

    s1_vars = {m: (s1_gold if m == "golden" else fit_s1(data, m)[0]) for m in s1_modes}
    s2_vars = {m: (s2_gold if m == "golden" else fit_s2(data, m)[0]) for m in s2_modes}
    s3_vars = {m: (s3_gold if m == "golden" else fit_s3(data, m)[0]) for m in s3_modes}

    # 21 blind variants (golden + 6 S1 + 5 S2 + 6 S3 + 4 joint combinations = 22 incl golden, 21 non-golden variants)
    variants = {}
    for m in s1_modes[1:]:
        variants[f"V_S1_{m}"] = (s1_vars[m], s2_gold, s3_gold)
    for m in s2_modes[1:]:
        variants[f"V_S2_{m}"] = (s1_gold, s2_vars[m], s3_gold)
    for m in s3_modes[1:]:
        variants[f"V_S3_{m}"] = (s1_gold, s2_gold, s3_vars[m])
    variants["V_J1_bins_huber_joint"] = (s1_vars["empirical_bins"], s2_vars["huber"], s3_vars["joint_rev_clm"])
    variants["V_J2_gamma_ols_post"] = (s1_vars["gamma_kernel"], s2_vars["ols_nnls"], s3_vars["post_break_only"])
    variants["V_J3_s3t_soft_weib"] = (s1_vars["season_3tier"], s2_vars["soft_l1"], s3_vars["weibull_post"])
    variants["V_J4_poly_log_trim"] = (s1_vars["poly_logit"], s2_vars["log_nls"], s3_vars["trimmed_sev"])

    gold_net = combine_books(books, s1_gold, s2_gold, s3_gold)
    gold_calls = call_of(books, gold_net, hurdles)

    # Full 7*6*7 = 294 Cartesian combination envelope check
    cart_min = {f"S1_{b}": min(s1_vars[m][b] for m in s1_modes) for b in books}
    cart_max = {f"S1_{b}": max(s1_vars[m][b] for m in s1_modes) for b in books}
    for b in books:
        cart_min[f"S2_{b}"] = min(s2_vars[m][b] for m in s2_modes)
        cart_max[f"S2_{b}"] = max(s2_vars[m][b] for m in s2_modes)
        cart_min[f"S3_{b}"] = min(s3_vars[m][b] for m in s3_modes)
        cart_max[f"S3_{b}"] = max(s3_vars[m][b] for m in s3_modes)
        cart_min[f"NET_{b}"] = cart_min[f"S1_{b}"] + cart_min[f"S3_{b}"] - cart_max[f"S2_{b}"]
        cart_max[f"NET_{b}"] = cart_max[f"S1_{b}"] + cart_max[f"S3_{b}"] - cart_min[f"S2_{b}"]

    cart_flips = 0
    for m1 in s1_modes:
        for m2 in s2_modes:
            for m3 in s3_modes:
                c_net = combine_books(books, s1_vars[m1], s2_vars[m2], s3_vars[m3])
                if call_of(books, c_net, hurdles) != gold_calls:
                    cart_flips += 1

    # Named routes & lattice
    r1, r2, r3 = s1_sh["rigorous"], s2_sh["rigorous"], s3_sh["rigorous"]
    d1, d2, d3 = s1_sh["direct"], s2_sh["direct"], s3_sh["direct"]

    def _blend(a_d, b_d, w):
        return {b: w * a_d[b] + (1.0 - w) * b_d[b] for b in books}

    routes_raw = {
        "golden": (s1_gold, s2_gold, s3_gold),
        "direct": (d1, d2, d3),
        "rigorous": (r1, r2, r3),
        "reflex": (r1, r2, r3),
        "ofs_S1": (s1_sh["ofs"], s2_gold, s3_gold),
        "ofs_S2": (s1_gold, s2_sh["ofs"], s3_gold),
        "ofs_S3": (s1_gold, s2_gold, s3_sh["ofs"]),
        "ofs_all": (s1_sh["ofs"], s2_sh["ofs"], s3_sh["ofs"]),
        "cutoff": (s1_sh["cutoff"], s2_sh["cutoff"], s3_sh["cutoff"]),
        "over_S1": (s1_sh["over"], s2_gold, s3_gold),
        "over_S2": (s1_gold, s2_sh["over"], s3_gold),
        "over_S3": (s1_gold, s2_gold, s3_sh["over"]),
        "generous": (s1_sh["over"], s2_sh["over"], s3_sh["over"]),
        "hedge": (_blend(s1_gold, r1, 0.20), _blend(s2_gold, r2, 0.20), _blend(s3_gold, r3, 0.20)),
        "hedge45": (_blend(s1_gold, r1, 0.45), _blend(s2_gold, r2, 0.45), _blend(s3_gold, r3, 0.45)),
    }
    routes = {}
    for k, (v1, v2, v3) in routes_raw.items():
        nm = combine_books(books, v1, v2, v3)
        routes[k] = dict(s1=v1, s2=v2, s3=v3, net=nm, calls=call_of(books, nm, hurdles))

    lattice = {}
    for lk, l1, l2, l3 in [
        ("none", 0, 0, 0), ("S1", 1, 0, 0), ("S2", 0, 1, 0), ("S3", 0, 0, 1),
        ("S1+S2", 1, 1, 0), ("S1+S3", 1, 0, 1), ("S2+S3", 0, 1, 1), ("S1+S2+S3", 1, 1, 1),
    ]:
        v1 = r1 if l1 else s1_gold
        v2 = r2 if l2 else s2_gold
        v3 = r3 if l3 else s3_gold
        nm = combine_books(books, v1, v2, v3)
        lattice[lk] = dict(s1=v1, s2=v2, s3=v3, net=nm, calls=call_of(books, nm, hurdles))

    fal = compute_falsification(data)

    return dict(
        data=data,
        s1_gold=s1_gold, s2_gold=s2_gold, s3_gold=s3_gold,
        s1_meta=s1_meta, s2_coef=s2_coef.tolist(), s3_meta=s3_meta,
        s2_sh_meta=s2_sh_meta,
        gold_net=gold_net, gold_calls=gold_calls,
        variants={
            k: dict(s1=v[0], s2=v[1], s3=v[2], net=combine_books(books, *v), calls=call_of(books, combine_books(books, *v), hurdles))
            for k, v in variants.items()
        },
        cart_min=cart_min, cart_max=cart_max,
        cart_n=len(s1_modes) * len(s2_modes) * len(s3_modes),
        cart_flips=cart_flips,
        routes=routes,
        lattice=lattice,
        fal=fal,
    )


if __name__ == "__main__":
    res = solve_all()
    d = res["data"]
    print("Controls:", d["controls"])
    for b in d["books"]:
        ln = d["hurdles"][b]
        print(
            f"  {b:10s}: S1={res['s1_gold'][b]:5.2f} | S2={res['s2_gold'][b]:5.2f} | S3={res['s3_gold'][b]:5.2f} "
            f"| Net={res['gold_net'][b]:5.2f} vs {ln:5.2f} ({res['gold_calls'][b]})"
        )
    print(f"Cartesian {res['cart_n']} combos, flips={res['cart_flips']}")
    print("Falsification composite:", {k: round(v, 3) for k, v in res["fal"]["composite"].items()})
