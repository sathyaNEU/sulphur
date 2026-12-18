#!/usr/bin/env python3
"""pack.py: Emit the 13 coupled operational tabular & semi-structured files for ag_task1 v7.5.

Reads directly from core.simulate_bennelong_fund(core.SEED, run_assertions=True) and writes
byte-deterministic CSV, Parquet, and JSONL files under out_dir with:
  - Organic non-round row counts & authentic 2.0-3.5% missingness on non-key metadata fields
  - ZERO leaked px_aud / mid_close_aud / exec_price_aud / gross_notional_aud in fills
  - ZERO px_ex_aud or deployed_cap_aud in security master/actions or FIFO tax lots
  - ZERO AUD notional column in prime_broker_stock_loan_2022_2026.csv
  - ZERO avg_deployed_cap_aud or avg_gross_leverage in fund_admin_monthly_nav_2022_2026.csv
  - ZERO pre-computed ATO/franking/vol/risk columns
  - 2 unlabelled Australian non-equity CSV distractors (Austraclear bond repo & Sydney FX forwards)
"""
import csv
import datetime as dt
import json
import os
import sys

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import core  # noqa: E402

HEDGE_ETFS = {
    "Financials": "OZFN.AX",
    "Materials": "OZMT.AX",
    "Health Care": "OZHC.AX",
    "Industrials": "OZIN.AX",
    "Consumer Discretionary": "OZCD.AX",
    "Consumer Staples": "OZCS.AX",
    "Energy": "OZEN.AX",
    "Information Technology": "OZIT.AX",
}

DESK_CODES = ["SYD-EQ-01", "SYD-EQ-02", "SYD-EQ-04", "SYD-DMA-07", "SYD-ALGO-03"]
PB_SUB_ACCTS = ["MQP-AU-MN1", "MQP-AU-MN2", "MQP-PB-EQ7", "MQP-COLL-04"]
TAX_REVIEWERS = ["K.Harrison", "A.Moreno", "A.Freeman", "J.Reed"]
IC_SLEEVE_NOTES = [
    "Core Systematic Basket",
    "Scheduled Sector Tilt Sleeve",
    "High-Conviction Active Tilt",
    "Liquidity-Capped Rebalance",
]
PRICING_SOURCES = {
    "ASX": "ASX-CLOSING-AUCTION",
    "NYSE": "NYSE-OFFICIAL-CLOSE",
    "LSE": "LSE-UT-CLOSE",
    "NZX": "NZX-OFFICIAL-CLOSE",
}


def _build_asx_bday_set():
    """Regular ASX trading dates across 2022-2027 (excluding weekends and NSW/AU public holidays)."""
    bdays = set(core.build_asx_calendar(2022, 2027))
    # Include 2027 Good Friday / Easter Monday exclusions cleanly
    bdays.discard(dt.date(2027, 3, 26))
    bdays.discard(dt.date(2027, 3, 29))
    # Include 2026-12-31 only if needed? No, roll into Jan 2027 regular ASX bday cleanly
    return bdays


_ASX_BDAYS = _build_asx_bday_set()


def _next_asx_bday(d_str):
    """Roll weekend or NSW/Australian public-holiday settlement dates forward to the next regular ASX business day."""
    d = dt.date.fromisoformat(d_str)
    while d not in _ASX_BDAYS and d.year <= 2027:
        d += dt.timedelta(days=1)
    return d.isoformat()


