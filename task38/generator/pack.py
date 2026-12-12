#!/usr/bin/env python3
"""task38/generator/pack.py: Build the 11 data/structured/spreadsheet files of the CoralPay
Instant Clearing Pty Ltd FY2027/28 input pack (Architecture v3) directly from core.py (seed 3803).

Core stochastic draws (simulate_s1, simulate_s2, simulate_s3) run in the exact sequence of
core.py with core.SEED = 3803; all non-deciding export texture (disjoint irregular IDs WLT-, END-,
ACC-, mixed AU/ISO dates, duplicate batch rows, distractors, and gateway context logs) uses a
separate RNG stream so frozen core figures reproduce cleanly from the cut CSVs.
"""
import csv
import datetime as dt
import json
import math
import os
import sys

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402
import world as WD  # noqa: E402

if WD.WRITERS_DIR not in sys.path:
    sys.path.insert(0, WD.WRITERS_DIR)
import postprocess  # noqa: E402


def _irregular_ids(rng, prefix, n, start, step_lo=3, step_hi=19, width=7):
    """Generate unique non-constant-step operational IDs (no fixed stride)."""
    steps = rng.integers(step_lo, step_hi + 1, size=n)
    vals = start + np.cumsum(steps)
    return [f"{prefix}{int(v):0{width}d}" for v in vals]


def _fmt_ts_mixed(ts_utc, use_au):
    if use_au:
        return ts_utc.strftime("%d/%m/%Y %H:%M:%S")
    return ts_utc.strftime("%Y-%m-%d %H:%M:%S")


def _fmt_date_mixed(d_obj, use_au):
    if use_au:
        return d_obj.strftime("%d/%m/%Y")
    return d_obj.strftime("%Y-%m-%d")


