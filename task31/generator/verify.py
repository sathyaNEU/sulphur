"""The independent verifier: reads only the bundle (target/, golden/, submission.md, figures.json) and recomputes on
its own path, in the files' order. The counts, the raw readings of the stamps, the door and claims loss and the
award's carriage come from the raw CSVs and the award workbook in pandas, with their own joins and none of the
generator's code; the golden estimates come from the pack through reader.py and core.py's estimators, and the
charge is rebuilt here from the contract's terms. Exit 1 on any mismatch.

    python3 task31/generator/verify.py
"""
import json
import os
import re
import subprocess
import sys

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402
import openpyxl  # noqa: E402
import pandas as pd  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
TARGET = os.path.join(TASK, "target")
GOLDEN = os.path.join(TASK, "golden")
F = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
SUB = open(os.path.join(TASK, "submission.md"), encoding="utf-8").read()
BAD = []
CODES = ["TAN", "CLV", "RCZ", "MSC", "BTT", "GDP"]
NAMES = ["Transportes Arlanzón Norte", "Cargas Levantia", "Rutas Cierzo", "Meseta Carga", "Bética Trans",
         "Galaica de Portes"]


def ok(label, cond, detail=""):
    print("%s %s%s" % ("PASS" if cond else "FAIL", label, (" (%s)" % (detail,)) if detail != "" else ""))
    if not cond:
        BAD.append(label)


def rd(name):
    return pd.read_csv(os.path.join(TARGET, name), dtype=str, keep_default_na=False)


def close(a, b, dp):
    return abs(float(a) - float(b)) <= 0.5 * 10 ** -dp + 1e-9


def ts(col):
    return pd.to_datetime(col, format="%Y-%m-%d %H:%M:%S")


