"""Materialize all CSV and XLSX files in ag_task1/target/ deterministically from core.py (Seed 1011).

Applies realistic clearing-house Layer 1 processes (legacy sub-account crosswalk, CHF_K/CHF_M unit mix,
Swiss DD.MM.YYYY vs ISO dates, superseded quarterly collateral schedules, dated M&A parent transfers)
while preserving exact mathematical identity with core.simulate_world(SEED).
"""
import csv
import datetime as dt
import os

import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

import core as C

ORG = "Limmat Clearing & Treasury AG"
AS_OF = "2027-01-12"
PEOPLE = {
    "head": "Deborah Frey",
    "cro": "Yasmina Rüegg",
    "ops": "Enis Hirt",
    "quant": "Gökhan Baumgartner",
    "settle": "Leila Näf",
    "counsel": "Jon Schumacher",
}

BOOK_NAMES = {
    "NORD-EQ": "Nordic Equity Index Options & Futures",
    "ALPEN-IR": "Swiss & Euro Interest-Rate Swaps & Bunds",
    "RHEIN-FX": "G10 FX Forward & Cross-Currency Basis",
    "SUD-CR": "European Investment-Grade Credit Index CDS",
    "JURA-CM": "Power & Metals Exchange-Cleared Forwards",
    "AARE-HY": "Sub-Investment-Grade & Sovereign Spreads",
}

EXISTING_FACILITY = {
    "NORD-EQ": 48.0,
    "ALPEN-IR": 45.0,
    "RHEIN-FX": 48.0,
    "SUD-CR": 52.0,
    "JURA-CM": 46.0,
    "AARE-HY": 38.0,
}

FILES = {
    "calls": "hourly_ccp_calls_2026.csv",
    "eod": "eod_margin_settlements_2026.csv",
    "snaps": "treasury_pool_snapshots_2026.csv",
    "vol": "market_volatility_regime_2026.csv",
    "xwalk": "clearing_subaccount_crosswalk.csv",
    "pledge": "collateral_pledge_inventory_2026.csv",
    "hier": "entity_guarantee_hierarchy.csv",
    "gfin": "guarantor_financials_2026.csv",
    "gbeta": "guarantor_factor_betas_2026.csv",
    "hc_hist": "collateral_haircut_history_2026.csv",
    "lots": "collateral_allocation_lots_2026.csv",
    "offset": "omnibus_offset_history_2026.csv",
    "deliv": "exchange_delivery_calendar_2026_2027.csv",
    "sched_xlsx": "clearing_schedule_2027.xlsx",
    # Unlabelled distractors (recorded only in metadata.json)
    "dist_rwa": "basel_rwa_capital_summary_2026.xlsx",
    "dist_swift": "swift_wire_ack_latency_2026.csv",
}

# Authentic Swiss/European corporate parent guarantor group names paired with matching domicile (24 groups)
PARENT_GROUPS = [
    ("Helvetia Capital Holdings AG", "CH"),
    ("Alpenbank Konzern AG", "CH"),
    ("Rheinland Finanzgruppe GmbH", "DE"),
    ("Nordisk Clearing Partners AB", "SE"),
    ("Aargau Credit & Treasury Holding AG", "CH"),
    ("Zentral-Europa Handelsbank AG", "DE"),
    ("Bavaria Energie & Rohstoff Holding GmbH", "DE"),
    ("Lombardia Strutturati S.p.A.", "IT"),
    ("Geneva Derivatives Group SA", "CH"),
    ("Danube Sovereign Finance Holding AG", "AT"),
    ("Baltic Industrial Treasury AB", "SE"),
    ("Basel Structured Credit AG", "CH"),
    ("Eidgenossische Pfandbrief-Kasse", "CH"),
    ("Svenska Kommunal Kredit AB", "SE"),
    ("Oesterreichische Landesfinanz AG", "AT"),
    ("Nederlandse Export Garantie NV", "NL"),
    ("Zuercher Kantonal Infrastruktur AG", "CH"),
    ("Nordic Hydro & Grid Finance ASA", "NO"),
    ("Vaud Municipal Bond Trust SA", "CH"),
    ("Luxembourg Sovereign Agency SA", "LU"),
    ("Flanders Public Treasury NV", "BE"),
    ("Baden-Wuerttemberg Utility Finance GmbH", "DE"),
    ("Helsinki Covered Funding Oyj", "FI"),
    ("Bernese Transport Infrastructure AG", "CH"),
]
PARENT_NAMES = [x[0] for x in PARENT_GROUPS]
PARENT_DOMS = [x[1] for x in PARENT_GROUPS]

