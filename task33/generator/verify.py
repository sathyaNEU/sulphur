"""The independent verifier: reads only the bundle (target/, golden/, submission.md) with pandas, on its own code path
(no import of core.py, reader.py or results.py), recomputes F1 to F6 and every town's three expected counts, and
reads back the golden CSV and workbook and the filed sentences the pinning list homes.

    python3 task33/generator/verify.py      -> exit 0 when every graded figure lands in its band and the list agrees

Its own estimators, written from the policy's definitions and the field's methods:
  coastal   a harmonic analysis of the high waters on the astronomical periods (the M2 nodal factor, spring-neap,
            anomalistic and declinational months), each calendar quarter's amplitude scale
            regressed on the channel depth the dredging log and surveys give, read at the 2027 plan; skew surges by
            October-to-March season with an exponential tail past the 97th percentile, summed over 2027's high waters:
            the office's 2027 tables rescaled from its 2022 amplitude to the 2027 amplitude (the harmonic fit's own
            pattern carried forward is printed as a second form, WARN when it leaves a band)
  river     the town peaks (72-hour rule) paired with the upstream peaks 0 to 48 hours before, the town record carried
            back by the line of organic correlation, the town-only floods by a normal fit over the town's own years
  rain      the tips on UTC, re-sent rows dropped, storms at six hours, minutes rebuilt by spreading each tip over its
            interval, the loss anchored at the manual's figure at the pivot renewal and growing straight to the
            checks, inverted minute by minute, the 60-minute maxima with an exponential tail over 0.55 of the threshold
"""
import json
import math
import os
import re
import subprocess
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
TGT = os.path.join(TASK, "target")
GOLD = os.path.join(TASK, "golden")
BASE = pd.Timestamp("2000-01-01")
YEARDAYS = 365.2425
M2_H = 12.4206012
FAILS = []


def ok(cond, msg):
    print("%s  %s" % ("PASS" if cond else "FAIL", msg))
    if not cond:
        FAILS.append(msg)


def dec(ts):
    return 2000.0 + (pd.to_datetime(ts) - BASE).dt.total_seconds().to_numpy() / 86400.0 / YEARDAYS \
        if isinstance(ts, pd.Series) else 2000.0 + (pd.Timestamp(ts) - BASE).total_seconds() / 86400.0 / YEARDAYS


def pdf(name):
    return " ".join(subprocess.run(["pdftotext", "-layout", os.path.join(TGT, name), "-"], capture_output=True,
                                   text=True).stdout.split())


def sheet(name, header_first):
    raw = pd.read_excel(os.path.join(TGT, name), sheet_name=0, header=None)
    i = int(raw.index[raw[0] == header_first][0])
    df = raw.iloc[i + 1:].copy()
    df.columns = raw.iloc[i].tolist()
    return df[df[header_first].notna()]


# ----------------------------------------------------------------------------------------------- the policy
POL = pdf("flood_warning_policy_2027.pdf")
LINE = float(re.search(r"(\d+\.\d) or more flood alerts", POL).group(1))
TOWNS = ["Arnmouth", "Brackley Quay", "Carran", "Dunlin Bay", "Elmsford", "Fennick", "Glenarrow", "Hallowmoss"]
AL = {t: float(v) for t, v in re.findall(r"(%s) LF-TG\d+ [A-Za-z ]+? (\d\.\d\d)" % "|".join(TOWNS), POL)}
WF = {t: float(v) for t, v in re.findall(r"(%s) \d{6} [A-Za-z ]+? (\d+\.\d)\b" % "|".join(TOWNS), POL)}
TH = {t: float(v) for t, v in re.findall(r"(%s) RG-[A-Z]{3} [A-Za-z ]+? (\d+\.\d)\b" % "|".join(TOWNS), POL)}


# ----------------------------------------------------------------------------------------------- coastal
def node_factor(t):
    """the M2 nodal factor f = 1.0004 - 0.0373 cos N, N the longitude of the moon's ascending node (Meeus)."""
    T = (np.asarray(t, float) - 2000.0) / 100.0
    N = np.radians(125.04452 - 1934.136261 * T)
    return 1.0004 - 0.0373 * np.cos(N)


