"""The build's assertions on the cut pack, the goldens and the write-up: the fork table's closures (SF1 to SF20), the
process the files come from, each hidden factor's footprint outside the deciding units, the realism sweep, the
input gates, the Never-filed list, the read-back of core.py's arrays, the routes on the stated bands and the
results chain in effort.json. Exit 1 on any failure.

    python3 task31/generator/checks.py
"""
import json
import os
import re
import subprocess
import sys
import zipfile

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
import openpyxl  # noqa: E402
import pandas as pd  # noqa: E402

import core  # noqa: E402
import docs  # noqa: E402
import pack  # noqa: E402
import reader  # noqa: E402
import results  # noqa: E402

TASK = os.path.dirname(HERE)
TARGET = os.path.join(TASK, "target")
GOLDEN = os.path.join(TASK, "golden")
F = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
E = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))
SUB = open(os.path.join(TASK, "submission.md"), encoding="utf-8").read()
BAD = []
CAR = pack.NAME
LINES = (2.5, 3.5)


def ok(label, cond, detail=""):
    print("%s %s%s" % ("PASS" if cond else "FAIL", label, (" (%s)" % (detail,)) if detail != "" else ""))
    if not cond:
        BAD.append(label)


def note(label, detail):
    print("NOTE %s (%s)" % (label, detail))


def csv(name, **kw):
    return pd.read_csv(os.path.join(TARGET, name), dtype=str, keep_default_na=False, **kw)


def pdf(name):
    t = subprocess.run(["pdftotext", "-layout", os.path.join(TARGET, name), "-"], capture_output=True, text=True).stdout
    return re.sub(r"\s+", " ", t)


def xlsx_text(path):
    wb = openpyxl.load_workbook(path)
    out = list(wb.sheetnames)
    for ws in wb.worksheets:
        for row in ws.iter_rows(values_only=True):
            out += [str(v) for v in row if v is not None]
    return wb, " ".join(out)


def call_of(r):
    return "re-tender" if r >= 3.5 else "improvement notice" if r >= 2.5 else "renew"


