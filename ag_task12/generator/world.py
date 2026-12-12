#!/usr/bin/env python3
"""ag_task12/generator/world.py: World constants, Canadian banking calendar, personas,
file registry, non-sequential ID generators, and distinct per-file UTC timestamps
for Laurentian Commercial Factoring Inc. (Architecture v7).
"""
import datetime as dt
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
REPO_DIR = os.path.dirname(TASK_DIR)
TARGET_DIR = os.path.join(TASK_DIR, "target")
GOLDEN_DIR = os.path.join(TASK_DIR, "golden")
WRITERS_DIR = os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")

ORG_NAME = "Laurentian Commercial Factoring Inc."
ORG_SHORT = "Laurentian"
ORG_DOMAIN = "laurentianfactoring.ca"
ORG_CITIES = ("Montreal", "Toronto")
CURRENCY = "CAD"

ARCHIVE_START = "2021-05-01"
ARCHIVE_CLOSE = "2027-04-30"
AS_OF = "2027-05-14"
FISCAL_YEAR = "FY2027/28"
FISCAL_WINDOW = "1 July 2027 to 30 June 2028"

SECTORS = ("CORE_DISC", "XBDR_EXPT", "INDL_CONF")
SECTOR_LABELS = {
    "CORE_DISC": "Core Invoice Discounting",
    "XBDR_EXPT": "Cross-Border Export Factoring",
    "INDL_CONF": "Industrial Supply-Chain Confirming",
    "PASS": "Pass",
}
SECTOR_PREFIX = {
    "CORE_DISC": "CD",
    "XBDR_EXPT": "XE",
    "INDL_CONF": "IC",
}

# Approved personas from guard.py names (never in prompt.txt)
PERSONAS = {
    "ceo": ("Matthew Tucker", "Chief Executive Officer", "mtucker@laurentianfactoring.ca"),
    "vp_sourcing": ("Justin French", "VP of Portfolio Sourcing and Acquisitions", "jfrench@laurentianfactoring.ca"),
    "vp_risk": ("Laura Pineda", "VP Corporate Credit and Risk Governance", "lpineda@laurentianfactoring.ca"),
    "treasury_dir": ("Megan Hamilton", "Director of Treasury and Capital Funding", "mhamilton@laurentianfactoring.ca"),
    "credit_ops": ("John Zavala", "Senior Manager, Credit Operations and Data Systems", "jzavala@laurentianfactoring.ca"),
}

# Exact 14-file target pack (0/6 house-template tells: no 2027 in filenames, no crosswalk, no DRAFT_2026)
FILES = {
    "term_sheet_pdf": "Laurentian_FY28_Buyout_Term_Sheet.pdf",
    "facility_daily_csv": "facility_daily_balances.csv",
    "import_lc_csv": "import_lc_schedules.csv",
    "fy28_lc_plan_csv": "fy28_facility_lc_plan.csv",
    "syndicated_quotes_csv": "syndicated_facility_quotes.csv",
    "syndicate_register_csv": "syndicate_facilities_register.csv",
    "buyout_legacy_spreads_csv": "buyout_legacy_spread_quotes.csv",
    "fy28_funding_sched_csv": "fy28_buyout_funding_schedules.csv",
    "obligor_loss_csv": "obligor_loss_records.csv",
    "fy28_treaty_csv": "fy28_tranche_treaty_terms.csv",
    "ic_thread_txt": "ic_sourcing_thread_may2027.txt",
    "pro_forma_xlsx": "buyout_pro_forma_summary_fy28.xlsx",
    "dist_corra_csv": "boc_corra_cad_yield_curve_2021_2027.csv",
    "dist_staffing_csv": "montreal_toronto_backoffice_staffing_2024_2027.csv",
}

DISTRACTOR_KEYS = ("dist_corra_csv", "dist_staffing_csv")

GOLDEN_FILES = {
    "xlsx": "laurentian_buyout_valuation_fy28.xlsx",
}


def utc(y, mo, d, h, mi, s=0):
    return dt.datetime(y, mo, d, h, mi, s, tzinfo=dt.timezone.utc)


def iso_z(t):
    return t.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# Distinct per-file created/modified stamps (all <= AS_OF 2027-05-14; no two share any timestamp)