def _write_csv(path, fieldnames, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def _write_parquet(path, df, schema):
    table = pa.Table.from_pandas(df, schema=schema, preserve_index=False)
    pq.write_table(
        table,
        path,
        compression="snappy",
        row_group_size=50000,
        use_dictionary=True,
        write_statistics=True,
        version="2.6",
    )


def _write_austraclear_distractor(path, rng):
    """Unlabelled Australian sovereign bond repo roll CSV distractor (1,147 organic rows)."""
    bonds = [
        ("ACGB-3.00-NOV33", "AU0000047003", "Commonwealth of Australia", "2033-11-21", 3.00),
        ("ACGB-3.75-MAY34", "AU0000274706", "Commonwealth of Australia", "2034-05-21", 3.75),
        ("ACGB-2.75-JUN35", "AU0000000072", "Commonwealth of Australia", "2035-06-21", 2.75),
        ("ACGB-4.25-DEC35", "AU0000338220", "Commonwealth of Australia", "2035-12-21", 4.25),
        ("NSWTC-3.00-FEB30", "AU3SG0002025", "NSW Treasury Corporation", "2030-02-20", 3.00),
        ("QTC-3.50-AUG30", "AU3SG0001910", "Queensland Treasury Corp", "2030-08-21", 3.50),
        ("TCV-2.25-NOV34", "AU3SG0002322", "Treasury Corp of Victoria", "2034-11-20", 2.25),
    ]
    dealers = ["CBA-FI-SYD", "NAB-RATES", "WBC-REPO", "ANZ-MKTS", "MQG-FICC"]
    dates = core.build_asx_calendar(2026, 2026)
    rows = []
    seq = 40001
    for dt_v in dates:
        # 4 to 5 rolls per trading day -> exact 1,147 rows
        k = 5 if len(rows) < 1147 - 4 * (len(dates) - dates.index(dt_v)) else 4
        if len(rows) + k > 1147:
            k = 1147 - len(rows)
        if k <= 0:
            break
        idxs = rng.choice(len(bonds), size=min(k, len(bonds)), replace=False)
        for idx in idxs:
            code, isin, issuer, mat, cpn = bonds[int(idx)]
            term = int(rng.choice([1, 7, 14, 28, 91], p=[0.42, 0.28, 0.14, 0.10, 0.06]))
            repo_rate = round(float(3.85 + rng.normal(0.0, 0.14) - (0.08 if "ACGB" in code else 0.0)), 4)
            haircut = round(float(1.50 if "ACGB" in code else 2.25), 2)
            face_m = round(float(rng.uniform(8.5, 42.0)), 2)
            note = "" if rng.random() < 0.025 else f"EXCH-ACL-{int(rng.integers(100, 999))}"
            rows.append({
                "roll_id": f"ACL-2026-{seq}",
                "settlement_date": dt_v.isoformat(),
                "security_code": code,
                "isin_id": isin,
                "issuer": issuer,
                "maturity_date": mat,
                "coupon_pct": f"{cpn:.2f}",
                "repo_term_days": term,
                "repo_rate_pct": f"{repo_rate:.4f}",
                "haircut_pct": f"{haircut:.2f}",
                "face_value_aud_m": f"{face_m:.2f}",
                "counterparty_desk": dealers[int(rng.integers(0, len(dealers)))],
                "clearing_ref": note,
            })
            seq += 1
    _write_csv(
        path,
        [
            "roll_id", "settlement_date", "security_code", "isin_id", "issuer",
            "maturity_date", "coupon_pct", "repo_term_days", "repo_rate_pct",
            "haircut_pct", "face_value_aud_m", "counterparty_desk", "clearing_ref",
        ],
        rows,
    )
    return len(rows)


def _write_fx_forwards_distractor(path, rng, w):
    """Unlabelled Sydney AUD/USD & AUD/JPY FX forward points distractor (strictly chronological, RBA-spot-aligned)."""
    tenors = [("1M", 30, 1.0), ("3M", 91, 2.95), ("6M", 182, 5.85), ("12M", 365, 11.40)]
    venues = ["REUTERS-SYD", "EBS-SYD", "BBG-FXGO"]
    # Anchor AUDUSD spot directly to 2026 RBA daily FX series; OU mean-reverting AUDJPY with realistic 3% carry
    dates_2026 = [(t, d) for t, d in enumerate(w["dates"]) if d.year == 2026]
    rows = []
    spot_j = 98.40
    for t_idx, dt_v in dates_2026:
        spot_u = round(1.0 / float(w["fx_to_aud"]["USD"][t_idx]), 5)
        spot_j = spot_j + 0.03 * (98.0 - spot_j) + float(rng.normal(0.0, 0.45))
        for pair, sp, base_pts in [("AUDUSD", spot_u, -18.5), ("AUDJPY", spot_j, -24.5)]:
            for t_lbl, t_days, t_mult in tenors:
                if rng.random() > 0.545:
                    continue
                pts = round(base_pts * t_mult * (1.0 + float(rng.normal(0.0, 0.06))), 2)
                outright = round(sp + pts / (10000.0 if pair == "AUDUSD" else 100.0), 5 if pair == "AUDUSD" else 3)
                basis = round(float(rng.normal(-8.5, 2.4)), 2)
                quote_ref = "" if rng.random() < 0.024 else f"SYD-FX-{int(rng.integers(1000, 9999))}"
                rows.append({
                    "quote_date": dt_v.isoformat(),
                    "ccy_pair": pair,
                    "tenor": t_lbl,
                    "tenor_days": t_days,
                    "spot_mid": f"{sp:.5f}" if pair == "AUDUSD" else f"{sp:.3f}",
                    "forward_points": f"{pts:.2f}",
                    "outright_forward": f"{outright:.5f}" if pair == "AUDUSD" else f"{outright:.3f}",
                    "cross_ccy_basis_bps": f"{basis:.2f}",
                    "quote_venue": venues[int(rng.integers(0, len(venues)))],
                    "dealer_quote_ref": quote_ref,
                })
    _write_csv(
        path,
        [
            "quote_date", "ccy_pair", "tenor", "tenor_days", "spot_mid",
            "forward_points", "outright_forward", "cross_ccy_basis_bps",
            "quote_venue", "dealer_quote_ref",
        ],
        rows,
    )
    return len(rows)


def write_pack(out_dir, w=None):
    """Write all 13 coupled operational tabular & JSONL files into out_dir."""
    os.makedirs(out_dir, exist_ok=True)
    if w is None:
        w = core.simulate_bennelong_fund(core.SEED, run_assertions=True)

    # Separate deterministic RNG for non-key operational metadata & distractors
    rng = np.random.default_rng(core.SEED + 50001)
    T = len(w["dates"])
    N = len(w["stocks"])
    stocks = w["stocks"]
    date_strs = w["date_strs"]
    counts = {}

    # 1. asx_broker_fills_2022_2026.csv (27,775 live fills, local-ccy ONLY, ZERO px_aud leakage!)
    fill_rows = []
    for idx, f in enumerate(w["fills"]):
        assert "mid_close_aud" not in f and "exec_price_aud" not in f and "gross_notional_aud" not in f
        desk = "" if rng.random() < 0.024 else DESK_CODES[int(rng.integers(0, len(DESK_CODES)))]
        vref = "" if rng.random() < 0.023 else f"IRESS-{f['trade_date'].replace('-', '')}-{10000 + (idx % 89999)}"
        fill_rows.append({
            "fill_id": f["fill_id"],
            "trade_date": f["trade_date"],
            "asx_code": f["asx_code"],
            "isin_id": f["isin_id"],
            "side": f["side"],
            "shares": f["shares"],
            "exec_ccy": f["exec_ccy"],
            "exec_price_local": f"{f['exec_price_local']:.5f}",
            "brokerage_bps_ex_gst": f"{f['brokerage_bps_ex_gst']:.2f}",
            "gst_rate": f"{f['gst_rate']:.2f}",
            "broker_desk_id": desk,
            "venue_exec_ref": vref,
        })
    _write_csv(
        os.path.join(out_dir, "asx_broker_fills_2022_2026.csv"),
        [
            "fill_id", "trade_date", "asx_code", "isin_id", "side", "shares",
            "exec_ccy", "exec_price_local", "brokerage_bps_ex_gst", "gst_rate",
            "broker_desk_id", "venue_exec_ref",
        ],
        fill_rows,
    )
    counts["asx_broker_fills_2022_2026.csv"] = len(fill_rows)

    # 2 & 3. asx_daily_holdings_2022_2026.parquet & asx_daily_prices_2022_2026.parquet
    h_dates, h_codes, h_isins, h_shares, h_batch = [], [], [], [], []
    p_dates, p_codes, p_isins, p_exch, p_ccy, p_close, p_src = [], [], [], [], [], [], []
    shares_mat = w["shares"]
    px_home_mat = w["px_home"]

    for t in range(T):
        ds = date_strs[t]
        b_tag = f"PERP-{ds.replace('-', '')}-EOD"
        for i, st in enumerate(stocks):
            if st["start_day"] <= t <= st["end_day"]:
                h_dates.append(ds)
                h_codes.append(st["asx_code"])
                h_isins.append(st["isin_id"])
                h_shares.append(int(shares_mat[t, i]))
                h_batch.append(None if rng.random() < 0.026 else b_tag)

                p_dates.append(ds)
                p_codes.append(st["asx_code"])
                p_isins.append(st["isin_id"])
                p_exch.append(st["home_exch"])
                p_ccy.append(st["home_ccy"])
                p_close.append(float(px_home_mat[t, i]))
                p_src.append(None if rng.random() < 0.022 else PRICING_SOURCES[st["home_exch"]])

    df_hold = pd.DataFrame({
        "trade_date": h_dates,
        "asx_code": h_codes,
        "isin_id": h_isins,
        "eod_shares": np.array(h_shares, dtype=np.int64),
        "custody_batch_ref": h_batch,
    })
    _write_parquet(
        os.path.join(out_dir, "asx_daily_holdings_2022_2026.parquet"),
        df_hold,
        pa.schema([
            ("trade_date", pa.string()),
            ("asx_code", pa.string()),
            ("isin_id", pa.string()),
            ("eod_shares", pa.int64()),
            ("custody_batch_ref", pa.string()),
        ]),
    )
    counts["asx_daily_holdings_2022_2026.parquet"] = len(df_hold)

    df_px = pd.DataFrame({
        "trade_date": p_dates,
        "asx_code": p_codes,
        "isin_id": p_isins,
        "home_exch": p_exch,
        "home_ccy": p_ccy,
        "close_price_home": np.array(p_close, dtype=np.float64),
        "pricing_source": p_src,
    })
    _write_parquet(
        os.path.join(out_dir, "asx_daily_prices_2022_2026.parquet"),
        df_px,
        pa.schema([
            ("trade_date", pa.string()),
            ("asx_code", pa.string()),
            ("isin_id", pa.string()),
            ("home_exch", pa.string()),
            ("home_ccy", pa.string()),
            ("close_price_home", pa.float64()),
            ("pricing_source", pa.string()),
        ]),
    )
    counts["asx_daily_prices_2022_2026.parquet"] = len(df_px)

    # 4. rba_fx_rates_daily_2022_2026.csv (1,264 regular ASX sessions)
    fx_rows = []
    for t in range(T):
        fnote = "" if rng.random() < 0.022 else "RBA-1600-AEST-FIX"
        fx_rows.append({
            "trade_date": date_strs[t],
            "aud_per_usd": f"{w['fx_to_aud']['USD'][t]:.6f}",
            "aud_per_gbp": f"{w['fx_to_aud']['GBP'][t]:.6f}",
            "aud_per_nzd": f"{w['fx_to_aud']['NZD'][t]:.6f}",
            "rba_cash_rate_pct": f"{w['rba_cash_daily'][t]:.4f}",
            "asx200_daily_ret": f"{w['asx200_ret'][t]:.7f}",
            "rba_fix_note": fnote,
        })
    _write_csv(
        os.path.join(out_dir, "rba_fx_rates_daily_2022_2026.csv"),
        [
            "trade_date", "aud_per_usd", "aud_per_gbp", "aud_per_nzd",
            "rba_cash_rate_pct", "asx200_daily_ret", "rba_fix_note",
        ],
        fx_rows,
    )
    counts["rba_fx_rates_daily_2022_2026.csv"] = len(fx_rows)

    # 5. asx_security_master_and_actions_2022_2026.jsonl (258 unique issuers + 7 splits + 13 takeovers + 2,059 market divs)
    au_roots = [
        "Pilbara", "Yarra", "Barossa", "Kimberley", "Gippsland", "Darling", "Hunter", "Lachlan",
        "Flinders", "Murrumbidgee", "Fremantle", "Wollongong", "Tasman", "Capricorn", "Bass",
        "Eyre", "Torrens", "Fitzroy", "Ord", "Hawkesbury", "Illawarra", "Nepean", "Macleay",
        "Clarence", "Shoalhaven", "Derwent", "Tamar", "Murchison", "Gascoyne", "Ashburton",
        "DeGrey", "Canning", "Cooper", "Surat", "Bowen", "Galilee", "Otway", "Bight",
        "Arafura", "Carpentaria", "Coral", "Whitsunday", "Daintree", "Atherton", "Burnett",
        "Mallee", "Wimmera", "Riverina", "Monaro", "Snowy", "Goulburn", "Loddon", "Campaspe",
        "Ovens", "Kiewa", "Mitchell", "Tambo", "Latrobe", "Bellarine", "Mornington", "Stradbroke",
        "Moreton", "Fraser", "Hervey", "Keppel", "Mackay", "Burdekin", "Herbert", "Tully",
        "Barron", "Endeavour", "Normanton", "Georgina", "Diamantina", "Warrego", "Maranoa",
        "Balonne", "Condamine", "Macintyre", "Gwydir", "Namoi", "Castlereagh", "Macquarie Basin",
        "Bogan", "Paroo", "Bulloo", "Finke", "Todd", "Roper", "Daly", "Victoria River",
        "Katherine", "Arnhem", "Tiwi", "Groote", "Gove", "Barkly", "Tanami", "Gibson",
        "Nullarbor", "Eucla", "Esperance", "Albany", "Bunbury", "Mandurah", "Geraldton",
        "Carnarvon", "Exmouth", "Karratha", "Hedland", "Broome", "Kununurra", "Kalgoorlie",
        "Coolgardie", "Leonora", "Laverton", "Meekatharra", "Wiluna", "Newman", "Tom Price",
    ]
    sec_suffix = {
        "Financials": ["Capital Group", "Financial Holdings", "Trust Partners", "Bancorp", "Asset Management", "Equities"],
        "Materials": ["Minerals", "Resources", "Mining Holdings", "Metals", "Ore & Metals", "Exploration"],
        "Health Care": ["Biotech", "Health Systems", "Diagnostics", "Medical", "Therapeutics", "Life Sciences"],
        "Industrials": ["Infrastructure", "Engineering", "Logistics", "Industrials", "Rail & Ports", "Services"],
        "Consumer Discretionary": ["Retail Group", "Leisure Holdings", "Brands", "Hospitality", "Consumer Group", "Enterprises"],
        "Consumer Staples": ["Agribusiness", "Foods", "Beverages", "Provisions", "Pastoral", "Nutrition"],
        "Energy": ["Energy", "Gas & Power", "Petroleum", "Renewables", "Generation", "Hydrocarbons"],
        "Information Technology": ["Software", "Cloud Systems", "Data Tech", "Digital", "Networks", "Analytics"],
    }
    us_roots = [
        "Cascade", "Chesapeake", "Allegheny", "Mohawk", "Piedmont", "Shenandoah", "Redwood", "Sierra",
        "Columbia", "Hudson", "Potomac", "Willamette", "Wabash", "Ozark", "Cumberland", "Susquehanna",
        "Merrimack", "Kennebec", "Roanoke", "Savannah", "Apalachicola", "Cimarron", "Brazos", "Pecos",
    ]
    uk_roots = [
        "Thames", "Severn", "Clyde", "Tyne", "Mersey", "Humber", "Solent", "Cotswold",
        "Pennine", "Chiltern", "Mendips", "Cheviot", "Albion", "Mercia", "Wessex", "Cumbria",
        "Northumbria", "Brecon", "Galloway", "Lothian", "Fife", "Anglia", "Sussex", "Dorset",
    ]
    nz_roots = [
        "Waikato", "Canterbury", "Otago", "Marlborough", "Southland", "Hawkes Bay",
        "Taranaki", "Nelson", "Manawatu", "Gisborne", "Northland", "Westland",
    ]
    used_names = set()
    ccy_counters = {"AUD": 0, "USD": 0, "GBP": 0, "NZD": 0}
    jsonl_lines = []
    for s_idx, st in enumerate(stocks):
        ccy = st["home_ccy"]
        ci = ccy_counters[ccy]
        ccy_counters[ccy] = ci + 1
        suf_list = sec_suffix[st["gics_sector"]]
        if ccy == "USD":
            roots, entity_suf = us_roots, "Inc (CDI)"
        elif ccy == "GBP":
            roots, entity_suf = uk_roots, "PLC (CDI)"
        elif ccy == "NZD":
            roots, entity_suf = nz_roots, "Ltd (NZ)"
        else:
            roots, entity_suf = au_roots, "Ltd"
        root_nm = roots[ci % len(roots)]
        suf_idx = (ci // len(roots)) % len(suf_list)
        comp_nm = f"{root_nm} {suf_list[suf_idx]} {entity_suf}"
        bump = 1
        while comp_nm in used_names:
            comp_nm = f"{root_nm} {suf_list[(suf_idx + bump) % len(suf_list)]} {entity_suf}"
            bump += 1
            if bump > len(suf_list):
                comp_nm = f"{root_nm} Australia {suf_list[suf_idx]} {entity_suf}"
                break
        used_names.add(comp_nm)

        # Normalize primary-exchange RIC suffixes (.LS -> .L for LSE, .NY -> .N for NYSE)
        raw_ht = st["home_ticker"]
        if raw_ht.endswith(".LS"):
            clean_ht = raw_ht[:-3] + ".L"
        elif raw_ht.endswith(".NY"):
            clean_ht = raw_ht[:-3] + ".N"
        else:
            clean_ht = raw_ht

        rec = {
            "record_type": "SECURITY_MASTER",
            "asx_code": st["asx_code"],
            "company_name": comp_nm,
            "home_ticker": clean_ht,
            "isin_id": st["isin_id"],
            "gics_sector": st["gics_sector"],
            "home_exch": st["home_exch"],
            "home_ccy": ccy,
            "cdi_ratio": float(st["cdi_ratio"]),
            "listing_start_date": date_strs[st["start_day"]],
            "listing_end_date": "" if st["end_day"] == T - 1 else date_strs[st["end_day"]],
            "chess_subregister_note": None if rng.random() < 0.025 else ("CDI-SPONSORED" if st["cdi_ratio"] > 1 else "CHESS-DIRECT"),
        }
        jsonl_lines.append(json.dumps(rec, sort_keys=False))

    for ca in w["corp_actions"]:
        rec = {
            "record_type": ca["ca_type"],
            "ca_id": ca["ca_id"],
            "eff_date": ca["eff_date"],
            "asx_code": ca["asx_code"],
            "isin_id": ca["isin_id"],
            "share_ratio": float(ca["share_ratio"]),
            "cash_boot_ps_aud": float(ca["cash_boot_ps_aud"]),
            "shares_settled": int(ca.get("shares_settled", 0)),
            "total_cash_proceeds_aud": round(float(ca.get("total_cash_proceeds_aud", 0.0)), 2),
        }
        jsonl_lines.append(json.dumps(rec, sort_keys=False))

    for dv in w["div_events"]:
        assert "px_ex_aud" not in dv and "deployed_cap_aud" not in dv
        rec = {
            "record_type": "DIVIDEND_EVENT",
            "div_id": dv["div_id"],
            "asx_code": dv["asx_code"],
            "isin_id": dv["isin_id"],
            "gics_sector": dv["gics_sector"],
            "ex_date": dv["ex_date"],
            "pay_date": _next_asx_bday(dv["pay_date"]),
            "is_special": bool(dv["is_special"]),
            "cash_div_ps_aud": round(float(dv["cash_div_ps_aud"]), 4),
            "franking_pct": round(float(dv["franking_pct"]), 4),
            "registry_ref": None if rng.random() < 0.024 else f"CHESS-DIV-{dv['ex_date'].replace('-', '')}",
        }
        jsonl_lines.append(json.dumps(rec, sort_keys=False))

    with open(os.path.join(out_dir, "asx_security_master_and_actions_2022_2026.jsonl"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(jsonl_lines) + "\n")
    counts["asx_security_master_and_actions_2022_2026.jsonl"] = len(jsonl_lines)

    # 6. fund_admin_monthly_nav_2022_2026.csv (60 audited statements; ZERO leverage/deployed_cap columns!)
    nav_rows = []
    for m in w["monthly_nav"]:
        signoff = "" if rng.random() < 0.034 else f"LFS-AUD-{m['year_month'].replace('-', '')}-FIN"
        nav_rows.append({
            "year_month": m["year_month"],
            "month_end_date": m["month_end_date"],
            "trading_days": m["trading_days"],
            "opening_nav_aud": f"{m['opening_nav_aud']:.2f}",
            "total_comprehensive_pnl_aud": f"{m['total_comprehensive_pnl_aud']:.2f}",
            "net_subscriptions_redemptions_aud": f"{m['net_subscriptions_redemptions_aud']:.2f}",
            "mit_cash_distribution_aud": f"{m['mit_cash_distribution_aud']:.2f}",
            "closing_nav_aud": f"{m['closing_nav_aud']:.2f}",
            "monthly_nav_return": f"{m['monthly_nav_return']:.8f}",
            "admin_signoff_ref": signoff,
        })
    _write_csv(
        os.path.join(out_dir, "fund_admin_monthly_nav_2022_2026.csv"),
        [
            "year_month", "month_end_date", "trading_days", "opening_nav_aud",
            "total_comprehensive_pnl_aud", "net_subscriptions_redemptions_aud",
            "mit_cash_distribution_aud", "closing_nav_aud", "monthly_nav_return",
            "admin_signoff_ref",
        ],
        nav_rows,
    )
    counts["fund_admin_monthly_nav_2022_2026.csv"] = len(nav_rows)

    # 7. bennelong_fy2027_target_weights.csv (374 exact approved FY2027 stock-quarter target weights)
    tw_rows = []
    for r in w["fy2027_target_rows"]:
        snote = "" if rng.random() < 0.024 else IC_SLEEVE_NOTES[int(rng.integers(0, len(IC_SLEEVE_NOTES)))]
        tw_rows.append({
            "forecast_quarter": r["forecast_quarter"],
            "asx_code": r["asx_code"],
            "isin_id": r["isin_id"],
            "gics_sector": r["gics_sector"],
            "target_weight_1x": f"{r['target_weight_1x']:.8f}",
            "ic_sleeve_note": snote,
        })
    _write_csv(
        os.path.join(out_dir, "bennelong_fy2027_target_weights.csv"),
        ["forecast_quarter", "asx_code", "isin_id", "gics_sector", "target_weight_1x", "ic_sleeve_note"],
        tw_rows,
    )
    counts["bennelong_fy2027_target_weights.csv"] = len(tw_rows)

    # 8. asx_sector_hedge_windows_2022_2026.csv (92 documented GICS sector-ETF delta-hedge windows, chronological IDs)
    flat_hw = []
    for s_nm, wins in w["sector_hedge_windows"].items():
        for d0, d1 in wins:
            flat_hw.append((d0, d1, s_nm))
    flat_hw.sort(key=lambda x: (x[0], x[2]))
    hw_rows = []
    yr_seq = {}
    for d0, d1, s_nm in flat_hw:
        yr_seq[d0.year] = yr_seq.get(d0.year, 0) + 1
        seq_str = f"{yr_seq[d0.year]:03d}"
        rsign = "" if rng.random() < 0.022 else f"PRISK-SYD-{d0.year}-{seq_str}"
        hw_rows.append({
            "window_id": f"SHW-{d0.year}-{seq_str}",
            "gics_sector": s_nm,
            "hedge_etf_ticker": HEDGE_ETFS[s_nm],
            "start_date": d0.isoformat(),
            "end_date": d1.isoformat(),
            "risk_signoff_code": rsign,
        })
    _write_csv(
        os.path.join(out_dir, "asx_sector_hedge_windows_2022_2026.csv"),
        ["window_id", "gics_sector", "hedge_etf_ticker", "start_date", "end_date", "risk_signoff_code"],
        hw_rows,
    )
    counts["asx_sector_hedge_windows_2022_2026.csv"] = len(hw_rows)

    # 9. ato_fifo_tax_lots_2022_2026.csv (1,697 long FIFO lots; ZERO pre-computed ATO/franking/deployed_cap columns!)
    lot_rows = []
    lot_seq = 50001
    for lr in w["lot_records"]:
        if lr["side"] != "LONG":
            continue
        assert "deployed_cap_aud" not in lr
        rev = "" if rng.random() < 0.024 else TAX_REVIEWERS[int(rng.integers(0, len(TAX_REVIEWERS)))]
        lot_rows.append({
            "lot_id": f"LOT-{lr['year']}-{lot_seq}",
            "div_id": lr["div_id"],
            "asx_code": lr["asx_code"],
            "ex_date": lr["ex_date"],
            "acq_date": lr["acq_date"],
            "disp_date": lr["disp_date"],
            "shares": int(lr["shares"]),
            "cash_div_aud": f"{lr['cash_div_aud']:.2f}",
            "tax_reviewer_ref": rev,
        })
        lot_seq += 1
    _write_csv(
        os.path.join(out_dir, "ato_fifo_tax_lots_2022_2026.csv"),
        [
            "lot_id", "div_id", "asx_code", "ex_date", "acq_date",
            "disp_date", "shares", "cash_div_aud", "tax_reviewer_ref",
        ],
        lot_rows,
    )
    counts["ato_fifo_tax_lots_2022_2026.csv"] = len(lot_rows)

    # 10. prime_broker_stock_loan_2022_2026.csv (Large messy CSV #2: shares-only borrow ledger + ALL 1,775 ex-date borrows!)
    #     ZERO AUD notional column! Includes regular weekly Wednesday snapshots (~23k rows) + exact ex-date rows!
    pb_rows = []
    ex_short_keys = set()
    # First build map of ex-date short borrows from lot_records
    short_ex_by_day_stock = {}
    for lr in w["lot_records"]:
        if lr["side"] == "SHORT":
            short_ex_by_day_stock.setdefault((lr["ex_date"], lr["asx_code"]), []).append(lr)
            ex_short_keys.add((lr["ex_date"], lr["asx_code"]))

    # Emit weekly Wednesday snapshots (plus every exact ex-date short borrow day!)
    lend_probs = np.array([0.18, 0.17, 0.17, 0.16, 0.11, 0.11, 0.10])
    stock_by_code = {s["asx_code"]: s for s in stocks}
    for t in range(1, T):
        ds = date_strs[t]
        is_wed = (w["dates"][t].weekday() == 2)
        for i, st in enumerate(stocks):
            code = st["asx_code"]
            if (ds, code) in short_ex_by_day_stock:
                for lr in short_ex_by_day_stock[(ds, code)]:
                    sub = "" if rng.random() < 0.026 else PB_SUB_ACCTS[int(rng.integers(0, len(PB_SUB_ACCTS)))]
                    pb_rows.append({
                        "borrow_date": ds,
                        "asx_code": code,
                        "isin_id": st["isin_id"],
                        "div_id": lr["div_id"],
                        "lender_id": lr["lender_id"],
                        "lender_domicile": lr["lender_domicile"],
                        "shares_borrowed": int(lr["shares"]),
                        "stock_loan_fee_bps": f"{core.STOCK_LOAN_FEE_ANN_BPS:.1f}",
                        "borrow_event_type": "EX_DIV_ALLOC",
                        "lender_sub_code": sub,
                    })
            elif is_wed:
                sh_prev = int(shares_mat[t - 1, i])
                if sh_prev < 0:
                    tot_s = abs(sh_prev)
                    # Regular non-ex-date weekly borrow snapshot across 1-2 lenders (sums to abs(shares[t-1, i]))
                    n_l = 1 if (tot_s < 2 or rng.random() < 0.55) else 2
                    c_idx = rng.choice(len(core.LENDER_POOL), size=n_l, replace=False, p=lend_probs)
                    if n_l == 1:
                        sh_split = [tot_s]
                    else:
                        s1 = max(1, min(tot_s - 1, int(round(tot_s * float(rng.uniform(0.35, 0.65))))))
                        sh_split = [s1, tot_s - s1]
                    for li, sh_c in zip(c_idx, sh_split):
                        lid, dom = core.LENDER_POOL[int(li)]
                        sub = "" if rng.random() < 0.026 else PB_SUB_ACCTS[int(rng.integers(0, len(PB_SUB_ACCTS)))]
                        pb_rows.append({
                            "borrow_date": ds,
                            "asx_code": code,
                            "isin_id": st["isin_id"],
                            "div_id": "",
                            "lender_id": lid,
                            "lender_domicile": dom,
                            "shares_borrowed": int(sh_c),
                            "stock_loan_fee_bps": f"{core.STOCK_LOAN_FEE_ANN_BPS:.1f}",
                            "borrow_event_type": "WEEKLY_SNAPSHOT",
                            "lender_sub_code": sub,
                        })
    _write_csv(
        os.path.join(out_dir, "prime_broker_stock_loan_2022_2026.csv"),
        [
            "borrow_date", "asx_code", "isin_id", "div_id", "lender_id",
            "lender_domicile", "shares_borrowed", "stock_loan_fee_bps",
            "borrow_event_type", "lender_sub_code",
        ],
        pb_rows,
    )
    counts["prime_broker_stock_loan_2022_2026.csv"] = len(pb_rows)

    # 11. strategy_signal_archive_2022_2026.jsonl (1,264 daily pre-cost paper backtest lines)
    sig_lines = []
    for t in range(T):
        rc_note = None if rng.random() < 0.023 else f"BEN-RES-ALPHA-v3.{2 if w['dates'][t].year >= 2024 else 1}"
        rec = {
            "trade_date": date_strs[t],
            "model_version": "ASX300-MN-SIGNAL-3.2",
            "gross_exposure_target": 2.0,
            "paper_pre_cost_ret_1x": round(float(w["signal_backtest_ret_daily"][t]), 8),
            "research_cluster_note": rc_note,
        }
        sig_lines.append(json.dumps(rec, sort_keys=False))
    with open(os.path.join(out_dir, "strategy_signal_archive_2022_2026.jsonl"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(sig_lines) + "\n")
    counts["strategy_signal_archive_2022_2026.jsonl"] = len(sig_lines)

    # 12 & 13. Unlabelled Australian non-equity CSV distractors
    counts["asx_austraclear_fixed_income_roll_2026.csv"] = _write_austraclear_distractor(
        os.path.join(out_dir, "asx_austraclear_fixed_income_roll_2026.csv"), rng
    )
    counts["sydney_fx_hedging_forward_points_2026.csv"] = _write_fx_forwards_distractor(
        os.path.join(out_dir, "sydney_fx_hedging_forward_points_2026.csv"), rng, w
    )
    return counts, w


if __name__ == "__main__":
    target_dir = os.path.join(os.path.dirname(HERE), "target")
    c, _ = write_pack(target_dir)
    for k, v in sorted(c.items()):
        print(f"  {k:52s} {v:>8,d} rows")
