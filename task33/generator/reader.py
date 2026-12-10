"""Read target/ back into the arrays core.py's estimators take, so every golden figure is computed from the pack:

  tides     each gauge's high waters on chart datum (duplicates from the modem retries dropped, Dunlin Bay's old
            gauge zero reduced by the register), on the high-water cycles the telemetry kept
  msl       each gauge's monthly means on chart datum
  channel   the dredging log's campaigns and the declared depths, the siltation the surveys show after each capital
            campaign, the plan's 2027 dredge and the design depth
  levels    the policy's coastal alert levels, warning flows and surface-water thresholds
  rivers    each town's peaks paired with its river's upstream peaks (log flows), the former station codes mapped
  rain      each gauge's storms (six hours without a tip) from the tip times on UTC (the loggers' UTC+1 spells put
            back, re-uploaded tips dropped), each storm's minutes rebuilt with core.minutes_from_tips (and binned by the
            minute, core.minutes_binned, the referee's rival), the field checks (rates in mm/min put in mm/h), each
            gauge's pivot renewal, and Glenarrow's weighing gauge storm by storm
"""
import csv
import datetime as dt
import math
import os
import re
import subprocess
import sys

import numpy as np
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core as C  # noqa: E402

UTC = dt.timezone.utc
EPOCH = dt.datetime(2000, 1, 1, tzinfo=UTC)
TGT = os.path.join(os.path.dirname(HERE), "target")
KEY = {v: k for k, v in C.NAMES.items()}