TARGET_STAMPS = {
    FILES["dist_corra_csv"]:            (utc(2027, 5, 3, 13, 14, 22), utc(2027, 5, 3, 13, 14, 22)),
    FILES["dist_staffing_csv"]:         (utc(2027, 5, 4, 15, 42, 10), utc(2027, 5, 4, 15, 42, 10)),
    FILES["facility_daily_csv"]:        (utc(2027, 5, 5, 11, 8, 44),  utc(2027, 5, 5, 11, 8, 44)),
    FILES["import_lc_csv"]:             (utc(2027, 5, 5, 16, 27, 18), utc(2027, 5, 5, 16, 27, 18)),
    FILES["syndicate_register_csv"]:    (utc(2027, 5, 6, 11, 34, 26), utc(2027, 5, 6, 11, 34, 26)),
    FILES["syndicated_quotes_csv"]:     (utc(2027, 5, 6, 16, 48, 14), utc(2027, 5, 6, 16, 48, 14)),
    FILES["obligor_loss_csv"]:          (utc(2027, 5, 7, 15, 33, 52), utc(2027, 5, 7, 15, 33, 52)),
    FILES["buyout_legacy_spreads_csv"]: (utc(2027, 5, 9, 14, 22, 8),  utc(2027, 5, 9, 14, 22, 8)),
    FILES["fy28_lc_plan_csv"]:          (utc(2027, 5, 10, 14, 6, 12), utc(2027, 5, 10, 14, 6, 12)),
    FILES["fy28_funding_sched_csv"]:    (utc(2027, 5, 10, 17, 22, 48),utc(2027, 5, 10, 17, 22, 48)),
    FILES["fy28_treaty_csv"]:           (utc(2027, 5, 11, 13, 45, 30),utc(2027, 5, 11, 13, 45, 30)),
    FILES["pro_forma_xlsx"]:            (utc(2027, 5, 8, 16, 12, 0),  utc(2027, 5, 12, 18, 24, 0)),
    FILES["ic_thread_txt"]:             (utc(2027, 5, 13, 19, 4, 16), utc(2027, 5, 13, 19, 4, 16)),
    FILES["term_sheet_pdf"]:            (utc(2027, 5, 14, 14, 30, 0), utc(2027, 5, 14, 15, 10, 0)),
}

# Golden timestamps strictly after AS_OF 2027-05-14
GOLDEN_STAMPS = {
    GOLDEN_FILES["xlsx"]: (utc(2027, 5, 18, 13, 40, 0), utc(2027, 5, 20, 17, 15, 0)),
}

# Realistic Canadian facility identifiers (no hyphenated XXXX-YYYY regional codes)
FACILITY_IDS = {
    "CORE_DISC": ["FAC_CD_01", "FAC_CD_02", "FAC_CD_03", "FAC_CD_04", "FAC_CD_05", "FAC_CD_06"],
    "XBDR_EXPT": ["FAC_XE_01", "FAC_XE_02", "FAC_XE_03", "FAC_XE_04", "FAC_XE_05", "FAC_XE_06"],
    "INDL_CONF": ["FAC_IC_01", "FAC_IC_02", "FAC_IC_03", "FAC_IC_04", "FAC_IC_05", "FAC_IC_06"],
}

COLLATERAL_CLASSES = (
    "Wholesale Trade Receivables",
    "Cross-Border Export AR",
    "Industrial Supply-Chain AR",
    "Equipment & Rail Receivables",
    "Agri-Food & Distribution AR",
)


def _canadian_holidays(year):
    """Statutory Canadian banking holidays (federal + Ontario/Quebec clearing calendar)."""
    hols = set()

    def obs(d):
        if d.weekday() == 5:
            return d + dt.timedelta(days=2)
        if d.weekday() == 6:
            return d + dt.timedelta(days=1)
        return d

    hols.add(obs(dt.date(year, 1, 1)))
    feb1 = dt.date(year, 2, 1)
    first_mon_feb = feb1 + dt.timedelta(days=(7 - feb1.weekday()) % 7)
    hols.add(first_mon_feb + dt.timedelta(days=14))
    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    easter = dt.date(year, month, day)
    hols.add(easter - dt.timedelta(days=2))
    may24 = dt.date(year, 5, 24)
    hols.add(may24 - dt.timedelta(days=may24.weekday()))
    hols.add(obs(dt.date(year, 7, 1)))
    aug1 = dt.date(year, 8, 1)
    hols.add(aug1 + dt.timedelta(days=(7 - aug1.weekday()) % 7))
    sep1 = dt.date(year, 9, 1)
    hols.add(sep1 + dt.timedelta(days=(7 - sep1.weekday()) % 7))
    oct1 = dt.date(year, 10, 1)
    first_mon_oct = oct1 + dt.timedelta(days=(7 - oct1.weekday()) % 7)
    hols.add(first_mon_oct + dt.timedelta(days=7))
    dec25 = dt.date(year, 12, 25)
    dec26 = dt.date(year, 12, 26)
    if dec25.weekday() == 5:
        hols.add(dt.date(year, 12, 27))
        hols.add(dt.date(year, 12, 28))
    elif dec25.weekday() == 6:
        hols.add(dt.date(year, 12, 26))
        hols.add(dt.date(year, 12, 27))
    else:
        hols.add(dec25)
        hols.add(obs(dec26))
    return hols


def get_business_days(n_days=1500, end_date=dt.date(2027, 4, 30)):
    """Return exact n_days Canadian banking business days ending on end_date (2027-04-30)."""
    hols = set()
    for yr in range(2020, 2029):
        hols |= _canadian_holidays(yr)
    days = []
    cur = end_date
    while len(days) < n_days:
        if cur.weekday() < 5 and cur not in hols:
            days.append(cur)
        cur -= dt.timedelta(days=1)
    days.reverse()
    return days


