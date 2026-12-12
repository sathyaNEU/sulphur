#!/usr/bin/env python3
"""Generate all CSV and XLSX input pack files for ag_task1 v4 directly from core.simulate_world(SEED=4109).

Strict anti-template & data-integrity guarantees:
  - Zero hyphenated regional unit codes, zero crosswalk files, zero DRAFT_2026 rows, zero 2027 plan XLSX tell.
  - Exact deterministic reproduction of core.py arrays (with realistic Layer 1 mess: ~1% exact duplicates,
    mixed ISO vs DD-Mon-YYYY dates, and explicit DECIMAL_PCT vs ANNUALIZED_BPS basis_unit flags).
  - Normalized OOXML containers via postprocess.normalize_ooxml with distinct Asia/Singapore timestamps.
"""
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

SGT = ZoneInfo("Asia/Singapore")
SESSIONS = ["AM_OPEN", "MIDDAY", "PM_EARLY", "PM_CLOSE"]
CCP_ACCOUNTS = ["Clearing Account Alpha", "Clearing Account Beta", "Clearing Account Gamma"]
INCIDENT_CAUSES = [
    "VENDOR_FEED_STALE_HEARTBEAT",
    "EXCHANGE_MULTICAST_PACKET_GAP",
    "SURFACE_CALIBRATION_TIMEOUT",
    "CROSS_CONNECT_FAILOVER_LAG",
]
MILESTONE_DESC = {
    "LNY_REOPEN": "First SGX trading session following Lunar New Year closure",
    "MAS_MPS_RELEASE": "Monetary Authority of Singapore semi-annual Monetary Policy Statement release",
    "REGIONAL_INDEX_REBAL": "Semi-annual ASEAN and Asia-Pacific equity index rebalance effective close",
    "EASTER_REOPEN": "First SGX trading session following Good Friday market holiday",
    "HARI_RAYA_REOPEN": "First SGX trading session following Hari Raya Puasa holiday",
    "VESAK_REOPEN": "First SGX trading session following Vesak Day holiday",
    "NATIONAL_DAY_REOPEN": "First SGX trading session following Singapore National Day holiday",
    "DEEPAVALI_REOPEN": "First SGX trading session following Deepavali market holiday",
    "QUARTERLY_FUT_ROLL": "Quarterly SGX equity-index futures contract roll expiry",
}


def _fmt_date(d, rng, mix_prob=0.15):
    if rng.random() < mix_prob:
        return d.strftime("%d-%b-%Y")
    return d.isoformat()


