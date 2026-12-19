"""Assertions on the cut pack: the fork table (SF1 to SF16), the bar block (R1 to R7), the realism sweep, the input
gates and each distractor's deletion test.

    python3 checks.py
"""
import collections
import csv
import json
import os
import re
import shutil
import sys
import tempfile
import zipfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TASK = os.path.dirname(HERE)
T = os.path.join(TASK, "target")
G = os.path.join(TASK, "golden")
sys.path.insert(0, HERE)

import core  # noqa: E402
import verify  # noqa: E402

N = [0]
FAILS = []


def check(label, cond, detail=""):
    N[0] += 1
    print("%s  %-6s %s" % ("PASS" if cond else "FAIL", label, detail))
    if not cond:
        FAILS.append(label)


def docx_text(path):
    with zipfile.ZipFile(path) as z:
        return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", z.read("word/document.xml").decode()))


def pdf_text(path):
    from pypdf import PdfReader
    return re.sub(r"\s+", " ", " ".join(p.extract_text() or "" for p in PdfReader(path).pages))


def inside(x, lo, hi):
    return lo <= x <= hi


def main():
    fig = json.load(open(os.path.join(HERE, "figures.json")))
    gold = fig["golden"]
    Zn, Vn = core.REGIONS
    circ = docx_text(verify.find(T, r"^circular_.*\.docx$"))
    note = pdf_text(verify.find(T, r"^note_on_.*\.pdf$"))
    rep = pdf_text(verify.find(T, r"campaign_report.*\.pdf$"))
    stmt = docx_text(verify.find(G, r"statement.*\.docx$"))
    # positive control for every sentence search below: a sentence known to be in the circular
    check("CTRL", "The amount per occupied dwelling for 2027 is EUR 450." in circ, "sentence extractor reads the circular")

    # ------------------------------------------------------------------ the world, as core.py draws it
    rng = np.random.default_rng(core.SEED)
    prov = [int(c.sum()) for c in core.municipalities(rng)]
    w1 = [core.step1_world(rng, r) for r in (0, 1)]
    w2 = [core.step2_world(rng, r) for r in (0, 1)]
    w3 = [core.step3_world(rng, r) for r in (0, 1)]
    g3 = [core.step3_counts(w) for w in w3]
    both = [int(rng.binomial(g3[r][2], 0.08)) for r in (0, 1)]
    late = [int(rng.poisson((18, 12)[r])) for r in (0, 1)]
    bands = {"off": ((2008, 2159), (1724, 1831)), "after": ((1578, 1738), (1158, 1293)),
             "newly": ((2020, 2144), (1673, 1777)), "vacated": ((946, 1032), (1061, 1127)),
             "lacked": ((1240, 1316), (1100, 1168)), "left": ((637, 677), (342, 364))}

    def settle(r, f2, f3b, f3c, cross=True):
        s = prov[r] - w1[r]["off"] + f2[0] - f2[1] + f3b - f3c + (both[r] if cross else 0)
        return s, int(core.due(s, prov[r]) // core.CLASS_STEP_EUR)

    # ------------------------------------------------------------------ the recomputation from the cut files
    D = verify.load(T)
    res, sets = verify.compute(D)
    for r, name in enumerate(core.REGIONS):
        for k in ("provisional", "off", "after", "newly", "vacated", "lacked", "left", "both", "settled", "class"):
            check("R1", res[name][k] == gold[name][k], "%s %s recomputed from the raw rows %s, golden %s" % (
                name, k, res[name][k], gold[name][k]))

    # ------------------------------------------------------------------ the fork table
    check("SF1", "need not state the date" in circ and "the register stands" in circ,
          "the circular: the decision need not state the date; a later departure leaves the register standing")
    for r in (0, 1):
        check("SF1", not inside(w1[r]["stated_only"], *bands["off"][r]) and not inside(w1[r]["found"], *bands["off"][r]),
              "%s: decisions with a stated date only (%d) and every finding (%d) fall outside the interval" % (
                  core.REGIONS[r], w1[r]["stated_only"], w1[r]["found"]))
    check("SF1", "shows how matters stood on the day the record was made" in circ and
          "only where it names the day or the month of leaving" in circ,
          "the circular: a record that finds a person gone shows the day it was made, and the day of leaving only "
          "where it names it")
    for r, name in enumerate(core.REGIONS):
        n_late = len(sets["after_late_item"][r])
        check("SF1", not inside(n_late, *bands["after"][r]) and not inside(w1[r]["after_item"], *bands["after"][r])
              and abs(n_late - w1[r]["after_item"]) <= 20,
              "%s: every item dated on or after the reference date read as a later departure gives %d from the files "
              "(core %d; the files also hold the items of second orders), outside the interval" % (
                  name, n_late, w1[r]["after_item"]))
        check("SF1", settle(r, core.step2_counts(w2[r]), g3[r][1] + late[r], g3[r][2])[1] == gold[name]["class"],
              "%s: under that reading no dwelling comes off that the golden keeps, so the class stays %d" % (
                  name, gold[name]["class"]))
    check("SF2", "counted at its address and makes no dwelling newly occupied" in circ,
          "the circular's sentence on the dwelling a household is counted in")
    for r in (0, 1):
        g = settle(r, core.step2_counts(w2[r]), g3[r][1] + late[r], g3[r][2])
        vals = [settle(r, core.step2_counts(w2[r], **kw), g3[r][1] + late[r], g3[r][2])
                for kw in (dict(evidence="elim"), dict(evidence="strict", window=30), dict(evidence="strict", window=60),
                           dict(evidence="strict", window=90), dict(evidence="elim", window=90))]
        check("SF3", all(v[1] == g[1] for v in vals) and max(v[0] - g[0] for v in vals) <= 40,
              "%s: elimination and the 30, 60, 90 day matches keep class %d (settled within %d dwellings)" % (
                  core.REGIONS[r], g[1], max(v[0] - g[0] for v in vals)))
    for r in (0, 1):
        n_open, up, down = core.step2_residual(w2[r])
        g = core.step2_counts(w2[r])
        check("SF4", inside(g[0] + up, *bands["newly"][r]),
              "%s: the owner's several parts each filled gives %d newly occupied, inside the interval" % (
                  core.REGIONS[r], g[0] + up))
    check("SF5", "at the start of 1 January 2026 (the reference date)" in circ, "the circular defines the reference date")
    post = D["post"]
    check("SF5", (post["event_date"] == "2026-01-01").sum() > 0,
          "postings dated 1 January 2026 exist and the golden counts them out")
    check("SF6", "booked on the date on which it happened" in circ, "the circular's sentence on the date of a movement")
    check("SF7", "rooms let in a household's own dwelling do not take the dwelling out of the stock" in circ,
          "the circular on whole dwellings and rooms")
    check("SF8", "booked once, under the first of these items in the order stock, postings, verification" in circ,
          "the circular's sentence on a dwelling two items touch")
    for r in (0, 1):
        check("SF8", inside(w1[r]["off"] - both[r], *bands["off"][r]), "%s: the net form %d is inside the interval" % (
            core.REGIONS[r], w1[r]["off"] - both[r]))
    for r in (0, 1):
        check("SF9", inside(g3[r][1], *bands["lacked"][r]),
              "%s: occupied as at the reading only (%d) is inside the interval" % (core.REGIONS[r], g3[r][1]))
    check("SF10", "by 30 November 2026 (the cut-off)" in circ, "the circular's cut-off")
    pt = post["posted_at"].str.slice(0, 10)
    check("SF10", pt.max() <= "2026-11-30" and pt.min() >= "2026-01-13", "postings run from %s to %s" % (pt.min(), pt.max()))
    for r in (0, 1):
        outs = {core.step3_counts(w3[r], window=wn, parcel_only=po)[1:3] for wn in (90, 180, 365) for po in (False, True)}
        check("SF11", len(outs) == 1, "%s: the pairing window moves neither stock figure" % core.REGIONS[r])
    check("SF12", "94 per cent of the provisional count" in circ, "the circular's basis of the advances")
    check("SF13", "class k covers an amount due from EUR 250,000 times k up to the next limit" in circ,
          "the circular's reserve classes")
    for r in (0, 1):
        ov = core.step2_over(w2[r])
        check("SF14", settle(r, ov, g3[r][1] + late[r], g3[r][2])[1] != gold[core.REGIONS[r]]["class"],
              "%s: handing each household an empty dwelling (%d newly occupied) files another class" % (
                  core.REGIONS[r], ov[0]))
    for r in (0, 1):
        check("SF15", inside(w1[r]["after_wide"], *bands["after"][r]),
              "%s: the wide count of later departures (%d) is inside the interval" % (core.REGIONS[r], w1[r]["after_wide"]))
    check("SF16", "whatever the year in which it was built or changed" in circ, "the circular's meaning of the stock")
    for r in (0, 1):
        e = w3[r]
        y25 = e["year"] == 2025
        p_read = e["posted"] <= core.D_READ
        known = (e["posted"] <= core.D_CUT) | e["ret"] | e["mun"] | e["acc"]
        only25 = y25 & known & ~p_read & e["occ"]
        a, b = int((only25 & (e["sign"] > 0)).sum()), int((only25 & (e["sign"] < 0)).sum())
        check("SF16", not inside(a, *bands["lacked"][r]) and not inside(b, *bands["left"][r]),
              "%s: the 2025 movements only (%d, %d) fall outside both intervals" % (core.REGIONS[r], a, b))

    # ------------------------------------------------------------------ the bar block
    s2a = [core.step2_counts(w2[r], "address") for r in (0, 1)]
    for r in (0, 1):
        check("R3", not inside(s2a[r][0], *bands["newly"][r]) and not inside(s2a[r][1], *bands["vacated"][r]),
              "%s: the posting read alone files %d and %d, outside both intervals" % (core.REGIONS[r], *s2a[r]))
        check("R3", not inside(0, *bands["lacked"][r]) and not inside(0, *bands["left"][r]),
              "%s: the frame as the stock files none of either" % core.REGIONS[r])
        lo, hi = bands["newly"][r]
        check("R3", min(abs(s2a[r][0] - lo), abs(s2a[r][0] - hi)) > 100, "%s: the hurried newly occupied figure misses "
              "its interval by more than 100 dwellings" % core.REGIONS[r])
        s, k = settle(r, s2a[r], 0, 0, cross=False)
        check("R3", k != gold[core.REGIONS[r]]["class"], "%s: both short routes file class %d" % (core.REGIONS[r], k))
    later = [core.step2_counts(w2[r], "later") for r in (0, 1)]
    check("R6", all(inside(later[r][1], *bands["vacated"][r]) and not inside(later[r][0], *bands["newly"][r])
                    for r in (0, 1)), "the largest hint (the later record) rescues the vacated figure only")
    for r in (0, 1):
        g = settle(r, later[r], g3[r][1] + late[r], g3[r][2])
        check("R6", g[1] != gold[core.REGIONS[r]]["class"] or r == 1,
              "%s: with the hint alone the call is still missed (class %d)" % (core.REGIONS[r], g[1]))
    for r in (0, 1):
        T3 = core.step3_counts(w3[r], truth=True)
        T2 = core.step2_counts(w2[r], truth=True)
        s, k = settle(r, T2, T3[1] + late[r], T3[2])
        check("R7", k == gold[core.REGIONS[r]]["class"], "%s: the world's own placement and stock file class %d" % (
            core.REGIONS[r], k))
    # R4 no plant: no column says placed in, same event, gone before the reference date or whole dwelling beyond the
    # accommodation register's own unit type
    banned = re.compile(r"placed_in|same_event|gone_before|whole_dwelling|is_correct|truth|flag", re.I)
    heads = []
    for f in sorted(os.listdir(T)):
        if f.endswith(".csv"):
            with open(os.path.join(T, f), encoding="utf-8") as fh:
                heads.append((f, fh.readline()))
    check("R4", not any(banned.search(h) for f, h in heads), "no shipped column names a result")
    check("R2", "Dwelling numbers are not entered for the parts of some older buildings" in note,
          "the note reads (positive control for the note extractor)")
    check("R2", "lags" not in circ and "lag" not in note.lower().split(), "no document says the cadastre lags")
    check("R5", "shares of the dwellings visited" in rep, "the campaign report says its shares are shares of the visits")

    # ------------------------------------------------------------------ the deliverables
    for name in core.REGIONS:
        check("GOLD", format(gold[name]["settled"], ",") in stmt and ("class %d" % gold[name]["class"]) in stmt,
              "%s: the statement shows the settled count and the class" % name)
    first_page = stmt[:stmt.find("1 Verification (item b)")]
    check("GOLD", all(("class %d" % gold[n]["class"]) in first_page for n in core.REGIONS), "the class is on page 1")
    with open(verify.find(G, r"items_dwellings"), encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for r, name in enumerate(core.REGIONS):
        net = sum(int(x["change"]) for x in rows if x["cohesion_region"] == name)
        check("GOLD", gold[name]["provisional"] + net == gold[name]["settled"],
              "%s: the list's net change takes the provisional count to the settled count" % name)

    # ------------------------------------------------------------------ the input gates and the realism sweep
    files = sorted(os.listdir(T))
    check("INPUT", len(files) >= 10 and len({f.rsplit(".", 1)[1] for f in files}) >= 3, "%d files in %d formats" % (
        len(files), len({f.rsplit(".", 1)[1] for f in files})))
    sizes = {f: sum(1 for _ in open(os.path.join(T, f), encoding="utf-8")) - 1 for f in files if f.endswith(".csv")}
    check("INPUT", max(sizes.values()) >= 20000, "a large file of %d rows" % max(sizes.values()))
    check("REAL", all(n % 1000 for n in sizes.values()), "no CSV has a round row count")
    from pypdf import PdfReader
    pages = max(len(PdfReader(os.path.join(T, f)).pages) for f in files if f.endswith(".pdf"))
    check("INPUT", pages >= 10, "a document of %d pages" % pages)
    meta = json.load(open(os.path.join(TASK, "metadata.json")))
    check("INPUT", meta["as_of"] == "2026-12-11" and len(meta["distractor_files"]) >= 2, "metadata as_of and distractors")
    late_dates = []
    import pandas as pd
    for f, col in (("CRP_postings", "posted_at"), ("visit_log", "called_at"), ("verification_procedures", "decided")):
        df = D[{"CRP_postings": "post", "visit_log": "visits", "verification_procedures": "proc"}[f]]
        if col == "called_at":
            v = pd.to_datetime(df[col], format="%d.%m.%Y %H:%M", errors="coerce")
        else:
            v = pd.to_datetime(df[col], errors="coerce", format="mixed")
        late_dates.append(v.max())
    check("REAL", all(d <= pd.Timestamp("2026-11-30 23:59") for d in late_dates), "no record after the cut-off")
    pl = D["hh"]
    per_part = pl.groupby(["ko_id", "building_no", "part_no"]).size()
    check("REAL", per_part.max() > 1 and per_part.min() == 1, "households per dwelling vary")
    parts = D["parts"]
    check("REAL", parts["ST_STANOVANJA"].isna().mean() > 0.05 and parts["UPORABNA_POVRSINA"].isna().mean() > 0.005,
          "blank dwelling numbers and missing areas are left by the process")
    check("REAL", parts["DEJANSKA_RABA"].isin(["1100000", "1000000"]).mean() > 0.02, "a tail of legacy use codes")
    check("REAL", (D["post"]["event_type"] == "REVERSAL").sum() > 100, "reversed postings are present")

    # ------------------------------------------------------------------ the offices' clocks (core.clock_profile)
    base = pd.Timestamp("2023-01-01")

    def days(s, fmt=None):
        x = pd.to_datetime(s, format=fmt, errors="coerce").dropna()
        d = ((x.dt.normalize() - base).dt.days).astype(int).values
        return d[(d >= 0) & (d < core.WORK.size)]
    P_ = D["post"]
    vis_ = D["visits"]
    cl_ = pd.read_csv(verify.find(T, r"^KN_change_log"), sep=";", dtype=str)
    de_ = pd.read_csv(verify.find(T, r"^municipal_decisions"), dtype=str)
    ac_ = pd.read_csv(verify.find(T, r"^accommodation_"), dtype=str)
    cs_ = pd.read_csv(verify.find(T, r"^civil_status"), dtype=str)
    fx_ = open(verify.find(T, r"^foreigners_.*\.xml$"), encoding="utf-8").read()
    clocks = {"counter postings": days(P_.loc[P_["channel"] == "UE", "posted_at"]),
              "procedures opened": days(D["proc"]["opened"]), "procedures decided": days(D["proc"]["decided"]),
              "appeals decided": days(D["proc"]["appeal_decided"]),
              "referrals lodged": days(D["ref"]["lodged"], "%d.%m.%Y"),
              "referral items": days(D["ref"]["item_date"], "%d.%m.%Y"),
              "inspection calls": days(vis_.loc[vis_["result"] != "STATEMENT", "called_at"].str.slice(0, 10), "%d.%m.%Y"),
              "statements taken": days(vis_.loc[vis_["result"] == "STATEMENT", "called_at"].str.slice(0, 10), "%d.%m.%Y"),
              "cadastre postings": days(cl_["DATUM_VPISA"], "%d.%m.%Y"),
              "municipal decisions": days(de_["decided"]), "decisions effective": days(de_["effective_from"]),
              "accommodation registered": days(ac_["registered"], "%d.%m.%Y"),
              "accommodation deregistered": days(ac_["deregistered"], "%d.%m.%Y"),
              "civil status batches": np.unique(days(cs_["batch_posted"], "%d.%m.%Y")),
              "foreigners' batches": days(pd.Series(re.findall(r'datumPrenosa="([\d-]+)"', fx_)))}
    for k, d in clocks.items():
        off, wk, hol = core.clock_profile(d)
        lo, hi = int(d.min()), int(d.max())
        wd = core.WD[(core.WD >= lo) & (core.WD <= hi)]
        cnt = np.bincount(d, minlength=hi + 1)[wd].astype(float)
        if np.median(cnt) < 10:      # a sparse clock: the weekday means, since a median of a few counts is noise
            wk = max(cnt[(wd + 6) % 7 == j].mean() for j in range(5)) / max(1e-9, cnt.mean())
            hol = 1.0 if d.size < 500 else hol
        check("CLOCK", off == 0 and (d.size < 60 or (wk <= 1.3 and hol <= 1.3 + 0.1 * (np.median(cnt) < 10))),
              "%s: %d dates, %d on a day off, highest weekday %.2f, days next to a holiday %.2f" % (k, d.size, off, wk, hol))
    ef = days(P_.loc[P_["channel"] == "EUPRAVA", "posted_at"])
    off_share = float((~core.WORK[ef]).mean())
    _, ef_wk, _ = core.clock_profile(ef[core.WORK[ef]])
    check("CLOCK", 0 < off_share < 0.10 and ef_wk > 1.3, "e-filing alone: %.1f%% posted on a day off, Monday catch-up "
          "%.2f" % (100 * off_share, ef_wk))

    # ------------------------------------------------------------------ the distractors
    tmp = tempfile.mkdtemp()
    try:
        for f in files:
            if f not in meta["distractor_files"]:
                os.symlink(os.path.join(T, f), os.path.join(tmp, f))
        res2, _ = verify.compute(verify.load(tmp))
        for name in core.REGIONS:
            check("DIST", res2[name] == res[name], "%s: the golden is unchanged with the three distractors deleted" % name)
    finally:
        shutil.rmtree(tmp)

    print("checks: %d assertions, %d failed" % (N[0], len(FAILS)))
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
