#!/usr/bin/env python3
"""task38/generator/pack.py: Build the 11 data/structured/spreadsheet files of the CoralPay
Instant Clearing Pty Ltd FY2027/28 input pack directly from task38/generator/core.py (seed 3802).

Core stochastic draws (simulate_s1, simulate_s2, simulate_s3) run in the exact sequence of
core.py with core.SEED = 3802; all non-deciding export texture (IDs, mixed AU/ISO dates,
duplicate batch rows, distractors, and gateway context logs) uses a separate RNG stream so
frozen core figures are preserved cleanly.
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
        "selection_criterion": "Least-disruptive candidate rule with projected annual total unmitigated illicit outflows strictly below safeguarding_ceiling_aud_m; emergency throttle if none qualifies.",
        "breaker_effectiveness": {
            "originating_rail_interception": float(WD.ALPHA_ORIG),
            "downstream_only_interception": float(WD.ALPHA_DOWN),
        },
        "wallet_rails": [
            {"rail": r, "display_name": WD.RAIL_LABELS[r]} for r in WD.RAILS
        ],
        "labelling_feeds": [
            {
                "feed_id": f,
                "display_name": WD.FEED_LABELS[f],
                "deployment_status": "HISTORICAL_PRODUCTION" if f in WD.HIST_FEEDS else "PROPOSED_FY28",
            }
            for f in WD.FEEDS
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
                "retraining_pool_records": {
                    f: int(n) for f, n in WD.S2_RULE_POOLS[rule].items()
                },
                "circuit_breaker_rails": sorted(WD.S3_RULE_BREAKERS[rule]),
            }
            for rule in WD.RULES
        ],
    }
    path = os.path.join(out_dir, WD.FILES["rule_json"])
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")


def _write_operating_forecast_xlsx(out_dir):
    """Ship multi-sheet FY2027/28 operating volume workbook via openpyxl + postprocess.py."""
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

    # Sheet 2: scam_exposure_baseline
    ws2 = wb.create_sheet("scam_exposure_baseline")
    rows2 = [
        ["FY2024/25", "REALIZED_HISTORICAL", 46.8, "AUD", "Treasury Ops", "2025-07-18"],
        ["FY2025/26", "REALIZED_HISTORICAL", 52.4, "AUD", "Treasury Ops", "2026-07-16"],
        ["FY2026/27", "REALIZED_HISTORICAL", 56.9, "AUD", "Treasury Ops", "2027-06-25"],
        ["FY2027/28", "APPROVED_FY28_BASELINE", float(WD.G_SCAM_FY28_AUD_M), "AUD", WD.PERSONAS["treasury"][0], "2027-06-27"],
    ]
    _fill_sheet(
        ws2,
        [
            "fiscal_year",
            "baseline_status",
            "gross_scam_ato_exposure_aud_m",
            "currency",
            "owner",
            "signoff_date",
        ],
        rows2,
        [14, 26, 30, 11, 20, 15],
        num_fmts={3: "0.0"},
        hi_rows={3},
    )

    # Sheet 3: cascade_volume_growth
    ws3 = wb.create_sheet("cascade_volume_growth")
    sett_growth = {
        "payid_p2p": 11.4,
        "qr_merchant": 9.8,
        "outbound_remit": 17.6,
        "gig_payout": 14.9,
    }
    rows3 = [
        [
            r,
            WD.RAIL_LABELS[r],
            float(WD.S3_GROWTH_FY28[r]),
            float(sett_growth[r]),
            "2027-06-27",
        ]
        for r in WD.RAILS
    ]
    _fill_sheet(
        ws3,
        [
            "rail",
            "rail_display_name",
            "fy28_cascade_growth_multiplier",
            "projected_settlement_growth_pct",
            "signoff_date",
        ],
        rows3,
        [18, 24, 30, 30, 15],
        num_fmts={3: "0.00", 4: "0.0"},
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
    """Write wallet_pkyc_registry_fy25_fy27.csv and pkyc_wallet_reviews_fy25_fy27.csv."""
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
    all_wids = _irregular_ids(rng_fmt, "WLT", n_active_total + n_closed_total, 108410, 3, 21, 8)

    # Map (rail, local_idx) -> wallet_id
    wid_map = {}
    registry_rows = []
    pos = 0
    for r in WD.RAILS:
        # Active wallets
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
                else ("TIER_2_ENHANCED" if r in ("outbound_remit", "gig_payout") and rng_fmt.random() < 0.55 else str(rng_fmt.choice(tiers, p=[0.62, 0.28, 0.10])))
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
        # Pre-FY25 closed wallets excluded from active panel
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

    # Shuffle registry rows so ordering is never alphabetical or rail-grouped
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

    # Event-triggered pKYC wallet reviews from d1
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

        # Convert exact continuous years in [0, 3.0) to integer UTC seconds in [1, HIST_SECONDS - 1]
        t_secs = np.clip(np.rint(r_times * 365.0 * 86400.0).astype(np.int64), 1, WD.HIST_SECONDS - 1)
        # Ensure strictly increasing timestamps within each wallet (in case two reviews round to same second)
        for i in range(1, n_rev):
            if w_ids[i] == w_ids[i - 1] and t_secs[i] <= t_secs[i - 1]:
                t_secs[i] = min(int(t_secs[i - 1]) + 1, WD.HIST_SECONDS - 1)

        # Draw per-review annualised illicit AUD for ACTIVE_MULE reviews matching d1[r]["mean_flow_m"]
        n_mule = int(np.sum(r_states == 1))
        sigma_ln = 0.22
        target_mean_aud = dr["mean_flow_m"] * 1_000_000.0
        raw_fl = rng_fmt.lognormal(
            math.log(target_mean_aud) - 0.5 * sigma_ln ** 2, sigma_ln, size=n_mule
        )
        scaled_fl = np.round(raw_fl * (target_mean_aud / float(raw_fl.mean())), 2)
        # Adjust single element by residual cents so sample mean equals target_mean_aud to < 1e-6 AUD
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

    # Sort chronologically by timestamp (natural operational log order), assign non-constant-step review_ids
    raw_reviews.sort(key=lambda x: (x[0], x[1]))
    n_uniq_rev = len(raw_reviews)
    rev_ids = _irregular_ids(rng_fmt, "PKR", n_uniq_rev, 24070112, 3, 23, 9)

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

    # Inject ~1.2% exact duplicate batch retransmission rows (non-deciding Layer-1 hygiene)
    n_dup_rev = int(round(0.012 * n_uniq_rev))
    dup_indices = rng_fmt.choice(n_uniq_rev, size=n_dup_rev, replace=False)
    for idx in dup_indices:
        review_rows.append(dict(review_rows[int(idx)]))

    # Mix duplicates back into realistic near-chronological batch order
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


def _build_concordance_block(rng_fmt, fa, fb, n_pairs, n_dis, p_scam=0.35):
    """Build exact n_pairs (label_a, label_b) outcomes with exactly n_dis disagreements
    and exact theoretical conditional marginals under symmetric flip errors ea, eb."""
    ea, eb = WD.S2_FEED_NOISE[fa], WD.S2_FEED_NOISE[fb]
    # Disagreement split: P(1,0) vs P(0,1)
    p10 = p_scam * (1.0 - ea) * eb + (1.0 - p_scam) * ea * (1.0 - eb)
    p01 = p_scam * ea * (1.0 - eb) + (1.0 - p_scam) * (1.0 - ea) * eb
    q10 = p10 / max(p10 + p01, 1e-12)
    n10 = int(rng_fmt.binomial(n_dis, q10))
    n01 = n_dis - n10

    # Agreement split: P(1,1) vs P(0,0)
    n_agr = n_pairs - n_dis
    p11 = p_scam * (1.0 - ea) * (1.0 - eb) + (1.0 - p_scam) * ea * eb
    p00 = p_scam * ea * eb + (1.0 - p_scam) * (1.0 - ea) * (1.0 - eb)
    q11 = p11 / max(p11 + p00, 1e-12)
    n11 = int(rng_fmt.binomial(n_agr, q11))
    n00 = n_agr - n11

    pairs = (
        [("SCAM_ATO", "BENIGN")] * n10
        + [("BENIGN", "SCAM_ATO")] * n01
        + [("SCAM_ATO", "SCAM_ATO")] * n11
        + [("BENIGN", "BENIGN")] * n00
    )
    perm = rng_fmt.permutation(n_pairs)
    return [pairs[int(i)] for i in perm]


def _write_step2_files(out_dir, d2, rng_fmt):
    """Write dual_review_concordance_fy25_fy27.csv and model_retraining_cycles_fy25_fy27.csv."""
    rev_pools = {
        "feed_partner_bank": _irregular_ids(rng_fmt, "PBK_R", 28, 104, 2, 11, 3),
        "feed_legacy_ops": _irregular_ids(rng_fmt, "OPS_A", 36, 207, 2, 13, 3),
        "feed_branch_escalations": _irregular_ids(rng_fmt, "BRE_S", 32, 309, 2, 11, 3),
        "feed_crowd_report": _irregular_ids(rng_fmt, "CRD_U", 60, 4018, 3, 19, 4),
        "feed_forensic_desk": _irregular_ids(rng_fmt, "FDS_E", 18, 19, 2, 9, 3),
    }

    raw_pairs = []
    # Within-feed blocks (5 x 3,600 = 18,000)
    for f in WD.FEEDS:
        n_p = d2["within_n"][f]
        n_d = d2["within_dis"][f]
        lbls = _build_concordance_block(rng_fmt, f, f, n_p, n_d)
        pool = rev_pools[f]
        for la, lb in lbls:
            day_off = int(rng_fmt.integers(1, WD.HIST_DAYS - 1))
            ra, rb = rng_fmt.choice(pool, size=2, replace=False)
            raw_pairs.append((day_off, f, str(ra), la, f, str(rb), lb))

    # Cross-feed blocks (10 x 1,200 = 12,000)
    for i in range(len(WD.FEEDS)):
        for j in range(i + 1, len(WD.FEEDS)):
            fa, fb = WD.FEEDS[i], WD.FEEDS[j]
            n_p = d2["cross_n"][(fa, fb)]
            n_d = d2["cross_dis"][(fa, fb)]
            lbls = _build_concordance_block(rng_fmt, fa, fb, n_p, n_d)
            pa, pb = rev_pools[fa], rev_pools[fb]
            for la, lb in lbls:
                day_off = int(rng_fmt.integers(1, WD.HIST_DAYS - 1))
                ra = str(rng_fmt.choice(pa))
                rb = str(rng_fmt.choice(pb))
                raw_pairs.append((day_off, fa, ra, la, fb, rb, lb))

    # Sort by review date and assign non-constant-step IDs
    raw_pairs.sort(key=lambda x: x[0])
    n_uniq_pairs = len(raw_pairs)
    pair_ids = _irregular_ids(rng_fmt, "DRC", n_uniq_pairs, 504109, 3, 19, 8)
    alert_refs = _irregular_ids(rng_fmt, "ALT", n_uniq_pairs, 8112034, 5, 31, 9)
    au_flags = rng_fmt.random(n_uniq_pairs) < 0.35

    conc_rows = []
    for i, rec in enumerate(raw_pairs):
        d_obj = dt.date(2024, 7, 1) + dt.timedelta(days=rec[0])
        conc_rows.append({
            "pair_id": pair_ids[i],
            "alert_ref": alert_refs[i],
            "review_date": _fmt_date_mixed(d_obj, bool(au_flags[i])),
            "feed_a": rec[1],
            "reviewer_a_id": rec[2],
            "label_a": rec[3],
            "feed_b": rec[4],
            "reviewer_b_id": rec[5],
            "label_b": rec[6],
        })

    # Inject ~1.5% exact duplicate pair_id rows
    n_dup_pairs = int(round(0.015 * n_uniq_pairs))
    dup_idx = rng_fmt.choice(n_uniq_pairs, size=n_dup_pairs, replace=False)
    for idx in dup_idx:
        conc_rows.append(dict(conc_rows[int(idx)]))
    ord_key = np.concatenate([
        np.arange(n_uniq_pairs, dtype=float),
        dup_idx.astype(float) + rng_fmt.uniform(0.3, 28.0, size=n_dup_pairs),
    ])
    conc_rows = [conc_rows[int(i)] for i in np.argsort(ord_key, kind="mergesort")]

    _write_csv(
        os.path.join(out_dir, WD.FILES["concordance_csv"]),
        [
            "pair_id",
            "alert_ref",
            "review_date",
            "feed_a",
            "reviewer_a_id",
            "label_a",
            "feed_b",
            "reviewer_b_id",
            "label_b",
        ],
        conc_rows,
    )

    # Historical retraining cycles (72 unique + 2 exact duplicates = 74 rows)
    fy_names = ["FY2024/25", "FY2025/26", "FY2026/27"]
    fy_starts = [dt.date(2024, 7, 1), dt.date(2025, 7, 1), dt.date(2026, 7, 1)]
    cycles_by_yr = {0: [], 1: [], 2: []}
    for c in d2["cycles"]:
        cycles_by_yr[c["yr"]].append(c)

    # Interleave mixed and single-feed shadow cycles realistically across each year
    raw_cycles = []
    for yr in range(3):
        yr_list = list(cycles_by_yr[yr])
        perm_y = rng_fmt.permutation(len(yr_list))
        yr_list = [yr_list[int(i)] for i in perm_y]
        # 24 cycles spread across days 10..356 with irregular jitter (no constant step!)
        base_days = np.linspace(11, 355, len(yr_list))
        jit = rng_fmt.integers(-3, 4, size=len(yr_list))
        days = np.clip(np.rint(base_days).astype(int) + jit, 5, 360)
        for i in range(1, len(days)):
            if days[i] <= days[i - 1]:
                days[i] = min(int(days[i - 1]) + 2, 361)
        for i, c in enumerate(yr_list):
            c_date = fy_starts[yr] + dt.timedelta(days=int(days[i]))
            raw_cycles.append((c_date, fy_names[yr], c))

    raw_cycles.sort(key=lambda x: x[0])
    n_uniq_cyc = len(raw_cycles)
    cyc_ids = _irregular_ids(rng_fmt, "RTC", n_uniq_cyc, 4108, 3, 17, 5)
    eval_wins = [21, 28, 30, 35]

    cyc_rows = []
    for i, (c_date, fy_lbl, c) in enumerate(raw_cycles):
        cyc_rows.append({
            "cycle_id": cyc_ids[i],
            "fiscal_year": fy_lbl,
            "cycle_date": c_date.isoformat(),
            "cycle_type": "SINGLE_FEED_SHADOW" if c["single_feed"] is not None else "MIXED_PRODUCTION",
            "n_feed_partner_bank": int(c["counts"]["feed_partner_bank"]),
            "n_feed_legacy_ops": int(c["counts"]["feed_legacy_ops"]),
            "n_feed_branch_escalations": int(c["counts"]["feed_branch_escalations"]),
            "realized_miss_rate": f"{c['miss_obs']:.6f}",
            "eval_window_days": int(rng_fmt.choice(eval_wins)),
        })

    # Inject 2 exact duplicate cycle_id rows
    dup_cyc = [17, 53]
    for di in dup_cyc:
        cyc_rows.insert(di + 2, dict(cyc_rows[di]))

    _write_csv(
        os.path.join(out_dir, WD.FILES["retraining_csv"]),
        [
            "cycle_id",
            "fiscal_year",
            "cycle_date",
            "cycle_type",
            "n_feed_partner_bank",
            "n_feed_legacy_ops",
            "n_feed_branch_escalations",
            "realized_miss_rate",
            "eval_window_days",
        ],
        cyc_rows,
    )
    return {
        "concordance_total": len(conc_rows),
        "concordance_unique": n_uniq_pairs,
        "concordance_dups": n_dup_pairs,
        "cycles_total": len(cyc_rows),
        "cycles_unique": n_uniq_cyc,
        "cycles_dups": len(dup_cyc),
    }


def _all_aest_hours_by_yr():
    """Return dict[(yr, how)] -> list of UTC start datetimes for every exact AEST hour
    whose entire 60-minute window sits strictly inside [2024-07-01 00:00 UTC, 2027-06-30 23:59 UTC]."""
    fy_bounds = [
        (dt.datetime(2024, 7, 1, 0, 0, tzinfo=dt.timezone.utc), dt.datetime(2025, 7, 1, 0, 0, tzinfo=dt.timezone.utc)),
        (dt.datetime(2025, 7, 1, 0, 0, tzinfo=dt.timezone.utc), dt.datetime(2026, 7, 1, 0, 0, tzinfo=dt.timezone.utc)),
        (dt.datetime(2026, 7, 1, 0, 0, tzinfo=dt.timezone.utc), dt.datetime(2027, 7, 1, 0, 0, tzinfo=dt.timezone.utc)),
    ]
    slots = {}
    for yr, (t0, t1) in enumerate(fy_bounds):
        cur = t0
        while cur < t1:
            aest = cur + WD.AEST_OFFSET
            how = aest.weekday() * 24 + aest.hour
            slots.setdefault((yr, how), []).append(cur)
            cur += dt.timedelta(hours=1)
    return slots


def _write_step3_files(out_dir, d3, rng_fmt):
    """Write npp_cascade_events_fy25_fy27.csv and rail_minute_telemetry_fy25_fy27.csv."""
    bg = d3["bg"]
    cascades = d3["cascades"]
    mu_flat = {r: float(np.mean(bg[r])) for r in WD.RAILS}
    fy_names = ["FY2024/25", "FY2025/26", "FY2026/27"]

    slots = _all_aest_hours_by_yr()
    used_hours = set()

    # Assign each cascade a unique non-overlapping calendar hour matching (yr, how)
    cas_schedule = []
    for idx, c in enumerate(cascades):
        yr, how = c["yr"], c["how"]
        avail = [t for t in slots[(yr, how)] if t not in used_hours]
        assert avail, f"No available slot for yr={yr}, how={how}"
        chosen_t = avail[int(rng_fmt.integers(0, len(avail)))]
        used_hours.add(chosen_t)
        cas_schedule.append((chosen_t, idx, c))

    cas_schedule.sort(key=lambda x: x[0])
    n_cas = len(cas_schedule)
    cas_ids = _irregular_ids(rng_fmt, "CAS", n_cas, 240812, 4, 29, 7)

    # Rail average ticket sizes (AUD) for noisy tx_count generation (|r| ~ 0.65-0.82)
    ticket_mean = {
        "payid_p2p": 245.0,
        "qr_merchant": 64.0,
        "outbound_remit": 960.0,
        "gig_payout": 335.0,
    }

    cascade_rows = []
    telem_records = []  # (ts_utc, rail, how, tx_count, gross_flow_aud, cascade_id)

    for ci, (t_start, _orig_idx, c) in enumerate(cas_schedule):
        cid = cas_ids[ci]
        mat = c["mat"]
        how = c["how"]
        # Direct primary alert rail = largest gross AUD spike above 24/7 rail mean
        gross_spikes = [float(np.max(mat[ri] - mu_flat[r])) for ri, r in enumerate(WD.RAILS)]
        p_idx = int(np.argmax(gross_spikes))
        p_rail = WD.RAILS[p_idx]
        peak_spike_aud = round(gross_spikes[p_idx] * 1000.0, 2)
        net_outflow_aud = round(c["net_aud_m"] * 1_000_000.0, 2)
        t_end = t_start + dt.timedelta(minutes=WD.WIN_MINUTES - 1)

        cascade_rows.append({
            "cascade_id": cid,
            "fiscal_year": fy_names[c["yr"]],
            "window_start_utc": t_start.strftime("%Y-%m-%d %H:%M:%S"),
            "window_end_utc": t_end.strftime("%Y-%m-%d %H:%M:%S"),
            "hour_of_week_aest": int(how),
            "primary_alert_rail": p_rail,
            "peak_gross_spike_aud": f"{peak_spike_aud:.2f}",
            "net_external_outflow_aud": f"{net_outflow_aud:.2f}",
        })

        for ri, r in enumerate(WD.RAILS):
            tm = ticket_mean[r]
            tix_noise = rng_fmt.lognormal(math.log(tm) - 0.5 * 0.30 ** 2, 0.30, size=WD.WIN_MINUTES)
            for m_off in range(WD.WIN_MINUTES):
                ts = t_start + dt.timedelta(minutes=m_off)
                flow_aud = round(float(mat[ri, m_off]) * 1000.0, 2)
                tx_c = max(1, int(round(flow_aud / float(tix_noise[m_off]))))
                telem_records.append((ts, r, int(how), tx_c, flow_aud, cid))

    # Clean background telemetry: 30 readings per hour-of-week across non-cascade hours (all 4 rails)
    all_slots_by_how = {h: [] for h in range(168)}
    for (yr, how), t_list in slots.items():
        all_slots_by_how[how].extend([t for t in t_list if t not in used_hours])

    for how in range(168):
        cand_hrs = all_slots_by_how[how]
        assert len(cand_hrs) >= 30, f"Too few clean hours for how={how}: {len(cand_hrs)}"
        pick_idx = np.sort(rng_fmt.choice(len(cand_hrs), size=30, replace=False))
        for k, pi in enumerate(pick_idx):
            hr_start = cand_hrs[int(pi)]
            min_pick = int(rng_fmt.integers(0, 60))
            ts = hr_start + dt.timedelta(minutes=min_pick)
            for r in WD.RAILS:
                flow_aud = round(float(bg[r][how, k]) * 1000.0, 2)
                tm = ticket_mean[r]
                tix_sz = float(rng_fmt.lognormal(math.log(tm) - 0.5 * 0.30 ** 2, 0.30))
                tx_c = max(1, int(round(flow_aud / tix_sz)))
                telem_records.append((ts, r, int(how), tx_c, flow_aud, ""))

    # Inject 5 exact duplicate cascade_id rows
    dup_cas = [23, 71, 118, 164, 211]
    for offset, di in enumerate(dup_cas):
        cascade_rows.insert(di + 1 + offset, dict(cascade_rows[di + offset]))

    _write_csv(
        os.path.join(out_dir, WD.FILES["cascades_csv"]),
        [
            "cascade_id",
            "fiscal_year",
            "window_start_utc",
            "window_end_utc",
            "hour_of_week_aest",
            "primary_alert_rail",
            "peak_gross_spike_aud",
            "net_external_outflow_aud",
        ],
        cascade_rows,
    )

    # Sort telemetry chronologically and assign non-constant-step telemetry_ids
    telem_records.sort(key=lambda x: (x[0], x[1]))
    n_uniq_tel = len(telem_records)
    tel_ids = _irregular_ids(rng_fmt, "TLM", n_uniq_tel, 6102944, 3, 21, 9)

    telem_rows = []
    for i, rec in enumerate(telem_records):
        telem_rows.append({
            "telemetry_id": tel_ids[i],
            "rail": rec[1],
            "timestamp_utc": rec[0].strftime("%Y-%m-%d %H:%M:%S"),
            "hour_of_week_aest": rec[2],
            "tx_count": rec[3],
            "gross_flow_aud": f"{rec[4]:.2f}",
            "cascade_id": rec[5],
        })

    # Inject ~0.9% exact duplicate polling rows
    n_dup_tel = int(round(0.009 * n_uniq_tel))
    dup_tidx = rng_fmt.choice(n_uniq_tel, size=n_dup_tel, replace=False)
    for idx in dup_tidx:
        telem_rows.append(dict(telem_rows[int(idx)]))
    t_ord = np.concatenate([
        np.arange(n_uniq_tel, dtype=float),
        dup_tidx.astype(float) + rng_fmt.uniform(0.3, 35.0, size=n_dup_tel),
    ])
    telem_rows = [telem_rows[int(i)] for i in np.argsort(t_ord, kind="mergesort")]

    _write_csv(
        os.path.join(out_dir, WD.FILES["telemetry_csv"]),
        [
            "telemetry_id",
            "rail",
            "timestamp_utc",
            "hour_of_week_aest",
            "tx_count",
            "gross_flow_aud",
            "cascade_id",
        ],
        telem_rows,
    )
    return {
        "cascades_total": len(cascade_rows),
        "cascades_unique": n_cas,
        "cascades_dups": len(dup_cas),
        "telemetry_total": len(telem_rows),
        "telemetry_unique": n_uniq_tel,
        "telemetry_dups": n_dup_tel,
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

    # 2. Unlabelled distractor #1: sydney_office_occupancy_fy27.csv (~520 rows: FY26/27 business days x 2 sites)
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
    d2, _t2 = core.simulate_s2(rng_core)
    d3, _t3, _ = core.simulate_s3(rng_core)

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