def _write_csv(path, fieldnames, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def _write_rule_catalogue_json(out_dir):
    """Ship binding FY2027/28 candidate monitoring rule specifications (zero projections)."""
    payload = {
        "catalogue_ref": "CP-NPP-CAT-FY28",
        "organisation": WD.ORG,
        "governing_minute": WD.MINUTE_REF,
        "as_of_date": WD.AS_OF,
        "evaluation_fiscal_year": WD.FY_LABEL,
        "evaluation_window": WD.FY_WINDOW_TEXT,
        "currency": WD.CURRENCY,
        "safeguarding_ceiling_aud_m": float(WD.CEILING_AUD_M),
        "selection_criterion": (
            "Least-disruptive candidate rule with projected annual total unmitigated illicit "
            "outflows strictly below safeguarding_ceiling_aud_m; emergency throttle if none qualifies."
        ),
        "wallet_rails": [
            {"rail": r, "display_name": WD.RAIL_LABELS[r]} for r in WD.RAILS
        ],
        "candidate_rules": [
            {
                "rule_name": rule,
                "disruption_rank": WD.RULE_META[rule]["disruption_rank"],
                "est_annual_alerts": WD.RULE_META[rule]["est_annual_alerts"],
                "control_profile": WD.RULE_META[rule]["control_profile"],
                "velocity_cap_reduction": {
                    r: float(WD.S1_CAP_REDUCTION[rule][r]) for r in WD.RAILS
                },
                "endpoint_api_screening_reduction": {
                    r: float(WD.S2_API_SCREEN_REDUCTION[rule][r]) for r in WD.RAILS
                },
                "disputed_transfer_controls": {
                    r: {
                        "ato_control_eff": float(WD.S3_RULE_CONTROLS[rule][r][0]),
                        "app_scam_control_eff": float(WD.S3_RULE_CONTROLS[rule][r][1]),
                    }
                    for r in WD.RAILS
                },
            }
            for rule in WD.RULES
        ],
    }
    path = os.path.join(out_dir, WD.FILES["rule_json"])
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")


def _write_operating_forecast_xlsx(out_dir):
    """Ship multi-sheet FY2027/28 operating volume workbook via openpyxl + postprocess.py
    (NO 2027 in filename, NO DRAFT_2026, NO crosswalk sheet)."""
    wb = openpyxl.Workbook()
    navy = PatternFill("solid", fgColor="0F2942")
    zebra = PatternFill("solid", fgColor="F5F8FB")
    hi_fill = PatternFill("solid", fgColor="E6F4F1")
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_body = Font(name="Calibri", size=10, color="1E293B")
    f_bold = Font(name="Calibri", size=10, bold=True, color="0F2942")
    thin = Side(style="thin", color="CBD5E1")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    def _fill_sheet(ws, headers, rows, widths, num_fmts=None, hi_rows=None):
        num_fmts = num_fmts or {}
        hi_rows = hi_rows or set()
        for ci, h in enumerate(headers, start=1):
            c = ws.cell(1, ci, h)
            c.font = f_hdr
            c.fill = navy
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = bdr
        ws.row_dimensions[1].height = 24
        for idx, row in enumerate(rows):
            ri = idx + 2
            fill = hi_fill if idx in hi_rows else (zebra if idx % 2 == 1 else None)
            for ci, val in enumerate(row, start=1):
                c = ws.cell(ri, ci, val)
                c.font = f_bold if idx in hi_rows else f_body
                if fill:
                    c.fill = fill
                c.border = bdr
                if ci in num_fmts:
                    c.number_format = num_fmts[ci]
                    c.alignment = Alignment(horizontal="right", vertical="center")
                else:
                    c.alignment = Alignment(horizontal="left", vertical="center")
        for ci, w in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(ci)].width = w
        ws.freeze_panes = "A2"

    # Sheet 1: rail_wallet_forecast
    ws1 = wb.active
    ws1.title = "rail_wallet_forecast"
    cost_centres = {
        "payid_p2p": "CC-AU-114",
        "qr_merchant": "CC-AU-208",
        "outbound_remit": "CC-AU-319",
        "gig_payout": "CC-AU-422",
    }
    rows1 = [
        [
            r,
            WD.RAIL_LABELS[r],
            int(WD.N_WALLETS_HIST),
            int(WD.S1_RAIL_PARAMS[r]["w_fy28"]),
            cost_centres[r],
            "2027-06-24",
        ]
        for r in WD.RAILS
    ]
    _fill_sheet(
        ws1,
        [
            "rail",
            "rail_display_name",
            "active_panel_fy25_fy27_wallets",
            "projected_fy28_active_wallets",
            "cost_centre",
            "signoff_date",
        ],
        rows1,
        [18, 24, 30, 30, 14, 15],
        num_fmts={3: "#,##0", 4: "#,##0"},
    )

    # Sheet 2: endpoint_count_forecast
    ws2 = wb.create_sheet("endpoint_count_forecast")
    gw_clusters = {
        "payid_p2p": "SYD-API-01",
        "qr_merchant": "SYD-API-02",
        "outbound_remit": "MEL-API-01",
        "gig_payout": "MEL-API-02",
    }
    rows2 = [
        [
            r,
            WD.RAIL_LABELS[r],
            int(WD.N_ENDPOINTS_RAIL),
            int(WD.S2_RAIL_PARAMS[r]["e_fy28"]),
            gw_clusters[r],
            WD.PERSONAS["ops"][0],
            "2027-06-26",
        ]
        for r in WD.RAILS
    ]
    _fill_sheet(
        ws2,
        [
            "rail",
            "rail_display_name",
            "active_fy25_fy27_endpoints",
            "projected_fy28_active_endpoints",
            "api_gateway_cluster",
            "owner",
            "signoff_date",
        ],
        rows2,
        [18, 24, 26, 30, 20, 18, 15],
        num_fmts={3: "#,##0", 4: "#,##0"},
    )

    # Sheet 3: dispute_volume_growth
    ws3 = wb.create_sheet("dispute_volume_growth")
    rows3 = [
        [
            r,
            WD.RAIL_LABELS[r],
            int(WD.N_ACCOUNTS_RAIL),
            float(WD.S3_RAIL_PARAMS[r]["growth_fy28"]),
            WD.PERSONAS["treasury"][0],
            "2027-06-27",
        ]
        for r in WD.RAILS
    ]
    _fill_sheet(
        ws3,
        [
            "rail",
            "rail_display_name",
            "active_clearing_accounts_fy25_fy27",
            "fy28_dispute_growth_multiplier",
            "owner",
            "signoff_date",
        ],
        rows3,
        [18, 24, 34, 30, 18, 15],
        num_fmts={3: "#,##0", 4: "0.00"},
    )

    path = os.path.join(out_dir, WD.FILES["forecast_xlsx"])
    wb.save(path)
    c_dt, m_dt = WD.TARGET_STAMPS[WD.FILES["forecast_xlsx"]]
    postprocess.normalize_ooxml(
        path,
        creator=WD.PERSONAS["treasury"][0],
        last_by=WD.PERSONAS["analytics"][0],
        created=WD.iso_z(c_dt),
        modified=WD.iso_z(m_dt),
        title="CoralPay FY2027/28 NPP Operating Volume Forecast",
        excel=True,
        company=WD.ORG,
    )