BOOK_VENUES = {
    "NORD-EQ": ["CCP-EUREX", "CCP-SIX", "CCP-EUREX"],
    "ALPEN-IR": ["CCP-LCH", "CCP-EUREX", "CCP-SIX"],
    "RHEIN-FX": ["CCP-LCH", "CCP-CLS", "CCP-LCH"],
    "SUD-CR": ["CCP-ICE", "CCP-LCH", "CCP-ICE"],
    "JURA-CM": ["CCP-EEX", "CCP-LME", "CCP-EEX"],
    "AARE-HY": ["CCP-EUREX", "CCP-LCH", "CCP-SIX"],
}

SUB_SUFFIXES = [
    ("Covered Bond SPV", "LU"),
    ("Mortgage Finance AG", "CH"),
    ("Funding Vehicle SA", "LU"),
    ("Treasury Conduit BV", "NL"),
    ("Pfandbrief GmbH", "DE"),
    ("Capital Markets Ltd", "IE"),
    ("Clearing Notes AG", "CH"),
]

RATINGS_SAFE = ["AAA", "AA+", "AA", "AA-", "A+", "A"]
RATINGS_PARENT_HI = ["BBB+", "BBB", "BBB-", "BB+"]
RATINGS_PARENT_LO = ["AAA", "AA+", "AA", "AA-"]
ASSET_CLASSES = ["Covered Bond", "Senior Bank Note", "SPV Funding Note", "Agency Debenture", "Corporate Bond"]
HOUR_LABELS = ["09:00", "10:00", "11:00", "12:00", "13:00", "14:00", "15:00", "16:00"]


def trading_dates_2026():
    """Exact 252 Swiss/Eurex trading days strictly within 2026 (2026-01-02 through 2026-12-30)."""
    return C.trading_dates_2026()


def _write_csv(path, headers, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)
    return len(rows)


def _style_sheet(ws, widths):
    hdr_fill = PatternFill("solid", fgColor="1B365D")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1F2937")
    for cell in ws[1]:
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.font = body_font
    for idx, w in enumerate(widths, 1):
        col = openpyxl.utils.get_column_letter(idx)
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "A2"


