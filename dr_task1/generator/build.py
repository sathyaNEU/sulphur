#!/usr/bin/env python3
"""dr_task1/generator/build.py: Deterministic Stage 3/4 generator for dr_task1
(Limmat Education and Heritage Foundation -- FY2027 Alpine Systematic Equity Capacity Sizing).

Imports the unified real-world-mirroring operational universe from dr_task1/generator/core.py
(seed=20261218) and emits:
  - 17 domain-authentic input files across 8 formats (.csv, .docx, .json, .parquet, .tsv, .txt, .xlsx, .xml)
    under dr_task1/target/ (or --out <dir> for byte-identical rebuild verification),
  - target.zip via postprocess.zip_folder (UTC timestamps aligned to OOXML core.xml, distinct per file),
  - 2 golden deliverables (alpine_capacity_analysis.xlsx with live formulas + verified cached values,
    fy2027_mandate_sizing_deck.pptx with 6 slides and 4 clean charts) under dr_task1/golden/ and golden.zip,
  - generator/figures.json, generator/effort.json, and metadata.json.

ZERO Policy PDF, ZERO SQLite, ZERO Gen-1/Gen-2 boilerplate, ZERO planted model-selection contests.
"""
import argparse
import csv
import datetime as dt
import io
import json
import math
import os
import random
import re
import shutil
import statistics
import sys
import xml.etree.ElementTree as ET
import zipfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
import pyarrow as pa
import pyarrow.parquet as pq
from docx import Document
from docx.shared import Pt, RGBColor
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor as PptRGB
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches as PptIn, Pt as PptPt

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
REPO = os.path.abspath(os.path.join(TASK_DIR, ".."))
WRITERS_DIR = os.path.join(REPO, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
sys.path.insert(0, HERE)
sys.path.insert(0, WRITERS_DIR)

import core  # noqa: E402
import postprocess  # noqa: E402

SEED = 20261218
ORG_NAME = "Limmat Education and Heritage Foundation"
AS_OF = "2026-12-31"
OPEN_SNAP_DATE = "2021-12-30"  # Final SIX Swiss Exchange trading day of FY2021

SECTORS = [
    "Industrials",
    "Healthcare",
    "Financials",
    "Information Technology",
    "Consumer Staples",
    "Materials",
    "Consumer Discretionary",
    "Utilities",
]
SECTOR_SHORT = ["IND", "HLT", "FIN", "TEC", "CST", "MAT", "CDI", "UTL"]

LEGACY_SLEEVES = ["HELVETIA_CORE", "DACH_QUALITY", "RHEIN_INCOME"]
LEGACY_SHARES = list(core.LEGACY_SHARES)

# Swiss/DACH authentic-sounding fictional issuers (distinct from real SIX/DAX/ATX tickers & names)
PREFIXES = [
    "Aare", "Sihl", "Birs", "Reuss", "Thur", "Glatt", "Toss", "Emme", "Kander", "Simme",
    "Saane", "Broye", "Orbe", "Maggia", "Brenno", "Moesa", "Inn", "Albula", "Landquart", "Plessur",
    "Seez", "Linth", "Muota", "Suren", "Wigger", "Suhre", "Wyna", "Bünz", "Ergolz", "Lüssel",
    "Sorne", "Birse", "Doubs", "Arve", "Dranse", "Borgne", "Navizence", "Vispa", "Kiental", "Saltina",
    "Mera", "Poschiavo", "Vorderrhein", "Hinterrhein", "Rheinwald", "Prättigau", "Schanfigg", "Toggenburg",
    "Appenzell", "Säntis", "Churfirsten", "Pilatus", "Rigi", "Titlis", "Mythen", "Brünig", "Grimsel",
    "Furka", "Susten", "Gotthard", "Lukmanier", "Bernina", "Maloja", "Julier", "Splügen", "Flüela",
    "Ofen", "Umbrail", "Klausen", "Oberalp", "Nufenen", "Simplon", "Gemmi", "Rawil", "Sanetsch",
    "Pillon", "Mosses", "Jaun", "Gurnigel", "Glauben", "Pragel", "Sattelegg", "Etzel", "Albis",
    "Uetli", "Lägern", "Bözberg", "Staffelegg", "Hauenstein", "Passwang", "Weissenstein", "Chasseral",
    "Creux", "Chasseron", "Suchet", "Dent", "Dôle", "Moléson", "Stockhorn", "Niesen", "Brienz",
    "Rothorn", "Schilthorn", "Faulhorn", "Bettmer", "Aletsch", "Mischabel", "Allalin", "Breithorn",
    "Isar", "Lech", "Iller", "Wertach", "Amper", "Loisach", "Mangfall", "Alz", "Salzach", "Traun",
    "Enns", "Mur", "Drau", "Gail", "Möll", "Lieser", "Lavant", "Raab", "Leitha", "Kamp",
    "Krems", "Ybbs", "Erlauf", "Pielach", "Melk", "Steyr", "Alm", "Ager", "Vöckla", "Mattig",
    "Neckar", "Kocher", "Jagst", "Tauber", "Main", "Regnitz", "Pegnitz", "Rednitz", "Altmühl", "Naab",
    "Regen", "Ilz", "Vils", "Rott", "Paar", "Mindel", "Günz", "Kammel", "Brenz", "Fils",
    "Rems", "Murr", "Enz", "Nagold", "Würm", "Kinzig", "Rench", "Murg", "Alb", "Pfinz",
    "Kraich", "Elsenz", "Wiese", "Dreisam", "Elz", "Schutter", "Wutach", "Brigach", "Breg", "Schussen",
    "Argen", "Rotach", "Lauchert", "Eyach", "Starzel", "Ammer", "Glems", "Zaber", "Lein", "Brettach",
    "Bühler", "Wörnitz", "Zusam", "Schmutter", "Sempt", "Glonn", "Würmsee", "Ammersee", "Starnberg", "Tegern",
    "Schlier", "Spitzing", "Walchen", "Kochel", "Staffel", "Forgg", "Plansee", "Achen", "Ziller", "Sill",
    "Ötz", "Pitz", "Kauner", "Paznaun", "Montafon", "Bregenzer", "Dornbirn", "Feldkirch", "Bludenz", "Kufstein",
    "Kitzbühel", "Zell", "Pinzgau", "Pongau", "Lungau", "Tennengau", "Flachgau", "Innviertel", "Hausruck", "Mühl",
    "Traunsee", "Attersee", "Mondsee", "Hallstatt", "Wachau", "Weinviertel", "Mostviertel", "Waldviertel", "Engadin", "Lavaux",
]
SUFFIXES_BY_SECTOR = {
    0: ["Precision AG", "Maschinenbau AG", "Antriebstechnik AG", "Hydraulik AG", "Industriewerke AG", "Automation AG"],
    1: ["MedTech AG", "Diagnostik AG", "Biopharma AG", "Therapeutics AG", "Surgical Systems AG", "LifeSciences AG"],
    2: ["Asset Holdings AG", "Versicherung AG", "Kantonal Finanz AG", "Reinsurance AG", "Credit Partners AG", "Capital AG"],
    3: ["Semiconductors AG", "Photonics AG", "Cloud Systems AG", "Softwarewerke AG", "Microelectronics AG", "Sensorik AG"],
    4: ["Nahrungsmittel AG", "Molkerei Group AG", "Beverage Holdings AG", "Alpine Foods AG", "Ingredients AG", "Nutrition AG"],
    5: ["Spezialchemie AG", "Polymerwerke AG", "Metallurgie AG", "Minerals AG", "Composites AG", "Baustoffe AG"],
    6: ["Horlogerie AG", "Mobility Retail AG", "Apparel Group AG", "Optik Holdings AG", "Home Design AG", "Leisure AG"],
    7: ["Kraftwerke AG", "Wasserkraft AG", "Energie Netze AG", "Grid Infrastructure AG", "Fernwärme AG", "Power AG"],
}


def _ascii_clean(s):
    return (
        s.replace("ü", "ue").replace("ä", "ae").replace("ö", "oe")
        .replace("Ü", "Ue").replace("Ä", "Ae").replace("Ö", "Oe")
        .replace("ß", "ss").replace("é", "e").replace("ô", "o")
    )


def _snap_to_swiss_bday(d_obj):
    """Modified-following snap to a real Swiss business day <= 2026-12-30."""
    cur = min(d_obj, dt.date(2026, 12, 30))
    while cur.weekday() >= 5 or (cur.year, cur.month, cur.day) in core.SIX_HOLIDAYS:
        cur += dt.timedelta(days=1)
        if cur > dt.date(2026, 12, 30):
            cur = dt.date(2026, 12, 30)
            break
    return cur


def _fmt_hhmmss(total_sec):
    h = total_sec // 3600
    m = (total_sec % 3600) // 60
    s = total_sec % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


def build_security_master(u, dates):
    """Build 238 authentic Swiss/DACH equities aligned 1:1 to core.py's splits, IPOs, delistings, and prices."""
    rng = random.Random(SEED + 7001)
    n_stocks = u["n_stocks"]
    exchanges = ["XSWX", "XETR", "XWBO"]
    ex_probs = [0.54, 0.34, 0.12]
    ccy_country = {"XSWX": "CH", "XETR": "DE", "XWBO": "AT"}

    used_tickers = set()
    used_isins = set()
    stocks = []
    for i in range(n_stocks):
        sec = u["sector_of"][i]
        pref = _ascii_clean(PREFIXES[i])
        suff = _ascii_clean(SUFFIXES_BY_SECTOR[sec][i % len(SUFFIXES_BY_SECTOR[sec])])
        name = f"{pref} {suff}"
        r_ex = rng.random()
        ex = exchanges[0] if r_ex < ex_probs[0] else (exchanges[1] if r_ex < ex_probs[0] + ex_probs[1] else exchanges[2])
        ctry = ccy_country[ex]
        base_tk = re.sub(r"[^A-Z]", "", pref.upper())[:3]
        if len(base_tk) < 3:
            base_tk = (base_tk + "X" * 3)[:3]
        suf_ch = ["N", "S", "H", "P", "G", "T", "K", "M", "V", "Z"]
        tk = base_tk + suf_ch[i % len(suf_ch)]
        k_try = 0
        while tk in used_tickers:
            k_try += 1
            tk = base_tk[:2] + chr(65 + ((i + k_try * 7) % 26)) + suf_ch[(i + k_try) % len(suf_ch)]
        used_tickers.add(tk)

        num = rng.randint(100000000, 999999999)
        isin = f"{ctry}{num:09d}{(num % 9) + 1}"
        while isin in used_isins:
            num += 17
            isin = f"{ctry}{num:09d}{(num % 9) + 1}"
        used_isins.add(isin)

        stocks.append({
            "idx": i,
            "name": name,
            "ticker": tk,
            "isin": isin,
            "exchange": ex,
            "sector_id": sec,
            "sector": SECTORS[sec],
            "entry_day": u["entry_day"][i],
            "exit_day": u["exit_day"][i],
            "mcap_m": u["mcap_m"][i],
            "adv_m": u["adv_m"][i],
            "half_spread_bps": u["half_spread_bps"][i],
            "p0_adj": u["p0_adj"][i],
            "split": None,
        })

    # Attach exact split_info from core.py with pre-split legacy ISIN & ticker
    for i, (ex_day, ratio_int) in sorted(u["split_info"].items()):
        ctry = stocks[i]["isin"][:2]
        old_num = rng.randint(100000000, 999999999)
        old_isin = f"{ctry}{old_num:09d}{(old_num % 9) + 1}"
        while old_isin in used_isins:
            old_num += 23
            old_isin = f"{ctry}{old_num:09d}{(old_num % 9) + 1}"
        used_isins.add(old_isin)
        old_tk = stocks[i]["ticker"][:3] + "O"
        if old_tk in used_tickers:
            old_tk = stocks[i]["ticker"][:2] + "Q" + stocks[i]["ticker"][3]
        used_tickers.add(old_tk)
        stocks[i]["split"] = {
            "ex_day": ex_day,
            "ex_date": dates[ex_day].isoformat(),
            "ratio": int(ratio_int),
            "old_isin": old_isin,
            "new_isin": stocks[i]["isin"],
            "old_ticker": old_tk,
            "new_ticker": stocks[i]["ticker"],
        }

    return stocks


def _isin_ticker_on_day(st, d):
    sp = st["split"]
    if sp and d < sp["ex_day"]:
        return sp["old_isin"], sp["old_ticker"]
    return st["isin"], st["ticker"]


def _split_mult_on_day(st, d):
    sp = st["split"]
    if sp and d == sp["ex_day"]:
        return int(sp["ratio"])
    return 1


def _inject_cached_values_xlsx(xlsx_path, cached_map):
    """Inject exact verified <v> cached values into formula cells so openpyxl(data_only=True) and Excel both match."""
    with zipfile.ZipFile(xlsx_path, "r") as zin:
        items = [(i.filename, zin.read(i.filename)) for i in zin.infolist()]
    out = []
    for name, data in items:
        m = re.fullmatch(r"xl/worksheets/sheet(\d+)\.xml", name)
        if m and int(m.group(1)) in cached_map:
            cmap = cached_map[int(m.group(1))]
            s = data.decode("utf-8")
            for ref, val_str in cmap.items():
                pat = re.compile(
                    r'(<c\s+r="' + re.escape(ref) + r'"[^>]*><f[^>]*>.*?</f>)(?:<v>.*?</v>)?(</c>)',
                    re.S,
                )
                if isinstance(val_str, str) and not re.fullmatch(r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", val_str):
                    def repl_str(mm, v=val_str):
                        head = mm.group(1)
                        if ' t="' not in head.split(">")[0]:
                            head = head.replace(f'r="{ref}"', f'r="{ref}" t="str"', 1)
                        esc = v.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                        return f"{head}<v>{esc}</v>{mm.group(2)}"
                    s = pat.sub(repl_str, s, count=1)
                else:
                    s = pat.sub(lambda mm, v=str(val_str): f"{mm.group(1)}<v>{v}</v>{mm.group(2)}", s, count=1)
            data = s.encode("utf-8")
        out.append((name, data))
    with zipfile.ZipFile(xlsx_path, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for name, data in out:
            zout.writestr(name, data)


def _strip_png_metadata(png_bytes):
    """Strip all PNG text/Software chunks via Pillow so zero library tells remain in embedded slide charts."""
    im = Image.open(io.BytesIO(png_bytes))
    buf = io.BytesIO()
    im.save(buf, format="PNG", compress_level=9)
    return buf.getvalue()


def _fig_to_clean_png(fig, dpi=180):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, facecolor="white", metadata={"Software": None})
    plt.close(fig)
    return _strip_png_metadata(buf.getvalue())


def write_pack(target_dir, u, dates, stocks):
    """Write all 17 domain-authentic files into target_dir (zero PDF, zero SQLite)."""
    os.makedirs(target_dir, exist_ok=True)
    n_days = u["n_days"]
    n_stocks = u["n_stocks"]
    n_months = u["n_months"]
    unadj_px_open = u["unadj_px_open"]
    unadj_px = u["unadj_px"]
    active_mask = u["active_mask"]
    rng_aux = random.Random(SEED + 9101)

    # 1. corporate_actions_registry.xml (18 splits, 14 IPOs, 11 acquisition delistings)
    ca_root = ET.Element("CorporateActionsRegistry", {
        "provider": "SIX Financial Information Zurich",
        "account": "PB_MASTER_CH04",
        "as_of": AS_OF,
        "currency": "CHF",
    })
    events = []
    for st in stocks:
        if st["split"]:
            sp = st["split"]
            events.append((sp["ex_date"], "SPLIT", st["idx"], sp))
        if st["entry_day"] > 0:
            events.append((dates[st["entry_day"]].isoformat(), "IPO_LISTING", st["idx"], None))
        if st["exit_day"] < n_days:
            events.append((dates[st["exit_day"]].isoformat(), "ACQUISITION_DELIST", st["idx"], None))
    events.sort(key=lambda x: (x[0], x[1], x[2]))
    for seq, (ev_date, ev_type, idx_s, sp) in enumerate(events, 1):
        st = stocks[idx_s]
        el = ET.SubElement(ca_root, "Action", {"action_id": f"CA-{ev_date[:4]}-{seq:03d}", "type": ev_type})
        ET.SubElement(el, "EffectiveDate").text = ev_date
        ET.SubElement(el, "IssuerName").text = st["name"]
        ET.SubElement(el, "Exchange").text = st["exchange"]
        ET.SubElement(el, "Sector").text = st["sector"]
        if ev_type == "SPLIT":
            ET.SubElement(el, "OldISIN").text = sp["old_isin"]
            ET.SubElement(el, "NewISIN").text = sp["new_isin"]
            ET.SubElement(el, "OldTicker").text = sp["old_ticker"]
            ET.SubElement(el, "NewTicker").text = sp["new_ticker"]
            ET.SubElement(el, "SplitRatio").text = f"{sp['ratio']:.4f}"
        else:
            ET.SubElement(el, "ISIN").text = st["isin"]
            ET.SubElement(el, "Ticker").text = st["ticker"]
            ET.SubElement(el, "SplitRatio").text = "1.0000"
    ET.indent(ca_root, space="  ")
    ca_xml = b'<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(ca_root, encoding="utf-8") + b"\n"
    with open(os.path.join(target_dir, "corporate_actions_registry.xml"), "wb") as f:
        f.write(ca_xml)

    # 2. custodian_daily_nav_2022_2026.csv (exact 1,255 real SIX trading days; exact NAV compounding!)
    with open(os.path.join(target_dir, "custodian_daily_nav_2022_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "trade_date", "month_id", "alpine_nav_chf_m", "alpine_gross_active_ret_bps",
            "benchmark_daily_ret_bps", "alpine_total_daily_ret_bps",
            "helvetia_core_nav_chf_m", "dach_quality_nav_chf_m", "rhein_income_nav_chf_m",
        ])
        for d in range(n_days):
            td = dates[d].isoformat()
            mid = td[:7]
            pnav = u["pilot_nav_day"][d]
            act_bps = u["custodian_daily_active_bps"][d]
            bmk_bps = u["daily_r_idx"][d] * 10000.0
            tot_bps = bmk_bps + act_bps
            w.writerow([
                td, mid, f"{pnav:.6f}", f"{act_bps:.8f}", f"{bmk_bps:.8f}", f"{tot_bps:.8f}",
                f"{u['leg_sleeve_nav'][0][d]:.4f}", f"{u['leg_sleeve_nav'][1][d]:.4f}",
                f"{u['leg_sleeve_nav'][2][d]:.4f}",
            ])

    # 3. pb_omnibus_borrow_billing.tsv (1,255 daily master-account billing lines)
    with open(os.path.join(target_dir, "pb_omnibus_borrow_billing.tsv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["billing_date", "month_id", "master_account", "total_billed_borrow_chf", "day_count_basis", "currency"])
        for d in range(n_days):
            td = dates[d].isoformat()
            w.writerow([td, td[:7], "PB_MASTER_CH04", f"{u['omnibus_billed_day_chf'][d] * 1e6:.6f}", "ACT/360", "CHF"])

    # 4. market_daily_bars_2022_2026.parquet (ONLY active listed equities on each SIX trading day!)
    m_date, m_month, m_isin, m_tkr, m_sec, m_exch = [], [], [], [], [], []
    m_close, m_ret, m_bmk, m_iw, m_adv, m_hsp, m_vol = [], [], [], [], [], [], []
    for d in range(n_days):
        td = dates[d].isoformat()
        mid = td[:7]
        mo = u["month_of_day"][d]
        sav_m = u["stock_ann_vol_m"][mo]
        bmk_d = u["daily_r_idx"][d]
        rs_d = u["daily_rs"][d]
        px_d = unadj_px[d]
        iw_d = u["idx_weights_day"][d]
        act_d = active_mask[d]
        for i in range(n_stocks):
            if not act_d[i]:
                continue
            st = stocks[i]
            isin_d, tkr_d = _isin_ticker_on_day(st, d)
            m_date.append(td); m_month.append(mid); m_isin.append(isin_d); m_tkr.append(tkr_d)
            m_sec.append(st["sector"]); m_exch.append(st["exchange"])
            m_close.append(px_d[i]); m_ret.append(rs_d[i]); m_bmk.append(bmk_d)
            m_iw.append(iw_d[i]); m_adv.append(st["adv_m"] * 1e6); m_hsp.append(st["half_spread_bps"])
            m_vol.append((sav_m * u["stock_vol_factor"][i] / math.sqrt(252.0)) * 10000.0)
    mkt_tbl = pa.table({
        "trade_date": pa.array(m_date, type=pa.string()),
        "month_id": pa.array(m_month, type=pa.string()),
        "isin": pa.array(m_isin, type=pa.string()),
        "ticker": pa.array(m_tkr, type=pa.string()),
        "sector": pa.array(m_sec, type=pa.string()),
        "exchange": pa.array(m_exch, type=pa.string()),
        "close_px_chf": pa.array(m_close, type=pa.float64()),
        "adj_daily_ret": pa.array(m_ret, type=pa.float64()),
        "benchmark_daily_ret": pa.array(m_bmk, type=pa.float64()),
        "index_weight": pa.array(m_iw, type=pa.float64()),
        "adv_chf": pa.array(m_adv, type=pa.float64()),
        "half_spread_bps": pa.array(m_hsp, type=pa.float64()),
        "daily_vol_bps": pa.array(m_vol, type=pa.float64()),
    })
    pq.write_table(mkt_tbl, os.path.join(target_dir, "market_daily_bars_2022_2026.parquet"), compression="snappy")

    # 5. six_slb_market_rates_2022_2026.parquet (ONLY active listed equities on each SIX trading day!)
    r_date, r_isin, r_tkr, r_bps, r_tier = [], [], [], [], []
    for d in range(n_days):
        td = dates[d].isoformat()
        rates_d = u["daily_slb_rates"][d]
        act_d = active_mask[d]
        for i in range(n_stocks):
            if not act_d[i]:
                continue
            isin_d, tkr_d = _isin_ticker_on_day(stocks[i], d)
            rb = rates_d[i]
            r_date.append(td); r_isin.append(isin_d); r_tkr.append(tkr_d)
            r_bps.append(rb); r_tier.append("SPECIAL" if rb >= 180.0 else "GC")
    slb_tbl = pa.table({
        "rate_date": pa.array(r_date, type=pa.string()),
        "isin": pa.array(r_isin, type=pa.string()),
        "ticker": pa.array(r_tkr, type=pa.string()),
        "external_slb_rate_bps": pa.array(r_bps, type=pa.float64()),
        "rate_tier": pa.array(r_tier, type=pa.string()),
    })
    pq.write_table(slb_tbl, os.path.join(target_dir, "six_slb_market_rates_2022_2026.parquet"), compression="snappy")

    # 6 & 7. custodian_holdings_monthend.parquet (61 snapshots: 2021-12-30 + 60 month-ends, WHOLE INTEGER SHARES!)
    #        AND custodian_settled_trades_2022_2026.parquet (exact T+2 settled integer share deltas,
    #        with trade_px_chf anchored to actual trade_date close and CASH_MERGER_EXIT on delistings!)
    me_set = set(u["month_end_days"])
    alp_sh_mat = u["alp_sh_mat"]
    leg_sh_mat = u["leg_sh_mat"]

    # Opening whole integer shares on 2021-12-30 (strictly for stocks active on day 0!)
    cur_alp = [0] * n_stocks
    cur_leg = [[0] * n_stocks for _ in range(3)]
    for i in range(n_stocks):
        if not active_mask[0][i]:
            continue
        a0 = alp_sh_mat[0][i]
        cur_alp[i] = int(round(a0 * rng_aux.uniform(0.94, 1.06)))
        l0_tot = int(round(leg_sh_mat[0][i] * rng_aux.uniform(0.96, 1.04)))
        s0 = int(round(l0_tot * LEGACY_SHARES[0]))
        s1 = int(round(l0_tot * LEGACY_SHARES[1]))
        s2 = max(0, l0_tot - s0 - s1)
        cur_leg[0][i], cur_leg[1][i], cur_leg[2][i] = s0, s1, s2

    h_date, h_slv, h_isin, h_tkr, h_sec, h_sh, h_px, h_mv = [], [], [], [], [], [], [], []
    # Emit opening 2021-12-30 snapshot
    for i in range(n_stocks):
        if not active_mask[0][i]:
            continue
        st = stocks[i]
        isin_0, tkr_0 = _isin_ticker_on_day(st, -1)
        px0 = unadj_px_open[i]
        if cur_alp[i] != 0:
            h_date.append(OPEN_SNAP_DATE); h_slv.append("ALPINE_SYS"); h_isin.append(isin_0); h_tkr.append(tkr_0)
            h_sec.append(st["sector"]); h_sh.append(cur_alp[i]); h_px.append(px0); h_mv.append(round(cur_alp[i] * px0, 2))
        for s_idx, slv_nm in enumerate(LEGACY_SLEEVES):
            sh_v = cur_leg[s_idx][i]
            if sh_v != 0:
                h_date.append(OPEN_SNAP_DATE); h_slv.append(slv_nm); h_isin.append(isin_0); h_tkr.append(tkr_0)
                h_sec.append(st["sector"]); h_sh.append(sh_v); h_px.append(px0); h_mv.append(round(sh_v * px0, 2))

    tr_tdate, tr_sdate, tr_slv, tr_isin, tr_dsh, tr_px, tr_code = [], [], [], [], [], [], []
    for d in range(n_days):
        s_date_str = dates[d].isoformat()
        if d >= 2:
            t_date_str = dates[d - 2].isoformat()
            t_day_idx = d - 2
        elif d == 1:
            t_date_str = "2021-12-30"
            t_day_idx = -1
        else:
            t_date_str = "2021-12-29"
            t_day_idx = -1
        px_d = unadj_px[d]
        act_d = active_mask[d]
        a_targ_d = alp_sh_mat[d]
        l_targ_d = leg_sh_mat[d]

        for i in range(n_stocks):
            st = stocks[i]
            mult = _split_mult_on_day(st, d)
            if mult != 1:
                cur_alp[i] *= mult
                for s_idx in range(3):
                    cur_leg[s_idx][i] *= mult
            isin_d, tkr_d = _isin_ticker_on_day(st, d)

            # Determine authentic trade_date price (never the future settlement close!)
            if d == st["exit_day"]:
                # Acquisition cash buyout at final active trading day close
                base_tpx = unadj_px[d - 1][i] if d > 0 else unadj_px_open[i]
                t_px_val = round(base_tpx * rng_aux.uniform(1.01, 1.04), 2)
                is_delist_close = True
            elif not act_d[i]:
                continue
            else:
                is_delist_close = False
                if t_day_idx >= 0 and active_mask[t_day_idx][i]:
                    raw_tpx = unadj_px[t_day_idx][i]
                    # If split occurred on day d or d-1, reflect post-split share basis consistently
                    sp = st["split"]
                    if sp and t_day_idx < sp["ex_day"] <= d:
                        raw_tpx = raw_tpx / float(sp["ratio"])
                elif t_day_idx < 0 and st["entry_day"] == 0:
                    raw_tpx = unadj_px_open[i]
                else:
                    # IPO day or day+1: IPO allocation price near first trading close
                    raw_tpx = px_d[i]
                t_px_val = round(max(0.50, raw_tpx * rng_aux.uniform(0.997, 1.003)), 2)

            # Alpine 130/30 target (0 on acquisition exit day)
            targ_alp = 0 if is_delist_close else a_targ_d[i]
            d_alp = targ_alp - cur_alp[i]
            if d_alp != 0:
                if is_delist_close:
                    acode = "CASH_MERGER_EXIT"
                elif u["is_alpine_short_name"][i]:
                    acode = "OPEN_SHORT" if d_alp < 0 else "COVER_SHORT"
                else:
                    acode = "BUY_LONG" if d_alp > 0 else "SELL_LONG"
                tr_tdate.append(t_date_str); tr_sdate.append(s_date_str); tr_slv.append("ALPINE_SYS")
                tr_isin.append(isin_d); tr_dsh.append(d_alp); tr_px.append(t_px_val); tr_code.append(acode)
                cur_alp[i] = targ_alp

            # Legacy long sleeves target (0 on acquisition exit day)
            targ_leg_tot = 0 if is_delist_close else l_targ_d[i]
            cur_leg_tot = cur_leg[0][i] + cur_leg[1][i] + cur_leg[2][i]
            d_leg = targ_leg_tot - cur_leg_tot
            if d_leg != 0:
                p_slv = i % 3
                if is_delist_close or cur_leg[p_slv][i] + d_leg < 0:
                    s0 = int(round(targ_leg_tot * LEGACY_SHARES[0]))
                    s1 = int(round(targ_leg_tot * LEGACY_SHARES[1]))
                    s2 = max(0, targ_leg_tot - s0 - s1)
                    t_split = (s0, s1, s2)
                    for s_idx in range(3):
                        ds = t_split[s_idx] - cur_leg[s_idx][i]
                        if ds != 0:
                            acode = "CASH_MERGER_EXIT" if is_delist_close else ("BUY_LONG" if ds > 0 else "SELL_LONG")
                            tr_tdate.append(t_date_str); tr_sdate.append(s_date_str); tr_slv.append(LEGACY_SLEEVES[s_idx])
                            tr_isin.append(isin_d); tr_dsh.append(ds); tr_px.append(t_px_val); tr_code.append(acode)
                            cur_leg[s_idx][i] = t_split[s_idx]
                else:
                    acode = "BUY_LONG" if d_leg > 0 else "SELL_LONG"
                    tr_tdate.append(t_date_str); tr_sdate.append(s_date_str); tr_slv.append(LEGACY_SLEEVES[p_slv])
                    tr_isin.append(isin_d); tr_dsh.append(d_leg); tr_px.append(t_px_val); tr_code.append(acode)
                    cur_leg[p_slv][i] += d_leg

            if d in me_set and act_d[i]:
                px = px_d[i]
                if cur_alp[i] != 0:
                    h_date.append(s_date_str); h_slv.append("ALPINE_SYS"); h_isin.append(isin_d); h_tkr.append(tkr_d)
                    h_sec.append(st["sector"]); h_sh.append(cur_alp[i]); h_px.append(px); h_mv.append(round(cur_alp[i] * px, 2))
                for s_idx, slv_nm in enumerate(LEGACY_SLEEVES):
                    sh_v = cur_leg[s_idx][i]
                    if sh_v != 0:
                        h_date.append(s_date_str); h_slv.append(slv_nm); h_isin.append(isin_d); h_tkr.append(tkr_d)
                        h_sec.append(st["sector"]); h_sh.append(sh_v); h_px.append(px); h_mv.append(round(sh_v * px, 2))

    hold_tbl = pa.table({
        "snapshot_date": pa.array(h_date, type=pa.string()),
        "sleeve_id": pa.array(h_slv, type=pa.string()),
        "isin": pa.array(h_isin, type=pa.string()),
        "ticker": pa.array(h_tkr, type=pa.string()),
        "sector": pa.array(h_sec, type=pa.string()),
        "settled_shares": pa.array(h_sh, type=pa.int64()),
        "close_px_chf": pa.array(h_px, type=pa.float64()),
        "market_value_chf": pa.array(h_mv, type=pa.float64()),
    })
    pq.write_table(hold_tbl, os.path.join(target_dir, "custodian_holdings_monthend.parquet"), compression="snappy")

    tr_tbl = pa.table({
        "trade_date": pa.array(tr_tdate, type=pa.string()),
        "settlement_date": pa.array(tr_sdate, type=pa.string()),
        "sleeve_id": pa.array(tr_slv, type=pa.string()),
        "isin": pa.array(tr_isin, type=pa.string()),
        "signed_shares": pa.array(tr_dsh, type=pa.int64()),
        "trade_px_chf": pa.array(tr_px, type=pa.float64()),
        "activity_code": pa.array(tr_code, type=pa.string()),
    })
    pq.write_table(tr_tbl, os.path.join(target_dir, "custodian_settled_trades_2022_2026.parquet"), compression="snappy")

    # 8 & 9. pb_omnibus_executions_2022_2026.csv (Large CSV #1) & oms_order_staging_2022_2026.csv (Large CSV #2)
    # Realistic non-uniform intraday timestamps preserving strict chronological slice vs release ordering!
    slice_win_secs = [
        (9 * 3600 + 15 * 60, 9 * 3600 + 50 * 60),
        (10 * 3600 + 25 * 60, 11 * 3600 + 5 * 60),
        (11 * 3600 + 40 * 60, 12 * 3600 + 20 * 60),
        (12 * 3600 + 55 * 60, 13 * 3600 + 35 * 60),
        (14 * 3600 + 10 * 60, 14 * 3600 + 50 * 60),
        (15 * 3600 + 25 * 60, 16 * 3600 + 5 * 60),
    ]
    venues = ["XSWX", "XETR", "XWBO", "TQEX", "BATE"]

    co_map = {k: ci for ci, k in enumerate(u["co_idx"])}
    solo_map = {k: si for si, k in enumerate(u["solo_idx"])}

    pb_rows = []
    oms_rows = []
    ord_seq = 10411
    blk_seq = 20017
    slc_seq = 500031

    for k in range(len(u["ord_day"])):
        ord_seq += rng_aux.randint(1, 5)
        d = u["ord_day"][k]
        td = dates[d].isoformat()
        st_idx = u["ord_stock"][k]
        st = stocks[st_idx]
        isin_d, tkr_d = _isin_ticker_on_day(st, d)
        sd = u["ord_side"][k]
        side_str = "BUY" if sd == 1 else "SELL"
        if d == 0 or not active_mask[d - 1][st_idx]:
            prev_px = unadj_px_open[st_idx] if d == 0 else unadj_px[d][st_idx]
        else:
            prev_px = unadj_px[d - 1][st_idx] / float(_split_mult_on_day(st, d))
        ref_px = prev_px * rng_aux.uniform(0.996, 1.004)

        if k in co_map:
            ci = co_map[k]
            blk_seq += rng_aux.randint(1, 4)
            blk_id = f"BLK-{td.replace('-', '')}-{blk_seq}"
            rel_s = u["release_slice"][ci]
            afill = u["alp_filled_m"][ci] * 1e6
            atarg = u["alp_target_m"][ci] * 1e6
            lfill = u["leg_filled_m"][ci] * 1e6
            omni_bps = u["omnibus_avg_px_bps"][ci]
            arr_bps = u["alp_arrival_bps"][ci]
            omni_px = ref_px * (1.0 + sd * omni_bps / 10000.0)
            arr_px = ref_px * (1.0 + sd * arr_bps / 10000.0)
            spx_row = u["slice_px_bps"][ci]
            stot_row = u["slice_tot_m"][ci]

            # Jitter 6 intraday slice times and place oms_release_time strictly between slice[rel_s-1] and slice[rel_s]
            stimes = [rng_aux.randint(lo, hi) for lo, hi in slice_win_secs]
            rel_t_sec = rng_aux.randint(stimes[rel_s - 1] + 120, stimes[rel_s] - 120)
            win_end_sec = max(stimes[-1] + rng_aux.randint(120, 480), 16 * 3600 + 10 * 60)

            oms_rows.append([
                f"ORD-{td[:4]}-{ord_seq:06d}", td, "ALPINE_SYS", isin_d, tkr_d, st["sector"], side_str,
                "OMNIBUS_BLOCK", blk_id, _fmt_hhmmss(rel_t_sec), _fmt_hhmmss(min(win_end_sec, 17 * 3600 + 20 * 60)),
                f"{atarg:.2f}", f"{afill:.2f}", f"{ref_px:.6f}", f"{arr_px:.6f}", f"{omni_px:.6f}", "",
            ])
            for s in range(6):
                slc_seq += rng_aux.randint(1, 3)
                s_px = ref_px * (1.0 + sd * spx_row[s] / 10000.0)
                s_not = stot_row[s] * 1e6
                ven = st["exchange"] if rng_aux.random() < 0.78 else rng_aux.choice(venues[3:])
                pb_rows.append([
                    f"SLC-{slc_seq:08d}", blk_id, td, isin_d, tkr_d, st["sector"], side_str,
                    s + 1, _fmt_hhmmss(stimes[s]), f"{ref_px:.6f}", f"{s_px:.6f}", f"{s_not:.4f}",
                    f"{afill:.4f}", f"{lfill:.4f}", f"{omni_px:.6f}", ven,
                ])
        else:
            si = solo_map[k]
            slip_bps = u["is_solo_bps"][si]
            s_not = u["ord_notional_m"][k] * 1e6
            arr_px = ref_px
            exec_px = arr_px * (1.0 + sd * slip_bps / 10000.0)
            rel_t_sec = rng_aux.randint(9 * 3600 + 60, 9 * 3600 + 18 * 60)
            oms_rows.append([
                f"ORD-{td[:4]}-{ord_seq:06d}", td, "ALPINE_SYS", isin_d, tkr_d, st["sector"], side_str,
                "SOLO_ALGO", "", _fmt_hhmmss(rel_t_sec), "12:00:00",
                f"{s_not:.2f}", f"{s_not:.2f}", f"{arr_px:.6f}", f"{arr_px:.6f}", f"{exec_px:.6f}", "",
            ])

    # Append Alpine's morning SECTOR_PROGRAM rebalance basket waves (monthly evolving sector_bench_adv_chf!)
    for d in range(n_days):
        td = dates[d].isoformat()
        mo = u["month_of_day"][d]
        for g in range(8):
            pa_val = u["phi_alp_mat"][d][g]
            if abs(pa_val) < 1e-12:
                continue
            ord_seq += rng_aux.randint(1, 3)
            badv = u["sector_bench_adv_m"][mo][g]
            s_not = abs(pa_val) * badv
            side_str = "BUY" if pa_val >= 0.0 else "SELL"
            sp_sec = rng_aux.randint(9 * 3600 + 65, 9 * 3600 + 11 * 60 + 55)
            oms_rows.append([
                f"ORD-{td[:4]}-{ord_seq:06d}", td, "ALPINE_SYS", "", f"BASKET_{SECTOR_SHORT[g]}",
                SECTORS[g], side_str, "SECTOR_PROGRAM", "", _fmt_hhmmss(sp_sec), "12:00:00",
                f"{s_not:.2f}", f"{s_not:.2f}", "", "", "", f"{badv:.2f}",
            ])

    oms_rows.sort(key=lambda r: (r[1], r[9], r[0]))

    with open(os.path.join(target_dir, "pb_omnibus_executions_2022_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "exec_slice_id", "omnibus_block_id", "trade_date", "isin", "ticker", "sector", "side",
            "slice_no", "slice_time_cet", "day_ref_px_chf", "slice_exec_px_chf",
            "slice_filled_notional_chf", "block_alpine_filled_chf", "block_legacy_filled_chf",
            "block_omnibus_avg_px_chf", "venue_code",
        ])
        w.writerows(pb_rows)

    with open(os.path.join(target_dir, "oms_order_staging_2022_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "order_id", "trade_date", "sleeve_id", "isin", "ticker", "sector", "side",
            "execution_mode", "omnibus_block_id", "oms_release_time", "exec_window_end",
            "target_notional_chf", "filled_notional_chf", "day_ref_px_chf",
            "arrival_px_chf", "booked_exec_px_chf", "sector_bench_adv_chf",
        ])
        w.writerows(oms_rows)

    # 10. endowment_sleeve_cashflows.csv (exogenous Legacy donor-gift & grant-payout sector waves)
    cf_rows = []
    cf_seq = 4007
    for d in range(n_days):
        td = dates[d].isoformat()
        mo = u["month_of_day"][d]
        for g in range(8):
            ov = u["phi_leg_ov_mat"][d][g]
            po = u["phi_leg_po_mat"][d][g]
            badv = u["sector_bench_adv_m"][mo][g]
            if abs(ov) > 1e-12:
                cf_seq += rng_aux.randint(1, 3)
                ctype = "DONOR_GIFT_INFLOW" if ov > 0 else "QUARTERLY_GRANT_OUTFLOW"
                cf_rows.append([
                    f"CF-{td[:4]}-{cf_seq:05d}", td, ctype, "HELVETIA_CORE|DACH_QUALITY|RHEIN_INCOME",
                    SECTORS[g], "09:00-12:00", f"{ov * badv:.4f}", f"{badv:.2f}",
                ])
            if abs(po) > 1e-12:
                cf_seq += rng_aux.randint(1, 3)
                ctype = "DONOR_GIFT_INFLOW" if po > 0 else "QUARTERLY_GRANT_OUTFLOW"
                cf_rows.append([
                    f"CF-{td[:4]}-{cf_seq:05d}", td, ctype, "HELVETIA_CORE|DACH_QUALITY|RHEIN_INCOME",
                    SECTORS[g], "13:30-16:30", f"{po * badv:.4f}", f"{badv:.2f}",
                ])
    with open(os.path.join(target_dir, "endowment_sleeve_cashflows.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "cashflow_id", "trade_date", "cashflow_reason", "sleeve_group",
            "sector", "exec_window", "signed_sector_flow_chf", "sector_bench_adv_chf",
        ])
        w.writerows(cf_rows)

    # 11. eurex_option_surface_2022_2026.parquet (listed 5-pt strikes + time-varying SNB/SARON CHF rates!)
    o_date, o_mid, o_utype, o_ucode, o_tmo, o_tyr = [], [], [], [], [], []
    o_fwd, o_k, o_otype, o_px, o_iv, o_rf, o_disc = [], [], [], [], [], [], []
    tenors_mo = [3, 6, 12]
    for m in range(n_months):
        md_idx = u["month_end_days"][m]
        qdate = dates[md_idx].isoformat()
        mid = qdate[:7]
        for utype, ucode, chains in (
            ("INDEX", "SMI_DACH_MID_IDX", u["all_idx_chains"]),
            ("CONSTITUENT_STRIP", "SMI_DACH_MID_CONSTIT", u["all_stk_chains"]),
        ):
            for j in range(3):
                strikes_m, otm_m, fwd_m, T_yr, rf_mj, disc, iv_k = chains[m][j]
                for idx_k in range(15):
                    k_val = strikes_m[idx_k]
                    otype = "CALL" if k_val > fwd_m else "PUT"
                    o_date.append(qdate); o_mid.append(mid); o_utype.append(utype); o_ucode.append(ucode)
                    o_tmo.append(tenors_mo[j]); o_tyr.append(T_yr)
                    o_fwd.append(fwd_m); o_k.append(k_val); o_otype.append(otype)
                    o_px.append(otm_m[idx_k]); o_iv.append(iv_k[idx_k]); o_rf.append(rf_mj); o_disc.append(disc)
    opt_tbl = pa.table({
        "quote_date": pa.array(o_date, type=pa.string()),
        "month_id": pa.array(o_mid, type=pa.string()),
        "underlying_type": pa.array(o_utype, type=pa.string()),
        "underlying_code": pa.array(o_ucode, type=pa.string()),
        "tenor_months": pa.array(o_tmo, type=pa.int32()),
        "tenor_years": pa.array(o_tyr, type=pa.float64()),
        "forward_level": pa.array(o_fwd, type=pa.float64()),
        "strike": pa.array(o_k, type=pa.float64()),
        "option_type": pa.array(o_otype, type=pa.string()),
        "otm_mid_price": pa.array(o_px, type=pa.float64()),
        "implied_vol": pa.array(o_iv, type=pa.float64()),
        "risk_free_rate_chf": pa.array(o_rf, type=pa.float64()),
        "discount_factor": pa.array(o_disc, type=pa.float64()),
    })
    pq.write_table(opt_tbl, os.path.join(target_dir, "eurex_option_surface_2022_2026.parquet"), compression="snappy")

    # 12. fy2027_target_rebalance_blueprint.xlsx
    # ZERO delisted stocks! ZERO concurrent_sector_waves multiplier ambiguity!
    # Explicit per-tier own_adv & simultaneous peer_adv participation filed directly per order.
    bp_path = os.path.join(target_dir, "fy2027_target_rebalance_blueprint.xlsx")
    wb_bp = openpyxl.Workbook()
    ws_tp = wb_bp.active
    ws_tp.title = "Tier_Parameters"
    hdr_fill = PatternFill("solid", fgColor="1B365D")
    hdr_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1F2933")
    thin = Side(style="thin", color="D1D9E6")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    tp_headers = [
        "tier_id", "aum_chf_m", "scale_multiple_vs_pilot", "annual_twoway_turnover", "lcb95_hurdle_bps",
    ]
    ws_tp.append(tp_headers)
    for col_i in range(1, len(tp_headers) + 1):
        c = ws_tp.cell(1, col_i)
        c.fill = hdr_fill; c.font = hdr_font; c.border = bdr
        c.alignment = Alignment(horizontal="center", vertical="center")
    tier_rows_bp = [("Pilot_84M", core.PILOT_AUM_M, 1.0, u["annual_turnover_2027"], core.HURDLE_BPS)]
    for tid, qm in core.TIERS_M.items():
        tier_rows_bp.append((tid, qm, qm / core.PILOT_AUM_M, u["annual_turnover_2027"], core.HURDLE_BPS))
    for r_idx, row_v in enumerate(tier_rows_bp, 2):
        ws_tp.append(list(row_v))
        for col_i in range(1, len(tp_headers) + 1):
            c = ws_tp.cell(r_idx, col_i)
            c.font = body_font; c.border = bdr
            if col_i == 2:
                c.number_format = "#,##0.0"
            elif col_i == 3:
                c.number_format = "0.000000"
            elif col_i == 4:
                c.number_format = "0.00"
            elif col_i == 5:
                c.number_format = "0.0"
    ws_tp.freeze_panes = "A2"
    for col_i, wv in enumerate([16, 14, 24, 24, 18], 1):
        ws_tp.column_dimensions[get_column_letter(col_i)].width = wv

    ws_po = wb_bp.create_sheet("Planned_Orders_FY2027")
    po_headers = [
        "blueprint_order_id", "isin", "ticker", "sector", "notional_weight", "est_daily_vol_bps",
        "own_adv_84m", "peer_adv_84m",
        "own_adv_140m", "peer_adv_140m",
        "own_adv_235m", "peer_adv_235m",
        "own_adv_285m", "peer_adv_285m",
        "own_adv_340m", "peer_adv_340m",
    ]
    ws_po.append(po_headers)
    for col_i in range(1, len(po_headers) + 1):
        c = ws_po.cell(1, col_i)
        c.fill = hdr_fill; c.font = hdr_font; c.border = bdr
        c.alignment = Alignment(horizontal="center", vertical="center")
    own_t = u["bp_own_tier"]
    peer_t = u["bp_peer_tier"]
    for idx_b in range(len(u["bp_stk"])):
        st = stocks[u["bp_stk"][idx_b]]
        ws_po.append([
            f"BP27-{idx_b + 1:04d}", st["isin"], st["ticker"], st["sector"],
            u["bp_weight"][idx_b], u["bp_sig_bps"][idx_b],
            own_t["Pilot_84M"][idx_b], peer_t["Pilot_84M"][idx_b],
            own_t["CHF_140M"][idx_b], peer_t["CHF_140M"][idx_b],
            own_t["CHF_235M"][idx_b], peer_t["CHF_235M"][idx_b],
            own_t["CHF_285M"][idx_b], peer_t["CHF_285M"][idx_b],
            own_t["CHF_340M"][idx_b], peer_t["CHF_340M"][idx_b],
        ])
    for r_idx in range(2, len(u["bp_stk"]) + 2):
        for col_i in range(1, 17):
            c = ws_po.cell(r_idx, col_i)
            c.font = body_font
            if col_i == 6:
                c.number_format = "0.00"
            elif col_i >= 5:
                c.number_format = "0.000000"
    ws_po.freeze_panes = "A2"
    for col_i, wv in enumerate([18, 16, 10, 24, 15, 16] + [14] * 10, 1):
        ws_po.column_dimensions[get_column_letter(col_i)].width = wv
    wb_bp.save(bp_path)
    postprocess.normalize_ooxml(
        bp_path, creator="Kaspar Widmer", last_by="Kaspar Widmer",
        created="2026-12-28T09:14:00Z", modified="2026-12-29T11:32:00Z",
        title="FY2027 Target Rebalance Blueprint", excel=True, company=ORG_NAME,
    )

    # 13. pb_master_fee_schedule.txt (operational prime-broker terms incl. Swiss agency fair-allocation convention)
    pb_txt = """HELVETIA PRIME SERVICES AG -- ZURICH
PRIME BROKERAGE MASTER ACCOUNT OPERATING NOTICE
Account Reference: PB_MASTER_CH04
Client: Limmat Education and Heritage Foundation
Effective Cycle: 2022-01-01 through 2026-12-31 (Reviewed 2026-12-22)
Issued by: Pirmin Bumann, Prime Brokerage Operations

1. PARTICIPATING SLEEVES
Master account PB_MASTER_CH04 clears and finances four equity sleeves of the Limmat Education
and Heritage Foundation: Alpine Systematic Equity (ALPINE_SYS, 130/30 active-extension) and
three long-only equity sleeves (HELVETIA_CORE, DACH_QUALITY, and RHEIN_INCOME).

2. OMNIBUS EXECUTION BOOKING AND AGENCY ALLOCATION TERMS
When two or more participating sleeves transmit same-side orders in the same equity on the
same Zurich trading date, Helvetia Prime Services aggregates executions into an omnibus block
across intraday market slices. While daily master-account statements book each participating
sleeve at the composite block average execution price for administrative convenience, under
Helvetia Prime Services' Swiss agency fair-allocation policy, market slices executed across
an active omnibus block are attributable only to orders already released to the desk at the
time of each slice, split pro-rata across open sleeves on a remaining-open notional basis.
Solo single-sleeve orders execute independently through the sleeve's own algorithmic schedule.

3. OMNIBUS STOCK-LOAN NETTING AND BORROW BILLING
Short positions across PB_MASTER_CH04 are financed on a settled-position basis under standard
T+2 Swiss and DACH settlement conventions (adjusting for ex-date corporate actions reported by
SIX Financial Information). At each close of business, Helvetia Prime Services nets aggregate
settled short inventory against aggregate lendable long shares held across participating
sleeves in PB_MASTER_CH04:
  - Internally crossed (boxed) short balances accrue a flat internal locate fee of 15.0 bps
    per annum on an ACT/360 day-count basis.
  - Unboxed short balances exceeding master-account lendable long inventory are sourced on
    the external SIX/DataLend securities-lending market at the prevailing daily external
    borrow rate (bps per annum, ACT/360).
  - Daily master-account borrow charges are billed in CHF on Helvetia Prime Services' daily
    master-account stock-loan billing statement.
"""
    with open(os.path.join(target_dir, "pb_master_fee_schedule.txt"), "w", encoding="utf-8") as f:
        f.write(pb_txt)

    # 14. ic_mandate_review_fy2027.docx (strictly pure business WHAT definitions; ZERO method hints, ZERO distractor labels!)
    docx_path = os.path.join(target_dir, "ic_mandate_review_fy2027.docx")
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10.5)

    p_hdr = doc.add_paragraph()
    r_h = p_hdr.add_run("LIMMAT EDUCATION AND HERITAGE FOUNDATION -- ZURICH")
    r_h.bold = True; r_h.font.size = Pt(13); r_h.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
    p_sub = doc.add_paragraph()
    r_s = p_sub.add_run("Investment Committee Period-Close Review Memorandum: FY2027 Alpine Systematic Equity Mandate Sizing")
    r_s.bold = True; r_s.font.size = Pt(11)

    meta_lines = [
        ("Date:", "30 December 2026 (Period Close As-Of 31 December 2026)"),
        ("From:", "Regula Zbinden, Investment Office"),
        ("To:", "Executive Team and Investment Committee"),
        ("Reference:", "LEHF-IC-2026-12-ALPINE"),
    ]
    tbl_m = doc.add_table(rows=len(meta_lines), cols=2)
    for idx_r, (k_m, v_m) in enumerate(meta_lines):
        tbl_m.cell(idx_r, 0).text = k_m
        tbl_m.cell(idx_r, 1).text = v_m
    doc.add_paragraph("")

    def add_sec(title_s, paras):
        h = doc.add_heading(title_s, level=2)
        for run in h.runs:
            run.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
        for pt in paras:
            doc.add_paragraph(pt)

    add_sec("1. Mandate Authorization Decision and Commitment Tiers", [
        f"Alpine Systematic Equity (ALPINE_SYS) has completed its five-year live institutional pilot from January 2022 through December 2026 ({n_days:,} SIX Swiss Exchange trading days across 60 calendar months), closing FY2026 at CHF 84.0 million in assets under management. For FY2027, the Investment Committee will decide whether to hold the mandate at its CHF 84.0 million pilot level or authorize expansion to one of four discrete commitment tiers: CHF 140 million, CHF 235 million, CHF 285 million, or CHF 340 million.",
        "Authorization Policy: The Foundation authorizes the single largest candidate expansion tier whose 95% one-sided lower confidence bound on FY2027 annualized net active return is at least +200.0 basis points per year. If no expansion tier clears +200.0 basis points per year on this 95% lower confidence bound basis, the Committee holds the mandate at CHF 84.0 million. Partial or interpolated tiers between these four discrete levels are outside the scope of this vote.",
    ])

    add_sec("2. Standalone Active-Return Basis and Evaluation Formula", [
        "All returns and costs are evaluated in Swiss Francs (CHF) on a CHF-hedged benchmark basis, gross of Foundation administrative overhead, and net of standalone external trading and stock-loan financing costs. Any FY2027 expansion above CHF 84.0 million will operate in a ring-fenced segregated account separate from the Foundation's three legacy long-only equity sleeves (HELVETIA_CORE, DACH_QUALITY, and RHEIN_INCOME).",
        "For each candidate commitment tier Q in {CHF 140M, CHF 235M, CHF 285M, CHF 340M}, the FY2027 95% one-sided lower confidence bound on annualized net active return (in basis points per year) is defined as:",
        "LCB_95(Q) = Alpha_standalone - DeltaC_scale(Q) - H_95",
        "where Alpha_standalone is Alpine Systematic Equity's 2022-2026 annualized gross active return restated on a strictly standalone basis (mean daily active return in basis points multiplied by 252 trading days), DeltaC_scale(Q) is the incremental annualized FY2027 execution cost strictly above the CHF 84.0 million pilot baseline at tier Q, and H_95 is the 95% one-sided confidence half-width on annualized active return over the five-year evaluation horizon.",
    ])

    add_sec("3. Business Definitions of Standalone Economics, Scale-Up Cost, and Forward Uncertainty", [
        "Standalone Gross Active Return (Alpha_standalone): Account daily active return records reflect realized performance under the shared PB_MASTER_CH04 omnibus arrangement. For FY2027 capacity sizing, historical pilot active performance is evaluated on a standalone segregated basis, net of standalone external execution and external street stock-loan financing (ACT/360) with no execution or securities-lending cross-subsidy from legacy sleeves. Historical position and trade records follow SIX Financial Information corporate action effective dates and standard T+2 settlement.",
        "Incremental Scale-Up Execution Cost (DeltaC_scale): Expansion execution cost is assessed strictly on the incremental annualized implementation shortfall above the CHF 84.0 million pilot baseline across the planned FY2027 rebalance schedule (5.20x annual two-way traded turnover, i.e., 2.60x one-way turnover, across the 1,200 weighted basket orders filed in the FY2027 rebalance blueprint). Realized implementation shortfall on standalone execution orders is measured as signed percentage deviation of booked execution price from arrival price in basis points.",
        "Forward FY2027 Active-Return Uncertainty Half-Width (H_95): Under the Committee's risk-adjusted hurdle convention, H_95 = 1.6448536 * sigma_active_FY2027 / sqrt(5.0) (expressed in basis points per year), where 1.6448536 is the 95% one-sided standard normal quantile, 5.0 years is the evaluation horizon, and sigma_active_FY2027 is the mandate's expected FY2027 annualized active tracking-error volatility as of 31 December 2026. Where cross-sectional equity return dispersion is reported, the Foundation defines it on the benchmark capitalization-weighted basis as Disp = sqrt(V_constituent - V_index).",
    ])

    add_sec("4. Mandate Scope and Committee Deliverables", [
        "This review covers strictly the Foundation's equity mandate operations under PB_MASTER_CH04 and listed equity derivatives market references; non-equity Foundation schedules sit outside mandate scope.",
        "The Investment Office requires a linked Excel workbook presenting standalone performance, scale-up execution cost projections, forward active-return uncertainty, and commitment tier sizing schedules, accompanied by an executive slide deck opening with the FY2027 authorization recommendation and summarizing the sizing trade-offs.",
    ])

    doc.save(docx_path)
    postprocess.normalize_docx(
        docx_path, creator="Regula Zbinden", last_by="Regula Zbinden",
        created="2026-12-23T14:22:00Z", modified="2026-12-30T18:38:00Z",
        revision=5, total_time=64, seed=20261230,
        title="FY2027 Alpine Systematic Equity Mandate Review", company=ORG_NAME,
    )

    # 15-17. Three unlabelled endowment distractors (strictly Swiss Mon-Fri business dates <= 2026-12-30!)
    cantons = ["Zurich", "Basel-Stadt", "Bern", "Geneva", "Vaud", "Lucerne", "St. Gallen", "Aargau"]
    prog_areas = ["Architectural Conservation", "Classical Music Fellowships", "Cantonal Archives", "STEM Scholarships", "Museum Acquisitions"]
    with open(os.path.join(target_dir, "endowment_grant_disbursements_2022_2026.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["grant_ref", "disbursement_date", "canton", "programme_area", "recipient_code", "amount_chf", "approval_cycle"])
        g_seq = 1800
        for yr in range(2022, 2027):
            for q in range(1, 5):
                n_g = rng_aux.randint(18, 24)
                for _ in range(n_g):
                    g_seq += rng_aux.randint(1, 3)
                    mo = (q - 1) * 3 + rng_aux.randint(1, 3)
                    dy = rng_aux.randint(3, 27)
                    bday = _snap_to_swiss_bday(dt.date(yr, mo, dy))
                    amt = round(math.exp(rng_aux.gauss(10.6, 0.72)), 2)
                    w.writerow([
                        f"GR-{yr}Q{q}-{g_seq:04d}", bday.isoformat(),
                        rng_aux.choice(cantons), rng_aux.choice(prog_areas),
                        f"INST-{rng_aux.randint(104, 889)}", f"{amt:.2f}", f"FY{yr}-Q{q}",
                    ])

    bonds = [
        ("CH0127181169", "Confederation 1.50% 2025", 1.50, 2025, 18500000),
        ("CH0184249990", "Confederation 1.25% 2026", 1.25, 2026, 22000000),
        ("CH0224397171", "Confederation 0.50% 2027", 0.50, 2027, 24000000),
        ("CH0344958688", "Confederation 0.00% 2029", 0.00, 2029, 19500000),
        ("CH0224397346", "Confederation 0.50% 2030", 0.50, 2030, 21000000),
        ("CH0440081393", "Confederation 0.25% 2031", 0.25, 2031, 16000000),
    ]
    with open(os.path.join(target_dir, "swiss_sovereign_bond_coupons.tsv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["isin", "series_label", "coupon_date", "maturity_year", "face_value_chf", "coupon_rate_pct", "coupon_paid_chf"])
        for isin_b, lbl_b, cpn, mat_yr, fv in bonds:
            for yr in range(2022, min(mat_yr, 2026) + 1):
                cdate = _snap_to_swiss_bday(dt.date(yr, 6, 27))
                w.writerow([isin_b, lbl_b, cdate.isoformat(), mat_yr, fv, f"{cpn:.2f}", f"{fv * cpn / 100.0:.2f}"])

    schol_recs = []
    for yr in range(2022, 2027):
        for ct in cantons:
            cnt = rng_aux.randint(6, 19)
            avg_s = round(rng_aux.uniform(14200.0, 22800.0), 2)
            pdate = _snap_to_swiss_bday(dt.date(yr, 10, rng_aux.randint(5, 22)))
            schol_recs.append({
                "academic_year": f"{yr}/{str(yr + 1)[-2:]}",
                "canton": ct,
                "award_count": cnt,
                "mean_stipend_chf": avg_s,
                "total_disbursed_chf": round(cnt * avg_s, 2),
                "posting_date": pdate.isoformat(),
            })
    with open(os.path.join(target_dir, "cantonal_scholarship_stipends.json"), "w", encoding="utf-8") as f:
        json.dump({"programme": "Limmat Cantonal Heritage Fellowships", "currency": "CHF", "records": schol_recs}, f, indent=2)

    # Distinct per-file UTC timestamps (aligned identically to OOXML core.xml modified timestamps, all <= 2026-12-30/31)
    stamps = {
        "corporate_actions_registry.xml": dt.datetime(2026, 12, 30, 17, 12, 14, tzinfo=dt.timezone.utc),
        "custodian_daily_nav_2022_2026.csv": dt.datetime(2026, 12, 30, 17, 26, 42, tzinfo=dt.timezone.utc),
        "custodian_holdings_monthend.parquet": dt.datetime(2026, 12, 30, 17, 31, 18, tzinfo=dt.timezone.utc),
        "custodian_settled_trades_2022_2026.parquet": dt.datetime(2026, 12, 30, 17, 35, 50, tzinfo=dt.timezone.utc),
        "pb_omnibus_executions_2022_2026.csv": dt.datetime(2026, 12, 30, 17, 42, 10, tzinfo=dt.timezone.utc),
        "oms_order_staging_2022_2026.csv": dt.datetime(2026, 12, 30, 17, 48, 28, tzinfo=dt.timezone.utc),
        "endowment_sleeve_cashflows.csv": dt.datetime(2026, 12, 30, 17, 54, 16, tzinfo=dt.timezone.utc),
        "market_daily_bars_2022_2026.parquet": dt.datetime(2026, 12, 30, 18, 4, 34, tzinfo=dt.timezone.utc),
        "six_slb_market_rates_2022_2026.parquet": dt.datetime(2026, 12, 30, 18, 11, 22, tzinfo=dt.timezone.utc),
        "eurex_option_surface_2022_2026.parquet": dt.datetime(2026, 12, 30, 18, 19, 46, tzinfo=dt.timezone.utc),
        "pb_omnibus_borrow_billing.tsv": dt.datetime(2026, 12, 30, 18, 25, 12, tzinfo=dt.timezone.utc),
        "fy2027_target_rebalance_blueprint.xlsx": dt.datetime(2026, 12, 29, 11, 32, 0, tzinfo=dt.timezone.utc),
        "ic_mandate_review_fy2027.docx": dt.datetime(2026, 12, 30, 18, 38, 0, tzinfo=dt.timezone.utc),
        "pb_master_fee_schedule.txt": dt.datetime(2026, 12, 22, 14, 17, 36, tzinfo=dt.timezone.utc),
        "endowment_grant_disbursements_2022_2026.csv": dt.datetime(2026, 12, 23, 10, 44, 18, tzinfo=dt.timezone.utc),
        "swiss_sovereign_bond_coupons.tsv": dt.datetime(2026, 12, 21, 15, 29, 40, tzinfo=dt.timezone.utc),
        "cantonal_scholarship_stipends.json": dt.datetime(2026, 12, 18, 11, 52, 8, tzinfo=dt.timezone.utc),
    }
    postprocess.own_mtimes(target_dir, stamps)
    return {"n_pb_rows": len(pb_rows), "n_oms_rows": len(oms_rows), "n_cf_rows": len(cf_rows)}


def compute_all_figures(u, spec, summary, target_dir):
    """Build exact figures.json and effort.json dictionaries directly from core.py outputs and cut target files."""
    s1_modes = ["golden", "var_target_prorata", "var_active_rate_slices", "var_365_daycount",
                "var_trim_ca_days", "var_geo_compound", "var_mid_quote_fill",
                "reflex", "rigorous", "one_fact", "over", "generous", "cutoff_drop_cotrade"]
    s2_modes = ["golden", "var_fixed_055", "var_fixed_060", "var_sector_fe",
                "var_wls_notional", "var_wls_inv_var", "var_exog_days_only",
                "var_no_alp_ctrl", "var_huber_trim",
                "reflex", "rigorous", "one_fact", "over", "generous", "cutoff_trim_top10"]
    s3_modes = ["golden", "var_12m_only", "var_3m_only", "var_6m_only",
                "var_median_vrp", "var_log_vrp", "var_ols_affine_vrp",
                "var_pure_trapz_mfiv", "var_simpson_mfiv", "var_trimmed_cboe_mfiv",
                "var_trimmed_trapz_mfiv", "var_no_intercept_psi",
                "var_standalone_vol_psi", "var_nonoverlap_3m",
                "reflex", "rigorous", "one_fact", "over", "generous", "cutoff_drop_hi_disp"]

    r1_all = {m: core.estimate_step1(u, m) for m in s1_modes}
    r2_all = {m: core.estimate_step2(u, m) for m in s2_modes}
    r3_all = {m: core.estimate_step3(u, m) for m in s3_modes}

    def band_of(fig_id):
        fobj = next(f for f in spec["figures"] if f["id"] == fig_id)
        g = fobj["golden"]
        fam = fobj["family"]
        lo = min(min(fam), g * 0.97)
        hi = max(max(fam), g * 1.03)
        return [round(lo, 2), round(hi, 2)]

    bands = {fid: band_of(fid) for fid in ("F1_alpha", "F1_subsidy", "F2_drag140", "F2_drag235", "F2_drag340", "F3_disp27", "F3_h95")}

    # Exact Step 2 parameter point estimates on golden (0.01-step DELTA_GRID)
    y = u["is_solo_bps"]; hsp = u["s_hspread"]; sig = u["s_sig_bps"]; phi = u["s_phi"]
    side = u["s_side"]; p_leg = u["phi_leg_overlap"]; p_alp = u["phi_alp_overlap"]; n = len(y)
    best_sse, best_par = float("inf"), None
    for d in core.DELTA_GRID:
        x_s = [sig[i] * (phi[i] ** d) for i in range(n)]
        x_l = [sig[i] * side[i] * core._signed_pow(p_leg[i], d) for i in range(n)]
        x_a = [sig[i] * side[i] * core._signed_pow(p_alp[i], d) for i in range(n)]
        b, sse = core._ols_cols([hsp, x_s, x_l, x_a], y)
        if sse < best_sse:
            best_sse, best_par = sse, (b[0], b[1], b[2], b[3], d)
    k0_hat, lam_self_hat, lam_cross_hat, lam_alp_hat, delta_hat = best_par

    # Strongest standard Step 2 rivals (1%/99% winsorized OLS, fixed d=0.50, 2SLS/IV additive & combined power)
    y_np = np.array(y, dtype=np.float64)
    hsp_np = np.array(hsp, dtype=np.float64)
    sig_np = np.array(sig, dtype=np.float64)
    phi_np = np.array(phi, dtype=np.float64)
    side_np = np.array(side, dtype=np.float64)
    pl_np = np.array(p_leg, dtype=np.float64)
    pa_np = np.array(p_alp, dtype=np.float64)

    def _spow_np(arr, dv):
        return np.sign(arr) * (np.abs(arr) ** dv)

    def _proj_bp(ls_v, lc_v, dv):
        turn = u["annual_turnover_2027"]
        w_b = u["bp_weight"]; s_b = u["bp_sig_bps"]
        own_t = u["bp_own_tier"]; peer_t = u["bp_peer_tier"]
        nb = len(w_b)
        b_s = turn * ls_v * sum(w_b[i] * s_b[i] * (own_t["Pilot_84M"][i] ** dv) for i in range(nb))
        b_c = turn * lc_v * sum(w_b[i] * s_b[i] * (peer_t["Pilot_84M"][i] ** dv) for i in range(nb))
        return {
            tid: max(0.0, (
                turn * ls_v * sum(w_b[i] * s_b[i] * (own_t[tid][i] ** dv) for i in range(nb))
                + turn * lc_v * sum(w_b[i] * s_b[i] * (peer_t[tid][i] ** dv) for i in range(nb))
            ) - (b_s + b_c))
            for tid in core.TIERS_M
        }

    lo_w, hi_w = np.percentile(y_np, [1.0, 99.0])
    y_win = np.clip(y_np, lo_w, hi_w)
    Xw = np.column_stack([hsp_np, sig_np * (phi_np ** delta_hat), sig_np * side_np * _spow_np(pl_np, delta_hat), sig_np * side_np * _spow_np(pa_np, delta_hat)])
    bw, *_ = np.linalg.lstsq(Xw, y_win, rcond=None)
    s2_winsor_1pct = _proj_bp(float(bw[1]), float(bw[2]), delta_hat)

    X50 = np.column_stack([hsp_np, sig_np * (phi_np ** 0.50), sig_np * side_np * _spow_np(pl_np, 0.50), sig_np * side_np * _spow_np(pa_np, 0.50)])
    b50, *_ = np.linalg.lstsq(X50, y_np, rcond=None)
    s2_fixed_050 = _proj_bp(float(b50[1]), float(b50[2]), 0.50)

    def _fit_2sls(dv, combined=False):
        xs_i = sig_np * (phi_np ** dv)
        zl_i = sig_np * side_np * _spow_np(pl_np, dv)
        xp_i = sig_np * side_np * (_spow_np(pl_np + pa_np, dv) if combined else (_spow_np(pl_np, dv) + _spow_np(pa_np, dv)))
        Z = np.column_stack([np.ones(n), hsp_np, xs_i, zl_i])
        X = np.column_stack([np.ones(n), hsp_np, xs_i, xp_i])
        X_hat = Z @ np.linalg.lstsq(Z, X, rcond=None)[0]
        b_iv, *_ = np.linalg.lstsq(X_hat, y_np, rcond=None)
        return _proj_bp(float(b_iv[2]), float(b_iv[3]), dv)

    s2_iv_add = _fit_2sls(delta_hat, combined=False)
    s2_iv_comb = _fit_2sls(delta_hat, combined=True)
    s2_iv_comb_050 = _fit_2sls(0.50, combined=True)

    # Exact Step 3 VRP & psi estimates on golden
    n_m = u["n_months"]
    def _fa(arr, h):
        return [sum(arr[t + 1: t + 1 + h]) / float(h) for t in range(n_m - h)]
    th_idx_hat = (
        sum(u["idx_mfiv_q"][t][0] for t in range(n_m - 3))
        + sum(u["idx_mfiv_q"][t][1] for t in range(n_m - 6))
        + sum(u["idx_mfiv_q"][t][2] for t in range(n_m - 12))
    ) / (sum(_fa(u["rv_idx_m"], 3)) + sum(_fa(u["rv_idx_m"], 6)) + sum(_fa(u["rv_idx_m"], 12)))
    th_stk_hat = (
        sum(u["stk_mfiv_q"][t][0] for t in range(n_m - 3))
        + sum(u["stk_mfiv_q"][t][1] for t in range(n_m - 6))
        + sum(u["stk_mfiv_q"][t][2] for t in range(n_m - 12))
    ) / (sum(_fa(u["rv_stk_m"], 3)) + sum(_fa(u["rv_stk_m"], 6)) + sum(_fa(u["rv_stk_m"], 12)))
    disp_hist = [math.sqrt(v) for v in u["rv_disp_m"]]
    psi_hat, _ = core._ols_cols([[1.0] * n_m, disp_hist], u["alpine_realized_vol_m"])
    sig_act_2027_pct = (psi_hat[0] + psi_hat[1] * (r3_all["golden"][0] / 100.0)) * 100.0

    # Strongest standard Step 3 rivals (Jiang-Tian flat-wing Black-76 extrapolated MFIV, ATM IV^2 + separate VRP)
    opt_tbl = pq.read_table(os.path.join(target_dir, "eurex_option_surface_2022_2026.parquet"))
    o_mid = opt_tbl["month_id"].to_pylist()
    o_ut = opt_tbl["underlying_type"].to_pylist()
    o_tm = opt_tbl["tenor_months"].to_pylist()
    o_ty = opt_tbl["tenor_years"].to_pylist()
    o_fwd = opt_tbl["forward_level"].to_pylist()
    o_k = opt_tbl["strike"].to_pylist()
    o_iv = opt_tbl["implied_vol"].to_pylist()
    o_disc = opt_tbl["discount_factor"].to_pylist()
    opt_chains = {}
    for idx_o in range(len(o_mid)):
        opt_chains.setdefault((o_mid[idx_o], o_ut[idx_o], o_tm[idx_o]), []).append(
            (o_k[idx_o], o_iv[idx_o], o_fwd[idx_o], o_ty[idx_o], o_disc[idx_o])
        )
    opt_months = sorted(set(o_mid))

    def _ncdf(xv):
        return 0.5 * (1.0 + math.erf(xv / math.sqrt(2.0)))

    def _b76_otm(fv, kv, tv, sv, dv):
        sq = sv * math.sqrt(tv)
        d1 = (math.log(fv / kv) + 0.5 * sq * sq) / sq
        d2 = d1 - sq
        return dv * (kv * _ncdf(-d2) - fv * _ncdf(-d1)) if kv < fv else dv * (fv * _ncdf(d1) - kv * _ncdf(d2))

    qi_atm, qs_atm, qi_jt, qs_jt = [], [], [], []
    for mid_s in opt_months:
        ri_a, rs_a, ri_j, rs_j = [], [], [], []
        for tm_v in (3, 6, 12):
            for ut_s, da, dj in (("INDEX", ri_a, ri_j), ("CONSTITUENT_STRIP", rs_a, rs_j)):
                pts_o = sorted(opt_chains[(mid_s, ut_s, tm_v)], key=lambda x: x[0])
                ks_o = np.array([p[0] for p in pts_o], dtype=np.float64)
                ivs_o = np.array([p[1] for p in pts_o], dtype=np.float64)
                F_o, T_o, disc_o = pts_o[0][2], pts_o[0][3], pts_o[0][4]
                atm_v = float(np.interp(F_o, ks_o, ivs_o))
                da.append(atm_v * atm_v)
                kg = np.linspace(F_o * 0.25, F_o * 3.0, 800)
                ivg = np.interp(kg, ks_o, ivs_o, left=ivs_o[0], right=ivs_o[-1])
                otmg = np.array([_b76_otm(F_o, kv, T_o, sv, disc_o) for kv, sv in zip(kg, ivg)], dtype=np.float64)
                dj.append((2.0 / (T_o * disc_o)) * float(np.trapezoid(otmg / (kg * kg), kg)))
        qi_atm.append(ri_a); qs_atm.append(rs_a)
        qi_jt.append(ri_j); qs_jt.append(rs_j)

    def _vrp_disp_h95(qi_m, qs_m):
        ti_r = (
            sum(qi_m[t][0] for t in range(n_m - 3))
            + sum(qi_m[t][1] for t in range(n_m - 6))
            + sum(qi_m[t][2] for t in range(n_m - 12))
        ) / (sum(_fa(u["rv_idx_m"], 3)) + sum(_fa(u["rv_idx_m"], 6)) + sum(_fa(u["rv_idx_m"], 12)))
        ts_r = (
            sum(qs_m[t][0] for t in range(n_m - 3))
            + sum(qs_m[t][1] for t in range(n_m - 6))
            + sum(qs_m[t][2] for t in range(n_m - 12))
        ) / (sum(_fa(u["rv_stk_m"], 3)) + sum(_fa(u["rv_stk_m"], 6)) + sum(_fa(u["rv_stk_m"], 12)))
        disp_r = math.sqrt(max(1e-6, qs_m[-1][2] / ts_r - qi_m[-1][2] / ti_r))
        h95_r = core.Z_95_ONE_SIDED * ((psi_hat[0] + psi_hat[1] * disp_r) * 10000.0) / math.sqrt(core.TRACK_YEARS)
        return disp_r * 100.0, h95_r

    atm_disp_pct, atm_h95_bps = _vrp_disp_h95(qi_atm, qs_atm)
    jt_disp_pct, jt_h95_bps = _vrp_disp_h95(qi_jt, qs_jt)

    # Widen Step 2 & Step 3 bands to admit all strongest standard arbitrage-free rivals
    bands["F2_drag140"] = [round(min(bands["F2_drag140"][0], s2_winsor_1pct["CHF_140M"]), 2),
                           round(max(bands["F2_drag140"][1], s2_iv_comb_050["CHF_140M"] + 0.03), 2)]
    bands["F2_drag235"] = [round(min(bands["F2_drag235"][0], s2_fixed_050["CHF_235M"]), 2),
                           round(max(bands["F2_drag235"][1], s2_iv_comb["CHF_235M"]), 2)]
    bands["F2_drag340"] = [round(min(bands["F2_drag340"][0], s2_fixed_050["CHF_340M"]), 2),
                           round(max(bands["F2_drag340"][1], s2_iv_comb["CHF_340M"]), 2)]
    bands["F3_disp27"] = [bands["F3_disp27"][0], round(max(bands["F3_disp27"][1], jt_disp_pct + 0.05), 2)]
    bands["F3_h95"] = [bands["F3_h95"][0], round(max(bands["F3_h95"][1], math.ceil(jt_h95_bps + 0.4)), 2)]

    # Aggregate slippage diagnostics (solo vs co-traded vs pooled)
    mean_solo_slip = statistics.mean(u["is_solo_bps"])
    mean_cotrade_raw_slip = statistics.mean(u["omnibus_avg_px_bps"][i] - u["alp_arrival_bps"][i] for i in range(len(u["co_days"])))
    pooled_slip = (sum(u["is_solo_bps"]) + sum(u["omnibus_avg_px_bps"][i] - u["alp_arrival_bps"][i] for i in range(len(u["co_days"])))) / (len(u["is_solo_bps"]) + len(u["co_days"]))

    # Month-end vs daily borrow billing totals (CHF M)
    tot_billed_chf_m = sum(u["omnibus_billed_day_chf"])
    tot_standalone_chf_m = sum(u["standalone_borrow_day_chf"])
    me_billed_chf_m = statistics.mean(u["omnibus_billed_day_chf"][d] for d in u["month_end_days"]) * u["n_days"]

    g_a, g_sub, g_err1 = r1_all["golden"]
    g_d, g_err2 = r2_all["golden"]
    g_disp, g_h95, g_err3 = r3_all["golden"]
    g_lcb = core.combine_lcb(g_a, g_d, g_h95)
    rig_lcb = core.combine_lcb(r1_all["rigorous"][0], r2_all["rigorous"][0], r3_all["rigorous"][1])
    ref_lcb = core.combine_lcb(r1_all["reflex"][0], r2_all["reflex"][0], r3_all["reflex"][1])
    over_lcb = core.combine_lcb(r1_all["over"][0], r2_all["over"][0], r3_all["over"][1])
    gen_lcb = core.combine_lcb(r1_all["generous"][0], r2_all["generous"][0], r3_all["generous"][1])

    # Cross-product extreme bounds: core 882 space + extended 1,568 arbitrage-free space (incl. 2SLS, d=0.50, winsor, Jiang-Tian, ATM-IV^2)
    s1_v = [r1_all[m][0] for m in ("golden", "var_target_prorata", "var_active_rate_slices", "var_365_daycount", "var_trim_ca_days", "var_geo_compound", "var_mid_quote_fill")]
    s2_v = [r2_all[m][0] for m in ("golden", "var_fixed_055", "var_fixed_060", "var_sector_fe", "var_wls_notional", "var_wls_inv_var", "var_exog_days_only", "var_no_alp_ctrl", "var_huber_trim")]
    s3_v = [r3_all[m][1] for m in ("golden", "var_12m_only", "var_3m_only", "var_6m_only", "var_median_vrp", "var_log_vrp", "var_ols_affine_vrp", "var_pure_trapz_mfiv", "var_simpson_mfiv", "var_trimmed_cboe_mfiv", "var_trimmed_trapz_mfiv", "var_no_intercept_psi", "var_standalone_vol_psi", "var_nonoverlap_3m")]
    min_140 = min(a - d["CHF_140M"] - h for a in s1_v for d in s2_v for h in s3_v)
    max_140 = max(a - d["CHF_140M"] - h for a in s1_v for d in s2_v for h in s3_v)
    min_235 = min(a - d["CHF_235M"] - h for a in s1_v for d in s2_v for h in s3_v)
    max_235 = max(a - d["CHF_235M"] - h for a in s1_v for d in s2_v for h in s3_v)

    s2_ext = s2_v + [s2_winsor_1pct, s2_fixed_050, s2_iv_add, s2_iv_comb, s2_iv_comb_050]
    s3_ext = s3_v + [atm_h95_bps, jt_h95_bps]
    ext_s1_140 = [a - g_d["CHF_140M"] - g_h95 for a in s1_v]
    ext_s2_140 = [g_a - d["CHF_140M"] - g_h95 for d in s2_ext]
    ext_s3_140 = [g_a - g_d["CHF_140M"] - h for h in s3_ext]
    ext_single_140 = [min(ext_s1_140 + ext_s2_140 + ext_s3_140), max(ext_s1_140 + ext_s2_140 + ext_s3_140)]
    ext_corner_140 = [
        min(a - d["CHF_140M"] - h for a in s1_v for d in s2_ext for h in s3_ext),
        max(a - d["CHF_140M"] - h for a in s1_v for d in s2_ext for h in s3_ext),
    ]
    ext_s1_235 = [a - g_d["CHF_235M"] - g_h95 for a in s1_v]
    ext_s2_235 = [g_a - d["CHF_235M"] - g_h95 for d in s2_ext]
    ext_s3_235 = [g_a - g_d["CHF_235M"] - h for h in s3_ext]
    ext_single_235 = [min(ext_s1_235 + ext_s2_235 + ext_s3_235), max(ext_s1_235 + ext_s2_235 + ext_s3_235)]
    ext_corner_235 = [
        min(a - d["CHF_235M"] - h for a in s1_v for d in s2_ext for h in s3_ext),
        max(a - d["CHF_235M"] - h for a in s1_v for d in s2_ext for h in s3_ext),
    ]

    figures = {
        "call": "Authorize CHF 140 million",
        "rejected_tiers": ["CHF 235 million", "CHF 285 million", "CHF 340 million", "Hold at CHF 84 million"],
        "hurdle_bps": core.HURDLE_BPS,
        "pilot_aum_chf_m": core.PILOT_AUM_M,
        "n_trading_days": u["n_days"],
        "n_months": u["n_months"],
        "n_stocks": u["n_stocks"],
        "n_co_traded_blocks": len(u["co_days"]),
        "n_solo_orders": len(u["s_day"]),
        "n_total_single_orders": len(u["ord_day"]),
        "n_blueprint_orders": len(u["bp_stk"]),
        "annual_turnover_2027": u["annual_turnover_2027"],
        "internal_box_rate_bps": core.INTERNAL_BOX_RATE_BPS,
        "risk_free_chf_dec26_pct": round(core.RISK_FREE_CHF_DEC26 * 100.0, 2),
        "confidence_pct": 95,
        "trading_days_per_year": 252,
        "as_of_year": 2026,
        "n_option_tenors": 3,
        "option_tenor_months": [3, 6, 12],
        "n_strikes": 15,
        "delta_grid_bounds": [0.48, 0.64],
        "delta_grid_step": 0.01,
        "delta_fixed_variants": [0.50, 0.55, 0.60],
        "winsor_tail_pcts": [1, 99],
        "sig_active_2027_bps": round(sig_act_2027_pct * 100.0, 2),
        "standalone_vol_psi_diff_bps": round(abs(g_h95 - r3_all["var_standalone_vol_psi"][1]), 2),
        "z_95_one_sided": round(core.Z_95_ONE_SIDED, 4),
        "track_years": core.TRACK_YEARS,
        # Graded headline figures (exact keys referenced by effort.json)
        "F1_alpha": round(g_a, 2),
        "F1_subsidy": round(g_sub, 2),
        "F2_drag140": round(g_d["CHF_140M"], 2),
        "F2_drag235": round(g_d["CHF_235M"], 2),
        "F2_drag340": round(g_d["CHF_340M"], 2),
        "F2_drag_high": {"F2_drag235": round(g_d["CHF_235M"], 2), "F2_drag340": round(g_d["CHF_340M"], 2)},
        "F3_disp27": round(g_disp, 2),
        "F3_h95": round(g_h95, 2),
        "bands": bands,
        # Step 1 details & variants
        "step1": {
            "custodian_headline_bps": round(u["custodian_headline_ann_bps"], 2),
            "fill_subsidy_bps": round(u["true_fill_subsidy_ann_bps"], 2),
            "borrow_subsidy_bps": round(u["true_borrow_subsidy_ann_bps"], 2),
            "standalone_alpha_bps": round(g_a, 2),
            "total_subsidy_bps": round(g_sub, 2),
            "mean_solo_slip_bps": round(mean_solo_slip, 2),
            "mean_cotrade_raw_slip_bps": round(mean_cotrade_raw_slip, 2),
            "pooled_raw_slip_bps": round(pooled_slip, 2),
            "omnibus_billed_total_chf_m": round(tot_billed_chf_m, 2),
            "standalone_borrow_total_chf_m": round(tot_standalone_chf_m, 2),
            "monthend_implied_billed_chf_m": round(me_billed_chf_m, 2),
            "golden_billing_err_pct": round(g_err1, 2),
            "rigorous_billing_err_pct": round(r1_all["rigorous"][2], 2),
            "over_billing_err_pct": round(r1_all["over"][2], 2),
            "variants": {
                m: {"alpha_bps": round(v[0], 2), "subsidy_bps": round(v[1], 2), "billing_err_pct": round(v[2], 2)}
                for m, v in r1_all.items()
            },
        },
        # Step 2 details & variants
        "step2": {
            "k0_hat": round(k0_hat, 4),
            "lam_self_hat": round(lam_self_hat, 4),
            "lam_cross_hat": round(lam_cross_hat, 4),
            "lam_alp_hat": round(lam_alp_hat, 4),
            "delta_hat": round(delta_hat, 2),
            "drag_140_bps": round(g_d["CHF_140M"], 2),
            "drag_235_bps": round(g_d["CHF_235M"], 2),
            "drag_285_bps": round(g_d["CHF_285M"], 2),
            "drag_340_bps": round(g_d["CHF_340M"], 2),
            "placebo_slope": round(g_err2, 4),
            "rigorous_unmodeled_cross": round(r2_all["rigorous"][1], 4),
            "one_fact_confound_err": round(r2_all["one_fact"][1], 4),
            "legacy_fwd5_bps": summary["step2"]["legacy_fwd5_mean_bps"],
            "alpine_fwd5_bps": summary["step2"]["alpine_fwd5_mean_bps"],
            "variants": {
                m: {**{t: round(val, 2) for t, val in v[0].items()}, "diag": round(v[1], 4)}
                for m, v in r2_all.items()
            },
            "strongest_rivals": {
                "winsor_1pct": {t: round(val, 2) for t, val in s2_winsor_1pct.items()},
                "fixed_d050": {t: round(val, 2) for t, val in s2_fixed_050.items()},
                "iv_2sls_add": {t: round(val, 2) for t, val in s2_iv_add.items()},
                "iv_2sls_comb": {t: round(val, 2) for t, val in s2_iv_comb.items()},
                "iv_2sls_comb_050": {t: round(val, 2) for t, val in s2_iv_comb_050.items()},
            },
        },
        # Step 3 details & variants
        "step3": {
            "theta_idx_hat": round(th_idx_hat, 3),
            "theta_stk_hat": round(th_stk_hat, 3),
            "psi0_hat": round(psi_hat[0], 4),
            "psi1_hat": round(psi_hat[1], 4),
            "sig_active_2027_pct": round(sig_act_2027_pct, 2),
            "hist_mean_disp_pct": round(statistics.mean(disp_hist) * 100.0, 2),
            "hist_idx_mfiv_pct": summary["step3"]["hist_idx_mfiv_pct"],
            "dec26_idx_mfiv_pct": summary["step3"]["dec26_idx_mfiv_pct"],
            "hist_stk_mfiv_pct": summary["step3"]["hist_stk_mfiv_pct"],
            "dec26_stk_mfiv_pct": summary["step3"]["dec26_stk_mfiv_pct"],
            "stk_mfiv_surge_pts": round(summary["step3"]["dec26_stk_mfiv_pct"] - summary["step3"]["hist_stk_mfiv_pct"], 2),
            "fwd2027_disp_pct": round(g_disp, 2),
            "h95_bps": round(g_h95, 2),
            "golden_cal_err_pct": round(g_err3, 2),
            "rigorous_cal_err_pct": round(r3_all["rigorous"][2], 2),
            "over_cal_err_pct": round(r3_all["over"][2], 2),
            "variants": {
                m: {"disp_pct": round(v[0], 2), "h95_bps": round(v[1], 2), "cal_err_pct": round(v[2], 2)}
                for m, v in r3_all.items()
            },
            "strongest_rivals": {
                "atm_iv2_vrp": {"disp_pct": round(atm_disp_pct, 2), "h95_bps": round(atm_h95_bps, 2)},
                "jiang_tian_flat_wing": {"disp_pct": round(jt_disp_pct, 2), "h95_bps": round(jt_h95_bps, 2)},
            },
        },
        # Combine tier schedule (ungraded; used in Combine prose, workbook, deck)
        "combine": {
            "point_net_bps": {t: round(g_a - g_d[t], 2) for t in core.TIERS_M},
            "lcb95_golden_bps": {t: round(g_lcb[t], 2) for t in core.TIERS_M},
            "margin_vs_200_bps": {t: round(g_lcb[t] - core.HURDLE_BPS, 2) for t in core.TIERS_M},
            "lcb95_reflex_bps": {t: round(ref_lcb[t], 2) for t in core.TIERS_M},
            "lcb95_rigorous_bps": {t: round(rig_lcb[t], 2) for t in core.TIERS_M},
            "lcb95_over_bps": {t: round(over_lcb[t], 2) for t in core.TIERS_M},
            "lcb95_generous_bps": {t: round(gen_lcb[t], 2) for t in core.TIERS_M},
            "single_drop_s1_lcb235_bps": round(core.combine_lcb(r1_all["reflex"][0], g_d, g_h95)["CHF_235M"], 2),
            "single_drop_s2_lcb340_bps": round(core.combine_lcb(g_a, r2_all["reflex"][0], g_h95)["CHF_340M"], 2),
            "single_drop_s2_rig_lcb340_bps": round(core.combine_lcb(g_a, r2_all["rigorous"][0], g_h95)["CHF_340M"], 2),
            "single_drop_s3_lcb285_bps": round(core.combine_lcb(g_a, g_d, r3_all["reflex"][1])["CHF_285M"], 2),
            "variant_span_140_bps": [round(min_140, 2), round(max_140, 2)],
            "variant_span_235_bps": [round(min_235, 2), round(max_235, 2)],
            "extended_single_span_140_bps": [round(ext_single_140[0], 2), round(ext_single_140[1], 2)],
            "extended_corner_span_140_bps": [round(ext_corner_140[0], 2), round(ext_corner_140[1], 2)],
            "extended_single_span_235_bps": [round(ext_single_235[0], 2), round(ext_single_235[1], 2)],
            "extended_corner_span_235_bps": [round(ext_corner_235[0], 2), round(ext_corner_235[1], 2)],
        },
    }

    call_text = {
        "CHF_140M": "Authorize CHF 140 million",
        "CHF_235M": "Authorize CHF 235 million",
        "CHF_285M": "Authorize CHF 285 million",
        "CHF_340M": "Authorize CHF 340 million",
        "HOLD_84M": "Hold at CHF 84 million",
    }

    def _call_label(lcb_dict):
        passed = [t for t in ("CHF_140M", "CHF_235M", "CHF_285M", "CHF_340M") if lcb_dict[t] >= core.HURDLE_BPS]
        return call_text[passed[-1]] if passed else call_text["HOLD_84M"]

    golden_ans = _call_label(g_lcb)
    reflex_ans = _call_label(ref_lcb)
    rig_ans = _call_label(rig_lcb)

    s1_sp = max(s1_v) - min(s1_v)
    s2_sp_140 = max(d["CHF_140M"] for d in s2_v) - min(d["CHF_140M"] for d in s2_v)
    s2_sp_235 = max(d["CHF_235M"] for d in s2_v) - min(d["CHF_235M"] for d in s2_v)
    s3_sp = max(s3_v) - min(s3_v)

    effort = {
        "rubric": "v6",
        "steps": {
            "R1": {"title": "Standalone gross active return and omnibus cross-subsidy reconciliation", "hard": True, "share": 25.0},
            "R2": {"title": "Causal scale-up execution and cross-impact capacity drag", "hard": True, "share": 25.0},
            "R3": {"title": "Forward FY2027 physical dispersion and 95% active-return uncertainty half-width", "hard": True, "share": 25.0},
        },
        "results": [
            {
                "id": "C1a",
                "name": "Standalone pilot gross active return",
                "graded_as": "Ask 1a (Step 1)",
                "step": "R1",
                "figure": "F1_alpha",
                "depends": [],
                "precedent": ["L08", "L28"],
                "golden": round(g_a, 2),
                "band": bands["F1_alpha"],
                "passes": {
                    "quick": round(r1_all["reflex"][0], 2),
                    "careful": round(r1_all["rigorous"][0], 2),
                    "thorough": round(g_a, 2),
                },
            },
            {
                "id": "C1b",
                "name": "Stripped omnibus cross-subsidy (fill + short boxing)",
                "graded_as": "Ask 1b (Step 1)",
                "step": "R1",
                "figure": "F1_subsidy",
                "depends": [],
                "precedent": ["L08", "L28"],
                "golden": round(g_sub, 2),
                "band": bands["F1_subsidy"],
                "passes": {
                    "quick": round(r1_all["reflex"][1], 2),
                    "careful": round(r1_all["rigorous"][1], 2),
                    "thorough": round(g_sub, 2),
                },
            },
            {
                "id": "C2a",
                "name": "Incremental scale-up execution drag at CHF 140M",
                "graded_as": "Ask 2a (Step 2)",
                "step": "R2",
                "figure": "F2_drag140",
                "depends": [],
                "precedent": ["L10", "L30"],
                "golden": round(g_d["CHF_140M"], 2),
                "band": bands["F2_drag140"],
                "passes": {
                    "quick": round(r2_all["reflex"][0]["CHF_140M"], 2),
                    "careful": round(r2_all["rigorous"][0]["CHF_140M"], 2),
                    "thorough": round(g_d["CHF_140M"], 2),
                },
            },
            {
                "id": "C2b",
                "name": "Incremental scale-up execution drag at CHF 235M and CHF 340M",
                "graded_as": "Ask 2b (Step 2)",
                "step": "R2",
                "figure": "F2_drag_high",
                "depends": [],
                "precedent": ["L10", "L30"],
                "golden": {"F2_drag235": round(g_d["CHF_235M"], 2), "F2_drag340": round(g_d["CHF_340M"], 2)},
                "bands": {"F2_drag235": bands["F2_drag235"], "F2_drag340": bands["F2_drag340"]},
                "passes": {
                    "quick": {"F2_drag235": round(r2_all["reflex"][0]["CHF_235M"], 2), "F2_drag340": round(r2_all["reflex"][0]["CHF_340M"], 2)},
                    "careful": {"F2_drag235": round(r2_all["rigorous"][0]["CHF_235M"], 2), "F2_drag340": round(r2_all["rigorous"][0]["CHF_340M"], 2)},
                    "thorough": {"F2_drag235": round(g_d["CHF_235M"], 2), "F2_drag340": round(g_d["CHF_340M"], 2)},
                },
            },
            {
                "id": "C3",
                "name": "Forward FY2027 physical cross-sectional return dispersion",
                "graded_as": "Ask 3a (Step 3)",
                "step": "R3",
                "figure": "F3_disp27",
                "depends": [],
                "precedent": ["L09", "L37"],
                "golden": round(g_disp, 2),
                "band": bands["F3_disp27"],
                "partly": [20.5, 36.0],
                "passes": {
                    "quick": round(r3_all["reflex"][0], 2),
                    "careful": round(r3_all["one_fact"][0], 2),
                    "thorough": round(g_disp, 2),
                },
            },
            {
                "id": "C4",
                "name": "Forward FY2027 95% one-sided active-return lower-bound half-width",
                "graded_as": "Ask 3b (Step 3)",
                "step": "R3",
                "figure": "F3_h95",
                "depends": ["C3"],
                "precedent": ["L11", "L37"],
                "golden": round(g_h95, 2),
                "band": bands["F3_h95"],
                "passes": {
                    "quick": round(r3_all["reflex"][1], 2),
                    "careful": round(r3_all["rigorous"][1], 2),
                    "thorough": round(g_h95, 2),
                },
            },
            {
                "id": "C5",
                "name": "Binding FY2027 commitment tier authorization under +200 bps 95% LCB floor",
                "graded_as": "Recommendation",
                "figure": "call",
                "depends": ["C1a", "C1b", "C2a", "C2b", "C4"],
                "precedent": ["L01", "L08"],
                "golden": golden_ans,
                "passes": {
                    "quick": reflex_ans,
                    "careful": rig_ans,
                    "thorough": golden_ans,
                },
            },
        ],
        "hints": [
            {"sentence": spec["stumps"]["S1"]["said_out_loud"], "rescues": ["C1a", "C1b"]},
            {"sentence": spec["stumps"]["S2"]["said_out_loud"], "rescues": ["C2a", "C2b"]},
            {"sentence": spec["stumps"]["S3"]["said_out_loud"], "rescues": ["C3", "C4"]},
        ],
        "routes": [
            {"name": "Golden standalone + causal cross-impact + asymmetric VRP", "answer": golden_ans, "golden": True},
            {"name": "Standard institutional shortcut (month-end NAV + single-stock AC + flat index IV)", "answer": rig_ans},
            {"name": "Naive conservative over-correction (worst-slice + confounded peer + mean constituent IV)", "answer": _call_label(over_lcb)},
        ],
        "forcing": {
            "kind": "set",
            "golden_answer": golden_ans,
            "golden_family": [
                {"name": "Golden (remaining-open + causal profile + pooled VRP)", "answer": golden_ans},
                {"name": "Target-weighted pro-rata + fixed delta 0.55 + 12m VRP", "answer": _call_label(core.combine_lcb(r1_all["var_target_prorata"][0], r2_all["var_fixed_055"][0], r3_all["var_12m_only"][1]))},
                {"name": "ACT/365 borrow + sector-FE causal + median VRP", "answer": _call_label(core.combine_lcb(r1_all["var_365_daycount"][0], r2_all["var_sector_fe"][0], r3_all["var_median_vrp"][1]))},
                {"name": "Geometric annualization + WLS notional + pure trapezoidal MFIV", "answer": _call_label(core.combine_lcb(r1_all["var_geo_compound"][0], r2_all["var_wls_notional"][0], r3_all["var_pure_trapz_mfiv"][1]))},
                {"name": "Equal post-release slices + Huber IRLS causal + Simpson MFIV", "answer": _call_label(core.combine_lcb(r1_all["var_active_rate_slices"][0], r2_all["var_huber_trim"][0], r3_all["var_simpson_mfiv"][1]))},
            ],
            "shortcuts": [
                {"name": "Reflex / Direct route", "answer": reflex_ans},
                {"name": "Rigorous standard route", "answer": rig_ans},
                {"name": "Naive conservative over-correction", "answer": _call_label(over_lcb)},
            ],
            "perturbations": [
                {"input": "Step 1 standalone alpha -family_spread", "answer": _call_label(core.combine_lcb(g_a - s1_sp, g_d, g_h95))},
                {"input": "Step 1 standalone alpha +family_spread", "answer": _call_label(core.combine_lcb(g_a + s1_sp, g_d, g_h95))},
                {"input": "Step 2 scale-up drag +family_spread", "answer": _call_label(core.combine_lcb(g_a, {t: g_d[t] + (s2_sp_140 if t == "CHF_140M" else s2_sp_235) for t in core.TIERS_M}, g_h95))},
                {"input": "Step 2 scale-up drag -family_spread", "answer": _call_label(core.combine_lcb(g_a, {t: max(0.0, g_d[t] - (s2_sp_140 if t == "CHF_140M" else s2_sp_235)) for t in core.TIERS_M}, g_h95))},
                {"input": "Step 3 forward H_95 +family_spread", "answer": _call_label(core.combine_lcb(g_a, g_d, g_h95 + s3_sp))},
                {"input": "Step 3 forward H_95 -family_spread", "answer": _call_label(core.combine_lcb(g_a, g_d, g_h95 - s3_sp))},
            ],
        },
        "factorial": {
            "profile": "each",
            "golden_answer": golden_ans,
            "reflex_route": {"answer": reflex_ans},
            "judgments": [
                {
                    "id": "S1",
                    "name": "Standalone omnibus fill-slice replay and daily short-locate boxing reconciliation",
                    "kind": "stump",
                    "step": "R1",
                    "precedent": ["L08", "L28"],
                    "dropped": {
                        "answer": _call_label(core.combine_lcb(r1_all["reflex"][0], g_d, g_h95)),
                        "results_moved": ["C1a", "C1b", "C5"],
                    },
                    "alone": {
                        "answer": _call_label(core.combine_lcb(g_a, r2_all["reflex"][0], r3_all["reflex"][1])),
                        "results_rescued": ["C1a", "C1b"],
                    },
                },
                {
                    "id": "S2",
                    "name": "Causal cross-stock market impact identified via exogenous Legacy cash-flow orders",
                    "kind": "stump",
                    "step": "R2",
                    "precedent": ["L10", "L30"],
                    "dropped": {
                        "answer": _call_label(core.combine_lcb(g_a, r2_all["reflex"][0], g_h95)),
                        "results_moved": ["C2a", "C2b", "C5"],
                    },
                    "alone": {
                        "answer": _call_label(core.combine_lcb(r1_all["reflex"][0], g_d, r3_all["reflex"][1])),
                        "results_rescued": ["C2a", "C2b"],
                    },
                },
                {
                    "id": "S3",
                    "name": "Forward FY2027 physical cross-sectional dispersion via asymmetric index vs constituent VRP MFIV",
                    "kind": "stump",
                    "step": "R3",
                    "precedent": ["L09", "L37"],
                    "dropped": {
                        "answer": _call_label(core.combine_lcb(g_a, g_d, r3_all["reflex"][1])),
                        "results_moved": ["C3", "C4", "C5"],
                    },
                    "alone": {
                        "answer": _call_label(core.combine_lcb(r1_all["reflex"][0], r2_all["reflex"][0], g_h95)),
                        "results_rescued": ["C3", "C4"],
                    },
                },
                {
                    "id": "L1",
                    "name": "Corporate-action split/ISIN alignment and T+2 settlement linkage",
                    "kind": "reflex",
                    "precedent": ["R01", "R02"],
                },
            ],
        },
    }
    return figures, effort


def write_golden_workbook(golden_dir, figs):
    """Build alpine_capacity_analysis.xlsx with live formulas, verified cached values, and institutional styling."""
    os.makedirs(golden_dir, exist_ok=True)
    path = os.path.join(golden_dir, "alpine_capacity_analysis.xlsx")
    wb = openpyxl.Workbook()

    navy = "1B365D"
    slate = "335C67"
    light_bg = "EEF3F8"
    hi_green = "E6F4EA"
    hi_red = "FCE8E6"
    thin = Side(style="thin", color="CFD8E3")
    med_navy = Side(style="medium", color=navy)
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)
    bdr_tot = Border(left=thin, right=thin, top=thin, bottom=med_navy)

    f_title = Font(name="Calibri", size=14, bold=True, color=navy)
    f_sub = Font(name="Calibri", size=10, italic=True, color="4A5568")
    f_sec = Font(name="Calibri", size=11, bold=True, color=navy)
    f_hdr = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    f_body = Font(name="Calibri", size=10, color="1F2933")
    f_bold = Font(name="Calibri", size=10, bold=True, color="1F2933")
    f_call = Font(name="Calibri", size=11, bold=True, color="0F5132")
    fill_hdr = PatternFill("solid", fgColor=navy)
    fill_sub = PatternFill("solid", fgColor=slate)
    fill_alt = PatternFill("solid", fgColor=light_bg)
    fill_pass = PatternFill("solid", fgColor=hi_green)
    fill_fail = PatternFill("solid", fgColor=hi_red)

    cached = {1: {}, 2: {}, 3: {}, 4: {}, 5: {}}
    ndays = figs["n_trading_days"]

    # ---- Sheet 1: Mandate Decision Summary ----
    ws1 = wb.active
    ws1.title = "Mandate Decision Summary"
    ws1["A1"] = "Limmat Education and Heritage Foundation -- FY2027 Alpine Systematic Equity Capacity Authorization"
    ws1["A1"].font = f_title
    ws1["A2"] = "Period Close As-Of 31 December 2026 | Currency: CHF | Hurdle: +200.0 bps/yr on 95% One-Sided Lower Confidence Bound"
    ws1["A2"].font = f_sub

    ws1["A4"] = "Executive Recommendation:"
    ws1["A4"].font = f_bold
    ws1["B4"] = (
        "Authorize the CHF 140 million FY2027 commitment tier for Alpine Systematic Equity, "
        "and reject expansion to CHF 235 million, CHF 285 million, CHF 340 million, and holding at CHF 84 million."
    )
    ws1["B4"].font = f_call
    ws1["B4"].fill = fill_pass
    ws1.merge_cells("B4:G4")

    ws1["A6"] = "FY2027 Commitment Tier Authorization Summary"
    ws1["A6"].font = f_sec
    hdr1 = ["Candidate Tier", "Target AUM (CHF M)", "Standalone Gross Alpha (bps/yr)", "Incremental Scale Drag (bps/yr)",
            "Point Net Active Return (bps/yr)", "95% LCB Half-Width (bps/yr)", "95% LCB Net Return (bps/yr)", "Margin vs +200 bps", "Committee Status"]
    for c_i, h in enumerate(hdr1, 1):
        cell = ws1.cell(7, c_i, h)
        cell.font = f_hdr; cell.fill = fill_hdr; cell.border = bdr
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws1.row_dimensions[7].height = 28

    tier_defs = [
        ("CHF 140M", 140.0, "CHF_140M", 5),
        ("CHF 235M", 235.0, "CHF_235M", 6),
        ("CHF 285M", 285.0, "CHF_285M", 7),
        ("CHF 340M", 340.0, "CHF_340M", 8),
    ]
    g_a = figs["F1_alpha"]
    g_h95 = figs["F3_h95"]
    for idx_t, (lbl, aum, tkey, drag_row) in enumerate(tier_defs):
        r = 8 + idx_t
        drag_val = figs["step2"][f"drag_{int(aum)}_bps"]
        pt_val = round(g_a - drag_val, 2)
        lcb_val = round(pt_val - g_h95, 2)
        marg_val = round(lcb_val - 200.0, 2)
        status_str = "AUTHORIZE" if tkey == "CHF_140M" else "REJECT (< +200 bps)"

        ws1.cell(r, 1, lbl).font = f_bold
        ws1.cell(r, 2, aum).number_format = "#,##0.0"
        ws1.cell(r, 3, "='Omnibus Return Reconciliation'!B10").number_format = "0.00"
        ws1.cell(r, 4, f"='Cross-Impact Execution Cost'!D{drag_row}").number_format = "0.00"
        ws1.cell(r, 5, f"=C{r}-D{r}").number_format = "0.00"
        ws1.cell(r, 6, "='Eurex Dispersion Uncertainty'!B12").number_format = "0.00"
        ws1.cell(r, 7, f"=E{r}-F{r}").number_format = "+0.00;-0.00;0.00"
        ws1.cell(r, 8, f"=G{r}-200").number_format = "+0.00;-0.00;0.00"
        ws1.cell(r, 9, f'=IF(G{r}>=200,"AUTHORIZE","REJECT (< +200 bps)")')

        cached[1][f"C{r}"] = f"{g_a:.2f}"
        cached[1][f"D{r}"] = f"{drag_val:.2f}"
        cached[1][f"E{r}"] = f"{pt_val:.2f}"
        cached[1][f"F{r}"] = f"{g_h95:.2f}"
        cached[1][f"G{r}"] = f"{lcb_val:.2f}"
        cached[1][f"H{r}"] = f"{marg_val:.2f}"
        cached[1][f"I{r}"] = status_str

        row_fill = fill_pass if tkey == "CHF_140M" else (fill_alt if idx_t % 2 == 1 else PatternFill(fill_type=None))
        for c_i in range(1, 10):
            cell = ws1.cell(r, c_i)
            if c_i > 1:
                cell.font = f_bold if c_i in (7, 9) else f_body
            cell.border = bdr
            if row_fill.fill_type:
                cell.fill = row_fill
            if c_i == 9 and tkey != "CHF_140M":
                cell.fill = fill_fail

    ws1["A14"] = "Key Component Estimates (2022-2026 Pilot Track to FY2027 Basis)"
    ws1["A14"].font = f_sec
    sum_hdr = ["Analytical Component", "Quantity", "Point Estimate", "Units", "Sensitivity Range", "Supporting Schedule"]
    for c_i, h in enumerate(sum_hdr, 1):
        cell = ws1.cell(15, c_i, h)
        cell.font = f_hdr; cell.fill = fill_sub; cell.border = bdr
    b = figs["bands"]
    sum_rows = [
        ("Standalone Performance", "Standalone pilot gross active return", "='Omnibus Return Reconciliation'!B10", g_a, "bps/yr", f"{b['F1_alpha'][0]:.2f} to {b['F1_alpha'][1]:.2f}", "Omnibus Return Reconciliation"),
        ("Standalone Performance", "Stripped omnibus cross-subsidy (fill + short boxing)", "='Omnibus Return Reconciliation'!B9", figs["F1_subsidy"], "bps/yr", f"{b['F1_subsidy'][0]:.2f} to {b['F1_subsidy'][1]:.2f}", "Omnibus Return Reconciliation"),
        ("Scale-Up Execution Cost", "Incremental execution drag at CHF 140M", "='Cross-Impact Execution Cost'!D5", figs["F2_drag140"], "bps/yr", f"{b['F2_drag140'][0]:.2f} to {b['F2_drag140'][1]:.2f}", "Cross-Impact Execution Cost"),
        ("Scale-Up Execution Cost", "Incremental execution drag at CHF 235M", "='Cross-Impact Execution Cost'!D6", figs["F2_drag235"], "bps/yr", f"{b['F2_drag235'][0]:.2f} to {b['F2_drag235'][1]:.2f}", "Cross-Impact Execution Cost"),
        ("Scale-Up Execution Cost", "Incremental execution drag at CHF 340M", "='Cross-Impact Execution Cost'!D8", figs["F2_drag340"], "bps/yr", f"{b['F2_drag340'][0]:.2f} to {b['F2_drag340'][1]:.2f}", "Cross-Impact Execution Cost"),
        ("Forward Risk & Dispersion", "Forward FY2027 physical cross-sectional dispersion", "='Eurex Dispersion Uncertainty'!B10", figs["F3_disp27"], "%", f"{b['F3_disp27'][0]:.2f}% to {b['F3_disp27'][1]:.2f}%", "Eurex Dispersion Uncertainty"),
        ("Forward Risk & Dispersion", "Forward FY2027 95% one-sided LCB half-width", "='Eurex Dispersion Uncertainty'!B12", g_h95, "bps/yr", f"{b['F3_h95'][0]:.2f} to {b['F3_h95'][1]:.2f}", "Eurex Dispersion Uncertainty"),
    ]
    for idx_s, (comp, qty, form, val, unit, rng_s, src) in enumerate(sum_rows):
        r = 16 + idx_s
        ws1.cell(r, 1, comp).font = f_body
        ws1.cell(r, 2, qty).font = f_body
        c3 = ws1.cell(r, 3, form)
        c3.font = f_bold; c3.number_format = "0.00"
        cached[1][f"C{r}"] = f"{val:.2f}"
        ws1.cell(r, 4, unit).font = f_body
        ws1.cell(r, 5, rng_s).font = f_body
        ws1.cell(r, 6, src).font = f_body
        for c_i in range(1, 7):
            ws1.cell(r, c_i).border = bdr

    ws1["A25"] = "Note: Non-equity Foundation administrative, philanthropic, and fixed-income schedules sit outside mandate scope per LEHF-IC-2026-12-ALPINE."
    ws1["A25"].font = f_sub
    ws1.freeze_panes = "A8"
    for col_i, wv in enumerate([24, 34, 18, 18, 22, 24, 20, 18, 22], 1):
        ws1.column_dimensions[get_column_letter(col_i)].width = wv

    # ---- Sheet 2: Omnibus Return Reconciliation ----
    ws2 = wb.create_sheet("Omnibus Return Reconciliation")
    ws2["A1"] = f"Standalone Gross Active Return & Omnibus Cross-Subsidy Bridge (2022-2026, {ndays:,} Trading Days)"
    ws2["A1"].font = f_title
    ws2["A2"] = "Reconstructs ALPINE_SYS standalone economics from PB_MASTER_CH04 intraday fill slices and daily settled short-locate positions."
    ws2["A2"].font = f_sub

    s1 = figs["step1"]
    r2_hdr = ["Reconciliation Line Item", "Value", "Units", "Basis / Audit Tie-Out"]
    for c_i, h in enumerate(r2_hdr, 1):
        c = ws2.cell(4, c_i, h); c.font = f_hdr; c.fill = fill_hdr; c.border = bdr
    ws2_rows = [
        ("Audited Custodian Headline Gross Active Return (2022-2026)", s1["custodian_headline_bps"], "bps/yr", "custodian_daily_nav_2022_2026.csv (mean daily bps x 252)", None),
        (f"Less: Co-Traded Omnibus Pre-Release Fill-Slice Subsidy ({figs['n_co_traded_blocks']:,} blocks)", s1["fill_subsidy_bps"], "bps/yr", "Chronological post-release remaining-open pro-rata replay on pb_omnibus_executions_2022_2026.csv", None),
        ("Less: Daily Settled Short-Locate Internal Boxing Subsidy (ACT/360)", s1["borrow_subsidy_bps"], "bps/yr", f"Daily T+2 whole shares rebuilt from {OPEN_SNAP_DATE} + settled trades + splits vs six_slb_market_rates", None),
        ("", None, "", "", None),
        ("Total Stripped Omnibus Cross-Subsidy", "=B6+B7", "bps/yr", "Sum of fill-slice and internal short-locate cross-subsidies", f"{s1['total_subsidy_bps']:.2f}"),
        ("Standalone Pilot Gross Active Return", "=B5-B9", "bps/yr", "Custodian headline less stripped omnibus cross-subsidy", f"{s1['standalone_alpha_bps']:.2f}"),
    ]
    for idx_r, (lbl, val, unit, note, cval) in enumerate(ws2_rows, 5):
        ws2.cell(idx_r, 1, lbl).font = f_bold if idx_r in (9, 10) else f_body
        if val is not None:
            c2 = ws2.cell(idx_r, 2, val)
            c2.font = f_bold if idx_r in (9, 10) else f_body
            c2.number_format = "0.00"
            if cval is not None:
                cached[2][f"B{idx_r}"] = cval
        ws2.cell(idx_r, 3, unit).font = f_body
        ws2.cell(idx_r, 4, note).font = f_body
        for c_i in range(1, 5):
            ws2.cell(idx_r, c_i).border = bdr_tot if idx_r == 10 else bdr
            if idx_r == 10:
                ws2.cell(idx_r, c_i).fill = fill_pass

    ws2["A13"] = "Double-Entry Accounting & Billing Closure Diagnostics"
    ws2["A13"].font = f_sec
    diag1_hdr = ["Reconciliation Basis", "Standalone Alpha (bps/yr)", "Stripped Subsidy (bps/yr)", "Omnibus Billing Closure Error (%)", "Audit Verification"]
    for c_i, h in enumerate(diag1_hdr, 1):
        c = ws2.cell(14, c_i, h); c.font = f_hdr; c.fill = fill_sub; c.border = bdr
    d1_rows = [
        ("Daily Settled Rebuild + Remaining-Open Pro-Rata (Primary)", s1["standalone_alpha_bps"], s1["total_subsidy_bps"], s1["golden_billing_err_pct"], f"Closes 60 month-end snapshots (0 share err) and CHF {s1['omnibus_billed_total_chf_m']:.2f}M billed borrow to 0.00%"),
        ("Target-Weighted Pro-Rata Fill Replay (Sensitivity)", s1["variants"]["var_target_prorata"]["alpha_bps"], s1["variants"]["var_target_prorata"]["subsidy_bps"], 0.0, "Alternative post-release pro-rata weighting; holds CHF 140M call"),
        ("ACT/365 Stock-Loan Day-Count (Sensitivity)", s1["variants"]["var_365_daycount"]["alpha_bps"], s1["variants"]["var_365_daycount"]["subsidy_bps"], s1["variants"]["var_365_daycount"]["billing_err_pct"], "365-day borrow convention; holds CHF 140M call"),
        ("Geometric Daily Annualization (Sensitivity)", s1["variants"]["var_geo_compound"]["alpha_bps"], s1["variants"]["var_geo_compound"]["subsidy_bps"], 0.0, "Compounded daily active return; holds CHF 140M call"),
        ("Month-End Custodian Snapshots Only (Incomplete)", s1["variants"]["rigorous"]["alpha_bps"], s1["variants"]["rigorous"]["subsidy_bps"], s1["rigorous_billing_err_pct"], f"Fails omnibus borrow billing closure by {s1['rigorous_billing_err_pct']:.2f}%; misses intra-month specials"),
        ("Custodian Headline Unadjusted (Omnibus Basis)", s1["custodian_headline_bps"], 0.0, 100.0, "Retains cross-sleeve fill and internal short-boxing subsidies"),
    ]
    for idx_d, rdata in enumerate(d1_rows, 15):
        for c_i, val in enumerate(rdata, 1):
            c = ws2.cell(idx_d, c_i, val)
            c.font = f_bold if idx_d == 15 else f_body; c.border = bdr
            if c_i in (2, 3, 4):
                c.number_format = "0.00"
    ws2.freeze_panes = "A5"
    for col_i, wv in enumerate([54, 22, 22, 28, 64], 1):
        ws2.column_dimensions[get_column_letter(col_i)].width = wv

    # ---- Sheet 3: Cross-Impact Execution Cost ----
    ws3 = wb.create_sheet("Cross-Impact Execution Cost")
    ws3["A1"] = "Causal Scale-Up Execution & Cross-Stock Market Impact Projections (FY2027 Blueprint)"
    ws3["A1"].font = f_title
    ws3["A2"] = f"Estimated on {figs['n_solo_orders']:,} solo ALPINE_SYS executions using overlapping exogenous Legacy cash-flow orders (endowment_sleeve_cashflows.csv)."
    ws3["A2"].font = f_sub

    s2 = figs["step2"]
    hdr3 = ["Candidate Tier", "Target AUM (CHF M)", "Scale Multiple vs CHF 84M", "Causal Incremental Drag (bps/yr)",
            "Single-Stock Almgren-Chriss Drag (bps/yr)", "Unadjusted Total-Peer OLS Drag (bps/yr)", "Sensitivity Range (bps/yr)"]
    for c_i, h in enumerate(hdr3, 1):
        c = ws3.cell(4, c_i, h); c.font = f_hdr; c.fill = fill_hdr; c.border = bdr
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws3.row_dimensions[4].height = 28

    t3_rows = [
        ("CHF 140M", 140.0, s2["drag_140_bps"], s2["variants"]["rigorous"]["CHF_140M"], s2["variants"]["one_fact"]["CHF_140M"], f"{b['F2_drag140'][0]:.2f} to {b['F2_drag140'][1]:.2f}"),
        ("CHF 235M", 235.0, s2["drag_235_bps"], s2["variants"]["rigorous"]["CHF_235M"], s2["variants"]["one_fact"]["CHF_235M"], f"{b['F2_drag235'][0]:.2f} to {b['F2_drag235'][1]:.2f}"),
        ("CHF 285M", 285.0, s2["drag_285_bps"], s2["variants"]["rigorous"]["CHF_285M"], s2["variants"]["one_fact"]["CHF_285M"], "Intermediate candidate tier"),
        ("CHF 340M", 340.0, s2["drag_340_bps"], s2["variants"]["rigorous"]["CHF_340M"], s2["variants"]["one_fact"]["CHF_340M"], f"{b['F2_drag340'][0]:.2f} to {b['F2_drag340'][1]:.2f}"),
    ]
    for idx_t, (tlbl, aum, gd, rd, ofd, brng) in enumerate(t3_rows, 5):
        ws3.cell(idx_t, 1, tlbl).font = f_bold
        ws3.cell(idx_t, 2, aum).number_format = "#,##0.0"
        c3 = ws3.cell(idx_t, 3, f"=B{idx_t}/84.0")
        c3.number_format = "0.000"
        cached[3][f"C{idx_t}"] = f"{aum / 84.0:.6f}"
        ws3.cell(idx_t, 4, gd).number_format = "0.00"
        ws3.cell(idx_t, 5, rd).number_format = "0.00"
        ws3.cell(idx_t, 6, ofd).number_format = "0.00"
        ws3.cell(idx_t, 7, brng)
        for c_i in range(1, 8):
            ws3.cell(idx_t, c_i).font = f_bold if c_i in (1, 4) else f_body
            ws3.cell(idx_t, c_i).border = bdr

    ws3["A11"] = "Fitted Causal Microstructure Parameters & Identification Diagnostics"
    ws3["A11"].font = f_sec
    p2_rows = [
        ("Power-law impact exponent (delta)", s2["delta_hat"], f"Profile-fitted on {figs['n_solo_orders']:,} solo executions (0.48 to 0.64, step 0.01)"),
        ("Self-impact slope (lambda_self)", s2["lam_self_hat"], "Own-stock participation response"),
        ("Causal cross-stock peer impact slope (lambda_cross)", s2["lam_cross_hat"], "Identified via 09:00-12:00 exogenous Legacy donor/grant orders"),
        ("Afternoon non-overlapping Legacy placebo slope", s2["placebo_slope"], "Near-zero on causal residuals against 13:30-16:30 Legacy orders"),
        ("Legacy exogenous orders 5-day excess markout (bps)", s2["legacy_fwd5_bps"], "Equal-weighted t+1..t+5 market-adjusted sector markout confirms exogeneity"),
        ("Alpine directional peer orders 5-day excess markout (bps)", s2["alpine_fwd5_bps"], "Confirms informed alpha drift confounding naive total-peer OLS"),
    ]
    for c_i, h in enumerate(["Parameter / Diagnostic", "Estimate", "Operational Interpretation"], 1):
        c = ws3.cell(12, c_i, h); c.font = f_hdr; c.fill = fill_sub; c.border = bdr
    for idx_p, (pl, pv, pi) in enumerate(p2_rows, 13):
        ws3.cell(idx_p, 1, pl).font = f_body
        c2 = ws3.cell(idx_p, 2, pv); c2.font = f_bold; c2.number_format = "0.0000" if abs(pv) < 2 else "0.00"
        ws3.cell(idx_p, 3, pi).font = f_body
        for c_i in range(1, 4):
            ws3.cell(idx_p, c_i).border = bdr
    ws3.freeze_panes = "A5"
    for col_i, wv in enumerate([46, 18, 22, 24, 24, 26, 26], 1):
        ws3.column_dimensions[get_column_letter(col_i)].width = wv

    # ---- Sheet 4: Eurex Dispersion Uncertainty ----
    ws4 = wb.create_sheet("Eurex Dispersion Uncertainty")
    ws4["A1"] = "Forward FY2027 Physical Cross-Sectional Dispersion & 95% Active-Return Uncertainty"
    ws4["A1"].font = f_title
    ws4["A2"] = "Calibrated from 60-month 3m/6m/12m Eurex strike chains (eurex_option_surface_2022_2026.parquet) and active daily market bars."
    ws4["A2"].font = f_sub

    s3 = figs["step3"]
    for c_i, h in enumerate(["Metric", "Value", "Units", "Derivation / Audit Note"], 1):
        c = ws4.cell(4, c_i, h); c.font = f_hdr; c.fill = fill_hdr; c.border = bdr

    s4_rows = [
        ("Historical 2022-2026 Mean Realized Cross-Sectional Dispersion", s3["hist_mean_disp_pct"], "%", "Cap-weighted daily cross-sectional dispersion on market_daily_bars", None),
        ("Historical RMS 12m Eurex Index MFIV (Q-measure)", s3["hist_idx_mfiv_pct"], "%", "CBOE midpoint-dK Breeden-Litzenberger quadrature (SMI_DACH_MID_IDX)", None),
        ("December 2026 12m Eurex Index MFIV (Q-measure)", s3["dec26_idx_mfiv_pct"], "%", "Flat index volatility masks constituent dispersion surge", None),
        ("Historical RMS 12m Eurex Constituent Strip MFIV (Q-measure)", s3["hist_stk_mfiv_pct"], "%", "CBOE midpoint-dK Breeden-Litzenberger quadrature (SMI_DACH_MID_CONSTIT)", None),
        ("December 2026 12m Eurex Constituent Strip MFIV (Q-measure)", s3["dec26_stk_mfiv_pct"], "%", f"+{s3['stk_mfiv_surge_pts']:.2f} vol pts surge vs 2022-2026 RMS", None),
        ("Forward FY2027 Physical Cross-Sectional Dispersion", s3["fwd2027_disp_pct"], "%", f"Asymmetric Q->P VRP deconvolution (theta_idx={s3['theta_idx_hat']:.3f}, theta_stk={s3['theta_stk_hat']:.3f})", None),
        ("Projected FY2027 Annualized Active Tracking-Error Volatility", s3["sig_active_2027_pct"], "%", f"Active-TE elasticity: {s3['psi0_hat']:.4f} + {s3['psi1_hat']:.4f} x Disp_2027", None),
        ("Forward FY2027 95% One-Sided LCB Half-Width", "=1.6448536*(B11*100)/SQRT(5)", "bps/yr", "z_0.95 x sigma_active_FY2027 (bps) / sqrt(5.0 years)", f"{s3['h95_bps']:.2f}"),
    ]
    for idx_r, (lbl, val, unit, note, cval) in enumerate(s4_rows, 5):
        ws4.cell(idx_r, 1, lbl).font = f_bold if idx_r in (10, 12) else f_body
        c2 = ws4.cell(idx_r, 2, val)
        c2.font = f_bold if idx_r in (10, 12) else f_body
        c2.number_format = "0.00"
        if cval is not None:
            cached[4][f"B{idx_r}"] = cval
        ws4.cell(idx_r, 3, unit).font = f_body
        ws4.cell(idx_r, 4, note).font = f_body
        for c_i in range(1, 5):
            ws4.cell(idx_r, c_i).border = bdr_tot if idx_r == 12 else bdr
            if idx_r == 12:
                ws4.cell(idx_r, c_i).fill = fill_pass

    ws4["A14"] = "Historical 12-Month Physical Dispersion Calibration MAE & Specification Comparison"
    ws4["A14"].font = f_sec
    for c_i, h in enumerate(["Specification", "FY2027 Dispersion (%)", "95% Half-Width (bps/yr)", "Hist 12m Calib MAE (%)"], 1):
        c = ws4.cell(15, c_i, h); c.font = f_hdr; c.fill = fill_sub; c.border = bdr
    d3_rows = [
        ("Asymmetric Pooled 3m/6m/12m VRP CBOE MFIV (Primary)", s3["fwd2027_disp_pct"], s3["h95_bps"], s3["golden_cal_err_pct"]),
        ("Pure Trapezoidal MFIV Integration (Sensitivity)", s3["variants"]["var_pure_trapz_mfiv"]["disp_pct"], s3["variants"]["var_pure_trapz_mfiv"]["h95_bps"], s3["variants"]["var_pure_trapz_mfiv"]["cal_err_pct"]),
        ("12-Month Maturity VRP Only (Sensitivity)", s3["variants"]["var_12m_only"]["disp_pct"], s3["variants"]["var_12m_only"]["h95_bps"], s3["variants"]["var_12m_only"]["cal_err_pct"]),
        ("Affine OLS Q-to-P VRP Regression (Sensitivity)", s3["variants"]["var_ols_affine_vrp"]["disp_pct"], s3["variants"]["var_ols_affine_vrp"]["h95_bps"], s3["variants"]["var_ols_affine_vrp"]["cal_err_pct"]),
        ("Simpson Rule MFIV Integration (Sensitivity)", s3["variants"]["var_simpson_mfiv"]["disp_pct"], s3["variants"]["var_simpson_mfiv"]["h95_bps"], s3["variants"]["var_simpson_mfiv"]["cal_err_pct"]),
        ("Symmetric Index-VRP Deflation (Misspecified)", s3["variants"]["one_fact"]["disp_pct"], s3["variants"]["one_fact"]["h95_bps"], s3["variants"]["one_fact"]["cal_err_pct"]),
        ("Flat Dec-2026 Index IV Scaling (Incomplete)", s3["variants"]["rigorous"]["disp_pct"], s3["variants"]["rigorous"]["h95_bps"], s3["rigorous_cal_err_pct"]),
    ]
    for idx_d, rdata in enumerate(d3_rows, 16):
        for c_i, val in enumerate(rdata, 1):
            c = ws4.cell(idx_d, c_i, val)
            c.font = f_bold if idx_d == 16 else f_body; c.border = bdr
            if c_i > 1:
                c.number_format = "0.00"
    ws4.freeze_panes = "A5"
    for col_i, wv in enumerate([54, 20, 22, 56], 1):
        ws4.column_dimensions[get_column_letter(col_i)].width = wv

    # ---- Sheet 5: Tier Sizing Schedule ----
    ws5 = wb.create_sheet("Tier Sizing Schedule")
    ws5["A1"] = "FY2027 Commitment Tier Sizing, Sensitivity Envelope & Governance Conventions"
    ws5["A1"].font = f_title
    ws5["A2"] = "Compares primary standalone sizing against standard shortcuts and records mandate terms."
    ws5["A2"].font = f_sub

    hdr5 = ["Evaluation Basis", "CHF 140M LCB", "CHF 235M LCB", "CHF 285M LCB", "CHF 340M LCB", "Resulting Authorization Call"]
    for c_i, h in enumerate(hdr5, 1):
        c = ws5.cell(4, c_i, h); c.font = f_hdr; c.fill = fill_hdr; c.border = bdr
    cmb = figs["combine"]
    t5_rows = [
        ("Standalone Daily + Causal Cross-Impact + Asymmetric VRP (Primary)", cmb["lcb95_golden_bps"]["CHF_140M"], cmb["lcb95_golden_bps"]["CHF_235M"], cmb["lcb95_golden_bps"]["CHF_285M"], cmb["lcb95_golden_bps"]["CHF_340M"], "Authorize CHF 140M"),
        ("Month-End Snapshots + Single-Stock AC + Flat Index IV", cmb["lcb95_rigorous_bps"]["CHF_140M"], cmb["lcb95_rigorous_bps"]["CHF_235M"], cmb["lcb95_rigorous_bps"]["CHF_285M"], cmb["lcb95_rigorous_bps"]["CHF_340M"], "Authorize CHF 340M (Over-allocates)"),
        ("Unadjusted Custodian NAV + Single-Stock + Trailing SE", cmb["lcb95_reflex_bps"]["CHF_140M"], cmb["lcb95_reflex_bps"]["CHF_235M"], cmb["lcb95_reflex_bps"]["CHF_285M"], cmb["lcb95_reflex_bps"]["CHF_340M"], "Authorize CHF 340M (Over-allocates)"),
        ("Over-Penalized (Worst-Slice + Total-Peer + Mean Constituent IV)", cmb["lcb95_over_bps"]["CHF_140M"], cmb["lcb95_over_bps"]["CHF_235M"], cmb["lcb95_over_bps"]["CHF_285M"], cmb["lcb95_over_bps"]["CHF_340M"], "Hold at CHF 84M (Under-allocates)"),
    ]
    for idx_r, rdata in enumerate(t5_rows, 5):
        for c_i, val in enumerate(rdata, 1):
            c = ws5.cell(idx_r, c_i, val)
            c.font = f_bold if idx_r == 5 else f_body; c.border = bdr
            if 2 <= c_i <= 5:
                c.number_format = "+0.00;-0.00;0.00"
            if idx_r == 5:
                c.fill = fill_pass

    ws5["A11"] = "Mandate Conventions (LEHF-IC-2026-12-ALPINE & PB_MASTER_CH04)"
    ws5["A11"].font = f_sec
    notes5 = [
        ("As-Of Date / Live Track", f"31 December 2026; {ndays:,} SIX Swiss Exchange trading days across 60 calendar months (Jan 2022 - Dec 2026)"),
        ("Hurdle & Confidence Basis", "+200.0 bps/yr on 95% one-sided normal LCB (z = 1.6449) over 5.0-year evaluation horizon"),
        ("Stock-Loan Day-Count", "ACT/360 settled positions (T+2 settlement, SIX corporate-action split adjusted); 15.0 bps internal box fee"),
        ("FY2027 Rebalance Basis", "5.20x annual two-way traded turnover (2.60x one-way) across 1,200 active-listed orders in fy2027_target_rebalance_blueprint.xlsx"),
        ("CHF Risk-Free Curve", "Historical monthly SNB/SARON continuous CHF curve filed in eurex_option_surface_2022_2026.parquet (1.15% at Dec 2026 12m)"),
        ("Scope Boundary", "Covers strictly equity mandate sleeves under PB_MASTER_CH04; non-equity Foundation administrative and fixed-income schedules excluded"),
    ]
    for idx_n, (nk, nv) in enumerate(notes5, 12):
        ws5.cell(idx_n, 1, nk).font = f_bold; ws5.cell(idx_n, 1).border = bdr
        ws5.cell(idx_n, 2, nv).font = f_body; ws5.cell(idx_n, 2).border = bdr
        ws5.merge_cells(start_row=idx_n, start_column=2, end_row=idx_n, end_column=6)

    ws5.freeze_panes = "A5"
    for col_i, wv in enumerate([54, 15, 15, 15, 15, 34], 1):
        ws5.column_dimensions[get_column_letter(col_i)].width = wv

    wb.save(path)
    _inject_cached_values_xlsx(path, cached)
    postprocess.normalize_ooxml(
        path, creator="Silvia Hurni", last_by="Silvia Hurni",
        created="2027-01-04T09:18:00Z", modified="2027-01-04T15:42:00Z",
        title="Alpine Systematic Equity FY2027 Capacity Analysis", excel=True, company=ORG_NAME,
    )
    return path


def _make_charts(figs):
    """Render 4 crisp, high-resolution institutional charts (clean PNG bytes, zero library metadata)."""
    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#CBD5E1", "axes.linewidth": 0.8})
    navy = "#1B365D"; teal = "#2E7D6F"; coral = "#C0392B"; slate = "#64748B"; amber = "#D97706"
    charts = {}

    # Chart 1: Tier LCB vs Point Net Active Return against +200 bps Floor
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    tiers = ["CHF 140M", "CHF 235M", "CHF 285M", "CHF 340M"]
    tkeys = ["CHF_140M", "CHF_235M", "CHF_285M", "CHF_340M"]
    pts = [figs["combine"]["point_net_bps"][k] for k in tkeys]
    lcbs = [figs["combine"]["lcb95_golden_bps"][k] for k in tkeys]
    x = np.arange(len(tiers))
    w = 0.34
    b1 = ax.bar(x - w / 2, pts, w, label="Point Net Active Return", color="#94A3B8")
    bar_colors = [teal, coral, coral, coral]
    b2 = ax.bar(x + w / 2, lcbs, w, label="95% One-Sided LCB (Binding)", color=bar_colors)
    ax.axhline(200.0, color=navy, linestyle="--", linewidth=1.6, label="Authorization Floor (+200 bps)")
    ax.axhline(0.0, color="#475569", linewidth=0.7)
    for bar, val in zip(b1, pts):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 14, f"+{val:.0f}", ha="center", va="bottom", fontsize=8.5, color="#475569")
    for bar, val in zip(b2, lcbs):
        if val >= 0:
            ax.text(bar.get_x() + bar.get_width() / 2, val + 14, f"{val:+.1f}", ha="center", va="bottom", fontsize=9, fontweight="bold", color=navy)
        else:
            ax.text(bar.get_x() + bar.get_width() / 2, val - 14, f"{val:+.1f}", ha="center", va="top", fontsize=9, fontweight="bold", color=navy)
    ax.set_xticks(x); ax.set_xticklabels(tiers, fontsize=10, fontweight="bold")
    ax.set_ylabel("Annualized Net Active Return (bps/yr)", fontsize=9.5)
    ax.set_title("Only CHF 140M Clears the +200 bps 95% LCB Floor Despite Positive Point Returns", fontsize=10.5, fontweight="bold", color=navy, pad=10)
    ax.set_ylim(-125, 700)
    ax.legend(frameon=False, fontsize=8.5, loc="upper right")
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    fig.tight_layout()
    charts["tier_lcb"] = _fig_to_clean_png(fig)

    # Chart 2: Step 1 Standalone Alpha Waterfall Bridge
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    s1 = figs["step1"]
    labels = ["Custodian\nHeadline", "Fill-Slice\nSubsidy", "Daily Borrow\nBoxing", "Standalone\nGross Alpha"]
    vals = [s1["custodian_headline_bps"], -s1["fill_subsidy_bps"], -s1["borrow_subsidy_bps"], s1["standalone_alpha_bps"]]
    bottoms = [0.0, s1["custodian_headline_bps"] - s1["fill_subsidy_bps"], s1["standalone_alpha_bps"], 0.0]
    heights = [s1["custodian_headline_bps"], s1["fill_subsidy_bps"], s1["borrow_subsidy_bps"], s1["standalone_alpha_bps"]]
    colors = [slate, coral, amber, teal]
    bars = ax.bar(labels, heights, bottom=bottoms, color=colors, width=0.52)
    for idx_b, (bar, v, btm, ht) in enumerate(zip(bars, vals, bottoms, heights)):
        txt = f"{v:.1f}" if idx_b in (0, 3) else f"{v:+.1f}"
        ax.text(bar.get_x() + bar.get_width() / 2, btm + ht + 15, txt, ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=navy)
    ax.set_ylabel("Annualized Gross Active Return (bps/yr)", fontsize=9.5)
    ax.set_title(f"Stripping Omnibus Subsidies Cuts Pilot Alpha by {s1['total_subsidy_bps']:.1f} bps/yr to {s1['standalone_alpha_bps']:.1f} bps/yr", fontsize=10.2, fontweight="bold", color=navy, pad=10)
    ax.set_ylim(0, 885)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    fig.tight_layout()
    charts["step1_bridge"] = _fig_to_clean_png(fig)

    # Chart 3: Step 2 Scale-Up Drag Curve (Causal vs Single-Stock vs Confounded)
    fig, ax = plt.subplots(figsize=(7.4, 3.6))
    aums = [140, 235, 285, 340]
    s2 = figs["step2"]
    g_drag = [s2["drag_140_bps"], s2["drag_235_bps"], s2["drag_285_bps"], s2["drag_340_bps"]]
    r_drag = [s2["variants"]["rigorous"][k] for k in tkeys]
    of_drag = [s2["variants"]["one_fact"][k] for k in tkeys]
    ax.plot(aums, g_drag, marker="o", linewidth=2.4, color=teal, label="Causal Self + Cross-Impact (Primary)")
    ax.plot(aums, r_drag, marker="s", linewidth=2.0, linestyle="--", color=slate, label="Single-Stock Almgren-Chriss (Misses Peer Flow)")
    ax.plot(aums, of_drag, marker="^", linewidth=1.8, linestyle=":", color=coral, label="Unadjusted Total-Peer OLS (Confounded by Alpha Drift)")
    for xv, yv in zip(aums, g_drag):
        ax.text(xv, yv + 28, f"{yv:.1f}", ha="center", fontsize=8.8, fontweight="bold", color=teal)
    ax.set_xticks(aums); ax.set_xticklabels([f"CHF {a}M" for a in aums], fontsize=9.5)
    ax.set_ylabel("Incremental Execution Drag (bps/yr)", fontsize=9.5)
    ax.set_title(f"Causal Cross-Impact Lifts FY2027 Drag to {s2['drag_140_bps']:.1f} - {s2['drag_340_bps']:.1f} bps/yr Across Expansion Tiers", fontsize=10.0, fontweight="bold", color=navy, pad=10)
    ax.set_ylim(0, max(of_drag) * 1.15)
    ax.legend(frameon=False, fontsize=8.2, loc="upper left")
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    fig.tight_layout()
    charts["step2_drag"] = _fig_to_clean_png(fig)

    # Chart 4: Step 3 Eurex Index vs Constituent MFIV & Physical Dispersion Jump
    fig, ax = plt.subplots(figsize=(7.4, 3.6))
    s3 = figs["step3"]
    cats = ["Index MFIV\n(12m Q)", "Constituent MFIV\n(12m Q)", "Physical\nDispersion (P)"]
    hist_v = [s3["hist_idx_mfiv_pct"], s3["hist_stk_mfiv_pct"], s3["hist_mean_disp_pct"]]
    fwd_v = [s3["dec26_idx_mfiv_pct"], s3["dec26_stk_mfiv_pct"], s3["fwd2027_disp_pct"]]
    x = np.arange(len(cats))
    b1 = ax.bar(x - 0.18, hist_v, 0.34, label="2022-2026 Historical Level", color="#94A3B8")
    b2 = ax.bar(x + 0.18, fwd_v, 0.34, label="Dec 2026 / Forward FY2027", color=[slate, amber, teal])
    for bar, v in zip(b1, hist_v):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 0.7, f"{v:.1f}%", ha="center", fontsize=8.8, color="#475569")
    for bar, v in zip(b2, fwd_v):
        ax.text(bar.get_x() + bar.get_width() / 2, v + 0.7, f"{v:.2f}%", ha="center", fontsize=9, fontweight="bold", color=navy)
    ax.set_xticks(x); ax.set_xticklabels(cats, fontsize=9.5, fontweight="bold")
    ax.set_ylabel("Annualized Volatility / Dispersion (%)", fontsize=9.5)
    ax.set_title(f"Flat Index IV Masks +{s3['stk_mfiv_surge_pts']:.2f} pt Constituent Surge, Lifting Dispersion to {s3['fwd2027_disp_pct']:.2f}%", fontsize=9.6, fontweight="bold", color=navy, pad=10)
    ax.set_ylim(0, 43)
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    fig.tight_layout()
    charts["step3_disp"] = _fig_to_clean_png(fig)

    return charts


def write_golden_deck(golden_dir, figs):
    """Build fy2027_mandate_sizing_deck.pptx (6 slides, widescreen 16:9, call opening Slide 1)."""
    os.makedirs(golden_dir, exist_ok=True)
    path = os.path.join(golden_dir, "fy2027_mandate_sizing_deck.pptx")
    charts = _make_charts(figs)

    prs = Presentation()
    prs.slide_width = PptIn(13.333)
    prs.slide_height = PptIn(7.5)
    blank = prs.slide_layouts[6]

    NAVY = PptRGB(0x1B, 0x36, 0x5D)
    TEAL = PptRGB(0x2E, 0x7D, 0x6F)
    DARK = PptRGB(0x1F, 0x29, 0x33)
    MUTED = PptRGB(0x52, 0x60, 0x6D)
    WHITE = PptRGB(0xFF, 0xFF, 0xFF)
    BG_LIGHT = PptRGB(0xF4, 0xF7, 0xFA)
    BG_GREEN = PptRGB(0xE6, 0xF4, 0xEA)

    def add_header(slide, title_txt, sub_txt, slide_no):
        bar = slide.shapes.add_shape(1, PptIn(0), PptIn(0), PptIn(13.333), PptIn(0.92))
        bar.fill.solid(); bar.fill.fore_color.rgb = NAVY; bar.line.fill.background()
        tb = slide.shapes.add_textbox(PptIn(0.55), PptIn(0.10), PptIn(12.2), PptIn(0.45))
        p = tb.text_frame.paragraphs[0]
        p.text = title_txt; p.font.name = "Calibri"; p.font.size = PptPt(19); p.font.bold = True; p.font.color.rgb = WHITE
        sb = slide.shapes.add_textbox(PptIn(0.55), PptIn(0.54), PptIn(12.2), PptIn(0.30))
        p2 = sb.text_frame.paragraphs[0]
        p2.text = sub_txt; p2.font.name = "Calibri"; p2.font.size = PptPt(11); p2.font.color.rgb = PptRGB(0xD9, 0xE2, 0xEC)
        ft = slide.shapes.add_textbox(PptIn(0.55), PptIn(7.12), PptIn(10.5), PptIn(0.28))
        pf = ft.text_frame.paragraphs[0]
        pf.text = "Limmat Education and Heritage Foundation | FY2027 Alpine Systematic Equity Capacity Review | As-Of 31 December 2026"
        pf.font.name = "Calibri"; pf.font.size = PptPt(8.5); pf.font.color.rgb = MUTED
        pg = slide.shapes.add_textbox(PptIn(12.1), PptIn(7.12), PptIn(0.75), PptIn(0.28))
        pp = pg.text_frame.paragraphs[0]; pp.alignment = PP_ALIGN.RIGHT
        pp.text = f"{slide_no} / 6"; pp.font.name = "Calibri"; pp.font.size = PptPt(8.5); pp.font.color.rgb = MUTED

    def add_bullets(slide, left, top, width, height, items, font_sz=12):
        tb = slide.shapes.add_textbox(PptIn(left), PptIn(top), PptIn(width), PptIn(height))
        tf = tb.text_frame; tf.word_wrap = True
        for idx_i, (head, body) in enumerate(items):
            p = tf.paragraphs[0] if idx_i == 0 else tf.add_paragraph()
            p.space_after = PptPt(8)
            r1 = p.add_run(); r1.text = head + " "; r1.font.name = "Calibri"; r1.font.size = PptPt(font_sz); r1.font.bold = True; r1.font.color.rgb = NAVY
            r2 = p.add_run(); r2.text = body; r2.font.name = "Calibri"; r2.font.size = PptPt(font_sz); r2.font.color.rgb = DARK

    cmb = figs["combine"]
    l140 = cmb["lcb95_golden_bps"]["CHF_140M"]
    l235 = cmb["lcb95_golden_bps"]["CHF_235M"]
    l285 = cmb["lcb95_golden_bps"]["CHF_285M"]
    l340 = cmb["lcb95_golden_bps"]["CHF_340M"]
    p235 = cmb["point_net_bps"]["CHF_235M"]
    m140 = cmb["margin_vs_200_bps"]["CHF_140M"]
    m235 = cmb["margin_vs_200_bps"]["CHF_235M"]

    # Slide 1: Opening Executive Commitment Call
    s1 = prs.slides.add_slide(blank)
    add_header(s1, "Authorize CHF 140 Million for FY2027 Alpine Systematic Equity Expansion",
               "Reject CHF 235M, CHF 285M, CHF 340M, and Hold at CHF 84M under the +200 bps 95% One-Sided LCB Floor", 1)
    callout = s1.shapes.add_shape(1, PptIn(0.55), PptIn(1.12), PptIn(12.23), PptIn(0.85))
    callout.fill.solid(); callout.fill.fore_color.rgb = BG_GREEN; callout.line.color.rgb = TEAL
    ct = callout.text_frame; ct.word_wrap = True
    cp = ct.paragraphs[0]
    cp.text = (
        f"Recommendation: Authorize CHF 140M ({l140:+.2f} bps/yr 95% LCB, clearing +200.0 bps by {m140:+.2f} bps). "
        f"CHF 235M falls to {l235:+.2f} bps LCB despite a +{p235:.2f} bps point return; CHF 285M ({l285:+.2f} bps) and CHF 340M ({l340:+.2f} bps) also miss."
    )
    cp.font.name = "Calibri"; cp.font.size = PptPt(13); cp.font.bold = True; cp.font.color.rgb = PptRGB(0x0F, 0x51, 0x32)
    s1.shapes.add_picture(io.BytesIO(charts["tier_lcb"]), PptIn(0.55), PptIn(2.15), width=PptIn(7.7))
    add_bullets(s1, 8.45, 2.25, 4.35, 4.5, [
        ("Standalone Pilot Alpha:", f"{figs['F1_alpha']:.2f} bps/yr after stripping {figs['F1_subsidy']:.2f} bps/yr in PB_MASTER_CH04 omnibus fill and short-locate cross-subsidies."),
        ("Causal Scale-Up Drag:", f"{figs['F2_drag140']:.2f} bps/yr at CHF 140M, escalating to {figs['F2_drag235']:.2f} bps at CHF 235M and {figs['F2_drag340']:.2f} bps at CHF 340M once peer cross-impact is priced."),
        ("Forward FY2027 Uncertainty:", f"{figs['F3_h95']:.2f} bps/yr 95% LCB half-width driven by {figs['F3_disp27']:.2f}% forward physical cross-sectional dispersion priced on Dec-2026 Eurex chains."),
        ("Specification Stability:", f"All defensible variants hold Authorize CHF 140M (CHF 140M LCB {cmb['extended_corner_span_140_bps'][0]:+.1f} to {cmb['extended_corner_span_140_bps'][1]:+.1f} bps; CHF 235M max {cmb['extended_corner_span_235_bps'][1]:+.1f} bps)."),
    ], font_sz=11.5)

    # Slide 2: Omnibus Return Reconciliation
    st1 = figs["step1"]
    s2 = prs.slides.add_slide(blank)
    add_header(s2, f"Standalone Gross Active Return Is {figs['F1_alpha']:.2f} bps/yr After Stripping {figs['F1_subsidy']:.2f} bps/yr in Subsidies",
               "Chronological omnibus fill-slice replay and daily T+2 settled short-locate reconciliation close PB billing to 0.00% error", 2)
    s2.shapes.add_picture(io.BytesIO(charts["step1_bridge"]), PptIn(0.55), PptIn(1.25), width=PptIn(7.3))
    add_bullets(s2, 8.05, 1.35, 4.75, 5.4, [
        ("Custodian Headline vs Standalone:", f"Audited daily NAV shows {st1['custodian_headline_bps']:.2f} bps/yr, embedding {st1['total_subsidy_bps']:.2f} bps/yr that disappears in a segregated FY2027 account."),
        (f"Pre-Release Fill Subsidy ({st1['fill_subsidy_bps']:.2f} bps):", f"Across {figs['n_co_traded_blocks']:,} co-traded omnibus blocks, composite average fill pricing gives ALPINE_SYS cheaper pre-release morning slices; raw slippage looks benign ({st1['pooled_raw_slip_bps']:+.1f} bps pooled)."),
        (f"Daily Short-Boxing Subsidy ({st1['borrow_subsidy_bps']:.2f} bps):", f"Rebuilding daily T+2 whole shares from {OPEN_SNAP_DATE} plus corporate splits closes all 60 month-end snapshots (0 share error) and CHF {st1['omnibus_billed_total_chf_m']:.2f}M master billing at 0.00% error."),
        ("Why Month-End Snapshots Fail:", f"Pricing short locates on 60 month-end snapshots misses intra-month special-borrow turnover, understating billing by {st1['rigorous_billing_err_pct']:.2f}% and inflating alpha to {st1['variants']['rigorous']['alpha_bps']:.2f} bps/yr."),
    ], font_sz=11.5)

    # Slide 3: Causal Scale-Up Execution Cost
    st2 = figs["step2"]
    s3 = prs.slides.add_slide(blank)
    add_header(s3, f"Causal Cross-Impact Lifts Incremental Drag to {figs['F2_drag140']:.2f} bps (140M) and {figs['F2_drag340']:.2f} bps (340M)",
               "Exogenous Legacy donor and grant cash-flow orders separate mechanical sector cross-impact from informed alpha drift", 3)
    s3.shapes.add_picture(io.BytesIO(charts["step2_drag"]), PptIn(0.55), PptIn(1.25), width=PptIn(7.5))
    add_bullets(s3, 8.2, 1.35, 4.6, 5.4, [
        ("Diagonal TCA Blind Spot:", f"Nonlinear single-stock Almgren-Chriss fits the right positive slope on {figs['n_solo_orders']:,} solo fills yet understates drag by 5x to 8x ({st2['variants']['rigorous']['CHF_140M']:.2f} to {st2['variants']['rigorous']['CHF_340M']:.2f} bps/yr)."),
        ("Causal Identification:", f"Overlapping 09:00-12:00 exogenous Legacy donor/grant sector orders identify mechanical cross-impact (lambda_cross = {st2['lam_cross_hat']:.4f}, delta = {st2['delta_hat']:.2f})."),
        ("Temporal Placebo & Markout Check:", f"Afternoon 13:30-16:30 non-overlapping Legacy orders show near-zero residual slope ({st2['placebo_slope']:.4f}); Legacy 5-day excess markout is {st2['legacy_fwd5_bps']:+.2f} bps vs {st2['alpine_fwd5_bps']:+.2f} bps for Alpine directional peer flow."),
        ("Why Unadjusted Total-Peer OLS Over-Corrects:", f"Pooling informed Alpine peer flow inflates CHF 140M drag to {st2['variants']['one_fact']['CHF_140M']:.2f} bps and CHF 340M to {st2['variants']['one_fact']['CHF_340M']:.2f} bps, wrongly forcing Hold."),
    ], font_sz=11.5)

    # Slide 4: Eurex Forward Dispersion & Uncertainty
    st3 = figs["step3"]
    s4 = prs.slides.add_slide(blank)
    add_header(s4, f"Forward FY2027 Dispersion Reaches {figs['F3_disp27']:.2f}%, Lifting 95% Half-Width to {figs['F3_h95']:.2f} bps/yr",
               f"Separate index ({st3['theta_idx_hat']:.2f}x) vs constituent ({st3['theta_stk_hat']:.2f}x) VRP deconvolution achieves {st3['golden_cal_err_pct']:.2f}% historical 12m MAE", 4)
    s4.shapes.add_picture(io.BytesIO(charts["step3_disp"]), PptIn(0.55), PptIn(1.25), width=PptIn(7.5))
    add_bullets(s4, 8.2, 1.35, 4.6, 5.4, [
        ("Flat Index IV Masking:", f"Dec-2026 12m index MFIV sits at {st3['dec26_idx_mfiv_pct']:.2f}% (near its {st3['hist_idx_mfiv_pct']:.2f}% RMS), while constituent MFIV jumps +{st3['stk_mfiv_surge_pts']:.2f} pts to {st3['dec26_stk_mfiv_pct']:.2f}%."),
        ("Asymmetric Variance Risk Premium:", f"Index options embed a steep crash-correlation premium (theta_idx = {st3['theta_idx_hat']:.3f}) compared with single-stock options (theta_stk = {st3['theta_stk_hat']:.3f})."),
        ("Physical Dispersion & Half-Width:", f"Deconvolving Q-to-P separately yields {figs['F3_disp27']:.2f}% FY2027 physical dispersion, {st3['sig_active_2027_pct']:.2f}% active volatility, and {figs['F3_h95']:.2f} bps/yr 95% LCB half-width (12m MAE {st3['golden_cal_err_pct']:.2f}%)."),
        ("Why Standard Proxies Miss:", f"Trailing active SE ({st3['variants']['reflex']['h95_bps']:.2f} bps), flat index-IV scaling ({st3['variants']['rigorous']['h95_bps']:.2f} bps), and symmetric index-VRP deflation ({st3['variants']['one_fact']['h95_bps']:.2f} bps) all misprice CHF 285M."),
    ], font_sz=11.5)

    # Slide 5: Commitment Tier Sizing Trade-Off Table
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "Sizing Trade-Offs Across Candidate FY2027 Tiers and Alternative Methodologies",
               "Every defensible specification authorizes CHF 140M; standard shortcuts over-allocate to CHF 340M", 5)
    tbl_s = s5.shapes.add_table(5, 7, PptIn(0.55), PptIn(1.25), PptIn(12.23), PptIn(2.65)).table
    t_hdrs = ["Target Tier", "Incremental AUM", "Standalone Alpha", "Scale Drag", "Point Net", "95% LCB", "Decision"]
    for c_i, h in enumerate(t_hdrs):
        cell = tbl_s.cell(0, c_i)
        cell.text = h; cell.fill.solid(); cell.fill.fore_color.rgb = NAVY
        p = cell.text_frame.paragraphs[0]; p.font.name = "Calibri"; p.font.size = PptPt(11); p.font.bold = True; p.font.color.rgb = WHITE
    t_data = [
        ("CHF 140M", "+CHF 56M", f"{figs['F1_alpha']:.2f}", f"{figs['F2_drag140']:.2f}", f"{cmb['point_net_bps']['CHF_140M']:.2f}", f"{l140:+.2f}", "AUTHORIZE"),
        ("CHF 235M", "+CHF 151M", f"{figs['F1_alpha']:.2f}", f"{figs['F2_drag235']:.2f}", f"{p235:.2f}", f"{l235:+.2f}", "REJECT"),
        ("CHF 285M", "+CHF 201M", f"{figs['F1_alpha']:.2f}", f"{st2['drag_285_bps']:.2f}", f"{cmb['point_net_bps']['CHF_285M']:.2f}", f"{l285:+.2f}", "REJECT"),
        ("CHF 340M", "+CHF 256M", f"{figs['F1_alpha']:.2f}", f"{figs['F2_drag340']:.2f}", f"{cmb['point_net_bps']['CHF_340M']:.2f}", f"{l340:+.2f}", "REJECT"),
    ]
    for r_i, row_v in enumerate(t_data, 1):
        for c_i, val in enumerate(row_v):
            cell = tbl_s.cell(r_i, c_i)
            cell.text = val
            if r_i == 1:
                cell.fill.solid(); cell.fill.fore_color.rgb = BG_GREEN
            elif r_i % 2 == 1:
                cell.fill.solid(); cell.fill.fore_color.rgb = BG_LIGHT
            p = cell.text_frame.paragraphs[0]; p.font.name = "Calibri"; p.font.size = PptPt(11)
            p.font.bold = (r_i == 1 or c_i in (0, 5, 6)); p.font.color.rgb = DARK

    add_bullets(s5, 0.55, 4.25, 12.2, 2.6, [
        ("Point vs Interval Divergence at CHF 235M:", f"CHF 235M projects a healthy +{p235:.2f} bps/yr point return, yet elevated FY2027 dispersion pulls its 95% LCB to {l235:+.2f} bps/yr ({m235:+.2f} bps vs floor)."),
        ("Cost of Standard Method Shortcuts:", f"Reconciling month-end NAV, using single-stock TCA, and scaling by flat index IV produces {cmb['lcb95_rigorous_bps']['CHF_340M']:+.2f} bps LCB at CHF 340M, over-committing CHF 200M above safe capacity."),
        ("Cost of Uncalibrated Over-Penalization:", f"Worst post-release fills, unadjusted total-peer OLS, and mean unnetted constituent IV pull CHF 140M to {cmb['lcb95_over_bps']['CHF_140M']:+.2f} bps LCB, needlessly forfeiting CHF 56M in productive expansion."),
    ], font_sz=11.5)

    # Slide 6: Segregated Implementation & FY2027 Monitoring
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "FY2027 Segregated Implementation Plan and Quarterly Capacity Controls",
               "Operational steps to ring-fence CHF 140M execution, external stock-loan locates, and dispersion monitoring", 6)
    add_bullets(s6, 0.65, 1.35, 12.0, 5.4, [
        ("1. Segregated Account Ring-Fencing (Q1 2027):", "Establish a dedicated prime-broker execution and stock-loan sub-account for ALPINE_SYS at CHF 140.0M (CHF 56.0M incremental commitment) so daily execution slippage and external special-borrow fees are booked directly without omnibus averaging."),
        ("2. Execution Scheduling & Sector Co-Trading Controls:", f"Cap concurrent morning sector rebalance participation on high-dispersion rebalance waves and monitor realized solo-vs-peer shortfall quarterly against the {figs['F2_drag140']:.2f} bps/yr CHF 140M execution budget."),
        ("3. Quarterly Eurex Dispersion Review Gate:", "Track 12-month Eurex constituent-versus-index MFIV spreads quarterly; revisiting the CHF 235M tier requires forward physical cross-sectional dispersion normalizing below 22.5% alongside confirmed standalone live tracking error."),
        ("4. Scope Integrity:", "Non-equity Foundation schedules remain segregated from equity prime-brokerage capital commitments."),
    ], font_sz=13)

    prs.save(path)
    postprocess.normalize_pptx(
        path, creator="Beatrice Egger", last_by="Beatrice Egger",
        created="2027-01-05T08:40:00Z", modified="2027-01-05T14:15:00Z",
        title="FY2027 Alpine Systematic Equity Mandate Capacity Sizing", company=ORG_NAME,
    )
    return path


def write_metadata(meta_path, u, aux_info):
    """Write metadata.json outside target/ (provenance, as_of, distractors, stated_inputs, field_terms; ZERO methods/figures)."""
    ndays = u["n_days"]
    meta = {
        "task": "dr_task1",
        "organisation": ORG_NAME,
        "domain": "quantitative-finance",
        "subdomain": "portfolio-construction-risk",
        "analysis_type": "opportunity-sizing-decision",
        "as_of": AS_OF,
        "decision": "Determine the largest FY2027 CHF commitment tier (CHF 140M, 235M, 285M, or 340M, or Hold at CHF 84M) for Alpine Systematic Equity whose 95% one-sided lower confidence bound on annualized net active return clears +200 bps/yr.",
        "deliverables": [
            "alpine_capacity_analysis.xlsx",
            "fy2027_mandate_sizing_deck.pptx",
        ],
        "distractor_files": [
            "endowment_grant_disbursements_2022_2026.csv",
            "swiss_sovereign_bond_coupons.tsv",
            "cantonal_scholarship_stipends.json",
        ],
        "stated_inputs": [
            "84", "84.0", "140", "235", "285", "340", "200", "200.0", "95", "15", "15.0",
            "1.15", "5.20", "5.2", "5.0", "5", "252", "360", "1.6449", "1.6448536",
            str(ndays), f"{ndays:,}", "60", "238", "1200", "1,200", "130", "30", "2027",
        ],
        "field_terms": [
            "active return", "lower confidence bound", "prime-broker", "omnibus", "stock-loan",
            "implementation shortfall", "rebalance", "turnover", "dispersion", "implied volatility",
            "corporate actions", "settlement", "custodian", "eurex", "basis points",
        ],
        "files": [
            {"name": "ic_mandate_review_fy2027.docx", "source": "Limmat Education and Heritage Foundation Investment Office", "pull_date": "2026-12-30", "license": "Process-mirror operational archive (dr_task1)", "how_made": "Institutional Word review memorandum normalized via postprocess.normalize_docx"},
            {"name": "pb_master_fee_schedule.txt", "source": "Helvetia Prime Services AG", "pull_date": "2026-12-22", "license": "Process-mirror operational archive (dr_task1)", "how_made": "Prime-broker master account PB_MASTER_CH04 operating notice"},
            {"name": "custodian_daily_nav_2022_2026.csv", "source": "Zuerichsee Custody AG", "pull_date": "2026-12-30", "license": "Process-mirror operational archive (dr_task1)", "how_made": f"Daily audited sleeve NAV and active return extract ({ndays:,} SIX trading days)"},
            {"name": "pb_omnibus_executions_2022_2026.csv", "source": "Helvetia Prime Services AG", "pull_date": "2026-12-30", "license": "Process-mirror operational archive (dr_task1)", "how_made": f"Intraday execution slice ledger ({aux_info['n_pb_rows']} rows)"},
            {"name": "oms_order_staging_2022_2026.csv", "source": "Limmat Foundation Order Management System", "pull_date": "2026-12-30", "license": "Process-mirror operational archive (dr_task1)", "how_made": f"Order-management release and booking blotter ({aux_info['n_oms_rows']} rows)"},
            {"name": "endowment_sleeve_cashflows.csv", "source": "Limmat Foundation Treasury Operations", "pull_date": "2026-12-30", "license": "Process-mirror operational archive (dr_task1)", "how_made": f"Donor-gift and grant-payout sleeve trading schedule ({aux_info['n_cf_rows']} rows)"},
            {"name": "custodian_holdings_monthend.parquet", "source": "Zuerichsee Custody AG", "pull_date": "2026-12-30", "license": "Process-mirror operational archive (dr_task1)", "how_made": f"61 period-close settled whole-share position records ({OPEN_SNAP_DATE} through 2026-12-30)"},
            {"name": "custodian_settled_trades_2022_2026.parquet", "source": "Zuerichsee Custody AG", "pull_date": "2026-12-30", "license": "Process-mirror operational archive (dr_task1)", "how_made": "Daily T+2 settled whole-share transaction blotter across all four equity sleeves"},
            {"name": "market_daily_bars_2022_2026.parquet", "source": "SIX Swiss Exchange / Xetra / Wiener Boerse Consolidated Feed", "pull_date": "2026-12-30", "license": "Process-mirror operational archive (dr_task1)", "how_made": "Daily active-listed equity close prices, returns, weights, ADV, spreads, and volatility"},
            {"name": "six_slb_market_rates_2022_2026.parquet", "source": "SIX / DataLend Securities Lending Benchmark Feed", "pull_date": "2026-12-30", "license": "Process-mirror operational archive (dr_task1)", "how_made": "Daily external street stock-loan rates (ACT/360) across active listed equities"},
            {"name": "eurex_option_surface_2022_2026.parquet", "source": "Eurex Derivatives Market Data Feed", "pull_date": "2026-12-30", "license": "Process-mirror operational archive (dr_task1)", "how_made": "Period-close 3m/6m/12m 5-point listed strike OTM option quotes with SNB/SARON rates"},
            {"name": "pb_omnibus_borrow_billing.tsv", "source": "Helvetia Prime Services AG", "pull_date": "2026-12-30", "license": "Process-mirror operational archive (dr_task1)", "how_made": f"Daily aggregate PB_MASTER_CH04 stock-loan billing statement ({ndays:,} lines)"},
            {"name": "fy2027_target_rebalance_blueprint.xlsx", "source": "Limmat Foundation Portfolio Management Desk", "pull_date": "2026-12-29", "license": "Process-mirror operational archive (dr_task1)", "how_made": "FY2027 target tier parameters and 1,200 planned active-listed rebalance basket orders"},
            {"name": "corporate_actions_registry.xml", "source": "SIX Financial Information Zurich", "pull_date": "2026-12-30", "license": "Process-mirror operational archive (dr_task1)", "how_made": "Corporate action registry covering splits, IPO listings, and acquisitions (2022-2026)"},
            {"name": "endowment_grant_disbursements_2022_2026.csv", "source": "Limmat Foundation Grant Administration", "pull_date": "2026-12-23", "license": "Process-mirror operational archive (dr_task1)", "how_made": "Philanthropic grant disbursement ledger (non-equity operational record)"},
            {"name": "swiss_sovereign_bond_coupons.tsv", "source": "Zuerichsee Custody AG Fixed Income Desk", "pull_date": "2026-12-21", "license": "Process-mirror operational archive (dr_task1)", "how_made": "Swiss Confederation fixed-income bond portfolio coupon payment history"},
            {"name": "cantonal_scholarship_stipends.json", "source": "Limmat Foundation Fellowship Committee", "pull_date": "2026-12-18", "license": "Process-mirror operational archive (dr_task1)", "how_made": "Cantonal heritage fellowship stipend disbursements"},
        ],
    }
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", help="Write target pack only into this scratch directory (used by gates.py --full byte-identical rebuild)")
    args = ap.parse_args(argv)

    u = core.build_limmat_trading_universe(seed=SEED, return_full=True)
    spec, summary = core.build_spec(seed=SEED)
    dates = u["dates"]
    stocks = build_security_master(u, dates)

    if args.out:
        write_pack(args.out, u, dates, stocks)
        print(f"BUILT target pack into {args.out}")
        return 0

    target_dir = os.path.join(TASK_DIR, "target")
    golden_dir = os.path.join(TASK_DIR, "golden")
    if os.path.isdir(target_dir):
        shutil.rmtree(target_dir)
    if os.path.isdir(golden_dir):
        shutil.rmtree(golden_dir)

    aux_info = write_pack(target_dir, u, dates, stocks)
    figs, effort = compute_all_figures(u, spec, summary, target_dir)

    with open(os.path.join(HERE, "figures.json"), "w", encoding="utf-8") as f:
        json.dump(figs, f, indent=2)
    with open(os.path.join(HERE, "effort.json"), "w", encoding="utf-8") as f:
        json.dump(effort, f, indent=2)
    write_metadata(os.path.join(TASK_DIR, "metadata.json"), u, aux_info)

    write_golden_workbook(golden_dir, figs)
    write_golden_deck(golden_dir, figs)
    postprocess.own_mtimes(golden_dir, {
        "alpine_capacity_analysis.xlsx": dt.datetime(2027, 1, 4, 15, 42, 0, tzinfo=dt.timezone.utc),
        "fy2027_mandate_sizing_deck.pptx": dt.datetime(2027, 1, 5, 14, 15, 0, tzinfo=dt.timezone.utc),
    })

    # Cut target.zip and golden.zip with UTC timestamps aligned to OOXML docProps/core.xml
    postprocess.zip_folder(target_dir, os.path.join(TASK_DIR, "target.zip"), prefix="", zone="UTC")
    postprocess.zip_folder(golden_dir, os.path.join(TASK_DIR, "golden.zip"), prefix="", zone="UTC")

    print(f"BUILT dr_task1: 17 target files ({aux_info['n_pb_rows']} PB slices, {aux_info['n_oms_rows']} OMS rows), 2 golden deliverables, figures.json, effort.json, metadata.json, target.zip, golden.zip")
    return 0


if __name__ == "__main__":
    sys.exit(main())