def _write_step1_files(out_dir, d1, rng_fmt):
    """Write wallet_pkyc_registry_fy25_fy27.csv and pkyc_wallet_reviews_fy25_fy27.csv (WLT-)."""
    states_au = ["NSW", "VIC", "QLD", "WA", "SA", "ACT"]
    state_probs = [0.36, 0.29, 0.16, 0.10, 0.06, 0.03]
    bsb_pool = ["802-985", "923-100", "732-000", "062-000", "083-004", "032-000", "013-006"]
    tiers = ["TIER_1_RETAIL", "TIER_2_ENHANCED", "TIER_3_COMMERCIAL"]
    closed_counts = {
        "payid_p2p": 412,
        "qr_merchant": 537,
        "outbound_remit": 468,
        "gig_payout": 397,
    }
    n_active_total = len(WD.RAILS) * WD.N_WALLETS_HIST
    n_closed_total = sum(closed_counts.values())
    all_wids = _irregular_ids(rng_fmt, "WLT-", n_active_total + n_closed_total, 108410, 3, 21, 8)
    perm_wids = rng_fmt.permutation(len(all_wids))
    all_wids = [all_wids[int(i)] for i in perm_wids]

    wid_map = {}
    registry_rows = []
    pos = 0
    for r in WD.RAILS:
        for idx in range(WD.N_WALLETS_HIST):
            wid = all_wids[pos]
            pos += 1
            wid_map[(r, idx)] = wid
            days_before = int(rng_fmt.integers(4, 1180))
            ob = dt.date(2024, 6, 30) - dt.timedelta(days=days_before)
            st = str(rng_fmt.choice(states_au, p=state_probs))
            bsb = str(rng_fmt.choice(bsb_pool))
            tier = (
                "TIER_3_COMMERCIAL"
                if r == "qr_merchant" and rng_fmt.random() < 0.62
                else (
                    "TIER_2_ENHANCED"
                    if r in ("outbound_remit", "gig_payout") and rng_fmt.random() < 0.55
                    else str(rng_fmt.choice(tiers, p=[0.62, 0.28, 0.10]))
                )
            )
            registry_rows.append({
                "wallet_id": wid,
                "rail": r,
                "panel_status": "ACTIVE_FY25_FY27",
                "onboarded_date": ob.isoformat(),
                "closed_date": "",
                "state_territory": st,
                "bsb_prefix": bsb,
                "kyc_tier": tier,
            })
        for _ in range(closed_counts[r]):
            wid = all_wids[pos]
            pos += 1
            cl_days = int(rng_fmt.integers(3, 620))
            cl_date = dt.date(2024, 6, 30) - dt.timedelta(days=cl_days)
            ob_date = cl_date - dt.timedelta(days=int(rng_fmt.integers(60, 740)))
            registry_rows.append({
                "wallet_id": wid,
                "rail": r,
                "panel_status": "CLOSED_PRE_FY25",
                "onboarded_date": ob_date.isoformat(),
                "closed_date": cl_date.isoformat(),
                "state_territory": str(rng_fmt.choice(states_au, p=state_probs)),
                "bsb_prefix": str(rng_fmt.choice(bsb_pool)),
                "kyc_tier": str(rng_fmt.choice(tiers, p=[0.65, 0.25, 0.10])),
            })

    perm = rng_fmt.permutation(len(registry_rows))
    registry_rows = [registry_rows[int(i)] for i in perm]
    _write_csv(
        os.path.join(out_dir, WD.FILES["registry_csv"]),
        [
            "wallet_id",
            "rail",
            "panel_status",
            "onboarded_date",
            "closed_date",
            "state_territory",
            "bsb_prefix",
            "kyc_tier",
        ],
        registry_rows,
    )

    channels_by_rail = {
        "payid_p2p": (["PAYID_FLAG", "OSKO_VELOCITY", "PERIODIC_SWEEP", "PARTNER_RFI"], [0.38, 0.31, 0.19, 0.12]),
        "qr_merchant": (["MERCHANT_SETTLE", "POS_DISPUTE", "OSKO_VELOCITY", "PERIODIC_SWEEP"], [0.42, 0.28, 0.18, 0.12]),
        "outbound_remit": (["CORRIDOR_SCREEN", "PARTNER_RFI", "PERIODIC_SWEEP", "OSKO_VELOCITY"], [0.36, 0.30, 0.22, 0.12]),
        "gig_payout": (["BATCH_PAYOUT_CHK", "PERIODIC_SWEEP", "PARTNER_RFI", "OSKO_VELOCITY"], [0.39, 0.27, 0.21, 0.13]),
    }

    raw_reviews = []
    for r in WD.RAILS:
        dr = d1[r]
        w_ids = dr["w_ids"]
        r_times = dr["r_times"]
        r_states = dr["r_states"]
        n_rev = len(w_ids)

        t_secs = np.clip(np.rint(r_times * 365.0 * 86400.0).astype(np.int64), 1, WD.HIST_SECONDS - 1)
        for i in range(1, n_rev):
            if w_ids[i] == w_ids[i - 1] and t_secs[i] <= t_secs[i - 1]:
                t_secs[i] = min(int(t_secs[i - 1]) + 1, WD.HIST_SECONDS - 1)

        n_mule = int(np.sum(r_states == 1))
        sigma_ln = 0.22
        target_mean_aud = dr["mean_flow_m"] * 1_000_000.0
        raw_fl = rng_fmt.lognormal(
            math.log(target_mean_aud) - 0.5 * sigma_ln ** 2, sigma_ln, size=n_mule
        )
        scaled_fl = np.round(raw_fl * (target_mean_aud / float(raw_fl.mean())), 2)
        resid = round(target_mean_aud * n_mule - float(np.sum(scaled_fl)), 2)
        scaled_fl[0] = round(float(scaled_fl[0]) + resid, 2)

        ch_names, ch_probs = channels_by_rail[r]
        ch_draws = rng_fmt.choice(ch_names, size=n_rev, p=ch_probs)
        au_flags = rng_fmt.random(n_rev) < 0.37

        mule_pos = 0
        for i in range(n_rev):
            ts_utc = WD.HIST_START_UTC + dt.timedelta(seconds=int(t_secs[i]))
            st = int(r_states[i])
            if st == 1:
                fl_str = f"{scaled_fl[mule_pos]:.2f}"
                mule_pos += 1
                st_label = "ACTIVE_MULE"
            else:
                fl_str = ""
                st_label = "STANDARD"
            raw_reviews.append((
                int(t_secs[i]),
                wid_map[(r, int(w_ids[i]))],
                r,
                _fmt_ts_mixed(ts_utc, bool(au_flags[i])),
                st_label,
                fl_str,
                str(ch_draws[i]),
            ))

    raw_reviews.sort(key=lambda x: (x[0], x[1]))
    n_uniq_rev = len(raw_reviews)
    rev_ids = _irregular_ids(rng_fmt, "PKR-", n_uniq_rev, 24070112, 3, 23, 9)

    review_rows = []
    for i, rec in enumerate(raw_reviews):
        review_rows.append({
            "review_id": rev_ids[i],
            "wallet_id": rec[1],
            "rail": rec[2],
            "review_timestamp": rec[3],
            "verified_state": rec[4],
            "verified_annual_illicit_aud": rec[5],
            "trigger_channel": rec[6],
        })

    n_dup_rev = int(round(0.012 * n_uniq_rev))
    dup_indices = rng_fmt.choice(n_uniq_rev, size=n_dup_rev, replace=False)
    for idx in dup_indices:
        review_rows.append(dict(review_rows[int(idx)]))

    dup_order = np.concatenate([
        np.arange(n_uniq_rev, dtype=float),
        dup_indices.astype(float) + rng_fmt.uniform(0.2, 45.0, size=n_dup_rev),
    ])
    final_idx = np.argsort(dup_order, kind="mergesort")
    review_rows = [review_rows[int(i)] for i in final_idx]

    _write_csv(
        os.path.join(out_dir, WD.FILES["reviews_csv"]),
        [
            "review_id",
            "wallet_id",
            "rail",
            "review_timestamp",
            "verified_state",
            "verified_annual_illicit_aud",
            "trigger_channel",
        ],
        review_rows,
    )
    return {
        "registry_total": len(registry_rows),
        "registry_active": n_active_total,
        "registry_closed_pre_fy25": n_closed_total,
        "reviews_total": len(review_rows),
        "reviews_unique": n_uniq_rev,
        "reviews_dups": n_dup_rev,
    }


