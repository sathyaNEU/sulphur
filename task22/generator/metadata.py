#!/usr/bin/env python3
"""Emit task22/metadata.json outside target/ with clean provenance, distractors, stated_inputs, and field_terms."""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402


def build_metadata():
    sim_src = (
        "Simulated Scottish high-voltage transmission reliability, SCADA telemetry, meteorology, "
        "Bulk Supply Point trial, and DNO embedded generation operational records for Caledonian Grid Transmission Ltd."
    )
    lic = "proprietary, internal Scottish transmission operations and adequacy simulation"

    covers = {
        WD.FILES["brief"]: "Winter 2027/28 synchronous-condenser adequacy brief defining core winter operating periods, GBP 17,000/MWh VoLL valuation, GBP 12.00M option fee, system boundaries, and archive status rules",
        WD.FILES["corridor_reg"]: "Active Scottish 132 kV, 275 kV, and 400 kV transmission corridor asset register with route length, thermal rating, regional band, and commissioning date",
        WD.FILES["scada"]: "FY2023/24 through FY2026/27 weekly winter sending-bus SCADA load and generation readings across Scottish HV transmission corridors",
        WD.FILES["corridor_out"]: "FY2023/24 through FY2026/27 four-week historical winter HV corridor thermal-overload unserved energy and transfer shift archive",
        WD.FILES["corridor_plan"]: "Filed Winter 2027/28 four-week signed corridor transfer shift schedule across Scottish HV circuits",
        WD.FILES["noncorr_out"]: "FY2023/24 through FY2026/27 weekly regional non-corridor N-1 forced-outage unserved energy archive keyed by operating year and operating week",
        WD.FILES["op_cal"]: "FY2023/24 through FY2027/28 Scottish utility operating calendar mapping all 261 operating weeks (including 53-week FY2026/27) to Monday-Sunday dates",
        WD.FILES["met_daily"]: "30-year daily calendar-dated Scottish Met Office frost degree-days and peak wind gusts across four regional weather zones (April 1997 to April 2027)",
        WD.FILES["bsp_reg"]: "Scottish Bulk Supply Point register with rated load, bus impedance weakness index, and baseline winter fault rate",
        WD.FILES["bsp_pilot"]: "2024 to 2025 planned soft-transfer Bulk Supply Point switching trial records comparing ALS_FR and MANUAL restoration arms",
        WD.FILES["bsp_live"]: "FY2023/24 through FY2026/27 unplanned live winter Bulk Supply Point fault log with switching mode, wind share, CHP load factor, voltage sag, and BSP unserved energy",
        WD.FILES["cogen_reg"]: "DNO-connected embedded 11 kV industrial CHP and biomass unit register keyed to parent Bulk Supply Point, protection relay class, and rated MW",
        WD.FILES["cogen_log"]: "FY2023/24 through FY2026/27 unplanned live winter fault event log for DNO-connected embedded CHP and biomass units recording trips and restoration outage MWh",
        WD.FILES["bsp_plan"]: "Filed Winter 2027/28 Bulk Supply Point operating outlook specifying expected winter faults, load factor, wind share, and CHP load factor per period",
        WD.FILES["oil_inv"]: "Substation dielectric ester oil drum stock ledger, laboratory moisture tests, and supplier replenishment invoices across Scottish maintenance depots",
        WD.FILES["heli_log"]: "FY2025/26 through FY2026/27 routine aerial LiDAR and infrared helicopter overhead line inspection flight log",
    }

    files_meta = {}
    for fname in sorted(WD.FILES.values()):
        _, m_dt = WD.TARGET_STAMPS[fname]
        files_meta[fname] = {
            "covers": covers[fname],
            "pulled": m_dt.strftime("%Y-%m-%d"),
            "source": sim_src,
            "license": lic,
        }

    meta = {
        "as_of": WD.AS_OF,
        "decision": (
            "Deciding whether Caledonian Grid Transmission Ltd should exercise its GBP 12.00 million "
            "synchronous-condenser call-off option in each core Winter 2027/28 four-week operating period "
            "(1 November 2027 to 19 March 2028) at GBP 17,000 per MWh VoLL, or leave all periods uncontracted"
        ),
        "deliverables": [
            WD.GOLDEN_FILES["csv"],
            WD.GOLDEN_FILES["xlsx"],
        ],
        "distractor_files": list(WD.DISTRACTORS),
        "stated_inputs": [
            "12.00", "12", "17,000", "17000", "0.017", "10", "1", "19", "28", "29", "30",
            "140", "4", "5", "52", "53", "209", "261", "31", "34", "35", "38", "39", "42",
            "43", "46", "47", "50", "132", "275", "400", "11", "0.05", "0.00", "1997",
            "2023", "2024", "2025", "2026", "2027", "2028",
        ],
        "field_terms": [
            "Caledonian", "Ofgem", "VoLL", "GBP", "MWh", "SCADA", "RIIO", "BSP", "DNO",
            "CHP", "ALS", "G59", "G99", "generator", "cogenerator", "LiDAR",
        ],
        "files": files_meta,
    }

    out_path = os.path.join(WD.TASK_DIR, "metadata.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)
    print(f"Wrote {out_path} ({len(files_meta)} pack files documented)")
    return out_path


if __name__ == "__main__":
    build_metadata()