def shift_business_days(ref_date, offset, hols=None):
    """Shift a calendar date by offset Canadian banking business days (positive or negative)."""
    if hols is None:
        hols = set()
        for yr in range(2020, 2029):
            hols |= _canadian_holidays(yr)
    cur = ref_date
    step = 1 if offset >= 0 else -1
    rem = abs(int(offset))
    while rem > 0:
        cur += dt.timedelta(days=step)
        if cur.weekday() < 5 and cur not in hols:
            rem -= 1
    return cur


def get_archive_months():
    """Return exact 72 historical archive months from 2021-05 through 2027-04."""
    months = []
    y, m = 2021, 5
    for _ in range(72):
        months.append(f"{y:04d}-{m:02d}")
        m += 1
        if m > 12:
            m = 1
            y += 1
    assert months[0] == "2021-05" and months[-1] == "2027-04" and len(months) == 72
    return months


def get_fy28_months():
    """Return exact 12 FY2027/28 fiscal months from 2027-07 through 2028-06."""
    months = []
    y, m = 2027, 7
    for _ in range(12):
        months.append(f"{y:04d}-{m:02d}")
        m += 1
        if m > 12:
            m = 1
            y += 1
    assert months[0] == "2027-07" and months[-1] == "2028-06" and len(months) == 12
    return months


def get_archive_quarters():
    """Return exact 25 historical quarters from 2021Q1 through 2027Q1 (Step 3 loss books)."""
    qs = []
    for y in range(2021, 2027):
        for q in (1, 2, 3, 4):
            qs.append(f"{y}Q{q}")
    qs.append("2027Q1")
    assert len(qs) == 25 and qs[0] == "2021Q1" and qs[-1] == "2027Q1"
    return qs


def get_s2_quarters():
    """Return exact 24 closed historical quarters from 2021Q2 through 2027Q1 (Step 2 syndicate archive)."""
    qs = []
    for y in range(2021, 2028):
        for q in (1, 2, 3, 4):
            lbl = f"{y}Q{q}"
            if lbl >= "2021Q2" and lbl <= "2027Q1":
                qs.append(lbl)
    assert len(qs) == 24 and qs[0] == "2021Q2" and qs[-1] == "2027Q1"
    return qs


def quarter_business_days(q_label, min_date=dt.date(2021, 5, 1), max_date=dt.date(2027, 4, 30)):
    """Return Canadian banking business days inside quarter YYYYQn clipped to [min_date, max_date]."""
    yr = int(q_label[:4])
    qn = int(q_label[-1])
    start_m = 3 * (qn - 1) + 1
    d = dt.date(yr, start_m, 1)
    end_m = start_m + 2
    if end_m == 12:
        end_d = dt.date(yr, 12, 31)
    else:
        end_d = dt.date(yr, end_m + 1, 1) - dt.timedelta(days=1)
    hols = _canadian_holidays(yr)
    bdays = []
    cur = max(d, min_date)
    hi = min(end_d, max_date)
    while cur <= hi:
        if cur.weekday() < 5 and cur not in hols:
            bdays.append(cur)
        cur += dt.timedelta(days=1)
    return bdays


def shift_quarter_label(q_label, delta_q):
    """Shift a YYYYQn quarter label by integer delta_q quarters."""
    yr = int(q_label[:4])
    qn = int(q_label[-1]) - 1
    tot = yr * 4 + qn + int(delta_q)
    return f"{tot // 4}Q{(tot % 4) + 1}"


def nonseq_ids(prefix, n, rng, start=100400, step_lo=3, step_hi=19):
    """Generate n strictly increasing non-constant-step identifiers (avoids H37 fixed-step ID tell)."""
    steps = rng.integers(step_lo, step_hi + 1, size=n)
    vals = start + np.cumsum(steps)
    return [f"{prefix}{int(v)}" for v in vals]


def format_date_messy(d, rng, iso_prob=0.82):
    """Format a date with realistic Canadian ERP export date-format drift (Layer-1 texture)."""
    u = float(rng.random())
    if u < iso_prob:
        return d.strftime("%Y-%m-%d")
    if u < iso_prob + 0.10:
        return d.strftime("%d/%m/%Y")
    return d.strftime("%d-%b-%Y")


def format_num_messy(val, decimals, rng, cad_prob=0.06, pad_prob=0.04):
    """Format a numeric field with occasional CAD suffix or trailing whitespace (Layer-1 texture)."""
    s = f"{val:.{decimals}f}"
    u = float(rng.random())
    if u < cad_prob:
        return f"CAD {s}"
    if u < cad_prob + pad_prob:
        return f" {s} "
    return s


def format_bps_messy(val, decimals, rng, bps_prob=0.06, pad_prob=0.04):
    """Format a basis-point spread field with occasional bps suffix or whitespace (Layer-1 texture)."""
    s = f"{val:.{decimals}f}"
    u = float(rng.random())
    if u < bps_prob:
        return f"{s} bps"
    if u < bps_prob + pad_prob:
        return f" {s} "
    return s
