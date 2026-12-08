"""An independent recompute from the shipped files alone, with pandas and none of the generator's code: the assembly
counts, the authority's own reading of the record (each unmonitored outage from its logged report or round find to
its repair, each monitored lantern on its logged faults and disconnects) by district, the plain outage rates by
structure, the monthly return's year against that reading, and the golden workbook's figures against figures.json.

    python3 task33/generator/verify.py
"""
import json
import os
import sqlite3
import sys

import numpy as np
import pandas as pd
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
TGT = os.path.join(TASK, "target")
GOLD = os.path.join(TASK, "golden")
FIG = json.load(open(os.path.join(HERE, "figures.json")))
REC0, FWD0, Y0 = pd.Timestamp("2019-10-01"), pd.Timestamp("2027-10-01"), pd.Timestamp("2026-10-01")
FAILS = []


def ok(name, cond, detail=""):
    print("%s  %-62s %s" % ("PASS" if cond else "FAIL", name, detail))
    if not cond:
        FAILS.append(name)


def close(a, b, tol):
    return all(abs(a[k] - b[k]) <= tol for k in b)


def main():
    reg = pd.read_csv(os.path.join(TGT, "aids_register.csv"))
    fr = pd.read_csv(os.path.join(TGT, "fault_reports.csv"), dtype={"aid": str})
    rr = pd.read_csv(os.path.join(TGT, "inspection_rounds.csv"))
    ais = pd.read_csv(os.path.join(TGT, "ais_passages_nightly.csv"))
    alm = pd.read_csv(os.path.join(TGT, "harbour_almanac_2019-2029.csv"), parse_dates=["date"])
    lf = pd.read_csv(os.path.join(TGT, "lantern_faults.csv"), parse_dates=["night_of", "cleared_date"])
    con = sqlite3.connect(os.path.join(TGT, "lantern_telemetry.sqlite"))
    tel = pd.read_sql("SELECT unit_serial, status, fw FROM nightly", con)
    con.close()
    A = FIG["assembly"]

    # the hours of darkness, cumulated night by night from 1 October 2019
    alm = alm[alm["date"] >= REC0].reset_index(drop=True)
    cum = np.concatenate([[0.0], np.cumsum(alm["darkness_hours"].values)])
    night = lambda ts: ((pd.to_datetime(ts) - REC0).dt.days).values  # noqa: E731
    T, T0 = (FWD0 - REC0).days, (Y0 - REC0).days

    # ---------------------------------------------------------------- the fault log, deduplicated
    fr["aid_no"] = fr["aid"].str.split("/").str[-1].astype(int)
    fr["logged"] = pd.to_datetime(fr["logged_local"])
    fr = fr.sort_values("logged")
    out = fr.drop_duplicates(["aid_no", "repaired_date"], keep="first").copy()
    ok("V1 fault tickets, desks, second copies, outages", len(fr) == A["fault tickets"]
       and (fr["desk"] == "VTS Corran").sum() == A["VTS tickets"] and len(fr) - len(out) == A["second desk copies"]
       and len(out) == FIG["outages logged"], "%d tickets, %d outages" % (len(fr), len(out)))
    ok("V2 outages reported and found", (out["source"] == "inspection round").sum() == FIG["outages found"]
       and (out["source"] != "inspection round").sum() == FIG["outages reported"])
    ok("V3 aid numbers carried with the district prefix", fr["aid"].str.contains("/").sum() == A["prefixed aid numbers"])
    out = out.merge(reg[["aid_no", "district", "structure", "monitoring"]], on="aid_no", how="left")
    ok("V4 every outage on an unmonitored light of the register", out["monitoring"].eq("none").all())
    out["d"] = night(out["logged"].dt.normalize())
    out["r"] = night(out["repaired_date"])
    out["h"] = cum[out["r"]] - cum[out["d"]]
    a, b = np.maximum(out["d"], T0), np.minimum(out["r"], T)
    out["hw"] = np.where(b > a, cum[np.clip(b, 0, None)] - cum[np.clip(a, 0, None)], 0.0)

    # ---------------------------------------------------------------- rounds, traffic, telemetry
    ok("V5 round visits and visits found unlit", len(rr) == A["round visits"]
       and int((rr["found"] == "unlit").sum()) == A["visits found unlit"], "%d visits" % len(rr))
    ok("V6 AIS rows and nights on the backup receiver", len(ais) == A["AIS rows"]
       and ais.loc[ais["receiver"] != "Corran Hill", "night_of"].nunique() == A["AIS nights on the backup receiver"])
    fw = tel[tel["fw"] == "3.2.0"]
    ok("V7 telemetry nights, LIT nights, the firmware batch", len(tel) == A["telemetry nights"]
       and (tel["status"] == "LIT").sum() == A["telemetry nights logged LIT"]
       and len(fw) == A["telemetry nights on firmware 3.2.0"] and fw["unit_serial"].nunique() == A["lanterns on firmware 3.2.0"])
    lv = lf["event"] == "low-voltage disconnect"
    ok("V8 lamp and controller faults, low-voltage disconnects", (~lv).sum() == A["lamp and controller faults"]
       and lv.sum() == A["low-voltage disconnects"])

    # ---------------------------------------------------------------- the authority's reading, by district
    R = FIG["routes"]["S1+S2"]["figures"]
    mdt = out.groupby("district")["h"].mean().round(1).to_dict()
    ok("V9 hours dark per logged outage, from report or find to repair", close(mdt, R["mdt"], 0.15),
       "North Arm %.1f against %.1f" % (mdt["North Arm"], R["mdt"]["North Arm"]))
    win = out.groupby("district")["hw"].sum().to_dict()
    ok("V10 logged dark hours of unmonitored lights in the year just ended", close(win, R["win"], 1.5),
       "North Arm %.0f against %d" % (win["North Arm"], R["win"]["North Arm"]))
    last = out[(out["d"] >= T0) & (out["d"] < T)].groupby("district").size().to_dict()
    ok("V11 last year's logged outages", close(last, FIG["wrong counts"]["last year's logged outages"], 0))
    lf = lf.merge(reg[["aid_no", "district"]], on="aid_no", how="left")
    s, r = night(lf["night_of"]), night(lf["cleared_date"])
    lf["h"] = np.where(lv, lf["dark_hours"], cum[r] - cum[s])
    a, b = np.maximum(s, T0), np.minimum(r, T)
    lf["hw"] = np.where(lv, np.where((s >= T0) & (s < T), lf["dark_hours"], 0.0),
                        np.where(b > a, cum[np.clip(b, 0, None)] - cum[np.clip(a, 0, None)], 0.0))
    mon = (lf.groupby("district")["h"].sum() / 8.0 * 366 / 365.25).to_dict()
    ok("V12 the record's logged monitored hours a year, carried to 2027-28", close(mon, R["mon"], 1.5),
       "East Passage %.0f against %d" % (mon["East Passage"], R["mon"]["East Passage"]))
    monw = lf.groupby("district")["hw"].sum().to_dict()
    ok("V13 logged monitored hours in the year just ended", close(monw, R["monw"], 1.5),
       "East Passage %.0f against %d" % (monw["East Passage"], R["monw"]["East Passage"]))

    # ---------------------------------------------------------------- the plain rates by structure
    um = reg[reg["monitoring"] == "none"]
    lit = {}
    for st in ("beacon", "buoy"):
        o = out[out["structure"] == st]
        dark = (np.minimum(o["r"], T) - o["d"]).clip(lower=0).sum()
        n = (um["structure"] == st).sum()
        lit[st] = round(len(o) / (n * T - dark) * 365.25, 3)
    vr = FIG["valid routes"]["rates"]["simple, lit nights, whole record"]
    ok("V14 outages per lit year by structure, counted plainly", abs(lit["beacon"] - vr[0]) <= 0.001
       and abs(lit["buoy"] - vr[1]) <= 0.001, "%.3f and %.3f" % (lit["beacon"], lit["buoy"]))

    # ---------------------------------------------------------------- the monthly return against that reading
    wb = load_workbook(os.path.join(TGT, "availability_returns_2019-2027.xlsx"), read_only=True)
    ret = pd.DataFrame(list(wb["Monthly return"].iter_rows(min_row=5, values_only=True)),
                       columns=["month", "district", "cat", "aids", "ah", "u", "pct", "tgt", "within"])
    ret = ret[ret["month"].notna()]
    yr = ret[pd.to_datetime(ret["month"]) >= Y0].groupby("district")["u"].sum()
    mine = {k: win[k] + monw[k] for k in win}
    ok("V15 the monthly return's year just ended equals the logged reading", all(
        abs(yr[k] - mine[k]) <= max(2.0, 0.001 * mine[k]) for k in mine),
       "North Arm %.1f against %.1f" % (yr["North Arm"], mine["North Arm"]))

    # ---------------------------------------------------------------- the golden workbook
    gw = load_workbook(os.path.join(GOLD, "aton_availability_2027-28_by_district.xlsx"), data_only=True)
    first = gw.worksheets[0]
    S = FIG["steps"]
    rows = {r[0]: r for r in first.iter_rows(min_row=1, values_only=True) if r and r[0] in S["cnt"]}
    ok("V16 the golden workbook's call sheet carries figures.json", len(rows) == 9 and all(
        rows[n][3] == S["cnt"][n]["golden"] and rows[n][5] == S["mdt"][n]["golden"] for n in rows))
    print()
    print("%d FAIL" % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