def _write_step2_files(out_dir, d2, rng_fmt):
    """Write endpoint_security_audits_fy25_fy27.csv and endpoint_weekly_claims_fy25_fy27.csv (END-).
    Strictly ZERO tier, cadence, remediation_reset, is_audit, tau, or scam_split columns."""
    n_ep_total = len(WD.RAILS) * WD.N_ENDPOINTS_RAIL
    all_eids = _irregular_ids(rng_fmt, "END-", n_ep_total, 410900, 5, 29, 7)
    # Randomly permute END- IDs across all rails and cadence cohorts so numeric ID never reveals cohort!
    perm_e = rng_fmt.permutation(n_ep_total)
    all_eids = [all_eids[int(i)] for i in perm_e]

    eid_map = {}
    pos = 0
    for r in WD.RAILS:
        for ei in range(WD.N_ENDPOINTS_RAIL):
            eid_map[(r, ei)] = all_eids[pos]
            pos += 1

    week_dates = [WD.HIST_START_DATE + dt.timedelta(days=7 * w) for w in range(WD.W_S2)]
    audit_teams = ["SYD-SEC-01", "SYD-SEC-02", "MEL-SEC-01", "MEL-SEC-02", "BNE-SEC-01"]
    team_probs = [0.27, 0.23, 0.22, 0.18, 0.10]

    # 1. Periodic forensic endpoint security audits
    raw_audits = []
    for r in WD.RAILS:
        dr = d2[r]
        is_aud = dr["is_audit"]
        s_aud = dr["S_audit_obs"]
        for ei in range(WD.N_ENDPOINTS_RAIL):
            eid = eid_map[(r, ei)]
            aud_wks = np.where(is_aud[ei])[0]
            for w in aud_wks:
                w_int = int(w)
                raw_audits.append((
                    w_int,
                    eid,
                    r,
                    week_dates[w_int],
                    round(float(s_aud[ei, w_int]), 2),
                ))

    raw_audits.sort(key=lambda x: (x[0], x[1]))
    n_uniq_aud = len(raw_audits)
    aud_ids = _irregular_ids(rng_fmt, "ESA-", n_uniq_aud, 712040, 3, 21, 8)
    au_flags = rng_fmt.random(n_uniq_aud) < 0.36
    teams_draw = rng_fmt.choice(audit_teams, size=n_uniq_aud, p=team_probs)

    audit_rows = []
    for i, rec in enumerate(raw_audits):
        audit_rows.append({
            "audit_id": aud_ids[i],
            "endpoint_id": rec[1],
            "rail": rec[2],
            "audit_week_start": _fmt_date_mixed(rec[3], bool(au_flags[i])),
            "week_idx": rec[0],
            "verified_compromised_scam_aud": f"{rec[4]:.2f}",
            "audit_team_ref": str(teams_draw[i]),
        })

    n_dup_aud = int(round(0.014 * n_uniq_aud))
    dup_aidx = rng_fmt.choice(n_uniq_aud, size=n_dup_aud, replace=False)
    for idx in dup_aidx:
        audit_rows.append(dict(audit_rows[int(idx)]))
    a_ord = np.concatenate([
        np.arange(n_uniq_aud, dtype=float),
        dup_aidx.astype(float) + rng_fmt.uniform(0.3, 24.0, size=n_dup_aud),
    ])
    audit_rows = [audit_rows[int(i)] for i in np.argsort(a_ord, kind="mergesort")]

    _write_csv(
        os.path.join(out_dir, WD.FILES["ep_audits_csv"]),
        [
            "audit_id",
            "endpoint_id",
            "rail",
            "audit_week_start",
            "week_idx",
            "verified_compromised_scam_aud",
            "audit_team_ref",
        ],
        audit_rows,
    )

    # 2. Continuous weekly commercial-endpoint claims and settlement ledger (640 x 156 = 99,840 unique)
    raw_claims = []
    for r in WD.RAILS:
        dr = d2[r]
        U = dr["U_obs"]
        vol = dr["vol_obs"]
        bd = dr["bill_disp"]
        for ei in range(WD.N_ENDPOINTS_RAIL):
            eid = eid_map[(r, ei)]
            for w in range(WD.W_S2):
                raw_claims.append((
                    w,
                    eid,
                    r,
                    week_dates[w].isoformat(),
                    round(float(U[ei, w]), 2),
                    round(float(vol[ei, w]), 2),
                    round(float(bd[ei, w]), 2),
                ))

    raw_claims.sort(key=lambda x: (x[0], x[1]))
    n_uniq_cl = len(raw_claims)
    cl_ids = _irregular_ids(rng_fmt, "EWC-", n_uniq_cl, 1840200, 3, 23, 9)

    claim_rows = []
    for i, rec in enumerate(raw_claims):
        claim_rows.append({
            "claim_week_id": cl_ids[i],
            "endpoint_id": rec[1],
            "rail": rec[2],
            "week_start_date": rec[3],
            "week_idx": rec[0],
            "total_unauth_claims_aud": f"{rec[4]:.2f}",
            "settled_volume_aud": f"{rec[5]:.2f}",
            "billing_disputes_aud": f"{rec[6]:.2f}",
        })

    n_dup_cl = int(round(0.011 * n_uniq_cl))
    dup_cidx = rng_fmt.choice(n_uniq_cl, size=n_dup_cl, replace=False)
    for idx in dup_cidx:
        claim_rows.append(dict(claim_rows[int(idx)]))
    c_ord = np.concatenate([
        np.arange(n_uniq_cl, dtype=float),
        dup_cidx.astype(float) + rng_fmt.uniform(0.2, 40.0, size=n_dup_cl),
    ])
    claim_rows = [claim_rows[int(i)] for i in np.argsort(c_ord, kind="mergesort")]

    _write_csv(
        os.path.join(out_dir, WD.FILES["ep_claims_csv"]),
        [
            "claim_week_id",
            "endpoint_id",
            "rail",
            "week_start_date",
            "week_idx",
            "total_unauth_claims_aud",
            "settled_volume_aud",
            "billing_disputes_aud",
        ],
        claim_rows,
    )
    return {
        "audits_total": len(audit_rows),
        "audits_unique": n_uniq_aud,
        "audits_dups": n_dup_aud,
        "claims_total": len(claim_rows),
        "claims_unique": n_uniq_cl,
        "claims_dups": n_dup_cl,
    }


