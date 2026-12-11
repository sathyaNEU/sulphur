"""Larkspur Prairie Credit Union's systems around core.py's world: loan numbers, branches and regions, the consumer
lending system's December snapshots, the commercial and agricultural collateral tape, the published property series
and risk management's annual default record.

core.py fixes the world (who is heading for default, what each property is worth, how many loans default each year);
this module adds only what the credit union's systems record about it, on texture streams of its own, never the main
stream.
"""
import functools
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import core as C  # noqa: E402

ORG = "Larkspur Prairie Credit Union"
SHORT = "Larkspur Prairie"
AS_OF = "2027-01-15"
PEOPLE = {"cro": "Regina Delacruz", "cfo": "Kevin Clark", "chair": "Monica Johnson", "analytics": "Richard Porter",
          "secretary": "Margaret Bennett", "lending": "Matthew Raymond", "ceo": "Lisa Johnston",
          "director": "Charles Sparks", "director2": "Jacqueline Levy"}
FILES = {
    "panel": "trigger_panel_2016_2026.csv",
    "tape": "collateral_tape_2026-12-31.csv",
    "regional": "regional_appraisal_indices_2006_2026.csv",
    "national": "national_property_indices_2006_2026.csv",
    "record": "default_record_1990_2026.csv",
    "params": "book_parameters_2027.xlsx",
    "budget": "budget_2027_net_margins.xlsx",
    "framework": "growth_framework_2027.pdf",
    "minute": "board_minutes_extract_2026-12-09.pdf",
    "deposits": "deposit_rate_sheet_2026.csv",
    "staff": "branch_staffing_2026.xlsx",
}
DISTRACTORS = [FILES["deposits"], FILES["staff"]]
BOOK_NAME = {"RES": "Residential mortgages", "PER": "Personal loans", "CRE": "Commercial real estate",
             "AGR": "Agriculture", "VEH": "Vehicle and equipment"}
OLD_VEH = "Auto"                 # the vehicle book's name before the 2022 product review
RENAME_YEAR = 2022
ORDER = ("RES", "PER", "CRE", "AGR", "VEH")
TEX = C.SEED + 9001              # the texture streams' root; the main stream stays core.py's alone
BALANCE_DATE = "2026-12-31"
SALE = dict(C.SALE)
WORKOUT = C.WORKOUT
LGD_FILED = dict(C.LGD_FILED)
PD_FILED = dict(C.PD_FILED)
REGIONS = ["Regina", "Saskatoon", "Moose Jaw", "Swift Current", "Yorkton", "Prince Albert", "North Battleford",
           "Estevan", "Weyburn", "Humboldt", "Melfort", "Kindersley"]
REGION_W = np.array([0.24, 0.22, 0.07, 0.07, 0.07, 0.07, 0.05, 0.05, 0.05, 0.04, 0.04, 0.03])
BRANCHES = [("101", "Regina Victoria Avenue", "Regina"), ("102", "Regina Albert North", "Regina"),
            ("103", "Regina Harbour Landing", "Regina"), ("201", "Saskatoon 8th Street", "Saskatoon"),
            ("202", "Saskatoon Stonebridge", "Saskatoon"), ("203", "Saskatoon Lawson Heights", "Saskatoon"),
            ("301", "Moose Jaw Main Street", "Moose Jaw"), ("302", "Swift Current Central", "Swift Current"),
            ("401", "Yorkton Broadway", "Yorkton"), ("402", "Melfort", "Melfort"), ("403", "Humboldt", "Humboldt"),
            ("501", "Prince Albert Marquis", "Prince Albert"), ("502", "North Battleford", "North Battleford"),
            ("601", "Estevan Kensington", "Estevan"), ("602", "Weyburn", "Weyburn"),
            ("701", "Kindersley", "Kindersley"), ("900", "Member Contact Centre", "Regina")]


@functools.lru_cache(maxsize=1)
def world():
    """core.py's world on core.py's own seeds: the trigger counts, the property values, the collateral and the record."""
    R = C.world_record(np.random.default_rng(C.SEED + 4))
    TW = C.world_triggers(np.random.default_rng(C.SEED + 1), R)
    V = C.world_values(np.random.default_rng(C.SEED + 2))
    L = C.world_collateral(np.random.default_rng(C.SEED + 3), V)
    return TW, V, L, R


@functools.lru_cache(maxsize=1)
def golden_inputs():
    """The golden's per-book inputs on core.py's world (2027 default rate, severity, unexpected default rate) and the
    margins core.py places from them: the figures the budget files, never read by the golden on the cut pack."""
    TW, V, L, R = world()
    a_cre = C.s2_a_pair(V, ("office", "retail", "industrial"))
    a_farm = C.s2_a_pair(V, ("farm",))
    sev = C.s2_routes(V, L, a_cre, a_farm, "desmooth")
    out = {}
    for b in C.BOOKS:
        pd27 = C.s1_golden(TW[b]) if b in C.PANEL else C.PD_FILED[b]
        lgd = sev[b] if b in ("CRE", "AGR") else C.LGD_FILED[b]
        n, d = R[b]["n"], R[b]["d"]
        u = C.u_of(C.lr_pd(R, b), C.mixed_rho(n, d))
        out[b] = (pd27, lgd, u)
    margin = C.place_margins({b: out[b][0] for b in C.BOOKS}, {b: out[b][1] for b in C.BOOKS},
                             {b: out[b][2] for b in C.BOOKS}, C.TARGET)
    return out, margin


def quarter_label(t):
    return "%dQ%d" % (C.Q0 + t // 4, t % 4 + 1)


def quarter_end(t):
    y, q = C.Q0 + t // 4, t % 4 + 1
    return "%d-%02d-%02d" % (y, 3 * q, {1: 31, 2: 30, 3: 30, 4: 31}[q])


def annuity_balance(amount, rate, term, age):
    i = rate / 12.0
    if age >= term:
        return 0.0
    f = (1 + i) ** term
    return amount * (f - (1 + i) ** age) / (f - 1)