def _rows(name, tgt):
    with open(os.path.join(tgt, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _t(s):
    return dt.datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=UTC)


def dyear(d):
    return 2000.0 + (d - EPOCH).total_seconds() / 86400.0 / C.YR


def _pdf(name, tgt):
    return subprocess.run(["pdftotext", "-layout", os.path.join(tgt, name), "-"], capture_output=True,
                          text=True).stdout


def _book(name, tgt):
    ws = load_workbook(os.path.join(tgt, name), data_only=True).worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    i = next(j for j, r in enumerate(rows) if r and r[0] and r[1] is not None and all(v is not None for v in r[:3]))
    head = [str(h) for h in rows[i]]
    return [dict(zip(head, r)) for r in rows[i + 1:] if r and r[0]]


# ------------------------------------------------------------------------------------------------ the policy
def levels(tgt=TGT):
    txt = _pdf("flood_warning_policy_2027.pdf", tgt)
    AL, WQ, TL = {}, {}, {}
    for line in txt.splitlines():
        m = re.match(r"\s*([A-Z][a-z]+(?: [A-Z][a-z]+)?)\s{2,}(LF-TG\d+|\d{6}|RG-[A-Z]{3})\b.*?\s([\d.]+)\s*$", line)
        if not m or m.group(1) not in KEY:
            continue
        k, code, v = KEY[m.group(1)], m.group(2), float(m.group(3))
        if code.startswith("LF-TG"):
            AL[k] = v
        elif code.startswith("RG-"):
            TL[k] = v
        else:
            WQ[k] = (code, v)
    line = float(re.search(r"expected to receive ([\d.]+) or more flood alerts", txt).group(1))
    return {"AL": AL, "WQ": WQ, "TL": TL, "line": line}


# ------------------------------------------------------------------------------------------------ tides
def tides(tgt=TGT):
    reg = _rows("tide_gauge_register.csv", tgt)
    off = {(r["station_id"], r["datum"]): float(r["datum_above_chart_datum_m"]) for r in reg}
    code_of = {}
    for r in reg:
        town = r["site"].replace(" Pier", "").replace(" Harbour", "").split(" Slip")[0]
        code_of[r["station_id"]] = KEY[town]
    seen, by = set(), {}
    dups = 0
    for r in _rows("tide_gauge_high_waters.csv", tgt):
        key = (r["station_id"], r["high_water_utc"])
        if key in seen:
            dups += 1
            continue
        seen.add(key)
        hours = (_t(r["high_water_utc"]) - EPOCH).total_seconds() / 3600.0
        c = int(round(hours / C.CYCLE_H))
        h = float(r["height_m"]) + off[(r["station_id"], r["datum"])]
        by.setdefault(code_of[r["station_id"]], {})[c] = h
    common = sorted(set.intersection(*[set(v) for v in by.values()]))
    cyc = np.array(common, dtype=np.int64)
    T = 2000.0 + cyc * C.CYCLE_H / 24.0 / C.YR
    hw = {k: np.array([by[k][c] for c in common]) for k in by}
    mm = {}
    for r in _rows("monthly_mean_sea_level.csv", tgt):
        y, mo = map(int, r["month"].split("-"))
        mm.setdefault(code_of[r["station_id"]], []).append(
            ((y * 12 + mo - 1) / 12.0 + 1 / 24.0, float(r["mean_sea_level_m"]) + off[(r["station_id"], r["datum"])]))
    msl = {k: (np.array([a for a, _ in sorted(v)]), np.array([b for _, b in sorted(v)])) for k, v in mm.items()}
    return {"C": cyc, "T": T, "hw": hw, "msl": msl, "duplicates": dups,
            "rows": {k: len(v) for k, v in by.items()}}


def channel(tgt=TGT):
    log = _book("dredging_log.xlsx", tgt)
    caps = sorted((r["Completed"], float(r["Declared depth (m below CD)"])) for r in log if r["Type"] == "capital")
    maint = [float(r["Declared depth (m below CD)"]) for r in log if r["Type"] == "maintenance"]
    camp = [(dyear(dt.datetime(d.year, d.month, d.day, tzinfo=UTC)), v) for d, v in caps]
    sv = _rows("hydrographic_surveys.csv", tgt)
    xs, ys = [], []
    for r in sv:
        t = dyear(dt.datetime.strptime(r["survey_date"], "%Y-%m-%d").replace(hour=12, tzinfo=UTC))
        last = [(tc, dc) for tc, dc in camp if tc <= t]
        if last:
            xs.append(t - last[-1][0])
            ys.append(last[-1][1] - float(r["mean_depth_below_cd_m"]))
    xs, ys = np.array(xs), np.array(ys)
    silt = float(np.sum(xs * ys) / np.sum(xs * xs))
    txt = _pdf("port_dredging_plan_2027.pdf", tgt)
    txt1 = " ".join(txt.split())
    m = re.search(r"declared at its maintained depth of ([\d.]+) m below chart datum from (\d{1,2} \w+ \d{4})", txt1)
    pd_ = dt.datetime.strptime(m.group(2), "%d %B %Y").replace(tzinfo=UTC)
    design = float(re.search(r"design depth of ([\d.]+) m", txt1).group(1))
    return {"campaigns": camp, "plan": [(dyear(pd_), float(m.group(1)))], "silt": silt, "base": maint[-1],
            "design": design, "surveys": len(sv)}


# ------------------------------------------------------------------------------------------------ rivers
def rivers(tgt=TGT, lv=None):
    lv = lv or levels(tgt)
    reg = _book("river_gauge_register.xlsx", tgt)
    former = {str(r["Former code"]): str(r["Station"]) for r in reg if r["Former code"]}
    river_of = {str(r["Station"]): r["River"] for r in reg}
    start = {str(r["Station"]): r["Record from"] for r in reg}
    peaks = {}
    for r in _rows("river_peaks.csv", tgt):
        s = former.get(r["station"], r["station"])
        peaks.setdefault(s, []).append((_t(r["peak_time_utc"]), float(r["peak_flow_m3s"])))
    out = {}
    for k, (tcode, wq) in lv["WQ"].items():
        ucode = next(s for s in river_of if river_of[s] == river_of[tcode] and s != tcode)
        town = sorted(peaks[tcode])
        # the policy's 72-hour rule: a peak within 72 hours of a larger one is the same flood
        kept = []
        for t, q in town:
            if kept and (t - kept[-1][0]).total_seconds() < 72 * 3600:
                if q > kept[-1][1]:
                    kept[-1] = (t, q)
                continue
            kept.append((t, q))
        up = sorted(peaks[ucode])
        used = set()
        year, fr, x, y = [], [], [], []
        for t, q in kept:
            hit = [i for i, (tu, qu) in enumerate(up) if 0 < (t - tu).total_seconds() / 3600.0 <= 48]
            if hit:
                i = hit[-1]
                used.add(i)
                year.append(up[i][0].year)
                fr.append(True)
                x.append(math.log(up[i][1]))
            else:
                year.append(t.year)
                fr.append(False)
                x.append(np.nan)
            y.append(math.log(q))
        for i, (tu, qu) in enumerate(up):
            if i not in used:
                year.append(tu.year)
                fr.append(True)
                x.append(math.log(qu))
                y.append(np.nan)
        out[k] = {"year": np.array(year, float), "fr": np.array(fr), "x": np.array(x), "y": np.array(y),
                  "wl": math.log(wq), "town_from": start[tcode].year, "up_from": start[ucode].year,
                  "codes": (ucode, tcode), "unpaired_town": int(np.sum(~np.array(fr)))}
    return out


# ------------------------------------------------------------------------------------------------ rain
def _storms(minutes, gap=360):
    keys = sorted(minutes)
    out, cur = [], [keys[0]]
    for a, b in zip(keys, keys[1:]):
        if (b - a).total_seconds() / 60.0 > gap:
            out.append(cur)
            cur = []
        cur.append(b)
    out.append(cur)
    return out


def rain(tgt=TGT):
    assets = _book("rain_gauge_asset_register.xlsx", tgt)
    town_of = {r["Gauge"]: KEY[r["Town"]] for r in assets if r["Gauge"].startswith("RG-")}
    inst = {town_of[r["Gauge"]]: dyear(dt.datetime.combine(r["Pivot assembly last replaced"].date(), dt.time(),
                                                           tzinfo=UTC))
            for r in assets if r["Gauge"].startswith("RG-")}
    tips, dups, shifted = {}, 0, 0
    for r in _rows("rain_gauge_tips.csv", tgt):
        t = dt.datetime.strptime(r["tipped_at"], "%Y-%m-%d %H:%M:%S").replace(tzinfo=UTC)
        if r["logger_clock"] != "UTC":
            t -= dt.timedelta(hours=int(r["logger_clock"].replace("UTC", "")))
            shifted += 1
        d = tips.setdefault(town_of[r["gauge_id"]], set())
        if t in d:
            dups += 1
            continue
        d.add(t)
    chk = {}
    for r in _rows("rain_gauge_field_checks.csv", tgt):
        rate = float(r["test_rate"])
        rate = rate * 60.0 if rate < 10.0 else rate          # rates entered in mm/min
        d = dt.datetime.strptime(r["check_date"], "%Y-%m-%d").replace(hour=12, tzinfo=UTC)
        chk.setdefault(town_of[r["gauge_id"]], []).append((dyear(d), rate, float(r["depth_per_100_tips_mm"]) / 100.0))
    wmin = {}
    for r in _rows("glenarrow_weighing_gauge.csv", tgt):
        wmin[_t(r["minute_utc"])] = float(r["depth_mm"])
    wst = _storms(wmin)
    out = {}
    for g, d in tips.items():
        st = _storms({t: 1 for t in d})
        recs, bins = [], []
        t = np.zeros(len(st))
        true60 = np.full(len(st), np.nan)
        for i, s in enumerate(st):
            m0 = s[0].replace(second=0)
            tt = np.array([(x - m0).total_seconds() / 60.0 for x in s])
            nmin = int(math.ceil(tt[-1])) + 60
            recs.append(C.minutes_from_tips(tt, nmin))
            bins.append(C.minutes_binned(tt, nmin))
            t[i] = dyear(s[0])
            if g == "G" and wst:
                lo, hi = s[0] - dt.timedelta(hours=6), s[-1] + dt.timedelta(hours=6)
                hit = [ws for ws in wst if ws[-1] >= lo and ws[0] <= hi]
                if hit:
                    mins = sorted(m for ws in hit for m in ws)
                    a = np.zeros(int((mins[-1] - mins[0]).total_seconds() // 60) + 61)
                    for m in mins:
                        a[int((m - mins[0]).total_seconds() // 60)] = wmin[m]
                    true60[i] = float(C.max60(a[None, :])[0])
        L = max(len(x) for x in recs)
        rec = np.zeros((len(st), L))
        rec_bin = np.zeros((len(st), L))
        for i, (a, b) in enumerate(zip(recs, bins)):
            rec[i, :a.size] = a
            rec_bin[i, :b.size] = b
        c = sorted(chk[g])
        out[g] = {"t": t, "rec": rec, "rec_bin": rec_bin, "true60": true60, "inst": inst[g],
                  "chk_t": np.array([a for a, _, _ in c]), "chk_i": np.array([b for _, b, _ in c]),
                  "chk_v": np.array([v for _, _, v in c])}
    return out, {"duplicates": dups, "shifted": shifted, "weighing_storms": len(wst)}


def read_all(tgt=TGT):
    lv = levels(tgt)
    rn, rmeta = rain(tgt)
    return {"levels": lv, "tides": tides(tgt), "channel": channel(tgt), "rivers": rivers(tgt, lv), "rain": rn,
            "rain_meta": rmeta}


if __name__ == "__main__":
    R = read_all()
    print("levels", R["levels"])
    print("tides", len(R["tides"]["C"]), "cycles, duplicates", R["tides"]["duplicates"])
    print("channel", R["channel"])
    for k, w in R["rivers"].items():
        print("river", k, w["codes"], "events", w["year"].size, "frontal", int(w["fr"].sum()), "town-only",
              w["unpaired_town"])
    for k, w in R["rain"].items():
        print("rain", k, "storms", w["t"].size, "checks", w["chk_t"].size, "inst %.3f" % w["inst"])
    print(R["rain_meta"])