def main():
    P = pack.FILES
    D = docs.FILES
    w = core.world()
    con, rp = pdf(D["contract"]), pdf(D["procedures"])
    lit = lambda k: re.sub(r"\s+", " ", docs.LITERAL[k])
    # ------------------------------------------------------------------ the fork table, SF1 to SF20
    for k, src, sf in (("c14_3", con, "SF1"), ("s3_1", con, "SF2"), ("s3_2", con, "SF3"), ("c14_1", con, "SF4"),
                       ("s3_3", con, "SF5"), ("s3_4", con, "SF6"), ("s4_1", con, "SF7"), ("s4_2", con, "SF8"),
                       ("s4_3", con, "SF9"), ("rp_modes", rp, "SF11"), ("c14_1", con, "SF12"), ("c14_2", con, "SF13"),
                       ("c14_1", con, "SF14"), ("rp_cycle", rp, "SF15"), ("rp_count", rp, "SF16"),
                       ("rp_arrival", rp, "SF1"), ("rp_checkin", rp, "SF1"), ("rp_order", rp, "process")):
        ok("%s filed sentence %s in its document" % (sf, k), lit(k) in src)
    c = csv(P["consignments"])
    ok("SF3 booking status takes confirmed, superseded and cancelled", set(c["booking_status"]) == {"confirmed", "superseded", "cancelled"})
    dl = c[c["consignment_status"] == "delivered"]
    ok("SF3 one confirmed booking per delivered consignment",
       dl[dl["booking_status"] == "confirmed"]["consignment_id"].is_unique
       and dl[dl["booking_status"] == "confirmed"]["consignment_id"].nunique() == dl["consignment_id"].nunique())
    sup = c[c["booking_status"] == "superseded"].merge(c[c["booking_status"] == "confirmed"], on="consignment_id",
                                                        suffixes=("_s", "_c"))
    ok("SF3 the superseded booking was made before the one in force", (sup["booked_at_s"] < sup["booked_at_c"]).all())
    ok("SF3 the booking in force was confirmed before the delivery day",
       (dl[dl["booking_status"] == "confirmed"]["booked_at"].str[:10]
        < dl[dl["booking_status"] == "confirmed"]["slot_start"].str[:10]).all())
    ok("SF4 consignment status takes delivered, cancelled and refused by carrier",
       set(c["consignment_status"]) == {"delivered", "cancelled", "refused by carrier"})
    ok("SF4 every slot in 2026", (c["slot_end"].str[:4] == "2026").all())
    b = csv(P["branches"])
    ok("SF10 each branch one lane type", set(b["lane_type"]) == {"direct", "cross-dock"} and b["branch_code"].is_unique)
    ok("SF11 receiving mode follows the lane type at every branch",
       ((b["lane_type"] == "direct") == (b["receiving"] == "door count")).all()
       and set(b["receiving"]) == {"door count", "advice note"})
    ok("SF10 110 direct branches", int((b["lane_type"] == "direct").sum()) == 110)
    # SF8: per 1,000 received against per 1,000 consigned moves no rate by 1 per cent and no call
    lx = np.array([F["loss_x"][m] for m in CAR]) / 1000.0
    ok("SF8 per 1,000 received differs from per 1,000 consigned by under 1 per cent", (lx / (1 - lx) / lx).max() < 1.01,
       "%.4f" % (lx / (1 - lx) / lx).max())
    gold = [F["rates"][m] for m in CAR]
    loss_c = np.array([F["loss_credit"][m] for m in CAR])
    recv = np.array(gold) + loss_c * (1 / (1 - lx) - 1)
    ok("SF8 the received reading files the same call", [call_of(r) for r in recv] == [call_of(r) for r in gold],
       ", ".join("%.3f" % r for r in recv))
    # SF12: the award workbook's amounts are the 2026 carriage times the plan; the 2026 mix files the same call
    wb, _ = xlsx_text(os.path.join(TARGET, D["award"]))
    W26 = np.bincount(w["car"] * 2 + w["st"], weights=w["charge"], minlength=12).reshape(6, 2)
    plan27 = W26 * core.PLAN
    ok("SF12 the planned 2027 carriage in figures.json is the award's", np.allclose(
        [F["planned_2027"][m] for m in CAR], np.round(plan27, 2), atol=0.006))
    nums = [v for ws in wb.worksheets for row in ws.iter_rows(values_only=True) for v in row
            if isinstance(v, (int, float))]
    ok("SF12 the award workbook holds every planned amount", all(any(abs(v - x) < 0.006 for v in nums)
                                                                 for x in np.round(plan27, 2).ravel()))
    mix = [F["rates_2026_mix"][m] for m in CAR]
    ok("SF12 the 2026 mix files the same call", [call_of(r) for r in mix] == [call_of(r) for r in gold],
       ", ".join("%.3f" % r for r in mix))
    fam = F["family_rates"]
    mg = min(abs(v - l) for vs in fam.values() for v in vs for l in LINES)
    ok("SF13 no rebuild's rate sits within 0.16 of a line", mg >= 0.16, "%.3f" % mg)
    # SF1 and SF2 (the stage 4 round): the regression's constant and the grid's alignment, from core's spec["stage4"]
    S4 = F["stage4"]
    rv4 = S4["rivals"]
    ok("SF1 the two-way regression as coded is refused by the statistics and the histogram",
       rv4["gap regressed on driver and desk, promptest tenth at nought"]["refused_by"] == ["the statistics", "the histogram"])
    ok("SF1 the two-way regression with its constant matched is refused by the histogram alone",
       rv4["gap regressed on driver and desk, constant matched to the record"]["refused_by"] == ["the histogram"],
       rv4["gap regressed on driver and desk, constant matched to the record"]["chi2"])
    ok("SF1 the earlier stamp less its mean residual is refused by both checks",
       rv4["earlier stamp less its mean residual"]["refused_by"] == ["the statistics", "the histogram"])
    ok("SF1 the world's own arrivals pass both checks", rv4["the world's own arrivals"]["refused_by"] == [])
    gr = S4["grid"]
    ok("SF2 the cells ending on the slot end are admitted at every width",
       all(v["admitted"] for k, v in gr.items() if k.startswith("cells ending")))
    ok("SF2 a cell centred on the slot end is refused at 2 and 1 minutes and admitted at half a minute",
       [gr["a cell centred on the slot end and counted on time, %s" % x]["admitted"]
        for x in ("2 minutes", "1 minute", "half a minute")] == [False, False, True])
    ok("SF2 every admitted grid files the golden's call", all(
        [call_of(v["rate"][m]) for m in CAR] == [call_of(F["rates"][m]) for m in CAR] for v in gr.values() if v["admitted"]))
    ok("SF13 every rebuild files the golden's call", all(call_of(fam[m][0]) == call_of(fam[m][1]) == call_of(F["rates"][m])
                                                         for m in CAR))
    r = csv(P["receipts"])
    ok("SF15 the receipts carry their own count cycle", "count_cycle" in r.columns
       and set(r["count_cycle"].astype(int)) == set(range(1, 27)))
    s = csv(P["counts"])
    y = s["count_loss_units"].astype(int)
    ok("SF16 count loss is book less counted stock on every row",
       (y == s["book_stock_units"].astype(int) - s["counted_stock_units"].astype(int)).all())
    note("SF16 gains (negative count losses) in the frozen world", int((y < 0).sum()))
    reg = csv(P["register"])
    clk = reg.groupby("carrier_code")["platform_clock"].agg(lambda x: set(x))
    ok("SF17 one carrier's platform on UTC, the others on Madrid time",
       sum(v == {"UTC"} for v in clk) == 1 and sum(v == {"Europe/Madrid"} for v in clk) == 5
       and clk[pack.CODE[pack.UTC_PLATFORM]] == {"UTC"})
    ev = csv(P["events"])
    dup = ev[ev.duplicated("event_id", keep=False)]
    ok("SF18 re-sent copies are identical in every column", (dup.groupby("event_id").nunique() == 1).all().all()
       and len(dup) > 0, len(dup))
    pc = b[b["previous_code"] != ""]
    ok("SF19 each old code maps to one new code and is no current code",
       pc["previous_code"].is_unique and not set(pc["previous_code"]) & set(b["branch_code"]))
    ok("SF19 renumbering on one date", set(pc["code_changed_on"]) == {pack.RENUMBERED_ON.isoformat()})
    # ------------------------------------------------------------------ the read-back
    R = reader.read(TARGET)
    Pl = pack.layout(w)
    Wr = reader.to_core(R, Pl["bcode"], Pl["cid"][:w["n"]], w)
    same = all(np.array_equal(np.asarray(Wr[k]), np.asarray(w[k])) and np.asarray(Wr[k]).dtype == np.asarray(w[k]).dtype
               for k in reader.FIELDS if k != "n") and Wr["n"] == w["n"]
    ok("read-back: every array core.py's estimators read equals world() exactly, dtypes included", same)
    X = results.run(TARGET)
    ok("core.py unchanged", results.core_md5() == results.CORE_MD5, results.core_md5())
    ok("core.py's output on the cut pack is the stage 2 output", X["md5"] == results.OUT_MD5, X["md5"])
    # the stock term read as book stock (book = counted + count loss) in place of counted stock
    Rb = dict(Wr)
    Rb["K"] = reader.to_core(dict(R, K=R["book"]), Pl["bcode"], Pl["cid"][:w["n"]])["K"]
    lxb = core.s2_golden(Rb)
    fb = core.figures_for(X["gold_ont"], X["gold_late"], lxb, X["g_ld"], X["W26"], X["W27"], X["N"])
    ok("SF20 book stock as the stock term lands inside both loss bands",
       F["r3_bands"]["Rutas Cierzo"][0] <= fb["LX_K3"] <= F["r3_bands"]["Rutas Cierzo"][1]
       and F["r3_bands"]["Bética Trans"][0] <= fb["LX_K5"] <= F["r3_bands"]["Bética Trans"][1],
       "%.3f, %.3f" % (fb["LX_K3"], fb["LX_K5"]))
    ok("SF20 book stock as the stock term files the golden's call and every rate inside its band",
       all(call_of(fb[k]) == F["call_by"][m] and F["rates_band"][m][0] <= fb[k] <= F["rates_band"][m][1]
           for k, m in zip(core.NAMES, CAR)), ", ".join("%.3f" % fb[k] for k in core.NAMES))
    # ------------------------------------------------------------------ the process
    ep = ev.drop_duplicates("event_id")
    dev = ep["device_code"].str.upper()
    utc = (dev.map(dict(zip(reg["device_code"].str.upper(), reg["platform_clock"]))) == "UTC").to_numpy()
    t = reader._sec(ep["event_time"])
    t = np.where(utc, reader.utc_to_madrid(t), t)
    ep = ep.assign(t=t)
    piv = ep.pivot(index="consignment_id", columns="event_type", values="t")
    g = csv(P["goodsin"]).set_index("consignment_id")
    tR = reader._sec(g.loc[piv.index, "checked_in_at"])
    ok("every delivered consignment has one collection, one arrival confirmation and one proof of delivery",
       piv.notna().all().all() and len(piv) == w["n"])
    ok("process: proof of delivery after both arrival stamps on every consignment",
       ((piv["POD"].to_numpy() > piv["ARR_CONF"].to_numpy()) & (piv["POD"].to_numpy() > tR)).all())
    ok("process: collection before both arrival stamps on every consignment",
       ((piv["COLL"].to_numpy() < piv["ARR_CONF"].to_numpy()) & (piv["COLL"].to_numpy() < tR)).all())
    conf = dl[dl["booking_status"] == "confirmed"].set_index("consignment_id")
    st_ = reader._sec(conf.loc[piv.index, "slot_start"])
    ok("process: collection before the slot opens", (piv["COLL"].to_numpy() < st_).all())
    hrs = b.set_index("branch_code")["goods_in_hours"]
    oldnew = dict(zip(b["previous_code"], b["branch_code"]))
    gb = g.loc[piv.index, "branch_code"].map(lambda x: oldnew.get(x, x))
    lo = gb.map(hrs).str[:5].map(lambda x: int(x[:2]) * 60 + int(x[3:]))
    hi = gb.map(hrs).str[6:].map(lambda x: int(x[:2]) * 60 + int(x[3:]))
    day0 = reader._sec(conf.loc[piv.index, "slot_end"]) // 86400 * 86400
    mod = (tR - day0) // 60
    endm = (reader._sec(conf.loc[piv.index, "slot_end"]) - day0) // 60
    inside = (mod >= lo.to_numpy()) & (mod <= hi.to_numpy())
    after = (mod > hi.to_numpy()) & (endm <= hi.to_numpy())
    ok("process: every check-in inside the branch's goods-in hours, or a late vehicle taken after closing",
       (inside | after).all(), int((~(inside | after)).sum()))
    note("process: late vehicles checked in after the posted closing", int(after.sum()))
    ro = csv(P["roster"])
    ok("process: roster clerks match the clerk codes listed",
       (ro["clerks_on_goods_in"].astype(int) == ro["clerk_codes"].str.count(";") + 1).all())
    rk = set(zip(ro["branch_code"].map(lambda x: oldnew.get(x, x)), ro["work_date"], ))
    ok("process: every delivery on a rostered branch day (the slot's day)",
       all((bb, d) in rk for bb, d in zip(gb, conf.loc[piv.index, "slot_end"].str[:10])))
    note("process: check-ins after midnight, taken by the desk of the slot's day", int((mod >= 1440).sum()))
    adv, bk = r["units_advised"].astype(int), r["units_booked_in"].astype(int)
    lane = b.set_index("branch_code")["lane_type"]
    rl = r["branch_code"].map(lambda x: oldnew.get(x, x)).map(lane)
    ok("process: booked in never exceeds advised", (bk <= adv).all())
    ok("process: by-exception branches book every receipt to the advice note", (bk[rl == "cross-dock"] == adv[rl == "cross-dock"]).all())
    ok("process: counting branches book shortages at the door", (bk[rl == "direct"] < adv[rl == "direct"]).sum() > 0)
    cl = csv(P["claims"])
    cll = cl["branch_code"].map(lambda x: oldnew.get(x, x)).map(lane)
    ok("process: claims raised at by-exception branches only", (cll == "cross-dock").all())
    cnt = pd.to_datetime(s.groupby("count_cycle")["count_date"].first().sort_index(key=lambda x: x.astype(int)))
    rd = pd.to_datetime(cl["raised_on"])
    opened = cnt.iloc[cl["count_cycle"].astype(int) - 1].to_numpy() - np.timedelta64(13, "D")
    ok("process: no claim raised before its count cycle opened", (rd.to_numpy() >= opened).all())
    ok("process: counted stock and book stock never negative", (s["counted_stock_units"].astype(int) >= 0).all()
       and (s["book_stock_units"].astype(int) >= 0).all())
    # ------------------------------------------------------------------ physical limits and the window
    ok("physical: pallets 1 to 33 a consignment", c["pallets"].astype(int).between(1, 33).all())
    kgp = c["gross_weight_kg"].astype(float) / c["pallets"].astype(float)
    ok("physical: 40 to 1,000 kg a pallet", kgp.between(40, 1000).all(), "%.0f to %.0f" % (kgp.min(), kgp.max()))
    ok("physical: gross weight within a 40 t articulated payload", (c["gross_weight_kg"].astype(float) <= 26000).all())
    sl = (reader._sec(c["slot_end"]) - reader._sec(c["slot_start"])) // 60
    ok("physical: slots of 60, 90 or 120 minutes", set(sl) <= {60, 90, 120})
    sod = (reader._sec(c["slot_start"]) % 86400) // 60
    first = int(sod.min())
    ok("window: the earliest slot is not piled at its first minute", int((sod == first).sum()) < 0.002 * len(sod),
       "%d at %02d:%02d" % (int((sod == first).sum()), first // 60, first % 60))
    tod = np.sort((reader._sec(ep["event_time"]) % 86400))
    ok("window: no event minute holds a pile against the clock's edges",
       np.bincount(tod // 60, minlength=1440)[[0, 1439]].max() < 20)
    ok("window: no handheld event after the feed's export on 12 January 2027",
       ep["event_time"].max() < "2027-01-12")
    # ------------------------------------------------------------------ the hidden factors' footprints
    oP, oR = w["oP"], w["oR"]
    for ci, m in enumerate(CAR):
        k = w["car"] == ci
        ok("footprint S1: both stamps trail and cross for %s" % m, ((oP[k] > oR[k]).mean() > 0.05)
           and ((oP[k] < oR[k]).mean() > 0.05) and F["lag_mean"][m] > 5,
           "confirmation later on %.2f, mean lag %.1f" % ((oP[k] > oR[k]).mean(), F["lag_mean"][m]))
    ok("footprint S1: the desk checks in late on both lane types", min(F["desk_mean"]) > 5, F["desk_mean"])
    ok("footprint S1: the earlier stamp under-reads every carrier, the non-deciding four included",
       all(F["ontime_routes"]["the earlier stamp as the arrival"][m] < F["ontime"][m] - 0.5 for m in CAR))
    ok("footprint S1: K6's misreading decides nothing (re-tender either way)",
       F["call_by"][CAR[5]] == "re-tender" and "Galaica de Portes: re-tender" in F["lattice"]["S1"]["call"])
    for m in CAR:
        ok("footprint S2: cross-dock loss above the door rate for %s" % m, F["loss_x"][m] > 1.5 * F["loss_d"][m],
           "%.2f against %.2f" % (F["loss_x"][m], F["loss_d"][m]))
    ok("footprint S2: K1's misreading decides nothing (renew either way)",
       F["call_by"][CAR[0]] == "renew" and "Transportes Arlanzón Norte: renew" in F["lattice"]["S2"]["call"])
    ok("footprint S2: shrinkage on stock held at the counting branches", F["stock_term"][1] > 10, F["stock_term"])
    ok("footprint S2: every by-exception branch and category carries count loss",
       (s[s["branch_code"].map(lambda x: oldnew.get(x, x)).map(lane) == "cross-dock"].groupby(
           ["branch_code", "category_code"])["count_loss_units"].apply(lambda x: x.astype(int).sum()) > 0).mean() > 0.95)
    # ------------------------------------------------------------------ realism sweep
    def numeric_part(col):
        return pd.to_numeric(col.str.replace(r"^[A-Za-z]+-?", "", regex=True).str.replace(r"\D", "", regex=True),
                             errors="coerce")
    for name, col in ((P["consignments"], "consignment_id"), (P["consignments"], "booking_ref"),
                      (P["events"], "event_id"), (P["claims"], "claim_ref"), (P["register"], "device_code"),
                      (P["goodsin"], "clerk_code"), (P["branches"], "branch_code")):
        v = np.sort(numeric_part(csv(name)[col]).dropna().unique())
        dd = np.unique(np.diff(v))
        ok("realism: %s %s advances in no constant step" % (name, col), len(dd) > 1, "%d distinct steps" % len(dd))
    for name, col in ((P["goodsin"], "checked_in_at"), (P["events"], "event_time"), (P["consignments"], "booked_at")):
        v = np.sort(reader._sec(csv(name)[col]))
        ok("realism: %s %s rises in no fixed increment" % (name, col), len(np.unique(np.diff(v))) > 10)
    ok("realism: branch names in code order follow no alphabet",
       not (b.sort_values("branch_code")["branch_name"].is_monotonic_increasing))
    # report-only measurements of the frozen world (independent arrival, delays and drivers by day)
    drv = ep[ep["event_type"] == "ARR_CONF"].assign(d=reader._drv_norm(ep[ep["event_type"] == "ARR_CONF"]["driver_code"]))
    drv = drv.assign(pod=piv.loc[drv["consignment_id"], "POD"].to_numpy()).sort_values(["d", "t"])
    sd = drv["d"].to_numpy()[1:] == drv["d"].to_numpy()[:-1]
    note("realism report: a driver's arrival confirmation before the previous drop's proof of delivery",
         int(((drv["t"].to_numpy()[1:] < drv["pod"].to_numpy()[:-1]) & sd).sum()))
    # ------------------------------------------------------------------ input gates
    files = sorted(os.listdir(TARGET))
    ext = {os.path.splitext(f)[1] for f in files}
    ok("input: 10 or more usable files", len(files) >= 10, len(files))
    ok("input: 2 or more file categories (spreadsheet, text)", {".csv", ".xlsx"} & ext and ".pdf" in ext, sorted(ext))
    ok("input: a CSV of 20,000 rows or more (the handheld events)", len(ev) >= 20000, len(ev))
    ok("input: a CSV of 10 printed pages or more (the stock counts)", len(s) >= 10 * 60, len(s))
    meta = json.load(open(os.path.join(TASK, "metadata.json"), encoding="utf-8"))
    ok("input: 2 or more distractors, recorded in metadata.json", len(meta["distractor_files"]) >= 2
       and all(f in files for f in meta["distractor_files"]))
    ok("input: metadata.json outside target/, covering every file", sorted(meta["files"]) == files)
    ok("input: no file named for its role", not any(re.search(r"distract|decoy|trap|readme|dictionar|manifest|notes|"
                                                              r"schema|field", f, re.I) for f in files))
    sheets = []
    for f in files:
        if f.endswith(".xlsx"):
            sheets += openpyxl.load_workbook(os.path.join(TARGET, f)).sheetnames
    ok("input: no sheet that describes the pack", not any(re.search(r"readme|dictionar|notes|about|field|schema|"
                                                                     r"how to", x, re.I) for x in sheets), sheets)
    # ------------------------------------------------------------------ Never filed
    text = [con, rp] + [xlsx_text(os.path.join(TARGET, f))[1] for f in files if f.endswith(".xlsx")]
    heads = [",".join(csv(f, nrows=1).columns) for f in files if f.endswith(".csv")]
    vals = []
    for f in files:
        if f.endswith(".csv"):
            d = csv(f)
            for col in d.columns:
                if d[col].nunique() < 60:
                    vals += list(d[col].unique())
    blob = " ".join(text + heads + vals + files + sheets)
    for word in ("lag", "deconvol", "mixture", "shrinkage model", "placebo", "calibrat", "delay"):
        ok("never filed: '%s' nowhere in the pack" % word, not re.search(r"\b%s" % word, blob, re.I))
    for word in ("gps", "geofence", "telematic", "tachograph", "gate log", "camera", "eta", "planned arrival",
                 "departure", "drive time", "earlier of", "gap between", "scorecard", "league table", "kpi",
                 "on-time share of", "shrinkage", "sample check", "audit"):
        ok("never filed: '%s' nowhere in the pack" % word, not re.search(r"\b%s\b" % re.escape(word), blob, re.I))
    for h in heads:
        ok("never filed: no late, loss-rate or arrival column in %s" % h.split(",")[0],
           not re.search(r"late|on_time|ontime|arriv|transit|loss_rate|shrink|(?<!sur)charge_pct|penalt", h, re.I))
    ok("never filed: no per cent figure in the contract or the procedure beyond the contract's own terms",
       set(re.findall(r"\d+(?:\.\d+)? per cent", con + rp)) <= {"20 per cent", "2.5 per cent", "3.5 per cent"},
       sorted(set(re.findall(r"\d+(?:\.\d+)? per cent", con + rp))))
    # ------------------------------------------------------------------ the goldens
    gfiles = sorted(os.listdir(GOLDEN))
    ok("golden: exactly the workbook and the CSV", gfiles == ["carrier_service_review_2027.csv",
                                                               "carrier_service_review_2027.xlsx"], gfiles)
    gw = openpyxl.load_workbook(os.path.join(GOLDEN, "carrier_service_review_2027.xlsx"))
    resolved = True
    for ws in gw.worksheets:
        for row in ws.iter_rows():
            for cell in row:
                try:
                    cell.font, cell.fill, cell.border, cell.number_format
                except Exception:
                    resolved = False
    ok("golden: every cell's style resolves", resolved)
    ws = gw["Call 2027"]
    ok("golden: the first sheet is the call", gw.sheetnames[0] == "Call 2027")
    hdr = ws.cell(row=5, column=1)
    ok("golden: the header keeps its fill and white bold type", hdr.fill.fgColor.rgb.endswith("1F4E5F")
       and hdr.font.bold and hdr.font.color.rgb.endswith("FFFFFF"))
    gold_rows = {ws.cell(row=i, column=1).value: (ws.cell(row=i, column=3).value, ws.cell(row=i, column=8).value)
                 for i in range(6, 12)}
    ok("golden: the workbook's rates and calls are figures.json's",
       all(gold_rows[m] == (F["rates"][m], F["call_by"][m]) for m in CAR))
    gc = pd.read_csv(os.path.join(GOLDEN, "carrier_service_review_2027.csv"), dtype=str)
    ok("golden: the CSV's rows are figures.json's", len(gc) == 6 and all(
        gc.iloc[i]["service_failure_charge_2027_pct"] == "%.3f" % F["rates"][m]
        and gc.iloc[i]["on_time_share_at_gate_2026_pct"] == "%.2f" % F["ontime"][m]
        and gc.iloc[i]["units_lost_per_1000_cross_dock_2026"] == "%.3f" % F["loss_x"][m]
        and gc.iloc[i]["call_2027"] == F["call_by"][m] for i, m in enumerate(CAR)))
    ok("golden: the component figures are in the workbook and the CSV",
       "%.2f" % F["r2_ontime"]["Cargas Levantia"] in set(gc["on_time_share_at_gate_2026_pct"])
       and "%.2f" % F["r2_ontime"]["Meseta Carga"] in set(gc["on_time_share_at_gate_2026_pct"])
       and "%.3f" % F["r3_loss"]["Rutas Cierzo"] in set(gc["units_lost_per_1000_cross_dock_2026"])
       and "%.3f" % F["r3_loss"]["Bética Trans"] in set(gc["units_lost_per_1000_cross_dock_2026"]))
    # ------------------------------------------------------------------ the write-up
    heads_ = re.findall(r"^## (.+)$", SUB, re.M)
    ok("write-up: the tags and the four blocks, no stump block before the runs",
       heads_ == ["Tags", "Final Recommendation", "Supplementary Questions", "Critical Components", "Step-by-Step"],
       heads_)
    for m in CAR:
        a, lo_, hi_ = F["rates_text"][m]
        ok("write-up: %s's rate and band stated" % m, "%s: %s per cent (band %s to %s), %s." % (
            m, a, lo_, hi_, F["call_by"][m]) in SUB)
    for fid, txt in F["components_text"].items():
        ok("write-up: component %s stated" % fid, "**%s" % txt[0] in SUB and "**%s to %s**" % (txt[1], txt[2]) in SUB)
    ok("write-up: no em or en dash", "\u2014" not in SUB and "\u2013" not in SUB)
    # ------------------------------------------------------------------ the routes and the chain
    rp_ = E["reprice"]["routes"]
    acc = set(E["reprice"]["accepted"])
    # the coordinator's ruling of 2026-12-06: these rows are accepted at core's price, as review risks
    ceiling = {"run calibrated:matched": (54.4, 54.0),
               "rejected fit: sales and stock slopes common to a category": (68.5, 69.0)}
    for k, v in sorted(rp_.items()):
        if v["call"] == "wrong" and k not in acc:
            ok("route %s files wrong at 50 or under on both rubrics" % k, v["house"] <= 50 and v["v4"] <= 50,
               "%.1f / %.1f" % (v["house"], v["v4"]))
    for k in acc:
        v = rp_[k]
        hc, vc = ceiling.get(k, (59.7, 61.5))
        ok("accepted row %s at core's price (%s)" % (k, v["call"]), (v["call"] == "right" or k in ceiling)
           and v["house"] <= hc + 1e-9 and v["v4"] <= vc + 1e-9, "%.1f / %.1f" % (v["house"], v["v4"]))
    ok("every stated-band price equals core's numeric price", all(
        abs(v["house"] - v["house_numeric"]) < 1e-6 and abs(v["v4"] - v["v4_numeric"]) < 1e-6 for v in rp_.values()))
    ids = [x["id"] for x in E["results"]]
    ok("effort: results R1 to R7", ids == ["R1", "R2", "R3", "R4", "R5", "R6", "R7"], ids)
    for x in E["results"]:
        key = x["figure"]
        ok("effort: %s's golden is figures.json's %s" % (x["id"], key), F[key] == x["golden"])
    ok("forcing: every rebuild files the golden's call", all(m["answer"] == F["call"] for m in E["forcing"]["golden_family"]))
    ok("forcing: every shortcut files another call", all(m["answer"] != F["call"] for m in E["forcing"]["shortcuts"]))
    ok("forcing: every perturbation holds the call", all(p["answer"] == F["call"] for p in E["forcing"]["perturbations"]))
    print("\n%d failed" % len(BAD))
    for x in BAD:
        print("  FAIL", x)
    return 1 if BAD else 0


if __name__ == "__main__":
    sys.exit(main())