def basis(t, parity):
    """the high-water pattern within a quarter: spring-neap, anomalistic month, the declinational inequality."""
    days = (t - 2000.0) * YEARDAYS
    sn = 2 * np.pi * days / 14.7653
    pg = 2 * np.pi * days / 27.5546
    dc = 2 * np.pi * days / 13.6608
    cols = [np.ones_like(t), np.cos(sn), np.sin(sn), np.cos(pg), np.sin(pg), parity * np.cos(dc), parity * np.sin(dc)]
    return np.stack(cols, 1)


def coastal():
    reg = pd.read_csv(os.path.join(TGT, "tide_gauge_register.csv"))
    off = {(r.station_id, r.datum): r.datum_above_chart_datum_m for r in reg.itertuples()}
    site = {r.station_id: r.site for r in reg.itertuples()}
    town_of = {s: next(t for t in TOWNS if n.startswith(t)) for s, n in site.items()}
    hw = pd.read_csv(os.path.join(TGT, "tide_gauge_high_waters.csv"))
    n0 = len(hw)
    hw = hw.drop_duplicates(["station_id", "high_water_utc"])
    hw["h"] = hw["height_m"] + [off[(a, b)] for a, b in zip(hw.station_id, hw.datum)]
    ts = pd.to_datetime(hw["high_water_utc"])
    hw["t"] = dec(ts)
    hours = (ts - BASE).dt.total_seconds().to_numpy() / 3600.0
    hw["par"] = np.where(np.round(hours / M2_H).astype(np.int64) % 2 == 0, 1.0, -1.0)
    hw["q"] = ts.dt.year.to_numpy() * 4 + (ts.dt.month.to_numpy() - 1) // 3
    hw["winter"] = ts.dt.month.isin([10, 11, 12, 1, 2, 3]).to_numpy()
    mm = pd.read_csv(os.path.join(TGT, "monthly_mean_sea_level.csv"))
    mm["h"] = mm["mean_sea_level_m"] + [off[(a, b)] for a, b in zip(mm.station_id, mm.datum)]
    mm["t"] = dec(pd.to_datetime(mm["month"] + "-15"))
    # the channel: the declared depths after each capital campaign, silting at the surveys' rate
    log = sheet("dredging_log.xlsx", "Campaign")
    cap = log[log["Type"] == "capital"].sort_values("Completed")
    camp = [(dec(pd.Timestamp(d)), float(v)) for d, v in zip(cap["Completed"], cap["Declared depth (m below CD)"])]
    base = float(log[log["Type"] == "maintenance"]["Declared depth (m below CD)"].iloc[-1])
    sv = pd.read_csv(os.path.join(TGT, "hydrographic_surveys.csv"))
    sv["t"] = dec(pd.to_datetime(sv["survey_date"]))
    el, lost = [], []
    for t, d in zip(sv["t"], sv["mean_depth_below_cd_m"]):
        prev = [c for c in camp if c[0] <= t]
        if prev:
            el.append(t - prev[-1][0])
            lost.append(prev[-1][1] - d)
    el, lost = np.array(el), np.array(lost)
    silt = float(np.dot(el, lost) / np.dot(el, el))
    m = re.search(r"maintained depth of ([\d.]+) m below chart datum from (\d+ \w+ \d{4})", pdf(
        "port_dredging_plan_2027.pdf"))
    plan = (dec(pd.Timestamp(m.group(2))), float(m.group(1)))

    def depth(t, with_plan):
        t = np.atleast_1d(np.asarray(t, float))
        out = np.full(t.shape, base)
        for tc, dc in camp + ([plan] if with_plan else []):
            out = np.where(t >= tc, dc - silt * (t - tc), out)
        return out

    tab = pd.read_csv(os.path.join(TGT, "tide_tables_2027.csv"))
    tab["ts"] = pd.to_datetime(tab["Date"] + " " + tab["Time (GMT)"].astype(str).str.zfill(4), format="%d/%m/%Y %H%M")
    tab = tab[(tab["ts"] >= "2027-01-01") & (tab["ts"] < "2028-01-01")]
    out, alt = {}, {}
    for sid, g in hw.groupby("station_id"):
        town = town_of[sid]
        mg = mm[mm.station_id == sid]
        b1, b0 = np.polyfit(mg["t"] - 2020.0, mg["h"], 1)
        msl = lambda t: b0 + b1 * (np.asarray(t) - 2020.0)
        nf = node_factor(g["t"].to_numpy())
        y = (g["h"].to_numpy() - msl(g["t"].to_numpy())) / nf
        X = basis(g["t"].to_numpy(), g["par"].to_numpy())
        q = g["q"].to_numpy()
        uq, inv = np.unique(q, return_inverse=True)
        A = np.array([y[inv == i].mean() for i in range(uq.size)])
        for _ in range(4):                                   # alternate the shape and each quarter's scale
            cf, *_ = np.linalg.lstsq(X, y / A[inv], rcond=None)
            shp = X @ cf
            A = np.array([np.dot(y[inv == i], shp[inv == i]) / np.dot(shp[inv == i], shp[inv == i])
                          for i in range(uq.size)])
        qmid = (uq // 4) + ((uq % 4) * 3 + 1.5) / 12.0
        tb = tab[tab["Port"] == town]
        tf = dec(tb["ts"])
        hf = np.round((tb["ts"] - BASE).dt.total_seconds().to_numpy() / 3600.0 / M2_H).astype(np.int64)
        shp_f = (basis(tf, np.where(hf % 2 == 0, 1.0, -1.0)) @ cf) * node_factor(tf)
        wf = tb["ts"].dt.month.isin([10, 11, 12, 1, 2, 3]).to_numpy()
        if town == "Arnmouth":                              # outside the dredged reach: one analysis of the record
            arec = np.full(y.size, A.mean())
            afwd = np.full(tf.size, A.mean())
        else:
            dq = depth(qmid, False)
            sl, ic = np.polyfit(dq, A, 1)
            arec = ic + sl * depth(g["t"].to_numpy(), False)
            afwd = ic + sl * depth(tf, True)
        s = (y - arec * shp) * nf
        # 2027's high waters: the office's 2027 predictions (its 2022 amplitude) rescaled to the 2027 amplitude; and,
        # as a second form, the pattern of this harmonic fit carried forward
        a_off = A[(qmid >= 2022) & (qmid < 2023)].mean()
        th = tb["HW (m)"].to_numpy()
        forms = {"tables": AL[town] - msl(tf) - (afwd / a_off) * (th - msl(tf)),
                 "own fit": AL[town] - msl(tf) - afwd * shp_f}
        for form, x in forms.items():
            e = 0.0
            for season in (True, False):
                ss = np.sort(s[g["winter"].to_numpy() == season])
                qv = ss[int(0.97 * ss.size)]
                beta = float(np.mean(ss[ss > qv] - qv))
                xx = x[wf == season]
                emp = 1.0 - np.searchsorted(ss, xx, side="left") / ss.size
                e += float(np.sum(np.where(xx > qv, 0.03 * np.exp(-(xx - qv) / beta), emp)))
            (out if form == "tables" else alt)[town] = e
    return out, {"rows": n0, "dropped": n0 - len(hw), "silt": silt, "plan": plan, "own fit": alt}


# ----------------------------------------------------------------------------------------------- river
def rivers():
    reg = sheet("river_gauge_register.xlsx", "Station")
    reg["Station"] = reg["Station"].astype(str)
    alias = {str(f): s for f, s in zip(reg["Former code"], reg["Station"]) if isinstance(f, str)}
    pk = pd.read_csv(os.path.join(TGT, "river_peaks.csv"), dtype={"station": str})
    pk["station"] = pk["station"].map(lambda s: alias.get(s, s))
    pk["ts"] = pd.to_datetime(pk["peak_time_utc"])
    out = {}
    for town, wq in WF.items():
        tcode = re.search(r"%s (\d{6})" % town, POL).group(1)
        river = reg.loc[reg["Station"] == tcode, "River"].iloc[0]
        ucode = reg.loc[(reg["River"] == river) & (reg["Station"] != tcode), "Station"].iloc[0]
        tp = pk[pk.station == tcode].sort_values("ts")[["ts", "peak_flow_m3s"]].to_numpy()
        merged = []
        for t, q in tp:
            if merged and (t - merged[-1][0]) < pd.Timedelta(hours=72):
                if q > merged[-1][1]:
                    merged[-1] = [t, q]
            else:
                merged.append([t, q])
        up = pk[pk.station == ucode].sort_values("ts")
        ut, uq = up["ts"].to_numpy(), up["peak_flow_m3s"].to_numpy()
        pairs, alone, used = [], [], set()
        for t, q in merged:
            lag = (np.datetime64(t) - ut) / np.timedelta64(1, "h")
            j = np.where((lag > 0) & (lag <= 48))[0]
            if j.size:
                used.add(int(j[-1]))
                pairs.append((math.log(uq[j[-1]]), math.log(q), pd.Timestamp(ut[j[-1]]).year))
            else:
                alone.append((math.log(q), pd.Timestamp(t).year))
        start = pd.Timestamp(reg.loc[reg["Station"] == tcode, "Record from"].iloc[0]).year
        y0 = pd.Timestamp(reg.loc[reg["Station"] == ucode, "Record from"].iloc[0]).year + 1
        years = 2027 - y0
        wl = math.log(wq)
        sf = lambda w, m, s: 0.5 * math.erfc((w - m) / s / math.sqrt(2))
        P = np.array([(a, b) for a, b, _ in pairs])
        yc = np.array([a for a, _ in alone])
        if start <= y0:                                     # a long town record: its own 40 years
            ye = P[:, 1]
            nyr_c = years
        else:
            x0, y0_ = P[:, 0], P[:, 1]
            xl = np.array([math.log(uq[i]) for i in range(ut.size) if i not in used
                           and pd.Timestamp(ut[i]).year < start])
            yl = y0_.mean() + y0_.std(ddof=1) / x0.std(ddof=1) * (xl - x0.mean())
            ye = np.concatenate([y0_, yl])
            nyr_c = 2027 - start
        e = ye.size / years * sf(wl, ye.mean(), ye.std(ddof=1)) + yc.size / nyr_c * sf(wl, yc.mean(), yc.std(ddof=1))
        out[town] = e
    return out


# ----------------------------------------------------------------------------------------------- rain
def rain():
    assets = sheet("rain_gauge_asset_register.xlsx", "Gauge")
    assets = assets[assets["Gauge"].str.startswith("RG-")]
    town_of = dict(zip(assets["Gauge"], assets["Town"]))
    renewal = {t: dec(pd.Timestamp(d)) for t, d in zip(assets["Town"], assets["Pivot assembly last replaced"])}
    tips = pd.read_csv(os.path.join(TGT, "rain_gauge_tips.csv"))
    shift = tips["logger_clock"].str.replace("UTC", "").replace("", "0").astype(int)
    tips["ts"] = pd.to_datetime(tips["tipped_at"]) - pd.to_timedelta(shift, unit="h")
    n0 = len(tips)
    tips = tips.drop_duplicates(["gauge_id", "ts"]).sort_values(["gauge_id", "ts"])
    chk = pd.read_csv(os.path.join(TGT, "rain_gauge_field_checks.csv"))
    chk["rate"] = np.where(chk["test_rate"] < 10, chk["test_rate"] * 60.0, chk["test_rate"])
    chk["t"] = dec(pd.to_datetime(chk["check_date"]) + pd.Timedelta(hours=12))
    out = {}
    for gid, g in tips.groupby("gauge_id"):
        town = town_of[gid]
        c = chk[chk.gauge_id == gid]
        age = np.maximum(c["t"].to_numpy() - renewal[town], 0.0)
        i = c["rate"].to_numpy()
        z = (c["depth_per_100_tips_mm"].to_numpy() / 100.0) / 0.2 - 1.0 - 0.001 * i
        wr = float(np.dot(z, i * age) / np.dot(i * age, i * age))
        ts = g["ts"].reset_index(drop=True)
        gap = ts.diff().dt.total_seconds().fillna(1e9) > 360 * 60
        sid = gap.cumsum()
        peaks = []
        for _, s in ts.groupby(sid):
            m0 = s.iloc[0].floor("min")
            tt = (s - m0).dt.total_seconds().to_numpy() / 60.0
            nmin = int(math.ceil(tt[-1])) + 60
            rec = np.zeros(nmin)
            rec[int(min(np.floor(tt[0]), nmin - 1))] += 0.2
            if tt.size > 1:
                rec += np.diff(np.interp(np.arange(nmin + 1, dtype=float), tt, 0.2 * np.arange(1, tt.size + 1)))
            k = 0.001 + wr * max(dec(s.iloc[0]) - renewal[town], 0.0)
            d = rec / np.maximum(1.0 - 60.0 * k * rec, 0.2)
            cs = np.concatenate([[0.0], np.cumsum(d)])
            peaks.append(float(np.max(cs[60:] - cs[:-60])) if cs.size > 60 else float(cs[-1]))
        v = np.array(peaks)
        T = TH[town]
        u = 0.55 * T
        ex = v[v >= u] - u
        out[town] = ex.size / 15.0 * math.exp(-(T - u) / float(np.mean(ex)))
    return out, {"rows": n0, "dropped": n0 - len(tips)}


def main():
    F = json.load(open(os.path.join(HERE, "figures.json")))
    G = F["figures"]
    ok(LINE == 8.0 and len(AL) == 4 and len(WF) == 4 and len(TH) == 8,
       "policy read back: line %.1f, %d alert levels, %d warning flows, %d thresholds" % (LINE, len(AL), len(WF), len(TH)))
    co, cmeta = coastal()
    rv = rivers()
    rn, rmeta = rain()
    ok(abs(cmeta["silt"] - F["tide"]["siltation m per year"]) < 0.01 and cmeta["plan"][1] == 11.5,
       "channel: silt %.3f m a year, plan %.1f m" % (cmeta["silt"], cmeta["plan"][1]))
    ok(cmeta["dropped"] == F["tide"]["duplicate rows"], "tide rows re-sent and dropped: %d" % cmeta["dropped"])
    ok(rmeta["dropped"] == F["rain"]["duplicate tips"], "tip rows re-sent and dropped: %d" % rmeta["dropped"])
    mine = {"F1": co["Brackley Quay"], "F2": co["Carran"], "F3": rv["Brackley Quay"], "F4": rv["Elmsford"],
            "F5": rn["Carran"], "F6": rn["Elmsford"]}
    for fid, v in mine.items():
        lo, hi = G[fid]["band"]
        ok(lo <= v <= hi, "%s independent %.3f, golden %.3f, band %.3f to %.3f" % (fid, v, G[fid]["golden"], lo, hi))
    for fid, t in (("F1", "Brackley Quay"), ("F2", "Carran")):
        v = cmeta["own fit"][t]
        lo, hi = G[fid]["band"]
        if not lo <= v <= hi:
            print("WARN  %s with the 2027 pattern from this harmonic fit instead of the office's tables: %.3f, outside "
                  "%.3f to %.3f (the coastal count moves about 10 per cent with 0.002 of spring-neap ratio)" % (fid, v, lo, hi))
    tot = {t: co.get(t, 0.0) + rv.get(t, 0.0) + rn.get(t, 0.0) for t in TOWNS}
    for t in TOWNS:
        print("      %-14s coastal %.2f river %.2f surface %.2f total %.2f (golden %.2f)" % (
            t, co.get(t, 0.0), rv.get(t, 0.0), rn.get(t, 0.0), tot[t], sum(F["towns raw"][t])))
    call = sorted(t for t in TOWNS if tot[t] >= LINE)
    ok(call == sorted(F["call"]), "independent list: %s" % ", ".join(call))
    # read back the golden files
    gc = pd.read_csv(os.path.join(GOLD, "flood_alerts_2027_by_town.csv"))
    ok(list(gc["town"]) == TOWNS, "golden CSV: one row per town in the council's order")
    for t, row in zip(gc["town"], gc.itertuples()):
        raw = F["towns raw"][t]
        ok(all(abs(a - round(b, 2)) < 1e-9 for a, b in zip(row[2:5], raw)) and abs(row[5] - round(sum(raw), 2)) < 1e-9,
           "golden CSV row %s matches figures.json" % t)
    wb = pd.read_excel(os.path.join(GOLD, "frequent_alert_list_2027.xlsx"), sheet_name=None, header=None)
    first = list(wb)[0]
    txt = " ".join(str(v) for v in wb[first].fillna("").to_numpy().ravel())
    ok(first == "List 2027" and F["call sentence"] in txt, "workbook first sheet names the list")
    ok(all(("%.2f" % G[f]["golden"]) in " ".join("%.2f" % v if isinstance(v, float) else str(v) for v in
                                                 np.concatenate([w.to_numpy().ravel() for w in wb.values()]))
           for f in G), "workbook carries F1 to F6 at two decimals")
    plan_txt = pdf("port_dredging_plan_2027.pdf")
    ok("design depth of 13.5 m" in plan_txt and "11.5 m below chart datum from 20 April 2027" in plan_txt,
       "plan read back: 11.5 m from 20 April 2027, design depth 13.5 m")
    man = pdf("tipping_bucket_manual.pdf")
    ok("0.0010" in man and "wear" not in man.lower(), "manual read back: new-bucket loss 0.0010, no word wear")
    sub = open(os.path.join(TASK, "submission.md"), encoding="utf-8").read()
    ok(F["call sentence"] in sub, "submission.md states the list")
    print("%s  verify: %d failure(s)" % ("PASS" if not FAILS else "FAIL", len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