def build(target_dir, world=None):
    os.makedirs(target_dir, exist_ok=True)
    data = world if world is not None else C.simulate_world(C.SEED)
    rng = np.random.default_rng(C.SEED + 77)
    dates = trading_dates_2026()
    counts = {}

    # 1. market_volatility_regime_2026.csv
    week_day_map = {int(d): f"2026-W{wi + 1:02d}" for wi, d in enumerate(data["week_days"])}
    vol_rows = []
    for d_i, d_dt in enumerate(dates):
        wk = week_day_map.get(d_i, "")
        vol_rows.append([
            d_i + 1,
            d_dt.isoformat(),
            f"{data['V'][d_i]:.6f}",
            "1" if wk else "0",
            wk,
        ])
    counts["vol"] = _write_csv(
        os.path.join(target_dir, FILES["vol"]),
        ["trading_day_seq", "trade_date", "vol_index", "is_weekly_haircut_fix", "week_id"],
        vol_rows,
    )

    # 2. clearing_subaccount_crosswalk.csv (18 active sub-accounts + 6 retired)
    xwalk_rows = []
    sub_defs = {}
    for bi, b in enumerate(C.BOOKS):
        sub_defs[b] = []
        venues = BOOK_VENUES[b]
        for s_i in range(3):
            new_id = f"SUB-{b}-{s_i + 1:02d}"
            use_legacy = (s_i == 0)
            leg_id = f"ACCT-{100 + bi * 10 + s_i + 1}"
            unit = "CHF_K" if s_i == 0 else "CHF_M"
            sub_defs[b].append((new_id, leg_id if use_legacy else new_id, unit))
            xwalk_rows.append([
                new_id,
                leg_id,
                b,
                BOOK_NAMES[b],
                venues[s_i],
                "ACTIVE",
                "2025-07-01",
                "2099-12-31",
            ])
    for r_i in range(6):
        b = C.BOOKS[r_i]
        xwalk_rows.append([
            f"SUB-RET-{r_i + 1:02d}",
            f"ACCT-09{r_i + 1}",
            b,
            BOOK_NAMES[b],
            BOOK_VENUES[b][0],
            "RETIRED",
            "2023-01-01",
            "2025-06-30",
        ])
    counts["xwalk"] = _write_csv(
        os.path.join(target_dir, FILES["xwalk"]),
        ["subaccount_id", "legacy_account_code", "book_id", "book_name", "ccp_venue", "status", "effective_from", "effective_to"],
        xwalk_rows,
    )

    # 3. hourly_ccp_calls_2026.csv (36,288 rows: 6 books x 3 sub-accounts x 252 days x 8 hours)
    call_rows = []
    for b in C.BOOKS:
        cp = data["s1"][b]["c_pos"]
        cn = data["s1"][b]["c_neg"]
        subs = sub_defs[b]
        for d_i, d_dt in enumerate(dates):
            d_str = d_dt.strftime("%d.%m.%Y") if d_dt.month <= 3 else d_dt.isoformat()
            for h_i in range(C.HOURS_DAY):
                w = rng.dirichlet([3.2, 2.5, 2.0])
                cp_tot = float(cp[d_i, h_i])
                cn_tot = float(cn[d_i, h_i])
                p_parts = [cp_tot * w[0], cp_tot * w[1], cp_tot - cp_tot * w[0] - cp_tot * w[1]]
                n_parts = [cn_tot * w[0], cn_tot * w[1], cn_tot - cn_tot * w[0] - cn_tot * w[1]]
                for s_i, (new_id, raw_id, unit) in enumerate(subs):
                    mult = 1000.0 if unit == "CHF_K" else 1.0
                    call_rows.append([
                        d_str,
                        HOUR_LABELS[h_i],
                        raw_id,
                        unit,
                        f"{p_parts[s_i] * mult:.6f}",
                        f"{n_parts[s_i] * mult:.6f}",
                    ])
    counts["calls"] = _write_csv(
        os.path.join(target_dir, FILES["calls"]),
        ["trade_date", "slot_cet", "account_code", "currency_unit", "vm_call_outflow", "vm_return_notice"],
        call_rows,
    )

    # 4. eod_margin_settlements_2026.csv (1,512 rows)
    eod_rows = []
    for b in C.BOOKS:
        en = data["s1"][b]["eod_net"]
        cp_d = np.sum(data["s1"][b]["c_pos"], axis=1)
        cn_d = np.sum(data["s1"][b]["c_neg"], axis=1)
        for d_i, d_dt in enumerate(dates):
            eod_rows.append([
                d_dt.isoformat(),
                b,
                f"{cp_d[d_i]:.6f}",
                f"{cn_d[d_i]:.6f}",
                f"{en[d_i]:.6f}",
                "CHF_M",
            ])
    counts["eod"] = _write_csv(
        os.path.join(target_dir, FILES["eod"]),
        ["settlement_date", "book_id", "gross_calls_chf_m", "gross_returns_chf_m", "eod_net_vm_chf_m", "currency_unit"],
        eod_rows,
    )

    # 5. treasury_pool_snapshots_2026.csv (3,024 rows)
    snap_rows = []
    for b in C.BOOKS:
        s11 = data["s1"][b]["snap_11"]
        s15 = data["s1"][b]["snap_15"]
        for d_i, d_dt in enumerate(dates):
            snap_rows.append([
                d_dt.strftime("%d.%m.%Y"),
                "11:00",
                b,
                f"{s11[d_i]:.6f}",
                "CHF_M",
                "VERIFIED",
            ])
            snap_rows.append([
                d_dt.isoformat(),
                "15:00",
                b,
                f"{s15[d_i]:.6f}",
                "CHF_M",
                "VERIFIED",
            ])
    counts["snaps"] = _write_csv(
        os.path.join(target_dir, FILES["snaps"]),
        ["snapshot_date", "snapshot_time_cet", "book_id", "uncollected_vm_balance_chf_m", "currency_unit", "recon_status"],
        snap_rows,
    )

    # 6. Multi-hop guarantee hierarchy & guarantor financials (domiciles match legal suffixes!)
    bonds = data["bonds"]
    hier_rows = []
    gfin_rows = []
    for p in range(C.N_PARENTS):
        pid = f"ULT-{p + 1:02d}"
        lev = float(data["parent_lev"][p])
        rat = RATINGS_PARENT_HI[p % len(RATINGS_PARENT_HI)] if p < 12 else RATINGS_PARENT_LO[p % len(RATINGS_PARENT_LO)]
        gfin_rows.append([
            pid,
            PARENT_NAMES[p],
            "ULTIMATE_PARENT",
            PARENT_DOMS[p],
            rat,
            f"{lev:.4f}",
            f"{rng.uniform(4.2, 28.5):.2f}",
            "2026-12-31",
        ])

    inter_lv1 = {}
    inter_lv2 = {}
    for p in range(C.N_PARENTS):
        pid = f"ULT-{p + 1:02d}"
        mid1 = f"HLD-{p + 1:02d}A"
        mid2 = f"HLD-{p + 1:02d}B"
        inter_lv1[p] = mid1
        inter_lv2[p] = mid2
        hier_rows.append([mid1, pid, "PARENT_GUARANTEE", "100.0", "2021-01-01", "2099-12-31"])
        hier_rows.append([mid2, mid1, "SUB_HOLDING_GUARANTEE", "100.0", "2022-03-01", "2099-12-31"])
        gfin_rows.append([mid1, f"{PARENT_NAMES[p].split()[0]} Euro Funding HoldCo SA", "INTERMEDIATE_HOLDING",
                          "LU", "A+", f"{rng.uniform(2.5, 4.4):.4f}",
                          f"{rng.uniform(1.1, 4.8):.2f}", "2026-12-31"])
        gfin_rows.append([mid2, f"{PARENT_NAMES[p].split()[0]} Regional Treasury BV", "INTERMEDIATE_HOLDING",
                          "NL", "AA-", f"{rng.uniform(2.1, 3.8):.4f}",
                          f"{rng.uniform(0.8, 3.2):.2f}", "2026-12-31"])

    issuers_by_parent = {p: [] for p in range(C.N_PARENTS)}
    iss_counter = 1
    ma_dates = [
        ("2026-03-31", "2026-04-01"),
        ("2026-05-31", "2026-06-01"),
        ("2026-06-30", "2026-07-01"),
        ("2026-09-30", "2026-10-01"),
    ]
    for p in range(C.N_PARENTS):
        pid = f"ULT-{p + 1:02d}"
        base_nm = PARENT_NAMES[p].split()[0]
        for k in range(7):
            iid = f"ISS-{iss_counter:03d}"
            iss_counter += 1
            hops = int(rng.choice([1, 2, 3], p=[0.30, 0.35, 0.35]))
            parent_link = pid if hops == 1 else (inter_lv1[p] if hops == 2 else inter_lv2[p])
            # Organic random historical M&A re-parenting (~16% of issuers, varied quarter-end cutovers)
            if rng.random() < 0.16:
                old_p = f"ULT-{((p + int(rng.integers(3, 19))) % C.N_PARENTS) + 1:02d}"
                end_old, start_new = ma_dates[int(rng.integers(0, len(ma_dates)))]
                hier_rows.append([iid, old_p, "LEGACY_GUARANTEE", "100.0", "2022-01-01", end_old])
                hier_rows.append([iid, parent_link, "FULL_UNCONDITIONAL_GUARANTEE", "100.0", start_new, "2099-12-31"])
            else:
                hier_rows.append([iid, parent_link, "FULL_UNCONDITIONAL_GUARANTEE", "100.0", "2023-01-01", "2099-12-31"])
            iss_lev = float(rng.uniform(1.9, 4.3))
            rat = RATINGS_SAFE[int(rng.integers(0, len(RATINGS_SAFE)))]
            suffix, sub_dom = SUB_SUFFIXES[k]
            gfin_rows.append([
                iid,
                f"{base_nm} {suffix} {k + 1}",
                "ISSUING_SUBSIDIARY",
                sub_dom,
                rat,
                f"{iss_lev:.4f}",
                f"{rng.uniform(0.35, 2.40):.2f}",
                "2026-12-31",
            ])
            issuers_by_parent[p].append((iid, rat, iss_lev))

    counts["hier"] = _write_csv(
        os.path.join(target_dir, FILES["hier"]),
        ["entity_id", "parent_entity_id", "guarantee_type", "guarantee_coverage_pct", "effective_from", "effective_to"],
        hier_rows,
    )
    counts["gfin"] = _write_csv(
        os.path.join(target_dir, FILES["gfin"]),
        ["entity_id", "legal_name", "entity_role", "domicile", "standalone_rating", "consolidated_leverage_x", "equity_buffer_chf_bn", "reporting_date"],
        gfin_rows,
    )

    # 7. guarantor_factor_betas_2026.csv
    gbeta_rows = []
    for p in range(C.N_PARENTS):
        v = data["parent_factors"][p]
        gbeta_rows.append([f"ULT-{p + 1:02d}", "ULTIMATE_PARENT"] + [f"{x:.6f}" for x in v])
    for b in C.BOOKS:
        v = data["book_fmap"][b]
        gbeta_rows.append([b, "CLEARING_BOOK"] + [f"{x:.6f}" for x in v])
    counts["gbeta"] = _write_csv(
        os.path.join(target_dir, FILES["gbeta"]),
        ["entity_id", "entity_type", "fac_eq", "fac_ir", "fac_fx", "fac_cr", "fac_cm", "fac_hy"],
        gbeta_rows,
    )

    # 8. collateral_pledge_inventory_2026.csv (288 active ISINs + organic random superseded Q3 drafts)
    pledge_rows = []
    isin_list = []
    for idx, bnd in enumerate(bonds):
        isin = f"CH0{410000 + idx:06d}{(idx * 7 + 3) % 10}"
        isin_list.append(isin)
        up = bnd["ult_parent"]
        iid, rat, _ = issuers_by_parent[up][int(rng.integers(0, len(issuers_by_parent[up])))]
        ac = ASSET_CLASSES[int(rng.integers(0, len(ASSET_CLASSES)))]
        has_sup = (rng.random() < 0.165)
        if has_sup:
            pledge_rows.append([
                isin,
                bnd["book"],
                iid,
                rat,
                ac,
                f"{bnd['dur'] + float(rng.uniform(0.18, 0.31)):.4f}",
                f"{bnd['mv_2027'] * float(rng.uniform(0.91, 1.07)):.6f}",
                f"{max(1.2, bnd['base_hc'] + float(rng.uniform(-0.35, 0.45))):.4f}",
                "V1",
                "2026-09-30",
                "SUPERSEDED",
            ])
        pledge_rows.append([
            isin,
            bnd["book"],
            iid,
            rat,
            ac,
            f"{bnd['dur']:.4f}",
            f"{bnd['mv_2027']:.6f}",
            f"{bnd['base_hc']:.4f}",
            "V2" if has_sup else "V1",
            "2026-12-31",
            "ACTIVE",
        ])
    counts["pledge"] = _write_csv(
        os.path.join(target_dir, FILES["pledge"]),
        ["isin", "book_id", "issuer_id", "issuer_standalone_rating", "asset_class", "duration_yrs",
         "projected_mv_2027_chf_m", "baseline_haircut_pct", "version_id", "as_of_date", "record_status"],
        pledge_rows,
    )

    # 9. collateral_haircut_history_2026.csv (14,976 rows: 288 ISINs x 52 Friday/week-end dates)
    hc_rows = []
    hc_obs = data["hc_obs"]
    for w_i, d_i in enumerate(data["week_days"]):
        wk_id = f"2026-W{w_i + 1:02d}"
        d_iso = dates[int(d_i)].isoformat()
        for b_i, isin in enumerate(isin_list):
            hc_rows.append([
                wk_id,
                d_iso,
                isin,
                bonds[b_i]["book"],
                f"{hc_obs[b_i, w_i]:.4f}",
            ])
    counts["hc_hist"] = _write_csv(
        os.path.join(target_dir, FILES["hc_hist"]),
        ["week_id", "valuation_date", "isin", "book_id", "observed_haircut_pct"],
        hc_rows,
    )

    # 10 & 12. Build exact aligned 2026 delivery/IMM/auction calendar windows AND matching daily lots!
    # Every linked_window_id in collateral_allocation_lots_2026.csv exists identically in exchange_delivery_calendar_2026_2027.csv!
    imm_starts = [52, 115, 178, 238]
    deliv_starts = list(range(14, C.DAYS_2026, 21))
    cal_2026_rows = [
        ["WIN-2026-BASE", "2026", "BASELINE_RESERVE", "SIX / Eurex Standing Buffer",
         dates[0].isoformat(), dates[-1].isoformat(), "34.00"],
    ]
    imm_day_win = {}
    for qi, q_s in enumerate(imm_starts, 1):
        wid = f"WIN-2026-IMM-Q{qi}"
        end_i = min(C.DAYS_2026 - 1, q_s + 3)
        cal_2026_rows.append([
            wid, "2026", "IMM_ROLL", f"Eurex / LCH Q{qi} IMM Roll",
            dates[q_s].isoformat(), dates[end_i].isoformat(), f"{66.0 + 2.0 * qi:.2f}",
        ])
        for dd in range(q_s, end_i + 1):
            imm_day_win[dd] = wid

    deliv_day_win = {}
    for mi, m_s in enumerate(deliv_starts, 1):
        wid = f"WIN-2026-DEL-{mi:02d}"
        end_i = min(C.DAYS_2026 - 1, m_s + 2)
        ev_type = "PHYSICAL_DELIVERY" if (mi % 2 == 1) else "SOVEREIGN_AUCTION"
        venue = "EEX Power & Metals Delivery" if ev_type == "PHYSICAL_DELIVERY" else "Swiss / Bund Debt Auction Settlement"
        cal_2026_rows.append([
            wid, "2026", ev_type, venue,
            dates[m_s].isoformat(), dates[end_i].isoformat(), f"{46.0 + (mi % 4) * 3.0:.2f}",
        ])
        for dd in range(m_s, end_i + 1):
            deliv_day_win[dd] = (wid, ev_type)

    lot_rows = []
    n_lots_day = 85
    for d_i, d_dt in enumerate(dates):
        d_iso = d_dt.isoformat()
        e_tot = float(data["E_planned"][d_i])
        h_tot = float(data["H_avail"][d_i])
        n_enc = max(12, min(68, int(round(n_lots_day * e_tot / C.K_POOL_CHF_M))))
        n_free = n_lots_day - n_enc
        w_e = rng.dirichlet(np.full(n_enc, 2.2))
        w_f = rng.dirichlet(np.full(n_free, 2.2))
        e_vals = [e_tot * x for x in w_e[:-1]]
        e_vals.append(e_tot - sum(e_vals))
        f_vals = [h_tot * x for x in w_f[:-1]]
        f_vals.append(h_tot - sum(f_vals))
        imm_wid = imm_day_win.get(d_i)
        del_info = deliv_day_win.get(d_i)
        lot_seq = 1
        for val in e_vals:
            if imm_wid and (lot_seq % 2 == 0):
                st = "ENCUMBERED_IMM"
                win = imm_wid
            elif del_info and (lot_seq % 3 != 0):
                win, ev_t = del_info
                st = "ENCUMBERED_DELIVERY" if ev_t == "PHYSICAL_DELIVERY" else "ENCUMBERED_AUCTION"
            else:
                st = "ENCUMBERED_BASELINE"
                win = "WIN-2026-BASE"
            lot_rows.append([d_iso, f"LOT-{d_i + 1:03d}-{lot_seq:02d}", st, win, f"{val:.6f}"])
            lot_seq += 1
        for val in f_vals:
            lot_rows.append([d_iso, f"LOT-{d_i + 1:03d}-{lot_seq:02d}", "FREE_POOL", "UNENCUMBERED", f"{val:.6f}"])
            lot_seq += 1
    counts["lots"] = _write_csv(
        os.path.join(target_dir, FILES["lots"]),
        ["trade_date", "lot_id", "lot_status", "linked_window_id", "lot_chf_m"],
        lot_rows,
    )

    # 11. omnibus_offset_history_2026.csv (1,512 rows)
    off_rows = []
    for b in C.BOOKS:
        L_d = data["s3"][b]["L_d"]
        th_d = data["s3"][b]["theta_obs"]
        for d_i, d_dt in enumerate(dates):
            off_rows.append([
                d_dt.isoformat(),
                b,
                f"{L_d[d_i]:.6f}",
                f"{th_d[d_i]:.6f}",
                "1" if data["is_delivery_day"][d_i] else "0",
            ])
    counts["offset"] = _write_csv(
        os.path.join(target_dir, FILES["offset"]),
        ["trade_date", "book_id", "gross_vm_demand_chf_m", "realized_offset_ratio", "is_delivery_or_imm_day"],
        off_rows,
    )

    # 12. exchange_delivery_calendar_2026_2027.csv (aligned 2026 + 2027 peak overlap = 178.00 CHF M)
    cal_2027_rows = [
        ["WIN-2027-BASE", "2027", "BASELINE_RESERVE", "SIX / Eurex Standing Buffer", "2027-01-04", "2027-12-30", "38.00"],
        ["WIN-2027-IMM-Q1", "2027", "IMM_ROLL", "Eurex / LCH Q1 IMM Roll", "2027-03-15", "2027-03-18", "52.00"],
        ["WIN-2027-DEL-Q1", "2027", "PHYSICAL_DELIVERY", "EEX Q1 Power & Metals Delivery", "2027-03-16", "2027-03-18", "44.00"],
        ["WIN-2027-IMM-Q2", "2027", "IMM_ROLL", "Eurex / LCH Q2 IMM Roll", "2027-06-14", "2027-06-17", "54.00"],
        ["WIN-2027-AUC-Q2", "2027", "SOVEREIGN_AUCTION", "Bund & Eidgenossen Syndication", "2027-06-15", "2027-06-17", "34.00"],
        ["WIN-2027-IMM-Q3", "2027", "IMM_ROLL", "Eurex / LCH Q3 IMM Roll", "2027-09-13", "2027-09-17", "56.00"],
        ["WIN-2027-DEL-Q3", "2027", "PHYSICAL_DELIVERY", "EEX / LME Q3 Concurrent Delivery", "2027-09-14", "2027-09-16", "48.00"],
        ["WIN-2027-AUC-Q3", "2027", "SOVEREIGN_AUCTION", "Q3 Sovereign Bund/Confederation Auction", "2027-09-15", "2027-09-16", "36.00"],
        ["WIN-2027-IMM-Q4", "2027", "IMM_ROLL", "Eurex / LCH Q4 IMM Roll", "2027-12-13", "2027-12-16", "55.00"],
        ["WIN-2027-DEL-Q4", "2027", "PHYSICAL_DELIVERY", "EEX Q4 Winter Baseload Delivery", "2027-12-14", "2027-12-16", "46.00"],
    ]
    counts["deliv"] = _write_csv(
        os.path.join(target_dir, FILES["deliv"]),
        ["window_id", "calendar_year", "event_type", "exchange_venue", "start_date", "end_date", "scheduled_encumbrance_chf_m"],
        cal_2026_rows + cal_2027_rows,
    )

    # 13. clearing_schedule_2027.xlsx (usable workbook)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Book_Schedule_2027"
    ws.append([
        "book_id", "book_name", "sched_notional_2027", "sched_weight",
        "projected_mv_2027_chf_m", "stress_vm_demand_2027_chf_m", "existing_facility_2026_chf_m",
    ])
    for b in C.BOOKS:
        bp = C.BOOK_PARAMS[b]
        ws.append([
            b, BOOK_NAMES[b], bp["sched_notional_2027"], bp["sched_weight"],
            bp["mv_2027"], bp["l_stress_2027"], EXISTING_FACILITY[b],
        ])
    _style_sheet(ws, [12, 42, 20, 14, 22, 26, 26])

    ws2 = wb.create_sheet("Macro_Parameters_2027")
    ws2.append(["parameter_code", "parameter_description", "value", "unit", "policy_reference"])
    ws2.append(["VOL_SCALE_2027", "2027 projected market volatility regime scaling multiplier vs 2026", C.V_VOL_SCALE_2027, "ratio", "Policy LCT-LR-2027 Sec 2.1"])
    ws2.append(["V_STRESS_2027", "2027 99% tail stress market volatility index", C.V_STRESS_2027, "index points", "Policy LCT-LR-2027 Sec 2.2"])
    ws2.append(["K_POOL_CHF_M", "Omnibus cross-margin pool gross capacity", C.K_POOL_CHF_M, "CHF M", "Policy LCT-LR-2027 Sec 2.3"])
    ws2.append(["TIER_EXPAND_CHF_M", "Credit-line expansion lower threshold (inclusive)", C.TIER_LINES[1], "CHF M", "Policy LCT-LR-2027 Sec 4.1"])
    ws2.append(["TIER_RENEW_CHF_M", "Maintain / renew lower threshold (inclusive)", C.TIER_LINES[0], "CHF M", "Policy LCT-LR-2027 Sec 4.1"])
    _style_sheet(ws2, [22, 56, 12, 14, 28])
    wb.save(os.path.join(target_dir, FILES["sched_xlsx"]))
    counts["sched_xlsx"] = len(C.BOOKS)

    # 14. Distractor 1: basel_rwa_capital_summary_2026.xlsx (smooth quarterly AR(1) progression!)
    wb_d = openpyxl.Workbook()
    wsd = wb_d.active
    wsd.title = "Quarterly_RWA_2026"
    wsd.append(["quarter", "book_id", "credit_rwa_chf_m", "market_rwa_chf_m", "cva_rwa_chf_m", "cet1_alloc_pct"])
    rwa_state = {
        b: [float(rng.uniform(55.0, 118.0)), float(rng.uniform(24.0, 68.0)),
            float(rng.uniform(6.0, 16.5)), float(rng.uniform(13.8, 15.2))]
        for b in C.BOOKS
    }
    for q_lbl in ["2026-Q1", "2026-Q2", "2026-Q3", "2026-Q4"]:
        for b in C.BOOKS:
            st = rwa_state[b]
            st[0] *= float(rng.uniform(0.96, 1.05))
            st[1] *= float(rng.uniform(0.95, 1.06))
            st[2] *= float(rng.uniform(0.95, 1.05))
            st[3] += float(rng.uniform(-0.18, 0.20))
            wsd.append([q_lbl, b, round(st[0], 2), round(st[1], 2), round(st[2], 2), round(st[3], 2)])
    _style_sheet(wsd, [12, 12, 18, 18, 16, 16])
    wb_d.save(os.path.join(target_dir, FILES["dist_rwa"]))
    counts["dist_rwa"] = 24

    # 15. Distractor 2: swift_wire_ack_latency_2026.csv
    sw_rows = []
    gateways = ["ZRH-SWF-01", "ZRH-SWF-02", "FRA-SWF-01"]
    for d_i, d_dt in enumerate(dates):
        for g_i, gw in enumerate(gateways):
            for sess in ("AM_OPEN", "MIDDAY", "PM_CLOSE", "EOD_CUT"):
                p50 = float(rng.lognormal(mean=4.8, sigma=0.22))
                p99 = p50 * float(rng.uniform(2.1, 3.8))
                sw_rows.append([d_dt.isoformat(), gw, sess, f"{p50:.1f}", f"{p99:.1f}", int(rng.integers(140, 620))])
    counts["dist_swift"] = _write_csv(
        os.path.join(target_dir, FILES["dist_swift"]),
        ["trade_date", "gateway_id", "session_block", "median_ack_ms", "p99_ack_ms", "message_count"],
        sw_rows,
    )

    return counts
