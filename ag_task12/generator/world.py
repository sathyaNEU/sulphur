#!/usr/bin/env python3
"""World constants for ag_task12 architecture 9: Coralhaven Business Finance Corporation's bid for the six lots of
the Nordbrandt Bank Australia SME book. Names, dates, file names and the in-fiction save stamps of every file."""
import datetime as dt
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.abspath(os.path.join(HERE, ".."))
REPO_DIR = os.path.abspath(os.path.join(TASK_DIR, ".."))
WRITERS_DIR = os.path.join(REPO_DIR, ".claude", "skills", "reduce-house-fixes", "scripts", "writers")
for p in (HERE, WRITERS_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

import sim  # noqa: E402

SEED = sim.SEED
LOTS = sim.LOTS
LOT_NAMES = sim.LOT_NAMES

ORG = "Coralhaven Business Finance Corporation"
ORG_SHORT = "Coralhaven"
SELLER = "Nordbrandt Bank Australia Limited"
SELLER_SHORT = "Nordbrandt"
CUTOFF = dt.date(2027, 3, 31)
TERM_SHEET_DATE = dt.date(2027, 4, 16)
BOARD_DATE = dt.date(2027, 5, 11)

# people (guard.py names --geo Australia --seed 9)
STEVEN = "Steven Brooks"        # Coralhaven, Head of Portfolio Acquisitions
RACHEL = "Rachel Miller"        # Coralhaven, Credit Portfolio Analytics
ANGELA = "Angela Jensen"        # Nordbrandt, Portfolio Sale Data Room Manager
JADE = "Jade Hayes"             # Coralhaven, Treasury and Pricing
WILLIAM = "William Bradshaw"    # Coralhaven, Chief Credit Officer
PERSONAS = (STEVEN, RACHEL, ANGELA, JADE, WILLIAM)

TERM_SHEET = "Nordbrandt_SME_Portfolio_Sale_Term_Sheet.pdf"
PILOT_MEMO = "LedgerLink_Alert_Pilot_Readout_2025.docx"
EMAIL = "data_room_qa_thread_april2027.txt"
GOLDEN_XLSX = "Coralhaven_Nordbrandt_SME_Bid_FY2028.xlsx"

PANEL = "credit_review_panel_fy2014_fy2026.csv"
SETTLE = "trade_settlement_statistics_fy2014_fy2027.csv"
FORWARDS = "forward_contract_register_20270331.csv"
VALUATIONS = "collateral_valuation_history.csv"
REALISATIONS = "workout_realisations.csv"
CRE_INDEX = "cre_capital_value_index_quarterly.csv"
CRE_PROJ = "cre_index_projection_2027q2_2029q2.csv"
MACRO = "macro_financial_year_series.csv"
CONSENTS = "ledgerlink_consent_register.csv"
FEEDLOG = "ledgerlink_feed_delivery_log_monthly.csv"
PILOT = "collections_alert_pilot_2024_assignment.csv"
DEFAULTED = "defaulted_revolving_facilities.csv"
TAPE = "cutoff_loan_tape_20270331.csv"
DEPOSITS = "nordbrandt_sme_deposit_balances_monthly.csv"
COMPLAINTS = "business_banking_complaints_register_fy2026_fy2027.csv"

DISTRACTOR_FILES = [DEPOSITS, COMPLAINTS]


def _utc(y, mo, d, h, mi, s):
    return dt.datetime(y, mo, d, h, mi, s, tzinfo=dt.timezone.utc)


# distinct in-fiction save stamps (UTC, even seconds), every one after the cut-off and on or before the term sheet
TARGET_FILE_STAMPS = {
    MACRO: _utc(2027, 4, 1, 23, 14, 6),
    CRE_INDEX: _utc(2027, 4, 2, 0, 41, 18),
    CRE_PROJ: _utc(2027, 4, 2, 1, 7, 52),
    PANEL: _utc(2027, 4, 4, 22, 36, 40),
    SETTLE: _utc(2027, 4, 5, 3, 12, 24),
    FORWARDS: _utc(2027, 4, 5, 5, 48, 10),
    VALUATIONS: _utc(2027, 4, 6, 23, 27, 34),
    REALISATIONS: _utc(2027, 4, 7, 2, 55, 2),
    CONSENTS: _utc(2027, 4, 7, 22, 18, 46),
    FEEDLOG: _utc(2027, 4, 8, 0, 9, 30),
    PILOT: _utc(2027, 4, 8, 1, 46, 14),
    DEFAULTED: _utc(2027, 4, 8, 4, 33, 58),
    TAPE: _utc(2027, 4, 9, 6, 2, 20),
    DEPOSITS: _utc(2027, 4, 9, 23, 51, 8),
    COMPLAINTS: _utc(2027, 4, 12, 0, 24, 36),
    PILOT_MEMO: _utc(2025, 4, 14, 5, 38, 12),
    EMAIL: _utc(2027, 4, 15, 7, 16, 44),
    TERM_SHEET: _utc(2027, 4, 16, 4, 30, 0),
}

CONTAINER_STAMPS = {
    PILOT_MEMO: ("2025-04-09T23:12:00Z", "2025-04-14T05:38:00Z", ANGELA, ANGELA),
    TERM_SHEET: (_utc(2027, 4, 14, 1, 20, 0), _utc(2027, 4, 16, 4, 30, 0), STEVEN),
    GOLDEN_XLSX: ("2027-04-26T00:18:00Z", "2027-05-03T06:42:00Z", RACHEL, RACHEL),
}

EXPECTED_TARGET_FILES = sorted(TARGET_FILE_STAMPS.keys())
