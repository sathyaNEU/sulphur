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
    for k in ("desk", "L", "H", "ho", "n", "nc", "nu", "rb", "F", "P", "U", "half", "yr", "run"):
        check("arrays: %s returns exactly, in the ledger's order" % k,
              np.array_equal(np.asarray(W[k]), np.asarray(world[k])[order]))
    wd = np.asarray(world["day"])[order]
    held = np.isin(W["desk"], HELD)
    pairs = set(zip(W["day"][held], wd[held]))
    check("arrays: the maker-days of the held desks return exactly",
          len(pairs) == len(set(W["day"][held])) == len(set(wd[held])))
    rc, DW = world_dump()
    check("core: core.py on the world still ends CORE PASS level 4", rc == 0)
    gw, gp = DW["golden"], D["golden"]
    check("core: the golden figures on the pack reproduce core.py's on the world to four decimals",
          all(abs(gw[k] - gp[k]) < 5e-5 for k in gw), max(abs(gw[k] - gp[k]) for k in gw))
    check("core: the printed output on the pack is the stage 2 output", X["md5"] == results.OUT_MD5, X["md5"])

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
    led = B.assign(desk=W["desk"], opened=keep["opened"], submitted=keep["submitted"], m_on=keep["m_on"])
    hl = led[led["desk"].isin(HELD)]
    g = hl.sort_values("opened").groupby(["maker_id", "watch_date"])
    sizes = g.size()
    first, second = g.nth(0).set_index(["maker_id", "watch_date"]), g.nth(1).set_index(["maker_id", "watch_date"])
    check("process: every maker-day at a held desk is a morning run and an afternoon run on one date",
          bool((sizes == 2).all()), sizes.value_counts().to_dict())
    check("process: the afternoon run opens when the morning run is submitted",
          bool((second["opened"] == first.loc[second.index, "submitted"]).all()))
    check("process: no file carries a keying time, an hours-on-watch or stint field, a run label or an error count",
          list(B.columns) == ["batch_id", "desk_code", "maker_id", "watch_date", "opened_at", "submitted_at",
                              "payments", "sent_to_second_check", "released_by"]
          and not [c for f in files if f.endswith(".csv")
                   for c in pd.read_csv(os.path.join(TARGET, f), nrows=0).columns
                   if re.search(r"keyed_at|keying|stint|hours_on|morning|afternoon|error_count|wrong", c, re.I)])
    sub_h = (hl["submitted"] - hl["m_on"]) / 60.0
    check("process: no batch at a held desk is submitted in the first stint of its watch", bool((sub_h >= 2.0).all()),
          "earliest %.2f hours" % sub_h.min())
    e = world["e"]
    course = [list(np.argsort(-e[d, k])) for d in range(ND) for k in range(NK)]
    check("process: the world's error rate follows the course over the stints at every desk and kind",
          all(o[0] == 4 and o[-1] == 1 for o in course))
    check("process: the fitted surfacing shares are within 0.02 of the world's", np.all(np.abs(X["sk"] - core.S0) <= 0.02),
          np.round(X["sk"], 3).tolist())

    # ------------------------------------------------------------ the realism rules (dataset-generation 7 and 8)
    rate = W["n"] / W["L"]
    check("realism: no maker keys more in an hour than people key (at most 150 payments an hour in any batch)",
          rate.max() <= 150, "%.0f an hour at most" % rate.max())
    lo_ = led.sort_values(["maker_id", "watch_date", "opened"])
    nxt = lo_.groupby(["maker_id", "watch_date"])["opened"].shift(-1)
    check("realism: a maker's batches on one watch never overlap", bool(((nxt - lo_["submitted"]).dropna() >= 0).all()))
    m_off = led["maker_id"] + "|" + led["watch_date"]
    off_of = dict(zip(WR["staff_id"] + "|" + WR["watch_date"], reader.minutes(WR["clocked_off"])))
    check("realism: every batch opens after its maker's clock-on and is submitted before the clock-off",
          bool((led["opened"] >= led["m_on"]).all() and (led["submitted"] <= m_off.map(off_of)).all()))
    rel = pd.Series(keep["submitted"], index=B["batch_id"])
    rel_day = (pd.Timestamp(pack.EPOCH) + pd.to_timedelta(V["batch_id"].map(rel).to_numpy(), unit="m")).normalize()
    vb = pd.to_datetime(V["booked_on"]).to_numpy() - rel_day.to_numpy()
    vb = pd.Series(pd.to_timedelta(vb))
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
                       r"settling in|surfac|go unnoticed|never reversed|understat|keying time|error rate", re.I)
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
    for key in ("s2", "made", "s3", "s4", "s5", "s6"):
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
    check("SF7 a stint is two hours from clock-on: QS-4 4.1 filed, and the release stint read that way returns "
          "core's", norm(docs.LITERAL["s4"]) in qs4 and np.array_equal(W["rb"], np.asarray(world["rb"])[order]))
    spec = X["spec"]
    lat = {core.corelib._key(k.split("+")): v for k, v in spec["lattice"].items()}
    cfigs, _ = core.corelib._figures(spec, lat)
    fam_out = [f["id"] for f in cfigs if [v for v in f["family"]
                                         if not (st[f["id"]][1] - 1e-9 <= round(v, 2) <= st[f["id"]][2] + 1e-9)]]
    check("SF8 keying even inside a window: the late-leaning window is in the battery, which files one pair and "
          "lands every graded figure inside its stated band", not fam_out and F["battery"]["edge"] > 0, fam_out)
    check("SF9 one course for the hub: free per desk and partially pooled strengths are in the battery, same pair, "
          "inside every band", not fam_out and F["battery"]["variants"] == 50)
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
    check("SF12 the rate to date is 2024 to 2026; read on 2026 alone Tax's slips run at %.4f, the same %.2f" % (
        r26, F["tax_slips_2027_over_2026"]), round(r26, 2) == F["tax_slips_2027_over_2026"])
    made = 1000 * u27 / core.s_kind(core.cells(W))
    today = made * (1 - core.Q * X["catch_today"])
    call_today = sorted(sorted(DESKS, key=lambda m: -today[DESKS.index(m)].sum())[:2])
    check("SF13 the bench in 2027 is the bench plan; the bench as it is today files the same pair", call_today == gcall,
          call_today)
    a_on, m_on = keep["a_on"], keep["m_on"]
    rb_m = np.minimum(NB - 1, np.floor((keep["submitted"] - m_on) / 120.0 + 1e-9)).astype(int)
    Wm = dict(W, rb=rb_m)
    gm = golden_of(Wm)
    out_m = inside_stated(gm, st)
    check("SF14 the release stint is the approver's watch at release (QS-4 4.1 and 5.1 with the watch register); "
          "read on the maker's watch instead (%d batches move a stint) every graded figure stays in its band and the "
          "pair holds" % int((rb_m != W["rb"]).sum()), not out_m and results.top2(gm) == gcall, out_m)
    cm27 = core.W27R[3] @ cm[0]
    lv27 = u27[3, 0] * (1 - core.Q * cm27)
    lvt = core.ubar(W)[3, 0] * (1 - core.Q * X["catch_today"][3, 0])
    lo15, hi15 = F["tax_slips_2027_over_2026_band"]
    check("SF15 Tax's keying slips are counted where they are made (QS-4 2.2); read as slips leaving the ratio is "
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
            g_, lo, hi, _ = st["leaving_%s_d%d" % (k, d)]
            lines += ("%s, %s: %.2f (band %.2f to %.2f)." % (DESKS[d], results.CELL_KIND[k], g_, lo, hi)) in SUB
    check("blocks: every ask line states its golden and band as the stated bands give them", lines == 24, lines)
    check("blocks: no stump answer block before the runs", "How is each model stumped" not in SUB)
    check("held edge: Suppliers missed warnings stated low edge at or above 0.5187", st["leaving_warning_d0"][1] >= 0.5187,
          st["leaving_warning_d0"][1])
    check("held edge: Suppliers made stated low edge at or above 9.094", st["made_2027_d0"][1] >= 9.094,
          st["made_2027_d0"][1])
    check("held edge: Payroll keying slips stated high edge at or below 4.366", st["leaving_slip_d1"][2] <= 4.366,
          st["leaving_slip_d1"][2])
    thin = E["thin_rows"]
    check("thin row: the easier route row holds by 0.10 or more", thin["easier route (Tax's direct against Payroll's "
                                                                     "reflex)"] >= 0.10,
          thin["easier route (Tax's direct against Payroll's reflex)"])
    rp = E["reprice"]
    check("thin row: the dearest swept family stays at 45 or under on both rubrics",
          rp["max_house"] <= 45 and rp["max_v4"] <= 45, "%.1f and %.1f" % (rp["max_house"], rp["max_v4"]))
    check("reprice: all %d swept settings of the %d families file a wrong call" % (rp["settings"], rp["families"]),
          rp["settings"] == 461 and rp["families"] == 55 and rp["right"] == 0)
    named = [k for k in ("the reflex route", "S1 lost", "S2 lost", "generous", "calibrated", "hedge", "cutoff",
                         "S1 one-fact shortcut", "S2 one-fact shortcut", "S1 over-corrected", "S2 over-corrected")]
    worst = max(max(X["prices"][k]["house"], X["prices"][k]["v4"]) for k in named)
    check("reprice: every named wrong route at 45 or under on both rubrics, every one a wrong call",
          worst <= 45 and not any(X["prices"][k]["right"] for k in named), "dearest %.1f" % worst)
    check("perturbation: each fitted input moved 20 per cent holds the pair",
          all(sorted(p["answer"]) == gcall for p in X["perturb"]), len(X["perturb"]))
    check("lattice: each stump dropped alone moves the call, and both dropped files a third pair",
          len({tuple(F["lattice"][k]["call"]) for k in ("S1", "S2", "S1+S2")} | {tuple(gcall)}) == 4)
    check("footprint: the surfacing share is not only in the deciding desks (the fall in reversals is under the "
          "rejections at all six desks, slips)", all(
              (W["U"][W["desk"] == d, 0] * W["nc"][W["desk"] == d] / W["nu"][W["desk"] == d]).sum()
              - W["P"][W["desk"] == d, 0].sum() < W["F"][W["desk"] == d, 0].sum() for d in range(ND)))
    check("footprint: the roster moves every held desk's keying (the 2027 effect is off one at every held desk)",
          all(abs(F["keying_effect"][DESKS[d]] - 1) >= 0.2 for d in HELD), F["keying_effect"])
    print("%s: %d checks, %d FAIL" % ("PASS" if not FAILS else "FAIL", COUNT[0], len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