def _split_amount_into_claims(rng_fmt, total_aud):
    """Split a positive account-quarter reported total into realistic individual disputed transfer
    amounts summing identically to round(total_aud, 2) to the exact cent."""
    tot_cents = int(round(total_aud * 100.0))
    if tot_cents <= 0:
        return []
    # Average individual disputed transfer ~$3,200-$3,600 (matches ~28k-29k total rows)
    est_k = max(1, int(round(total_aud / 3550.0)))
    if est_k == 1 or tot_cents < 60000:
        return [tot_cents / 100.0]
    weights = rng_fmt.gamma(2.2, 1.0, size=est_k)
    weights /= float(np.sum(weights))
    parts = np.maximum(np.rint(weights * tot_cents).astype(np.int64), 10000)
    diff = tot_cents - int(np.sum(parts))
    # Adjust largest piece by residual cents so sum is exact to the cent
    idx_max = int(np.argmax(parts))
    if parts[idx_max] + diff >= 10000:
        parts[idx_max] += diff
    else:
        return [tot_cents / 100.0]
    return [int(c) / 100.0 for c in parts]


def _write_step3_files(out_dir, d3, rng_fmt):
    """Write npp_disputed_transfers_fy25_fy27.csv and account_auth_posture_fy25_fy27.csv (ACC-).
    Strictly ZERO ground-truth fraud-type, anomalous_logins, fido2_flag, or target loss columns."""
    n_acc_total = len(WD.RAILS) * WD.N_ACCOUNTS_RAIL
    all_aids = _irregular_ids(rng_fmt, "ACC-", n_acc_total, 7120400, 3, 23, 8)
    perm_a = rng_fmt.permutation(n_acc_total)
    all_aids = [all_aids[int(i)] for i in perm_a]

    aid_map = {}
    pos = 0
    for r in WD.RAILS:
        for ai in range(WD.N_ACCOUNTS_RAIL):
            aid_map[(r, ai)] = all_aids[pos]
            pos += 1

    # 1. Quarterly authentication posture telemetry (6,000 x 12 = 72,000 unique rows)
    raw_posture = []
    for r in WD.RAILS:
        dr = d3[r]
        V = dr["V_iq"]
        x = dr["x_iq"]
        # Benign realistic operational telemetry columns (zero leakage, realistic noise)
        lat_ms = np.clip(205.0 + 42.0 * x + rng_fmt.normal(0.0, 38.0, size=V.shape), 88.0, 560.0)
        mfa_cnt = np.maximum(
            3,
            np.rint((V / 4800.0) * rng_fmt.lognormal(0.0, 0.45, size=V.shape)).astype(np.int64),
        )
        dev_cnt = np.clip(
            1 + rng_fmt.poisson(1.15 + 0.35 * np.log1p(V / 500000.0)),
            1,
            8,
        )
        for q in range(WD.Q_S3):
            qid = WD.QUARTER_IDS[q]
            for ai in range(WD.N_ACCOUNTS_RAIL):
                aid = aid_map[(r, ai)]
                x_val = float(x[ai, q])
                raw_posture.append((
                    q,
                    aid,
                    r,
                    qid,
                    round(float(V[ai, q]), 2),
                    0.0 if x_val == 0.0 else round(x_val, 4),
                    round(float(lat_ms[ai, q]), 1),
                    int(mfa_cnt[ai, q]),
                    int(dev_cnt[ai, q]),
                ))

    raw_posture.sort(key=lambda rec: (rec[0], rec[1]))
    n_uniq_pos = len(raw_posture)
    pos_ids = _irregular_ids(rng_fmt, "AAP-", n_uniq_pos, 3204100, 3, 21, 9)

    posture_rows = []
    for i, rec in enumerate(raw_posture):
        posture_rows.append({
            "posture_id": pos_ids[i],
            "account_id": rec[1],
            "rail": rec[2],
            "quarter_id": rec[3],
            "quarterly_npp_outflow_aud": f"{rec[4]:.2f}",
            "legacy_sms_session_share": f"{rec[5]:.4f}",
            "avg_auth_latency_ms": f"{rec[6]:.1f}",
            "mfa_challenge_count": rec[7],
            "registered_device_count": rec[8],
        })

    n_dup_pos = int(round(0.010 * n_uniq_pos))
    dup_pidx = rng_fmt.choice(n_uniq_pos, size=n_dup_pos, replace=False)
    for idx in dup_pidx:
        posture_rows.append(dict(posture_rows[int(idx)]))
    p_ord = np.concatenate([
        np.arange(n_uniq_pos, dtype=float),
        dup_pidx.astype(float) + rng_fmt.uniform(0.3, 35.0, size=n_dup_pos),
    ])
    posture_rows = [posture_rows[int(i)] for i in np.argsort(p_ord, kind="mergesort")]

    _write_csv(
        os.path.join(out_dir, WD.FILES["auth_posture_csv"]),
        [
            "posture_id",
            "account_id",
            "rail",
            "quarter_id",
            "quarterly_npp_outflow_aud",
            "legacy_sms_session_share",
            "avg_auth_latency_ms",
            "mfa_challenge_count",
            "registered_device_count",
        ],
        posture_rows,
    )

    # 2. Confirmed disputed instant-transfer customer claims (exact cent-level sum to y_rep_ato, y_rep_scam)
    raw_disputes = []
    for r in WD.RAILS:
        dr = d3[r]
        y_ra = dr["y_rep_ato"]
        y_rs = dr["y_rep_scam"]
        for q, (qid, q_start, q_end) in enumerate(WD.QUARTERS):
            q_days = (q_end - q_start).days + 1
            for ai in range(WD.N_ACCOUNTS_RAIL):
                aid = aid_map[(r, ai)]
                val_ato = float(y_ra[ai, q])
                if val_ato > 0.005:
                    for amt in _split_amount_into_claims(rng_fmt, val_ato):
                        d_off = int(rng_fmt.integers(0, q_days))
                        c_date = q_start + dt.timedelta(days=d_off)
                        raw_disputes.append((c_date, aid, r, qid, amt, "UNAUTHORISED_ATO"))
                val_scam = float(y_rs[ai, q])
                if val_scam > 0.005:
                    for amt in _split_amount_into_claims(rng_fmt, val_scam):
                        d_off = int(rng_fmt.integers(0, q_days))
                        c_date = q_start + dt.timedelta(days=d_off)
                        raw_disputes.append((c_date, aid, r, qid, amt, "COACHED_APP_SCAM"))

    raw_disputes.sort(key=lambda rec: (rec[0], rec[1], rec[5]))
    n_uniq_disp = len(raw_disputes)
    disp_ids = _irregular_ids(rng_fmt, "DTC-", n_uniq_disp, 5109200, 3, 21, 9)
    au_flags = rng_fmt.random(n_uniq_disp) < 0.36

    dispute_rows = []
    for i, rec in enumerate(raw_disputes):
        dispute_rows.append({
            "claim_id": disp_ids[i],
            "account_id": rec[1],
            "rail": rec[2],
            "claim_date": _fmt_date_mixed(rec[0], bool(au_flags[i])),
            "quarter_id": rec[3],
            "amount_aud": f"{rec[4]:.2f}",
            "claimant_reported_type": rec[5],
        })

    n_dup_disp = int(round(0.013 * n_uniq_disp))
    dup_didx = rng_fmt.choice(n_uniq_disp, size=n_dup_disp, replace=False)
    for idx in dup_didx:
        dispute_rows.append(dict(dispute_rows[int(idx)]))
    d_ord = np.concatenate([
        np.arange(n_uniq_disp, dtype=float),
        dup_didx.astype(float) + rng_fmt.uniform(0.3, 30.0, size=n_dup_disp),
    ])
    dispute_rows = [dispute_rows[int(i)] for i in np.argsort(d_ord, kind="mergesort")]

    _write_csv(
        os.path.join(out_dir, WD.FILES["disputes_csv"]),
        [
            "claim_id",
            "account_id",
            "rail",
            "claim_date",
            "quarter_id",
            "amount_aud",
            "claimant_reported_type",
        ],
        dispute_rows,
    )
    return {
        "disputes_total": len(dispute_rows),
        "disputes_unique": n_uniq_disp,
        "disputes_dups": n_dup_disp,
        "posture_total": len(posture_rows),
        "posture_unique": n_uniq_pos,
        "posture_dups": n_dup_pos,
    }


