"""The generator's assertions on the cut pack (dataset-generation section 11): the input gates, the design note's
process checks, every fork row of the semantic fork table (SF1 to SF15, each asserted under its own id), the
generator's realism rules (no keyer faster than people key, a recording window that cuts), the stated bands and the
held edges, the thin rows with their room, and the pack's golden against the world's. Reads target/, figures.json,
effort.json, metadata.json and submission.md; runs core.main() on the pack (results.run) and once on the world to
compare. Exit 1 on any FAIL.

    python3 task32/generator/checks.py
"""
import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402
import openpyxl  # noqa: E402
import pandas as pd  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import core  # noqa: E402
import deliver  # noqa: E402
import docs  # noqa: E402
import pack  # noqa: E402
import reader  # noqa: E402
import results  # noqa: E402

TASK = os.path.dirname(HERE)
ROOT = os.path.dirname(TASK)
TARGET = os.path.join(TASK, "target")
GOLDEN = os.path.join(TASK, "golden")
F = json.load(open(os.path.join(HERE, "figures.json"), encoding="utf-8"))
E = json.load(open(os.path.join(HERE, "effort.json"), encoding="utf-8"))
META = json.load(open(os.path.join(TASK, "metadata.json"), encoding="utf-8"))
SUB = open(os.path.join(TASK, "submission.md"), encoding="utf-8").read()
DESKS, KINDS, ND, NK, NB = core.DESKS, core.KINDS, core.ND, core.NK, core.NB
HELD = [d for d in range(ND) if core.REG[d] == "B"]
FAILS, COUNT = [], [0]


def check(label, cond, detail=""):
    COUNT[0] += 1
    print("%s %s%s" % ("PASS" if cond else "FAIL", label, (" (%s)" % (detail,)) if detail != "" else ""))
    if not cond:
        FAILS.append(label)


def pdf_text(name):
    r = subprocess.run(["pdftotext", "-layout", os.path.join(TARGET, name), "-"], capture_output=True, text=True)
    return re.sub(r"\s+", " ", r.stdout)


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def world_dump():
    """core.main() on the world itself, its dump: the stage 2 figures the pack must return."""
    fd, dump = tempfile.mkstemp(suffix=".json")
    os.close(fd)
    old = os.environ.get("CORE_DUMP")
    os.environ["CORE_DUMP"] = dump
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            rc = core.main()
    finally:
        if old is None:
            os.environ.pop("CORE_DUMP", None)
        else:
            os.environ["CORE_DUMP"] = old
    D = json.load(open(dump))
    os.remove(dump)
    return rc, D


def golden_of(Wx, sk=None, cm=None, u27=None):
    C = core.cells(Wx)
    sk = core.s_kind(C) if sk is None else sk
    cm = core.catch_mult(C) if cm is None else cm
    u27 = core.u27_of(Wx, core.curve_joint(Wx)) if u27 is None else u27
    return core.figs(Wx, sk, cm, u27)