def _write_csv(path, headers, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(headers)
        w.writerows(rows)


def _style_header(ws, n_cols):
    fill = PatternFill("solid", fgColor="1B365D")
    font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    for c in range(1, n_cols + 1):
        cell = ws.cell(row=1, column=c)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.freeze_panes = "A2"


def _write_proposals_xlsx(out_dir):
    wb = openpyxl.Workbook()

    # Sheet 1: Mandate_Terms (5 binding Dec 2026 bids + 1 withdrawn Oct 2026 RFP bid)
    ws1 = wb.active
    ws1.title = "Mandate_Terms"
    h1 = [
        "proposal_ref", "mandate_name", "dealer_bank", "submission_date",
        "proposal_status", "endowment_notional_sgd_m", "fixed_structuring_fee_sgd_m",
        "variance_notional_mult", "designated_feed_tier", "contract_year",
    ]
    ws1.append(h1)
    dealers = {
        "Harbour Dispersion Overlay": "Straits Institutional Markets Pte Ltd",
        "Shenton Tail Protector": "Marina Bay Derivatives Desk",
        "Equatorial Dynamic Corridor": "Pacific Rim Structuring Group",
        "Marina Variance Shield": "Raffles Cross-Asset Advisory",
        "Straits Calendar Collar": "Southern Cross Equity Derivatives",
    }
    sub_dates = ["2026-12-09", "2026-12-10", "2026-12-11", "2026-12-14", "2026-12-15"]
    for i, m in enumerate(core.MANDATES, start=1):
        ws1.append([
            f"TAEF-BID-2612-{i:02d}",
            m,
            dealers[m],
            sub_dates[i - 1],
            "BINDING_DEC_2026",
            core.ENDOWMENT_NOTIONAL_M,
            core.FIXED_FEES[m],
            core.VAR_NOTIONAL[m],
            core.MANDATE_FEED[m],
            2027,
        ])
    # 1 withdrawn Oct 2026 RFP submission (excluded by IC brief; NO DRAFT_2026 string!)
    ws1.append([
        "TAEF-RFP-2610-99",
        "Keppel Legacy Collar",
        "Harbourfront Credit and Options",
        "2026-10-22",
        "WITHDRAWN",
        core.ENDOWMENT_NOTIONAL_M,
        1.10,
        0.180,
        "Consolidated Vendor A",
        2027,
    ])
    _style_header(ws1, len(h1))

    # Sheet 2: Coverage_Windows (exact 2027 [start_date, end_date] per binding mandate, sorted chronologically)
    ws2 = wb.create_sheet("Coverage_Windows")
    h2 = ["mandate_name", "window_seq", "start_date", "end_date", "scheduled_trading_days"]
    ws2.append(h2)
    fut_days = core.build_trading_days(2027, 2027)
    for m in core.MANDATES:
        for seq, (d0, d1) in enumerate(sorted(core.MANDATE_WINDOWS_2027[m]), start=1):
            td = sum(1 for d in fut_days if d0 <= d <= d1)
            ws2.append([m, seq, d0.isoformat(), d1.isoformat(), td])
    _style_header(ws2, len(h2))

    # Sheet 3: Sleeve_Weights (contracted 2027 equity sleeve weights per binding mandate)
    ws3 = wb.create_sheet("Sleeve_Weights")
    h3 = ["mandate_name", "sleeve_name", "contracted_weight_2027", "allocated_notional_sgd_m"]
    ws3.append(h3)
    for m in core.MANDATES:
        for s in core.SLEEVES:
            wt = core.MANDATE_SLEEVE_WEIGHTS[m][s]
            ws3.append([m, s, wt, round(core.ENDOWMENT_NOTIONAL_M * wt, 4)])
    _style_header(ws3, len(h3))

    # Sheet 4: SGX_2027_Closures (exact 11 SGX 2027 exchange closure dates governing scheduled_trading_days)
    ws4 = wb.create_sheet("SGX_2027_Closures")
    h4 = ["closure_date", "holiday_name", "exchange"]
    ws4.append(h4)
    hol_names = {
        dt.date(2027, 1, 1): "New Year's Day",
        dt.date(2027, 2, 8): "Lunar New Year (Day 1)",
        dt.date(2027, 2, 9): "Lunar New Year (Day 2)",
        dt.date(2027, 3, 10): "Hari Raya Puasa",
        dt.date(2027, 3, 26): "Good Friday",
        dt.date(2027, 5, 3): "Labour Day (Observed)",
        dt.date(2027, 5, 17): "Hari Raya Haji",
        dt.date(2027, 5, 20): "Vesak Day",
        dt.date(2027, 8, 9): "National Day",
        dt.date(2027, 10, 28): "Deepavali",
        dt.date(2027, 12, 27): "Christmas Day (Observed)",
    }
    for d_hol in sorted(core.PUBLIC_HOLIDAYS[2027]):
        ws4.append([d_hol.isoformat(), hol_names[d_hol], "SGX-ST"])
    _style_header(ws4, len(h4))

    for ws in (ws1, ws2, ws3, ws4):
        for col in ws.columns:
            mx = max(len(str(c.value or "")) for c in col)
            ws.column_dimensions[col[0].column_letter].width = min(max(mx + 3, 12), 40)

    path = os.path.join(out_dir, "dealer_overlay_proposals.xlsx")
    wb.save(path)
    postprocess.normalize_ooxml(
        path,
        creator="Chandani Garg",
        last_by="Chandani Garg",
        created="2026-12-16T06:10:00Z",
        modified="2026-12-17T09:25:00Z",
        title="Telok Ayer 2027 Volatility-Overlay Dealer Proposals",
        excel=True,
        company="Telok Ayer Endowment Foundation",
    )


def _write_distractor_grants_xlsx(out_dir, rng):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Disbursements_2026"
    hdr = ["grant_id", "award_date", "district", "programme_pillar", "recipient_type", "amount_sgd", "status"]
    ws.append(hdr)
    districts = ["Central Singapore", "South West", "North East", "South East", "North West"]
    pillars = (
        ["Civic Education & STEM"] * 42
        + ["Coastal Heritage & Archives"] * 31
        + ["Neighbourhood Health & Mobility"] * 47
    )
    rtypes = ["Public School", "Community Archive", "Voluntary Welfare Group", "Youth Centre"]
    wkdays = [
        dt.date(2026, 1, 12) + dt.timedelta(days=k)
        for k in range(326)
        if (dt.date(2026, 1, 12) + dt.timedelta(days=k)).weekday() < 5
        and (dt.date(2026, 1, 12) + dt.timedelta(days=k)) <= dt.date(2026, 12, 3)
        and (dt.date(2026, 1, 12) + dt.timedelta(days=k)) not in core.PUBLIC_HOLIDAYS[2026]
    ]
    for i in range(120):
        d = wkdays[int(rng.integers(0, len(wkdays)))]
        amt = round(float(rng.uniform(85000.0, 225000.0)), 2)
        ws.append([
            f"GR2026{i + 1:04d}",
            d.isoformat(),
            districts[i % len(districts)],
            pillars[i],
            rtypes[i % len(rtypes)],
            amt,
            "DISBURSED",
        ])
    _style_header(ws, len(hdr))
    for col in ws.columns:
        mx = max(len(str(c.value or "")) for c in col)
        ws.column_dimensions[col[0].column_letter].width = min(max(mx + 3, 12), 30)

    path = os.path.join(out_dir, "foundation_grant_disbursements_2026.xlsx")
    wb.save(path)
    postprocess.normalize_ooxml(
        path,
        creator="Daksha Garde",
        last_by="Dhriti Upadhyay",
        created="2026-12-02T02:00:00Z",
        modified="2026-12-04T03:45:00Z",
        title="Foundation Grant Disbursements 2026",
        excel=True,
        company="Telok Ayer Endowment Foundation",
    )


def build_data_files(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    w = core.simulate_world(core.SEED)
    rng = np.random.default_rng(core.SEED + 777)

    # 1. dealer_overlay_proposals.xlsx
    _write_proposals_xlsx(out_dir)

    # 2. sgx_daily_realized_variance_2021_2026.csv (~1,515 rows w/ ~1% exact duplicates & mixed dates)
    hist_days = w["hist_days"]
    n_h = len(hist_days)
    rows_rv = []
    for i, d in enumerate(hist_days):
        iso_y, iso_w, _ = d.isocalendar()
        tot = float(w["total_rv"][i])
        bp = float(w["bipower_rv"][i])
        # Split total_rv cleanly into open_to_close_rv + overnight_gap_rv = total_rv exactly
        gap_share = float(np.clip(0.24 + (tot - bp) / max(tot, 1.0) * 0.45 + rng.normal(0.0, 0.03), 0.08, 0.72))
        gap_rv = round(tot * gap_share, 4)
        otc_rv = round(tot - gap_rv, 4)
        tot_r = round(gap_rv + otc_rv, 4)
        ret_pct = round(float(rng.normal(0.02, np.sqrt(tot / 252.0))), 4)
        turn = round(float(rng.lognormal(np.log(1250.0), 0.22)), 2)
        rows_rv.append([
            f"RV{i + 1:05d}",
            _fmt_date(d, rng, 0.14),
            iso_y,
            iso_w,
            f"{otc_rv:.4f}",
            f"{gap_rv:.4f}",
            f"{tot_r:.4f}",
            f"{round(bp, 4):.4f}",
            f"{ret_pct:.4f}",
            f"{turn:.2f}",
        ])
    dup_rv_idx = rng.choice(len(rows_rv), size=18, replace=False)
    for idx in dup_rv_idx:
        rows_rv.append(list(rows_rv[idx]))
    rng.shuffle(rows_rv)
    _write_csv(
        os.path.join(out_dir, "sgx_daily_realized_variance_2021_2026.csv"),
        [
            "var_obs_id", "trade_date", "iso_year", "iso_week",
            "open_to_close_rv", "overnight_gap_rv", "total_rv", "bipower_rv",
            "daily_return_pct", "index_turnover_sgd_m",
        ],
        rows_rv,
    )

    # 3. asean_market_holidays_and_settlements_2021_2027.csv (84 rows, unlabelled milestones)
    rows_cal = []
    cal_id = 0
    for yr in sorted(w["events_by_year"].keys()):
        for ev_d, ev_t in sorted(w["events_by_year"][yr], key=lambda x: x[0]):
            cal_id += 1
            iy, iw, _ = ev_d.isocalendar()
            rows_cal.append([
                f"CAL{cal_id:04d}",
                yr,
                ev_d.isoformat(),
                iy,
                iw,
                ev_t,
                MILESTONE_DESC[ev_t],
            ])
    _write_csv(
        os.path.join(out_dir, "asean_market_holidays_and_settlements_2021_2027.csv"),
        ["calendar_id", "calendar_year", "milestone_date", "iso_year", "iso_week", "milestone_type", "description"],
        rows_cal,
    )

    # 4. Build semi-monthly settlement dates for Step 2 (24 quarters x 6 dates = 144 dates)
    s2_dates = []
    s2_quarters = []
    for yr in range(2021, 2027):
        for mo in range(1, 13):
            q_label = f"{yr}Q{(mo - 1) // 3 + 1}"
            for dom in (14, 28):
                d = dt.date(yr, mo, dom)
                while d.weekday() >= 5:
                    d -= dt.timedelta(days=1)
                s2_dates.append(d)
                s2_quarters.append(q_label)
    assert len(s2_dates) == 144

    # 5. macro_market_curves_2021_2026.csv (144 historical + 1 closing 2027 forward strip row)
    rows_mac = []
    for ti in range(144):
        ex = w["macro_extra"][ti]
        rows_mac.append([
            s2_dates[ti].isoformat(),
            s2_quarters[ti],
            "HISTORICAL",
            f"{ex[0]:.4f}",
            f"{ex[1]:.4f}",
            f"{ex[2]:.4f}",
            f"{ex[3]:.4f}",
            f"{w['S_hist'][ti]:.4f}",
            f"{w['V_hist'][ti]:.4f}",
            f"{ex[4]:.2f}",
            f"{ex[5]:.2f}",
        ])
    # Closing 31 Dec 2026 2027 forward market strip row
    rows_mac.append([
        "2026-12-31",
        "2026Q4",
        "FORWARD_STRIP_2027",
        "2.9200",
        "4.2000",
        "3.1500",
        "1.3480",
        f"{w['S_fwd_2027']:.4f}",
        f"{w['V_fwd_2027']:.4f}",
        "96.50",
        "79.40",
    ])
    _write_csv(
        os.path.join(out_dir, "macro_market_curves_2021_2026.csv"),
        [
            "quote_date", "quarter", "record_type",
            "sora_overnight_pct", "sofr_overnight_pct", "sgs_10y_yield_pct", "usd_sgd_spot",
            "rate_carry_spread_bps", "asia_equity_vix_idx", "asean_ig_credit_oas_bps", "brent_crude_usd",
        ],
        rows_mac,
    )

    # 6. constituent_dealer_gamma_2021_2026.csv (160 constituents x 24 quarters = 3,840 rows)
    q_labels_24 = [f"{yr}Q{q}" for yr in range(2021, 2027) for q in range(1, 5)]
    rows_gam = []
    for c in range(len(w["const_sleeve"])):
        ccode = f"EQ{c + 1:03d}"
        sname = core.SLEEVES[int(w["const_sleeve"][c])]
        mcap = float(w["mcap_c"][c])
        for qi, qlab in enumerate(q_labels_24):
            g_val = float(w["g_cq"][c, qi])
            net_gam = g_val * mcap
            # Realistic dealer call/put open interest consistent with net_dealer_gamma_sgd_m
            base_oi = mcap * float(rng.uniform(0.55, 0.75))
            call_oi = max(120.0, base_oi + 0.5 * net_gam)
            put_oi = max(120.0, base_oi - 0.5 * net_gam)
            rows_gam.append([
                qlab,
                ccode,
                sname,
                f"{call_oi:.2f}",
                f"{put_oi:.2f}",
                f"{net_gam:.4f}",
                f"{mcap:.4f}",
            ])
    _write_csv(
        os.path.join(out_dir, "constituent_dealer_gamma_2021_2026.csv"),
        [
            "quarter", "constituent_code", "sleeve_name",
            "dealer_call_oi_sgd_m", "dealer_put_oi_sgd_m", "net_dealer_gamma_sgd_m", "market_cap_sgd_m",
        ],
        rows_gam,
    )

    # 7. constituent_option_basis_2021_2026.csv (LARGE MESSY CSV #1: 23,040 clean + 240 exact dups!)
    # Includes mixed dates (~14%) and ~8% DECIMAL_PCT unit rows flagged by basis_unit
    rows_bas = []
    obs_id = 0
    for c in range(len(w["const_sleeve"])):
        ccode = f"EQ{c + 1:03d}"
        sname = core.SLEEVES[int(w["const_sleeve"][c])]
        for ti in range(144):
            obs_id += 1
            bps_val = float(w["basis_ct"][c, ti])
            is_dec = (rng.random() < 0.08)
            rep_val = bps_val / 10000.0 if is_dec else bps_val
            unit_lbl = "DECIMAL_PCT" if is_dec else "ANNUALIZED_BPS"
            opt_not = round(float(rng.uniform(1.8, 4.4)), 3)
            idio_vol = round(float(rng.uniform(14.5, 29.0)), 2)
            rows_bas.append([
                f"OBS{obs_id:06d}",
                _fmt_date(s2_dates[ti], rng, 0.14),
                s2_quarters[ti],
                sname,
                ccode,
                f"{opt_not:.3f}",
                f"{rep_val:.6f}" if is_dec else f"{rep_val:.4f}",
                unit_lbl,
                f"{idio_vol:.2f}",
            ])
    dup_b_idx = rng.choice(len(rows_bas), size=240, replace=False)
    for idx in dup_b_idx:
        rows_bas.append(list(rows_bas[idx]))
    rng.shuffle(rows_bas)
    _write_csv(
        os.path.join(out_dir, "constituent_option_basis_2021_2026.csv"),
        [
            "obs_id", "settlement_date", "quarter", "sleeve_name", "constituent_code",
            "option_notional_sgd_m", "reported_skew_basis", "basis_unit", "realized_idiosyncratic_vol_pct",
        ],
        rows_bas,
    )

    # 8. market_data_feed_incidents_2024_2026.csv (~360 clean + 6 exact duplicate incident_id rows)
    days_24_26 = w["days_24_26"]
    tier_hrs = w["tier_outage_hrs"]
    active_tier = w["active_tier_day"]
    rows_inc = []
    inc_id = 0
    for di, d in enumerate(days_24_26):
        for si, sname_win in enumerate(SESSIONS):
            for ti, tname in enumerate(core.FEED_TIERS):
                dur = float(tier_hrs[di, si, ti])
                if dur > 0.0:
                    inc_id += 1
                    bus_status = "LIVE" if int(active_tier[di]) == ti else "STANDBY"
                    rows_inc.append([
                        f"INC{inc_id:05d}",
                        tname,
                        _fmt_date(d, rng, 0.12),
                        sname_win,
                        f"{dur:.4f}",
                        INCIDENT_CAUSES[inc_id % len(INCIDENT_CAUSES)],
                        bus_status,
                    ])
    dup_i_idx = rng.choice(len(rows_inc), size=6, replace=False)
    for idx in dup_i_idx:
        rows_inc.append(list(rows_inc[idx]))
    rng.shuffle(rows_inc)
    _write_csv(
        os.path.join(out_dir, "market_data_feed_incidents_2024_2026.csv"),
        [
            "incident_id", "feed_tier", "incident_date", "session_window",
            "duration_hours", "incident_cause", "feed_bus_status",
        ],
        rows_inc,
    )

    # 9. collar_roll_shadow_pilot_2026.csv (400 randomized windows on Reader 1, chronologically ordered)
    p_days = [d for d in days_24_26 if d.year == 2026 and 4 <= d.month <= 9]
    raw_rct = []
    for k in range(len(w["rct_slip"])):
        d = p_days[k % len(p_days)]
        raw_rct.append((
            d.isoformat(),
            SESSIONS[k % 4],
            "FALLBACK_HOLD" if int(w["rct_treat"][k]) == 1 else "LIVE_SURFACE",
            f"{w['rct_dur'][k]:.2f}",
            f"{w['rct_notional'][k]:.4f}",
            f"{w['rct_vol'][k]:.4f}",
            f"{w['rct_slip'][k]:.4f}",
        ))
    raw_rct.sort(key=lambda x: (x[0], SESSIONS.index(x[1])))
    rows_rct = [[f"PILOT{idx + 1:04d}", *rec] for idx, rec in enumerate(raw_rct)]
    _write_csv(
        os.path.join(out_dir, "collar_roll_shadow_pilot_2026.csv"),
        [
            "pilot_window_id", "pilot_date", "session_window", "surface_mode",
            "window_hours", "roll_notional_sgd_m", "session_rv_pct", "realized_roll_slippage_sgd_k",
        ],
        rows_rct,
    )

    # 10. collar_roll_session_executions_2024_2026.csv (3,000 natural production collar-roll sessions)
    rows_r1n = []
    r1_id = 0
    for di, d in enumerate(days_24_26):
        atier = core.FEED_TIERS[int(active_tier[di])]
        for si, swin in enumerate(SESSIONS):
            r1_id += 1
            rows_r1n.append([
                f"ROL{r1_id:05d}",
                d.isoformat(),
                swin,
                atier,
                f"{w['r1_not_ds'][di, si]:.4f}",
                f"{w['r1_vol_ds'][di, si]:.4f}",
                f"{w['r1_nat_slip_ds'][di, si]:.4f}",
            ])
    _write_csv(
        os.path.join(out_dir, "collar_roll_session_executions_2024_2026.csv"),
        [
            "roll_exec_id", "trade_date", "session_window", "active_feed_tier",
            "roll_notional_sgd_m", "session_rv_pct", "realized_roll_slippage_sgd_k",
        ],
        rows_r1n,
    )

    # 11. delta_hedge_session_fills_2024_2026.csv (LARGE MESSY CSV #2: 24,000 clean + 220 dups + mixed dates!)
    rows_r2 = []
    f_id = 0
    for di, d in enumerate(days_24_26):
        atier = core.FEED_TIERS[int(active_tier[di])]
        for si, swin in enumerate(SESSIONS):
            for sli, slname in enumerate(core.SLEEVES):
                f_id += 1
                rows_r2.append([
                    f"HDG{f_id:06d}",
                    _fmt_date(d, rng, 0.14),
                    swin,
                    slname,
                    atier,
                    f"{w['r2_not'][di, si, sli]:.4f}",
                    f"{w['r2_vol'][di, si, sli]:.4f}",
                    f"{w['r2_slip'][di, si, sli]:.4f}",
                ])
    dup_r2_idx = rng.choice(len(rows_r2), size=220, replace=False)
    for idx in dup_r2_idx:
        rows_r2.append(list(rows_r2[idx]))
    rng.shuffle(rows_r2)
    _write_csv(
        os.path.join(out_dir, "delta_hedge_session_fills_2024_2026.csv"),
        [
            "fill_id", "trade_date", "session_window", "sleeve_name", "active_feed_tier",
            "hedge_notional_sgd_m", "session_rv_pct", "realized_hedge_slippage_sgd_k",
        ],
        rows_r2,
    )

    # 12. ccp_variation_margin_ledger_2024_2026.csv (2,250 rows: 750 business days x 3 clearing accounts, T+1 settled)
    rows_r3 = []
    m_id = 0
    for di, d in enumerate(days_24_26):
        # Prior business day's active feed tier (day 0 falls back to day 0)
        p_tier = core.FEED_TIERS[int(active_tier[di - 1 if di > 0 else 0])]
        for ai, acc in enumerate(CCP_ACCOUNTS):
            m_id += 1
            rows_r3.append([
                f"CCP{m_id:05d}",
                d.isoformat(),
                acc,
                p_tier,
                f"{w['r3_not'][di, ai]:.4f}",
                f"{w['r3_pvol'][di]:.4f}",
                f"{w['r3_addon'][di, ai]:.4f}",
            ])
    _write_csv(
        os.path.join(out_dir, "ccp_variation_margin_ledger_2024_2026.csv"),
        [
            "margin_call_id", "settlement_date", "clearing_account", "active_feed_tier",
            "portfolio_notional_sgd_m", "prior_day_vol_pct", "variation_margin_addon_sgd_k",
        ],
        rows_r3,
    )

    # 13. singapore_office_utilities_2026.csv (unlabelled distractor #2)
    rows_util = []
    d0 = dt.date(2026, 1, 1)
    hol26 = set(core.PUBLIC_HOLIDAYS[2026])
    for k in range(365):
        d = d0 + dt.timedelta(days=k)
        is_off = (d.weekday() >= 5) or (d in hol26)
        kwh = round(float(rng.normal(220.0 if is_off else 640.0, 28.0)), 1)
        chilled = round(float(rng.normal(85.0 if is_off else 290.0, 18.0)), 1)
        water = round(float(rng.normal(4.2 if is_off else 14.8, 1.4)), 2)
        bill = round(kwh * 0.285 + chilled * 0.19 + water * 2.74, 2)
        rows_util.append([d.isoformat(), "Robinson Road Suite 14", f"{kwh:.1f}", f"{chilled:.1f}", f"{water:.2f}", f"{bill:.2f}"])
    _write_csv(
        os.path.join(out_dir, "singapore_office_utilities_2026.csv"),
        ["meter_date", "office_suite", "electricity_kwh", "chilled_water_rt_hrs", "potable_water_m3", "daily_utility_cost_sgd"],
        rows_util,
    )

    # 14. foundation_grant_disbursements_2026.xlsx (unlabelled distractor #3)
    _write_distractor_grants_xlsx(out_dir, rng)


if __name__ == "__main__":
    build_data_files(os.path.join(TASK_DIR, "target"))