def _write_context_and_distractors(out_dir, rng_fmt):
    """Write gateway context artifact and the two unlabelled corporate distractors."""
    # 1. Context artifact: npp_gateway_availability_log_fy25_fy27.csv (144 rows: 36 months x 4 rails)
    gw_rows = []
    base_msgs = {"payid_p2p": 4820.0, "qr_merchant": 7640.0, "outbound_remit": 1390.0, "gig_payout": 1950.0}
    base_lat = {"payid_p2p": 465.0, "qr_merchant": 420.0, "outbound_remit": 610.0, "gig_payout": 530.0}
    y, m = 2024, 7
    for step_m in range(36):
        next_y, next_m = (y + 1, 1) if m == 12 else (y, m + 1)
        m_end = dt.date(next_y, next_m, 1) - dt.timedelta(days=1)
        season = 1.0 + 0.08 * math.sin(2.0 * math.pi * (m - 3) / 12.0)
        trend = 1.0 + 0.009 * step_m
        for r in WD.RAILS:
            uptime = round(float(np.clip(99.972 + rng_fmt.normal(0.0, 0.014), 99.912, 99.999)), 3)
            p99 = round(float(max(340.0, base_lat[r] + rng_fmt.normal(0.0, 28.0) - 0.8 * step_m)), 1)
            msgs_k = round(float(base_msgs[r] * trend * season * rng_fmt.uniform(0.95, 1.06)), 1)
            maint = int(rng_fmt.choice([0, 0, 15, 20, 30, 45], p=[0.42, 0.18, 0.14, 0.12, 0.09, 0.05]))
            gw_rows.append({
                "month_end_date": m_end.isoformat(),
                "rail": r,
                "gateway_uptime_pct": f"{uptime:.3f}",
                "osko_p99_latency_ms": f"{p99:.1f}",
                "settled_messages_k": f"{msgs_k:.1f}",
                "planned_maintenance_mins": maint,
            })
        y, m = next_y, next_m
    _write_csv(
        os.path.join(out_dir, WD.FILES["gateway_csv"]),
        [
            "month_end_date",
            "rail",
            "gateway_uptime_pct",
            "osko_p99_latency_ms",
            "settled_messages_k",
            "planned_maintenance_mins",
        ],
        gw_rows,
    )

    # 2. Unlabelled distractor #1: sydney_office_occupancy_fy27.csv (~522 rows: FY26/27 business days x 2 sites)
    occ_rows = []
    sites = [
        ("Sydney_Barangaroo", 312, 0.72),
        ("Melbourne_Docklands", 184, 0.68),
    ]
    dow_mult = {0: 0.74, 1: 0.91, 2: 0.94, 3: 0.89, 4: 0.56}
    cur_d = dt.date(2026, 7, 1)
    end_d = dt.date(2027, 6, 30)
    while cur_d <= end_d:
        if cur_d.weekday() < 5:
            hol = 0.62 if (cur_d.month == 12 and cur_d.day >= 22) or (cur_d.month == 1 and cur_d.day <= 10) else 1.0
            for site, roster_base, att_base in sites:
                roster = roster_base + int((cur_d - dt.date(2026, 7, 1)).days // 45) * (2 if "Sydney" in site else 1)
                expected = roster * att_base * dow_mult[cur_d.weekday()] * hol
                badge_in = max(18, min(roster, int(round(expected + rng_fmt.normal(0.0, 9.5)))))
                visitors = max(0, int(rng_fmt.poisson(6.5 if "Sydney" in site else 3.8)))
                room_util = round(float(np.clip(100.0 * (badge_in / float(roster)) * rng_fmt.uniform(0.84, 1.08), 12.0, 96.5)), 1)
                occ_rows.append({
                    "business_date": cur_d.isoformat(),
                    "office_site": site,
                    "staff_headcount_rostered": roster,
                    "badge_in_count": badge_in,
                    "visitor_passes": visitors,
                    "meeting_room_util_pct": f"{room_util:.1f}",
                })
        cur_d += dt.timedelta(days=1)
    _write_csv(
        os.path.join(out_dir, WD.FILES["office_csv"]),
        [
            "business_date",
            "office_site",
            "staff_headcount_rostered",
            "badge_in_count",
            "visitor_passes",
            "meeting_room_util_pct",
        ],
        occ_rows,
    )

    # 3. Unlabelled distractor #2: npp_settlement_fee_rebates_fy27.csv (840 rows: 12 months FY26/27 x 70 corridors)
    reb_rows = []
    corridors = _irregular_ids(rng_fmt, "CORR_AU_", 70, 1020, 3, 17, 4)
    fee_tiers = ["TIER_A_DOMESTIC", "TIER_B_OSKO", "TIER_C_MANDATE"]
    corr_tiers = [str(rng_fmt.choice(fee_tiers, p=[0.46, 0.34, 0.20])) for _ in corridors]
    y, m = 2026, 7
    for step_m in range(12):
        next_y, next_m = (y + 1, 1) if m == 12 else (y, m + 1)
        m_end = dt.date(next_y, next_m, 1) - dt.timedelta(days=1)
        for ci, corr in enumerate(corridors):
            tier = corr_tiers[ci]
            batches = int(rng_fmt.integers(140, 1890))
            gross_fee = round(float(batches * rng_fmt.uniform(14.5, 42.8)), 2)
            rebate = round(float(gross_fee * rng_fmt.uniform(0.065, 0.165)), 2)
            sweep = round(float(rng_fmt.lognormal(12.2, 0.55)), 2)
            reb_rows.append({
                "month_end_date": m_end.isoformat(),
                "corridor_code": corr,
                "fee_tier": tier,
                "settled_batch_count": batches,
                "gross_scheme_fee_aud": f"{gross_fee:.2f}",
                "volume_rebate_aud": f"{rebate:.2f}",
                "liquidity_sweep_aud": f"{sweep:.2f}",
            })
        y, m = next_y, next_m
    _write_csv(
        os.path.join(out_dir, WD.FILES["rebates_csv"]),
        [
            "month_end_date",
            "corridor_code",
            "fee_tier",
            "settled_batch_count",
            "gross_scheme_fee_aud",
            "volume_rebate_aud",
            "liquidity_sweep_aud",
        ],
        reb_rows,
    )
    return {
        "gateway_rows": len(gw_rows),
        "office_rows": len(occ_rows),
        "rebates_rows": len(reb_rows),
    }


def build_pack(out_dir=WD.TARGET_DIR):
    """Run core.py's exact seeded simulations and materialize all 11 non-PDF pack files."""
    os.makedirs(out_dir, exist_ok=True)
    rng_core = np.random.default_rng(WD.SEED)
    d1, _t1, _ = core.simulate_s1(rng_core)
    d2, _t2, _ = core.simulate_s2(rng_core)
    d3, _t3, _, _ = core.simulate_s3(rng_core)

    rng_fmt = np.random.default_rng(WD.PACK_FMT_SEED)
    _write_rule_catalogue_json(out_dir)
    _write_operating_forecast_xlsx(out_dir)
    s1_info = _write_step1_files(out_dir, d1, rng_fmt)
    s2_info = _write_step2_files(out_dir, d2, rng_fmt)
    s3_info = _write_step3_files(out_dir, d3, rng_fmt)
    ctx_info = _write_context_and_distractors(out_dir, rng_fmt)
    return {"s1": s1_info, "s2": s2_info, "s3": s3_info, "ctx": ctx_info}


if __name__ == "__main__":
    info = build_pack()
    print(json.dumps(info, indent=2))