def approver_load(led2, W):
    """The checks each approver releases: the most in any sixty minutes from a release (sliding), the most in a clock
    hour, and the busiest sliding hour of the median approver-watch. A check is a payment sent to the second check."""
    ap = pd.factorize(led2["ap"])[0]
    rel, nc = led2["released"].to_numpy(), np.asarray(W["nc"])
    o = np.lexsort((rel, ap))
    A, Rt, C = ap[o], rel[o], nc[o]
    cut = np.r_[0, np.nonzero(np.diff(A))[0] + 1, len(A)]
    slide, clock = [], []
    for a, b in zip(cut[:-1], cut[1:]):
        r, c = Rt[a:b], C[a:b]
        cs = np.r_[0, np.cumsum(c)]
        j = np.searchsorted(r, r + 3600, side="left")
        slide.append(int((cs[j] - cs[:-1]).max()))
        clock.append(int(np.bincount(np.unique(r // 3600, return_inverse=True)[1], weights=c).max()))
    return {"sliding": max(slide), "clock": max(clock), "median_watch": int(np.median(slide)),
            "p95_watch": int(np.percentile(slide, 95))}


def inside_stated(fig, st):
    """Every graded figure of a route inside its stated band, at the blocks' two decimals."""
    return [fid for fid, (g, lo, hi, _) in st.items() if not (lo - 1e-9 <= round(fig[fid], 2) <= hi + 1e-9)]


def main():
    X = results.run(TARGET)
    W, D = X["W"], X["D"]
    st = results.stated_bands(X)
    X["stated"], X["prices"], X["perturb"] = st, results.price_on(X, st), results.perturb(X)
    gcall = sorted(D["golden_call"])
    keep = {}
    reader.read_all(TARGET, keep)
    B, R, V, WR, CD = keep["B"], keep["R"], keep["V"], keep["WR"], keep["CD"]
    world = core.simulate()
    order = np.asarray(pack.plan(world)["ledger"])          # the ledger's row r is the world's batch order[r]
    qs4 = pdf_text(docs.FILES["qs4"])

    # ------------------------------------------------------------ input gates
    files = sorted(f for f in os.listdir(TARGET) if not f.startswith(".") and os.path.getsize(os.path.join(TARGET, f)))
    check("input: ten or more usable files", len(files) >= 10, len(files))
    cats = {"spreadsheet" if f.endswith((".csv", ".xlsx")) else "text" if f.endswith(".pdf") else "other"
            for f in files}
    check("input: two or more file categories", len(cats - {"other"}) >= 2, sorted(cats))
    rows = {f: sum(1 for _ in open(os.path.join(TARGET, f), encoding="utf-8")) - 1 for f in files if f.endswith(".csv")}
    check("input: a CSV of 20,000 rows or more", max(rows.values()) >= 20000, max(rows, key=rows.get))
    pages = {f: (rows[f] + 1) / 55.0 for f in rows if f != max(rows, key=rows.get)}
    check("input: a second large CSV of 10 to 20 printed pages or more", max(pages.values()) >= 10,
          "%s, %d rows, about %d pages" % (max(pages, key=pages.get), rows[max(pages, key=pages.get)],
                                          max(pages.values())))
    dis = META.get("distractor_files") or []
    check("input: two or more distractors, each shipped", len(dis) >= 2 and all(d in files for d in dis), dis)
    read_by_golden = set(pack.FILES.values()) | {docs.FILES["qs4"], docs.FILES["roster"], docs.FILES["bench"]}
    check("input: no distractor is read by the golden", not (set(dis) & read_by_golden))
    check("input: no file name labels a distractor or a trap",
          not [f for f in files if re.search(r"distract|decoy|unused|trap|known_issue|readme", f, re.I)])
    check("input: metadata.json outside target/ with as-of, provenance, pull date and license per file",
          not os.path.exists(os.path.join(TARGET, "metadata.json")) and META.get("as_of") == "2027-04-01"
          and all(f in META["files"] and {"source", "pulled", "license"} <= set(META["files"][f]) for f in files))
    banned = re.compile(r"dictionar|readme|read_me|notes|manifest|field.?guide|schema|glossary|how.?to.?read", re.I)
    sheets = []
    for f in files:
        if f.endswith(".xlsx"):
            sheets += ["%s:%s" % (f, ws) for ws in openpyxl.load_workbook(os.path.join(TARGET, f)).sheetnames]
    check("input: no dictionary, readme, notes or manifest file or sheet", not [x for x in files + sheets
                                                                                if banned.search(x)], sheets)
    r = subprocess.run([sys.executable, os.path.join(ROOT, ".claude", "skills", "reduce-house-fixes", "scripts",
                                                     "audit_containers.py"), "task32"],
                       capture_output=True, text=True, cwd=ROOT)
    check("input: every container through the house writers (audit_containers.py exit 0)", r.returncode == 0,
          (r.stdout.strip().splitlines() or [""])[-1])
    gold = sorted(os.listdir(GOLDEN))
    check("golden: exactly the two files the prompt asks for", gold == sorted(deliver.FILES.values()), gold)

    # ------------------------------------------------------------ the pack returns core's arrays exactly
    for k in ("desk", "H", "ho_s", "L_s", "ha_s", "off_s", "L", "ho", "sb", "n", "nc", "nu", "rb", "F", "P", "U", "half",
              "yr", "run"):
        check("arrays: %s returns exactly, in the ledger's order" % k,
              np.array_equal(np.asarray(W[k]), np.asarray(world[k])[order]))
    wd = np.asarray(world["day"])[order]
    held = np.isin(W["desk"], HELD)
    pairs = set(zip(W["day"][held], wd[held]))
    check("arrays: the maker-days of the held desks return exactly",
          len(pairs) == len(set(W["day"][held])) == len(set(wd[held])))
    pairs = set(zip(W["day"], wd))
    check("arrays: every maker-day returns exactly, Same-day's core's own (%d)" % len(set(wd[~held])),
          len(pairs) == len(set(W["day"])) == len(set(wd)))
    rc, DW = world_dump()
    check("core: core.py on the world still ends CORE PASS level 4", rc == 0)
    gw, gp = DW["golden"], D["golden"]
    check("core: the golden figures on the pack reproduce core.py's on the world to four decimals",
          all(abs(gw[k] - gp[k]) < 5e-5 for k in gw), max(abs(gw[k] - gp[k]) for k in gw))
    check("core: the printed output on the pack is core.py's on the world", X["md5"] == results.OUT_MD5, X["md5"])
    check("core: the generator ran core.py md5 1457bb89609fbf1d2a70b9ada6dcb917, whose output is md5 "
          "b29e11fd276869ff04faa7f5521d7609 (the stage 4 core)",
          X["core_md5"] == "1457bb89609fbf1d2a70b9ada6dcb917" == results.CORE_MD5
          and X["md5"] == "b29e11fd276869ff04faa7f5521d7609", (X["core_md5"], X["md5"]))

    # ------------------------------------------------------------ the design note's process checks
    nc_d = np.bincount(W["desk"], weights=W["nc"], minlength=ND)
    n_d = np.bincount(W["desk"], weights=W["n"], minlength=ND)
    check("process: the checked share is 0.500 within 0.001 at every desk",
          np.all(np.abs(nc_d / n_d - 0.5) <= 0.001), np.round(nc_d / n_d, 4).tolist())
    check("process: every rejection carries one of the three kind codes", set(R["kind"]) <= set(pack.KIND_CODE))
    check("process: every reversal carries one of the three kind codes, in either case",
          set(V["kind"].str.upper()) <= set(pack.KIND_CODE))
    fr = X["fall_ratio"]
    check("process: on the checked half rejections exceed the fall in reversals at every kind",
          np.all(fr > 1) and [round(float(x), 2) for x in fr] == F["rejections_over_fall"],
          [round(float(x), 2) for x in fr])
    cm, cc = X["cm"], X["cc"]
    check("process: the catch share by kind falls from the first to the last release stint, fitted and raw",
          np.all(cm[:, 0] > cm[:, 4]) and np.all(cc[:, 0] > cc[:, 4]))
    led = B.assign(desk=W["desk"], opened=keep["opened"], submitted=keep["submitted"], released=keep["released"],
                   m_on=keep["m_on"], a_on=keep["a_on"])
    hl = led[led["desk"].isin(HELD)]
    g = hl.sort_values("opened").groupby(["maker_id", "watch_date"])
    sizes = g.size()
    first, second = g.nth(0).set_index(["maker_id", "watch_date"]), g.nth(1).set_index(["maker_id", "watch_date"])
    check("process: every maker-day at a held desk is a morning run and an afternoon run on one date",
          bool((sizes == 2).all()), sizes.value_counts().to_dict())
    brk = (second["opened"] - first.loc[second.index, "submitted"]) / 60.0
    check("process: the afternoon run opens after a break once the morning run is submitted (25 to 57 minutes for "
          "nearly all)", bool((brk > 0).all()) and 20 <= np.percentile(brk, 1) and np.percentile(brk, 99) <= 62,
          "%.1f, %.1f and %.1f minutes at the 1st, 50th and 99th percentiles" % tuple(np.percentile(brk, [1, 50, 99])))
    check("process: no file carries a keying time, an hours-on-watch or stint field, a run label or an error count",
          list(B.columns) == ["batch_id", "desk_code", "maker_id", "watch_date", "opened_at", "submitted_at",
                              "payments", "sent_to_second_check", "released_by", "released_at"]
          and not [c for f in files if f.endswith(".csv")
                   for c in pd.read_csv(os.path.join(TARGET, f), nrows=0).columns
                   if re.search(r"keyed_at|keying|stint|hours_on|morning|afternoon|error_count|wrong|wait|check_time"
                                r"|checking", c, re.I)])
    sub_h = (hl["submitted"] - hl["m_on"]) / 3600.0
    check("process: no batch at a held desk is submitted in the first stint of its watch", bool((sub_h >= 2.0).all()),
          "earliest %.2f hours" % sub_h.min())
    e = world["e"]
    course = [list(np.argsort(-e[d, k])) for d in range(ND) for k in range(NK)]
    check("process: the world's error rate follows the course over the stints at every desk and kind",
          all(o[0] == 4 and o[-1] == 1 for o in course))
    check("process: the fitted surfacing shares are within 0.03 of the world's", np.all(np.abs(X["sk"] - core.S0) <= 0.03),
          np.round(X["sk"], 3).tolist())
    gap = led["released"] - led["submitted"]
    check("process: every batch is released after it is submitted, none at its submit second", bool((gap > 0).all()),
          "%.1f, %.1f and %.1f minutes at the 1st, 50th and 99th percentiles" % tuple(np.percentile(gap / 60.0,
                                                                                              [1, 50, 99])))
    sub_s, ha_s = keep["submitted"] - keep["m_on"], keep["released"] - keep["a_on"]
    grid = {"open on a quarter hour of the maker's watch": int(((keep["opened"] - keep["m_on"]) % 900 == 0).sum()),
            "are submitted on a stint edge of it": int((sub_s % core.STINT == 0).sum()),
            "are released on a stint edge of the approver's": int((ha_s % core.STINT == 0).sum())}
    check("process: no more than one batch in 500 sits on a grid (%s)" % "; ".join("%d %s" % (v, k)
                                                                                   for k, v in grid.items()),
          all(v <= len(B) / 500 for v in grid.values()), len(B))
    rb_stamps = np.minimum(NB - 1, ha_s // core.STINT)
    check("process: the release stint read from the shipped stamps on the approver's clock is core's on every batch",
          np.array_equal(rb_stamps, np.asarray(world["rb"])[order]))

    # ------------------------------------------------------------ the realism rules (dataset-generation 7 and 8)
    rate = W["n"] / W["L"]
    check("realism: no maker keys faster than one payment in 15 seconds in any batch (240 an hour)", rate.max() <= 240,
          "%.0f an hour at most, %d batches over 150, the median %.0f" % (rate.max(), int((rate > 150).sum()),
                                                                          np.median(rate)))
    lo_ = led.sort_values(["maker_id", "watch_date", "opened"])
    nxt = lo_.groupby(["maker_id", "watch_date"])["opened"].shift(-1)
    check("realism: a maker's batches on one watch never overlap", bool(((nxt - lo_["submitted"]).dropna() >= 0).all()))
    m_off = led["maker_id"] + "|" + led["watch_date"]
    off_of = dict(zip(WR["staff_id"] + "|" + WR["watch_date"], reader.seconds(WR["clocked_off"])))
    a_off = (led["released_by"] + "|" + led["watch_date"]).map(off_of)
    check("realism: every batch opens after its maker's clock-on and is submitted before the clock-off, and every "
          "release falls before its approver's clock-off",
          bool((led["opened"] >= led["m_on"]).all() and (led["submitted"] < m_off.map(off_of)).all()
               and (led["released"] < a_off).all()))
    last = pd.concat([pd.DataFrame({"k": m_off, "t": led["submitted"]}),
                      pd.DataFrame({"k": led["released_by"] + "|" + led["watch_date"], "t": led["released"]})])
    last = last.groupby("k")["t"].max()
    tail = (pd.Series(off_of)[last.index] - last) / 60.0
    check("realism: no clock-off sits on the person's last stamp (a clock-off follows it by %.1f to %.1f minutes)"
          % (tail.min(), tail.max()), bool((tail > 0).all()))
    rel = pd.Series(keep["released"], index=B["batch_id"])
    rel_day = (pd.Timestamp(pack.EPOCH) + pd.to_timedelta(V["batch_id"].map(rel).to_numpy(), unit="s")).normalize()
    vb = pd.to_datetime(V["booked_on"]).to_numpy() - rel_day.to_numpy()
    vb = pd.Series(pd.to_timedelta(vb))
    # ---- the approvers (the coordinator's ruling of 2026-12-06): one approver a maker-day, one maker at a time
    led2 = led.assign(md=led["maker_id"] + "|" + led["watch_date"], ap=led["released_by"] + "|" + led["watch_date"])
    check("approvers: every run of a maker-day goes to one approver", bool((led2.groupby("md")["ap"].nunique() == 1).all()))
    clash = 0
    for ap, g_ in led2.sort_values(["ap", "submitted"]).groupby("ap", sort=False):
        if g_["md"].nunique() < 2:
            continue
        sub_, rel_, md_ = g_["submitted"].to_numpy(), g_["released"].to_numpy(), g_["md"].to_numpy()
        for i in range(len(sub_)):
            other = (md_ != md_[i]) & (sub_ < rel_[i]) & (sub_[i] < rel_)
            clash += int(other.sum())
    check("approvers: no approver holds two makers' batches between submit and release at once", clash == 0, clash)
    wr_ = WR.assign(k=WR["staff_id"] + "|" + WR["watch_date"])
    check("approvers: each person works one watch a day at most", not wr_["k"].duplicated().any())
    roles = WR.groupby("staff_id")["role"].nunique()
    check("approvers: no person is both a maker and an approver", bool((roles == 1).all()))
    load = approver_load(led2, W)
    check("approvers: the most checks any approver releases in one hour, measured (%d in a sliding hour, %d in a clock "
          "hour; the busiest hour of the median approver-watch %d)" % (load["sliding"], load["clock"],
                                                                      load["median_watch"]), load["sliding"] > 0)
    hc = openpyxl.load_workbook(os.path.join(TARGET, docs.FILES["headcount"]))["Headcount"]
    rows_hc = {(r[0], r[1]): (r[2], r[3]) for r in hc.iter_rows(min_row=5, values_only=True) if r and r[0]}
    wrd = WR.assign(desk=WR["desk_code"].map(dict(zip(CD["desk_code"], CD["desk"]))), ym=WR["watch_date"].str[:7])
    got = wrd.groupby(["ym", "desk", "role"])["staff_id"].nunique().unstack("role").fillna(0).astype(int)
    check("approvers: the headcount workbook's makers and approvers agree with the watch register, desk by month",
          all(rows_hc.get(k) == (int(v["maker"]), int(v["approver"])) for k, v in got.iterrows())
          and len(rows_hc) == len(got))
    check("realism: every reversal is booked within 60 days of release, inside the export (a cut, never a clamp)",
          bool(vb.dt.days.between(0, 60).all()) and V["booked_on"].max() <= "2027-03-31",
          "latest booking %s, longest %d days" % (V["booked_on"].max(), vb.dt.days.max()))
    last = V["booked_on"].value_counts().sort_index()
    check("realism: no pile of bookings on the export's last days", last.iloc[-5:].max() <= last.median(),
          "last day %s holds %d against a median day of %d" % (last.index[-1], last.iloc[-1], last.median()))
    check("mess: reversals booked twice under one payment reference", F["reversals_booked_twice"] > 0,
          F["reversals_booked_twice"])
    y25 = B["watch_date"].str[:4] == "2025"
    check("mess: two desk codes for Tax and statutory in 2025", {"TAX", "TXS"} <= set(B.loc[y25, "desk_code"]))
    check("mess: kind codes in two spellings", (V["kind"] != V["kind"].str.upper()).any())
    check("mess: submit times past midnight on the late crews' long watches",
          (B["submitted_at"].str[:10] > B["watch_date"]).sum() > 0,
          int((B["submitted_at"].str[:10] > B["watch_date"]).sum()))
    sweep = [qs4]
    for f in files:
        p = os.path.join(TARGET, f)
        if f.endswith(".xlsx"):
            sweep += [str(c) for ws in openpyxl.load_workbook(p).worksheets for row in ws.iter_rows(values_only=True)
                      for c in row if isinstance(c, str)]
        elif f.endswith(".csv") and rows[f] < 5000:
            sweep.append(open(p, encoding="utf-8").read())
    never = re.compile(r"fatigu|tired|vigilan|alertness|time on task|after the meal|post.?lunch|overtime stint|"
                       r"settling in|surfac|go unnoticed|never reversed|understat|keying time|error rate|"
                       r"seconds (?:a|per) payment|time to check|checking time|check takes|waiting time", re.I)
    hits = sorted({m.group(0) for t in sweep for m in never.finditer(t)})
    check("never filed: no sentence on fatigue, the course of a watch, surfacing or the keying time", not hits, hits)

    # ------------------------------------------------------------ the plans and the QS-4 sentences, as filed
    def plan(name, cols):
        ws = openpyxl.load_workbook(os.path.join(TARGET, name)).worksheets[0]
        got = {}
        for row in ws.iter_rows(values_only=True):
            if row and row[0] in DESKS:
                got[row[0]] = [float(x) for x in row[1:1 + cols]]
        return np.array([got[m] for m in DESKS])
    check("pinning: the roster plan files the 2027 keying shares by stint the golden uses",
          np.allclose(plan(docs.FILES["roster"], NB), core.W27K))
    check("pinning: the bench plan files the 2027 release shares by stint the golden uses",
          np.allclose(plan(docs.FILES["bench"], NB), core.W27R))
    for key in ("s2", "made", "s3", "s4", "s5", "s5r", "s6"):
        check("pinning: QS-4 carries its filed sentence %s verbatim" % key, norm(docs.LITERAL[key]) in qs4)

    # ------------------------------------------------------------ the semantic fork table
    up_k = np.stack([np.bincount(W["desk"], weights=W["U"][:, k] + W["P"][:, k], minlength=ND) for k in range(NK)], 1)
    left = 1000 * (up_k / X["sk"][None, :]).sum() / W["n"].sum()
    rev_hub = 1000 * up_k.sum() / W["n"].sum()
    check("SF1 a wrong payment is every one released wrong, reversed or not: QS-4 2.1 filed, no file counts them, and "
          "what left (%.2f) exceeds the reversals (%.2f)" % (left, rev_hub),
          "whether or not it is later reversed or recovered" in qs4 and left > rev_hub
          and abs(left - D["golden"]["left_2026"]) < 1e-9)
    check("SF2 leaving is released, a later recovery still left: QS-4 2.1 filed, no recovery field in any file",
          "reversed or recovered" in qs4 and not [c for f in files if f.endswith(".csv")
                                                  for c in pd.read_csv(os.path.join(TARGET, f), nrows=0).columns
                                                  if re.search(r"recover", c, re.I)])
    check("SF3 per 1,000 keyed at the desk: QS-4 3.1 filed, the golden's base is the ledger's payments",
          norm(docs.LITERAL["s3"]) in qs4 and int(B["payments"].astype(int).sum()) == int(W["n"].sum()))
    starts = []
    for name in (docs.FILES["roster"], docs.FILES["bench"]):
        ws = openpyxl.load_workbook(os.path.join(TARGET, name)).worksheets[0]
        starts.append(str(ws["A2"].value).startswith("Applies from 1 January 2027."))
    glide = [k for k, v in X["prices"].items() if "a glide from today's reversals" in k]
    check("SF4 2027 runs from 1 January under both plans: each plan's start date filed, and every glide from "
          "today's reversals files a wrong call", all(starts) and glide and not any(X["prices"][k]["right"]
                                                                                 for k in glide), len(glide))
    check("SF5 the second check in 2027 is the hashed half: QS-4 5.1 filed and the ledger's half is 0.500",
          norm(docs.LITERAL["s5"]) in qs4 and core.Q == 0.5 and abs(W["nc"].sum() / W["n"].sum() - 0.5) < 0.001)
    check("SF6 a kind of error is the one three-code list both files use: QS-4 2.3 filed, both files on it",
          "one list, used alike by the release bench and by payment investigations" in qs4
          and set(R["kind"]) == set(V["kind"].str.upper()) == set(pack.KIND_CODE))
    check("SF7 a stint is two hours from clock-on, the fifth holding time past the tenth hour: QS-4 4.1 filed, and the "
          "release stint read that way returns core's", norm(docs.LITERAL["s4"]) in qs4
          and np.array_equal(W["rb"], np.asarray(world["rb"])[order]))
    past = W["ha_s"] >= 10 * 3600
    Wp = {k: (np.asarray(v)[~past] if isinstance(v, np.ndarray) and len(v) == len(past) else v) for k, v in W.items()}
    Cp = core.cells(Wp)
    gp7 = core.figs(W, core.s_kind(Cp), core.catch_mult(Cp), core.u27_of(W, core.curve_joint(W)))
    out7 = inside_stated(gp7, st)
    mv = max(st, key=lambda f_: abs(gp7[f_] - D["golden"][f_]))
    check("SF7 time past the tenth hour left out of the three rates (%d batches): the pair holds and every graded "
          "figure stays in its stated band (the largest move %s, %.2f to %.2f)" % (
              int(past.sum()), mv, D["golden"][mv], gp7[mv]), not out7 and results.top2(gp7) == gcall, out7)
    on_edge = W["ha_s"] % core.STINT == 0
    edge = on_edge & (W["ha_s"] // core.STINT <= NB - 1)        # at the tenth hour the earlier stint is the fifth too
    We = dict(W, rb=np.where(edge, W["rb"] - 1, W["rb"]))
    ge = golden_of(We)
    moved_digit = [f_ for f_ in st if round(ge[f_], 2) != round(D["golden"][f_], 2)]
    check("SF7 an edge second put in the earlier stint (%d releases on an edge second, %d of them between two stints): "
          "no stated digit moves" % (int(on_edge.sum()), int(edge.sum())),
          not moved_digit and results.top2(ge) == gcall, moved_digit)
    spec = X["spec"]
    lat = {core.corelib._key(k.split("+")): v for k, v in spec["lattice"].items()}
    cfigs, _ = core.corelib._figures(spec, lat)
    fam_out = [f["id"] for f in cfigs if [v for v in f["family"]
                                         if not (st[f["id"]][1] - 1e-9 <= round(v, 2) <= st[f["id"]][2] + 1e-9)]]
    adm = D["admitted"]
    adm_out = {n: inside_stated(r, st) for n, r in adm.items()}
    check("SF8 keying even inside a window, against leaning late or early by up to 0.15: the battery's late-leaning "
          "window and the two rebuilds leaning early and late by 0.15 file one pair and land every graded figure "
          "inside its stated band", not fam_out and F["battery"]["edge"] > 0 and F["rebuilds_edge"] > 0
          and not adm_out["keying leaning early by 0.15"] and not adm_out["keying leaning late by 0.15"], fam_out)
    check("SF9 one course for the hub: free per desk and partially pooled strengths (the battery), stint rates desk by "
          "desk with the kinds apart and all three records fitted together (admitted at stage 4), same pair, inside "
          "every band", not fam_out and F["battery"]["variants"] == 50 and not [
              n for n in ("stint rates desk by desk, kinds apart", "all three records, one shape, kinds apart",
                          "all three records, stint rates desk by desk") if adm_out[n]])
    check("admitted at stage 4: core.py runs five rebuilds, each one convention moved with the golden's others",
          sorted(adm) == sorted(["keying leaning early by 0.15", "keying leaning late by 0.15",
                                 "stint rates desk by desk, kinds apart", "all three records, one shape, kinds apart",
                                 "all three records, stint rates desk by desk"]), sorted(adm))
    for n, r in adm.items():
        check("admitted at stage 4: %s files the golden's pair" % n, results.top2(r) == gcall, results.top2(r))
        check("admitted at stage 4: %s lands every graded figure inside its stated band (stated value against stated "
              "edges, inclusive)" % n, not adm_out[n], adm_out[n])
    check("SF10 surfacing by kind: by kind and desk, halfway, cells and cells shrunk are in the battery, same pair, "
          "inside every band", not fam_out)
    rev = {m: F["direct_reversals_per_1000"][m] for m in DESKS}
    top = sorted(DESKS, key=lambda m: -rev[m])
    check("SF11 the pair with the most reversals today is Suppliers and Payroll (%.2f and %.2f, the next %.2f)"
          % (rev[top[0]], rev[top[1]], rev[top[2]]), top[:2] == ["Suppliers", "Payroll"]
          and rev[top[1]] - rev[top[2]] > 0.5)
    m26 = W["yr"] == 2
    ub26 = np.bincount(W["desk"][m26], weights=W["U"][m26, 0], minlength=ND) / np.bincount(
        W["desk"][m26], weights=W["nu"][m26], minlength=ND)
    u27 = core.u27_of(W, core.curve_joint(W))
    r26 = u27[3, 0] / ub26[3]
    lo12, hi12 = F["tax_slips_2027_over_2026_band"]
    check("SF12 the rate to date is 2024 to 2026; read on 2026 alone Tax's slips run at %.4f, inside the stated band "
          "%.2f to %.2f" % (r26, lo12, hi12), lo12 <= round(r26, 2) <= hi12)
    made = 1000 * u27 / core.s_kind(core.cells(W))
    today = made * (1 - core.Q * X["catch_today"])
    call_today = sorted(sorted(DESKS, key=lambda m: -today[DESKS.index(m)].sum())[:2])
    check("SF13 the bench in 2027 is the bench plan; the bench as it is today files the same pair", call_today == gcall,
          call_today)
    a_on, m_on = keep["a_on"], keep["m_on"]
    for name, rb_alt in (("the maker's watch at submit", np.minimum(NB - 1, (keep["submitted"] - m_on) // core.STINT)),
                         ("the approver's watch at submit", np.minimum(NB - 1, np.maximum(keep["submitted"] - a_on, 0)
                                                                         // core.STINT))):
        gm = golden_of(dict(W, rb=rb_alt.astype(int)))
        out_m = inside_stated(gm, st)
        check("SF14 the release stint is the approver's watch at release (QS-4 4.1 and 5.1, `released_at` and the "
              "watch register); read on %s instead (%d batches move a stint) every graded figure stays in its band "
              "and the pair holds" % (name, int((rb_alt != W["rb"]).sum())), not out_m and results.top2(gm) == gcall,
              out_m)
    cm27 = core.W27R[3] @ cm[0]
    lv27 = u27[3, 0] * (1 - core.Q * cm27)
    lvt = core.ubar(W)[3, 0] * (1 - core.Q * X["catch_today"][3, 0])
    lo15, hi15 = F["tax_slips_2027_over_2026_band"]
    check("SF15 Tax's keying slips are the slips made (QS-4 2.2: a desk's errors are all of them unless stated as "
          "leaving); read as slips leaving the ratio is "
          "%.2f, outside %.2f to %.2f, and the 2.2 sentence closes it" % (lv27 / lvt, lo15, hi15),
          norm(docs.LITERAL["made"]) in qs4 and not (lo15 <= round(lv27 / lvt, 2) <= hi15)
          and abs(u27[3, 0] / core.ubar(W)[3, 0] - D["golden"]["tax_slips_2027_over_2026"]) < 1e-12)

    # ------------------------------------------------------------ stated bands, held edges, thin rows
    comp = [("left_2026", "**%.2f per 1,000 payments keyed** (band **%.2f to %.2f**)"),
            ("tax_slips_2027_over_2026", "**%.2f times** their rate to date (band **%.2f to %.2f**)")]
    for fid, pat in comp:
        g_, lo, hi, _ = st[fid]
        check("blocks: component %s states %.2f (%.2f to %.2f)" % (fid, g_, lo, hi), pat % (g_, lo, hi) in SUB)
    lines = 0
    for d, m in enumerate(DESKS):
        for what, fid in (("made", "made_2027_d%d" % d), ("leaving", "leaving_2027_d%d" % d)):
            g_, lo, hi, _ = st[fid]
            lines += ("%s, %s: %.2f (band %.2f to %.2f)." % (m, what, g_, lo, hi)) in SUB
    for d in results.FOUR:
        for k in KINDS:
            if "leaving_%s_d%d" % (k, d) in core.UNGRADED:
                continue
            g_, lo, hi, _ = st["leaving_%s_d%d" % (k, d)]
            lines += ("%s, %s: %.2f (band %.2f to %.2f)." % (DESKS[d], results.CELL_KIND[k], g_, lo, hi)) in SUB
    check("blocks: every ask line states its golden and band as the stated bands give them (21 asks)", lines == 21,
          lines)
    supp = SUB.split("## Supplementary Questions")[1].split("## Critical Components")[0]
    thin_txt = [("%s, judgement errors:" % DESKS[int(f_[-1])], "%.2f" % F["by_kind_reported"][DESKS[int(f_[-1])]][
        "judgement"]["value"]) for f_ in core.UNGRADED]
    check("blocks: the Supplementary block states no figure, range or bound for the three thin judgement cells",
          not [t for t in thin_txt if t[0] in supp or t[1] in supp]
          and not [u for u in F["by_kind_reported"].values() for x in u["judgement"]["rebuilds"] if "%.2f" % x in supp])
    stp = SUB.split("## Step-by-Step")[1]
    check("blocks: the Step-by-Step carries the three thin judgement figures with their ranges and reversal counts",
          all("%.2f" % v["judgement"]["value"] in stp and "%d" % v["judgement"]["reversals_unchecked"] in stp
              and "%.2f to %.2f" % tuple(v["judgement"]["rebuilds"]) in stp for v in F["by_kind_reported"].values()))
    check("blocks: no stump answer block before the runs", "How is each model stumped" not in SUB)
    nb = D["bands"]
    for fid, sides in D["bands_held"].items():
        ok_ = ("below" not in sides or st[fid][1] >= nb[fid][0] - 1e-12) and (
            "above" not in sides or st[fid][2] <= nb[fid][1] + 1e-12)
        check("held edge: %s stated %.2f to %.2f, each held edge rounded toward the golden (exact %.4f to %.4f)" % (
            fid, st[fid][1], st[fid][2], nb[fid][0], nb[fid][1]), ok_)
    check("held edges: core holds one edge, Tax and statutory's made below; an edge run out to a rebuild admitted at "
          "stage 4 is not a held edge (%d edges run out)" % sum(len(v) for v in D["bands_ran"].values()),
          {f_: sorted(v) for f_, v in D["bands_held"].items()} == {"made_2027_d3": ["below"]}
          and sum(len(v) for v in D["bands_ran"].values()) == 14)
    check("thin row: Tax and statutory's made stated 11.29, 10.90 to 11.46 (held below, run out above)",
          tuple(st["made_2027_d3"][:3]) == (11.29, 10.9, 11.46), st["made_2027_d3"][:3])
    thin = E["thin_rows"]
    er = thin["easier route (Tax's direct against Payroll's reflex)"]
    check("thin row: the easier route row holds above 0 (%.2f)" % er, er > 0)
    sep = thin["falsification separation (the nearest rival's error over the golden's)"]
    check("thin row: the falsification check separates the golden from the nearest rival by 3 times or more (%.2f, "
          "%s)" % (sep, thin["falsification, the nearest rival"]), sep >= 3.0)
    rp = E["reprice"]
    check("thin row: the dearest swept family stays at 45 or under on both rubrics",
          rp["max_house"] <= 45 and rp["max_v4"] <= 45, "%.1f and %.1f" % (rp["max_house"], rp["max_v4"]))
    check("reprice: all %d swept settings of the %d families file a wrong call" % (rp["settings"], rp["families"]),
          rp["settings"] == 464 and rp["families"] == 55 and rp["right"] == 0)
    named = [k for k in ("the reflex route", "S1 lost", "S2 lost", "generous", "calibrated", "hedge", "cutoff",
                         "S1 one-fact shortcut", "S2 one-fact shortcut", "S1 over-corrected", "S2 over-corrected")]
    worst = max(max(X["prices"][k]["house"], X["prices"][k]["v4"]) for k in named)
    check("reprice: every named wrong route at 45 or under on both rubrics, every one a wrong call",
          worst <= 45 and not any(X["prices"][k]["right"] for k in named), "dearest %.1f" % worst)
    check("perturbation: each fitted input moved 20 per cent holds the pair",
          all(sorted(p["answer"]) == gcall for p in X["perturb"]), len(X["perturb"]))
    check("lattice: each stump dropped alone moves the call, and both dropped files a third pair",
          len({tuple(F["lattice"][k]["call"]) for k in ("S1", "S2", "S1+S2")} | {tuple(gcall)}) == 4)
    nc_c, nu_c, U_c, P_c, F_c = core.cells(W)
    fall_d = (U_c * core._rat(nc_c, nu_c)[:, :, None] - P_c).sum(1)          # desk x kind, over the release stints
    check("footprint: the surfacing share is not only in the deciding desks (the fall in reversals is under the "
          "rejections at all six desks, every kind)", bool((fall_d < F_c.sum(1)).all()),
          np.round(F_c.sum(1) / fall_d, 2).tolist())
    ke = np.asarray(D["keying_effect"]["golden"])
    check("footprint: the roster moves every held desk's keying (the 2027 effect is a fifth or more off one at every "
          "held desk, to two decimals)", all(round(abs(ke[d] - 1), 2) >= 0.2 for d in HELD), np.round(ke, 3).tolist())
    print("%s: %d checks, %d FAIL" % ("PASS" if not FAILS else "FAIL", COUNT[0], len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