def main():
    # ---- branches.csv: current codes and lane types, old codes through the March renumbering
    b = rd("branches.csv")
    lane = dict(zip(b["branch_code"], b["lane_type"]))
    lane.update({p: lane[c] for p, c in zip(b["previous_code"], b["branch_code"]) if p})
    # ---- consignments_2026.csv
    c = rd("consignments_2026.csv")
    T = F["texture"]
    ok("booking rows", len(c) == T["booking_rows"], len(c))
    ok("superseded re-bookings", (c["booking_status"] == "superseded").sum() == T["superseded"])
    cons = c[c["booking_status"] != "superseded"].drop_duplicates("consignment_id")
    ok("cancelled consignments", (cons["consignment_status"] == "cancelled").sum() == T["cancelled"])
    ok("refused consignments", (cons["consignment_status"] == "refused by carrier").sum() == T["refused"])
    d = c[(c["consignment_status"] == "delivered") & (c["booking_status"] == "confirmed")].copy()
    d["lane"] = d["branch_code"].map(lane)
    ok("delivered consignments", len(d) == F["delivered_total"], len(d))
    for code, m in zip(CODES, NAMES):
        for ln in ("direct", "cross-dock"):
            n = int(((d["carrier_code"] == code) & (d["lane"] == ln)).sum())
            ok("delivered, %s, %s" % (m, ln), n == F["r1_counts"]["%s, %s" % (m, ln)], n)
    # ---- handheld_events_2026.csv with the register's clock
    ev = rd("handheld_events_2026.csv")
    ok("handheld rows", len(ev) == T["event_rows"])
    ok("re-sent copies", len(ev) - ev["event_id"].nunique() == T["event_copies"])
    ev = ev.drop_duplicates("event_id")
    reg = rd("handheld_register.csv")
    clock = dict(zip(reg["device_code"].str.upper(), reg["platform_clock"]))
    a = ev[ev["event_type"] == "ARR_CONF"].copy()
    t = ts(a["event_time"])
    isutc = a["device_code"].str.upper().map(clock) == "UTC"
    t = t.where(~isutc, t.dt.tz_localize("UTC").dt.tz_convert("Europe/Madrid").dt.tz_localize(None))
    a["t"] = t
    g = rd("goods_in_log_2026.csv")
    d = d.merge(a[["consignment_id", "t"]], on="consignment_id").merge(g[["consignment_id", "checked_in_at"]],
                                                                       on="consignment_id")
    end = ts(d["slot_end"])
    oP = (d["t"] - end).dt.total_seconds()
    oR = (ts(d["checked_in_at"]) - end).dt.total_seconds()
    for name, late in (("the handheld confirmation as the arrival", oP > 0), ("the desk check-in as the arrival", oR > 0),
                       ("the earlier stamp as the arrival", np.minimum(oP, oR) > 0)):
        for code, m in zip(CODES, NAMES):
            k = d["carrier_code"] == code
            v = 100 * (1 - late[k].mean())
            ok("on time, %s, %s" % (name, m), close(v, F["ontime_routes"][name][m], 2), "%.3f" % v)
    # ---- receipts_booked_2026.csv: the door loss on direct lanes; claims_2026.csv on cross-dock lanes
    r = rd("receipts_booked_2026.csv")
    r["lane"] = r["branch_code"].map(lane)
    r["adv"], r["bk"] = r["units_advised"].astype(int), r["units_booked_in"].astype(int)
    cl = rd("claims_2026.csv")
    cl["u"] = cl["units_claimed"].astype(int)
    LD = []
    for code, m in zip(CODES, NAMES):
        k = (r["carrier_code"] == code) & (r["lane"] == "direct")
        v = 1000 * (r["adv"] - r["bk"])[k].sum() / r["adv"][k].sum()
        LD.append(v / 1000.0)
        ok("door loss per 1,000, direct, %s" % m, close(v, F["loss_d"][m], 3), "%.4f" % v)
        kx = (r["carrier_code"] == code) & (r["lane"] == "cross-dock")
        v = 1000 * cl["u"][cl["carrier_code"] == code].sum() / r["adv"][kx].sum()
        ok("claims per 1,000, cross-dock, %s" % m, close(v, F["loss_routes"]["the claims raised"][m], 2), "%.4f" % v)
    # ---- draft_award_2027.xlsx: the planned carriage against the 2026 carriage
    wb = openpyxl.load_workbook(os.path.join(TARGET, "draft_award_2027.xlsx"), data_only=True)
    nums = [v for ws in wb.worksheets for row in ws.iter_rows(values_only=True) for v in row
            if isinstance(v, (int, float))]
    for m in NAMES:
        for i in (0, 1):
            ok("award: planned 2027 carriage, %s, %s" % (m, ("direct", "cross-dock")[i]),
               any(abs(v - F["planned_2027"][m][i]) < 0.006 for v in nums))
    # ---- the contract's terms, read back
    con = re.sub(r"\s+", " ", subprocess.run(["pdftotext", "-layout", os.path.join(TARGET, "carriage_contract_2025_2027.pdf"),
                                              "-"], capture_output=True, text=True).stdout)
    ok("contract: 20 per cent of the carriage of each late consignment", "20 per cent of the Carriage of each late" in con)
    ok("contract: three times the carriage of the units lost", "three times the Carriage attributable to the units lost" in con)
    ok("contract: the lines 2.5 and 3.5", "2.5 per cent" in con and "3.5 per cent" in con)
    # ---- the golden estimates through reader.py and core.py's estimators
    sys.path.insert(0, HERE)
    import core
    import reader
    R = reader.read(TARGET)
    W = {k: R[k] for k in ("n", "car", "brn", "drv", "day", "clerks", "new", "st", "oP", "oR", "charge", "bt", "region",
                           "second", "S", "K", "Uc", "Y", "door", "claims", "ex")}
    ont, late, chk, _ = core.s1_golden(W)
    lx = core.s2_golden(W)
    nn = np.bincount(W["car"] * 2 + W["st"], minlength=12).reshape(6, 2)
    ot = 100 * (ont * nn).sum(1) / nn.sum(1)
    for i, m in enumerate(NAMES):
        ok("on-time share at the gate, %s" % m, close(ot[i], F["ontime"][m], 2), "%.3f" % ot[i])
        ok("cross-dock loss per 1,000, %s" % m, close(1000 * lx[i], F["loss_x"][m], 3), "%.4f" % (1000 * lx[i]))
    # the charge from the contract's terms on the planned carriage
    W26 = np.bincount(W["car"] * 2 + W["st"], weights=W["charge"], minlength=12).reshape(6, 2)
    W27 = np.array([F["planned_2027"][m] for m in NAMES])
    ld = np.array(LD)
    loss = np.stack([ld, lx], 1)
    rate = 100 * (0.20 * (W27 * late).sum(1) + 3.0 * (W27 * loss).sum(1)) / W27.sum(1)
    for i, m in enumerate(NAMES):
        ok("2027 charge, %s" % m, close(rate[i], F["rates"][m], 3), "%.4f" % rate[i])
        call = "re-tender" if rate[i] >= 3.5 else "improvement notice" if rate[i] >= 2.5 else "renew"
        ok("call, %s" % m, call == F["call_by"][m], call)
        lo, hi = F["rates_band"][m]
        ok("band holds the rate, %s" % m, lo <= F["rates"][m] <= hi)
    ok("planned 2027 carriage is the 2026 carriage times the award's plan", np.allclose(np.round(W26 * core.PLAN, 2), W27, atol=0.006))
    miss = sum(abs(p - o) for p, o, _ in chk.values())
    ok("the check on the stamps, total miss in points", close(miss, F["r4_check_miss"], 3), "%.4f" % miss)
    # ---- golden/ and submission.md
    gw = openpyxl.load_workbook(os.path.join(GOLDEN, "carrier_service_review_2027.xlsx"))
    ws = gw.worksheets[0]
    ok("golden workbook: first sheet carries the recommendation", str(ws["A3"].value).startswith("Renew "))
    vals = {ws.cell(row=i, column=1).value: ws.cell(row=i, column=3).value for i in range(6, 12)}
    ok("golden workbook: the six rates", all(close(vals[m], F["rates"][m], 3) for m in NAMES))
    gc = pd.read_csv(os.path.join(GOLDEN, "carrier_service_review_2027.csv"), dtype=str)
    ok("golden CSV: codes in the contract's order", list(gc["carrier_code"]) == CODES)
    ok("golden CSV: on-time shares", all(close(gc.iloc[i]["on_time_share_at_gate_2026_pct"], ot[i], 2) for i in range(6)))
    ok("golden CSV: cross-dock loss", all(close(gc.iloc[i]["units_lost_per_1000_cross_dock_2026"], 1000 * lx[i], 3)
                                          for i in range(6)))
    ok("submission: every rate as figures.json states it", all(F["rates_text"][m][0] in SUB for m in NAMES))
    print("\n%d failed" % len(BAD))
    return 1 if BAD else 0


if __name__ == "__main__":
    sys.exit(main())
