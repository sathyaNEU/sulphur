#!/usr/bin/env python3
"""Build-stage assertions for ag_task12 architecture 9 (Coralhaven's bid for the Nordbrandt SME lots).

Covers the client's input gates and the bar block R1 to R7, every semantic fork SF1 to SF16 of the design note, the
three stumps' golden-against-hurried distances, the variant battery and forcing perturbations, mess neutrality, the
realism sweep (dates inside the cut-off, identifiers, no em dashes, no answer-key column), each distractor's deletion
test, and the read-back of the golden workbook and submission.md. Every absence assertion carries a positive control
found through the same extractor first.
"""
import csv
import datetime as dt
import io
import json
import os
import re
import shutil
import sys
import tempfile
import zipfile

import openpyxl
import pypdf

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core  # noqa: E402
import estimators as E  # noqa: E402
import packio  # noqa: E402
import world  # noqa: E402

TASK = world.TASK_DIR
TARGET = os.path.join(TASK, "target")
TARGET_ZIP = os.path.join(TASK, "target.zip")
GOLDEN_ZIP = os.path.join(TASK, "golden.zip")
GOLDEN_XLSX = os.path.join(TASK, "golden", world.GOLDEN_XLSX)
SUBMISSION = os.path.join(TASK, "submission.md")
F = json.load(open(os.path.join(HERE, "figures.json")))
EFF = json.load(open(os.path.join(HERE, "effort.json")))
META = json.load(open(os.path.join(TASK, "metadata.json")))
LOTS = list(world.LOTS)
CUTOFF = world.CUTOFF

N = 0


def check(label, cond, detail=""):
    global N
    N += 1
    if not cond:
        print("FAIL [%02d] %s: %s" % (N, label, detail))
        sys.exit(1)
    print("PASS [%02d] %s%s" % (N, label, (" (%s)" % detail) if detail else ""))


def pdf_text(path):
    return re.sub(r"\s+", " ", " ".join(p.extract_text() for p in pypdf.PdfReader(path).pages))


def docx_text(path):
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8")
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", xml))


def csv_rows(name):
    with open(os.path.join(TARGET, name), newline="", encoding="utf-8") as fh:
        rd = csv.reader(fh)
        return next(rd), list(rd)


def parse_date(s):
    s = s.strip()
    if not s:
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%Y-%m"):
        try:
            return dt.datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    return "BAD"


def ecl(l, pd=None, lgd=None, ead=None):
    pd = pd or F["pd_golden"]
    lgd = lgd or F["lgd_golden"]
    ead = ead or F["ead_golden"]
    return pd[l] / 100 * lgd[l] / 100 * ead[l]


def bidset(pd, lgd, ead):
    return [l for l in LOTS if ecl(l, pd, lgd, ead) < F["c_lot"][l]]


def main():
    files = sorted(os.listdir(TARGET))
    TS = pdf_text(os.path.join(TARGET, world.TERM_SHEET))

    # ---------------- input gates and bar block R1 to R7 ----------------
    check("R1 the data room holds 10 or more files, exactly the expected set", files == world.EXPECTED_TARGET_FILES
          and len(files) >= 10, "%d files" % len(files))
    exts = {os.path.splitext(f)[1].lower() for f in files}
    check("R1 two or more file categories", len(set(META["categories"])) >= 2 and len(exts) >= 3,
          "categories %s, extensions %s" % (META["categories"], sorted(exts)))
    counts = packio.counts(TARGET)
    big = [f for f in counts if os.path.getsize(os.path.join(TARGET, f)) > 5e6
           and counts[f]["repeated_ids"] > 0 and counts[f]["status_excluded"] > 0]
    check("R2 two or more large messy CSVs (over 5 MB, repeated ids and voided rows)", len(big) >= 2, ", ".join(big))
    hdr, rows = csv_rows(world.DEFAULTED)
    aud = sum(1 for r in rows if r[5].startswith("AUD "))
    dmy = sum(1 for r in rows if re.match(r"\d\d/\d\d/\d{4}$", r[4]))
    check("R2 mess present: AUD-prefixed amounts and day/month/year dates", aud > 0 and dmy > 0,
          "%d AUD amounts, %d dd/mm/yyyy dates in %s" % (aud, dmy, world.DEFAULTED))
    check("R3 two or more distractors named only in metadata.json",
          sorted(META["distractor_files"]) == sorted(world.DISTRACTOR_FILES) and len(world.DISTRACTOR_FILES) >= 2)
    meta_files = {m["filename"]: m for m in META["files"]}
    check("R4 metadata.json lists every shipped file with source, pull date and license",
          sorted(meta_files) == files and all(m.get("source") and m.get("pull_date") and m.get("license")
                                              for m in meta_files.values()))
    import hashlib
    bad = [f for f in files if hashlib.sha256(open(os.path.join(TARGET, f), "rb").read()).hexdigest()
           != meta_files[f]["sha256"]]
    check("R4 metadata.json hashes match the shipped bytes", not bad, ", ".join(bad) or "18 of 18")
    check("R4 as_of is the setting (term sheet issue, the data room as delivered) and data_cut_off the cut-off",
          META["as_of"] == world.TERM_SHEET_DATE.isoformat() and META["data_cut_off"] == CUTOFF.isoformat(),
          "%s, cut-off %s" % (META["as_of"], META.get("data_cut_off")))
    with zipfile.ZipFile(TARGET_ZIP) as z:
        names = sorted(n for n in z.namelist() if not n.endswith("/"))
        same = all(z.read(n) == open(os.path.join(TARGET, os.path.basename(n)), "rb").read() for n in names)
    check("R5 target.zip carries target/ byte for byte", [os.path.basename(n) for n in names] == files and same)
    leaky = []
    for f in files:
        if f.endswith(".csv"):
            h, _ = csv_rows(f)
            leaky += [f + ":" + c for c in h if re.search(r"is_correct|truth|latent|answer|label|golden|true_", c, re.I)]
    check("R6 no answer-key column in any CSV", not leaky, ", ".join(leaky) or "positive control: %d headers read" % sum(
        len(csv_rows(f)[0]) for f in files if f.endswith(".csv")))
    seq = [f for f in files if f.endswith(".csv") and re.match(r"(id|row|rec)_?0*1$", csv_rows(f)[1][0][0], re.I)]
    check("R6 identifiers are structured, never id_001", not seq)

    # ---------------- realism sweep ----------------
    texts = {}
    for f in files:
        p = os.path.join(TARGET, f)
        texts[f] = pdf_text(p) if f.endswith(".pdf") else docx_text(p) if f.endswith(".docx") else open(
            p, encoding="utf-8").read()
    check("positive control: the extractors read the governing documents",
          "Schedule A" in texts[world.TERM_SHEET] and "pilot" in texts[world.PILOT_MEMO].lower()
          and "Coralhaven" in texts[world.EMAIL])
    dash = [f for f, t in texts.items() if "\u2014" in t]
    sub = open(SUBMISSION, encoding="utf-8").read()
    check("R7 no em dash in any shipped file or the submission", not dash and "\u2014" not in sub, ", ".join(dash))
    date_cols = {world.PANEL: ["review_completed", "default_date"], world.SETTLE: ["period_end"],
                 world.FORWARDS: ["trade_date"], world.VALUATIONS: ["valuation_date"],
                 world.REALISATIONS: ["default_date", "sale_settlement_date"],
                 world.CONSENTS: ["consent_granted", "consent_ended"], world.FEEDLOG: ["delivery_month"],
                 world.PILOT: ["arm_start", "arm_end"], world.DEFAULTED: ["default_date"],
                 world.DEPOSITS: ["month"], world.COMPLAINTS: ["received_date"]}
    late, badfmt, nread = [], [], 0
    for f, cols in date_cols.items():
        h, rr = csv_rows(f)
        for c in cols:
            i = h.index(c)
            for r in rr:
                d = parse_date(r[i])
                if d == "BAD":
                    badfmt.append(f + ":" + c)
                    break
                if d is not None:
                    nread += 1
                    if d > CUTOFF:
                        late.append("%s:%s %s" % (f, c, r[i]))
                        break
    check("realism: no record dated after the 31 March 2027 cut-off", not late and not badfmt,
          "; ".join(late + badfmt) or "%d dates read" % nread)
    h, rr = csv_rows(world.FORWARDS)
    mat_after = sum(1 for r in rr if parse_date(r[3]) > dt.date(2027, 6, 30) and r[6].strip() == "OUTSTANDING")
    check("realism: forward maturities run past completion (the register is a live book)", mat_after > 0,
          "%d contracts mature after 30 June 2027" % mat_after)

    # ---------------- semantic forks ----------------
    check("SF1 FY2028 is 1 July 2027 to 30 June 2028 (term sheet 1.3)", "1 July 2027 to 30 June 2028" in TS)
    check("SF2 lot PD and LGD are facility-limit-weighted means (term sheet 3.1, 3.3)",
          TS.count("facility-limit-weighted mean") + TS.count("facility-limit- weighted mean") >= 2)
    h, rr = csv_rows(world.PANEL)
    flags = {r[h.index("default_in_year")] for r in rr}
    check("SF3 default is the panel's default flag (3.1), a 0/1 column on file",
          "as the credit review panel records default" in TS and flags <= {"0", "1"} and flags == {"0", "1"})
    h, rr = csv_rows(world.FORWARDS)
    new = [r[0] for r in rr if r[6].strip() == "OUTSTANDING" and parse_date(r[2]) > dt.date(2026, 9, 30)]
    check("SF4 hedging is the register run to maturity, nothing new after 30 September 2026 (3.2)",
          "run to their maturity dates" in TS and not new, "%d outstanding trades after 30 Sep 2026" % len(new))
    check("SF5 sale twelve months after default, defaults even over FY2028 (3.3)",
          "twelve months after the default month" in TS and "evenly across the twelve months of FY2028" in TS)
    h, rr = csv_rows(world.REALISATIONS)
    def num(s):
        return float(s.replace("AUD", "").replace(",", "").strip())
    sold = [r for r in rr if r[7].strip() == "SOLD"]
    off = sum(1 for r in sold if abs(num(r[6]) - (0.035 * num(r[5]) + 15000)) > 0.02)
    check("SF6 realisation costs 3.5% of price plus AUD 15,000 (3.3), and the disposals record them so",
          "3.5 percent of the price plus AUD 15,000" in TS and off == 0, "%d sold, %d off the rule" % (len(sold), off))
    check("SF7 LGD is the shortfall below the facility limit, nil floor (3.3)",
          "below its facility limit (nil when proceeds exceed the limit)" in TS
          and all(0 <= F["lgd_golden"][l] < 100 for l in LOTS))
    prof = F["lot_profile"]
    check("SF8 EAD is drawn plus further drawdown, capped at the limit (3.4)",
          "never above its facility limit" in TS and all(prof[l]["drawn_aud_m"] < F["ead_golden"][l] <= prof[l][
              "limit_aud_m"] for l in LOTS),
          "; ".join("%s %.1f<%.1f<=%.1f" % (l, prof[l]["drawn_aud_m"], F["ead_golden"][l], prof[l]["limit_aud_m"])
                    for l in LOTS))
    check("SF9 no LedgerLink data reaches any Coralhaven system in FY2028 (3.5)",
          "no LedgerLink data will reach any Coralhaven system during FY2028" in TS)
    h, rr = csv_rows(world.SETTLE)
    fy27 = [parse_date(r[3]) for r in rr if r[2] == "FY2027"]
    check("SF10 FY2027 settlements run nine months to the cut-off (4.2)",
          "for FY2027 run from 1 July 2026 to the cut-off" in TS and fy27 and max(fy27) <= CUTOFF,
          "%d FY2027 rows, latest %s" % (len(fy27), max(fy27)))
    h, rr = csv_rows(world.TAPE)
    src = {r[h.index("revenue_source")].strip() for r in rr}
    check("SF11 tape revenue is the FY2026 review or onboarding figure (4.2)",
          "the FY2026 review where one exists, otherwise the figure given at onboarding" in TS and len(src) == 2,
          ", ".join(sorted(src)))
    own = {}
    for f, sc in packio.STATUS_COL.items():
        hh, raw = csv_rows(f)
        seen, d, v, k = set(), 0, 0, 0
        for r in raw:
            if r[0] in seen:
                d += 1
                continue
            seen.add(r[0])
            if r[sc].strip() in {"FINAL", "SETTLED", "OUTSTANDING", "SOLD", "PENDING_SALE", "ACTIVE", "ENDED",
                                 "PERFORMING"}:
                k += 1
            else:
                v += 1
        own[f] = {"raw": len(raw), "repeated_ids": d, "status_excluded": v, "kept": k}
    check("SF12 record scoping (4.1) recounted on its own loop equals figures.json", own == F["counts"],
          "panel %(raw)d raw, %(repeated_ids)d repeated, %(status_excluded)d out, %(kept)d kept" % own[world.PANEL])
    check("SF12 statuses on file are only the 4.1 lists", all(
        {r[sc].strip() for r in csv_rows(f)[1]} <= {"FINAL", "SETTLED", "OUTSTANDING", "SOLD", "PENDING_SALE",
                                                     "ACTIVE", "ENDED", "PERFORMING", "VOID_SUPERSEDED",
                                                     "VOID_REVERSED", "VOID_WITHDRAWN", "CANCELLED"}
        for f, sc in packio.STATUS_COL.items()))
    e = {l: ecl(l) for l in LOTS}
    margin = min(abs(F["c_lot"][l] - e[l]) for l in LOTS)
    check("SF13 bid rule strictly below, any number of lots (2.1); no lot sits on its line",
          "is below its FY2028 contribution" in TS and "any number of lots" in TS and margin > 0.05,
          "smallest headroom %.3f AUD M" % margin)
    check("SF13 the call is the strict rule applied lot by lot",
          bidset(F["pd_golden"], F["lgd_golden"], F["ead_golden"]) == F["call_bid"] == ["L2", "L4", "L5", "L6"])
    nv = F["cartesian"]["n_variants"]
    check("SF14 PD specification battery: 14 or more variants", nv[0] >= 14, "%d variants" % nv[0])
    check("SF15 LGD specification battery: 16 or more variants", nv[1] >= 16, "%d variants" % nv[1])
    check("SF16 EAD specification battery: 12 or more variants", nv[2] >= 12, "%d variants" % nv[2])
    check("SF14 SF15 SF16 every variant combination files the same call",
          F["cartesian"]["flips"] == 0 and F["cartesian"]["total"] == nv[0] * nv[1] * nv[2],
          "%d combinations, %d flip" % (F["cartesian"]["total"], F["cartesian"]["flips"]))

    # ---------------- the three stumps ----------------
    for nm in ("pd", "lgd", "ead"):
        b = F["bands"][nm]
        check("%s golden inside its band, band at least 3%% either side" % nm.upper(), all(
            b[l][0] <= F[nm + "_golden"][l] * 0.97 + 1e-12 and b[l][1] >= F[nm + "_golden"][l] * 1.03 - 1e-12
            for l in LOTS))
        out = [l for l in LOTS if not b[l][0] <= F[nm]["hurried"][l] <= b[l][1]]
        check("%s hurried route lands outside the band on four or more lots" % nm.upper(), len(out) >= 4,
              "outside on %s" % ", ".join(out))
        outr = [l for l in LOTS if not b[l][0] <= F[nm]["rigorous"][l] <= b[l][1]]
        check("%s rigorous standard route lands outside the band on four or more lots" % nm.upper(), len(outr) >= 4,
              "outside on %s" % ", ".join(outr))
    lat = F["lattice"]
    for s in ("S1", "S2", "S3"):
        check("stump %s lost alone moves the call" % s, lat[s]["bid"] != F["call_bid"],
              "files %s" % lat[s]["bid"])
        check("stump %s over-corrected alone moves the call" % s, F["routes"][s + "_over"]["bid"] != F["call_bid"],
              "files %s" % F["routes"][s + "_over"]["bid"])
        nm = {"S1": "pd", "S2": "lgd", "S3": "ead"}[s]
        b = F["bands"][nm]
        out1 = [l for l in LOTS if not b[l][0] <= F[nm]["one_fact"][l] <= b[l][1]]
        check("stump %s one-fact fix once named leaves its step's figures outside the band on four or more lots" % s,
              len(out1) >= 4, "outside on %s; call %s" % (", ".join(out1), F["routes"][s + "_one_fact"]["bid"]))
    for k in ("rigorous", "generous", "one_fact", "direct"):
        check("route %s on all three steps moves the call" % k, F["routes"][k]["bid"] != F["call_bid"],
              "files %s" % F["routes"][k]["bid"])
    check("Lot 1 opened by S1 and Lot 3 by S2 and S3", "L1" in lat["S1"]["bid"] and "L3" in lat["S2"]["bid"]
          and "L3" in lat["S3"]["bid"] and "L1" not in F["call_bid"] and "L3" not in F["call_bid"])
    rv = F["review_routes"]
    tf, cn = rv["turnover_fx"], rv["connection_nil"]
    out_t = [l for l in LOTS if not F["bands"]["pd"][l][0] <= tf["pd"][l] <= F["bands"]["pd"][l][1]]
    check("review wrong approach: turnover-scaled FX share leaves the PD band on four or more lots and moves the "
          "call, refuted by its joint z", len(out_t) >= 4 and tf["bid"] != F["call_bid"]
          and abs(tf["joint_z_turnover"]) < 2 < abs(tf["joint_z_revenue"]),
          "outside on %s; files %s; z %.2f vs %.2f" % (", ".join(out_t), tf["bid"], tf["joint_z_turnover"],
                                                      tf["joint_z_revenue"]))
    out_n = [l for l in LOTS if not F["bands"]["ead"][l][0] <= cn["ead"][l] <= F["bands"]["ead"][l][1]]
    check("review wrong approach: connection term at nil leaves the EAD band on four or more lots and moves the "
          "call, refuted by the outage hold-out", len(out_n) >= 4 and cn["bid"] != F["call_bid"]
          and cn["outage_miss"] > 3 * cn["outage_miss_golden"],
          "outside on %s; files %s; outage miss %.4f vs golden %.4f" % (", ".join(out_n), cn["bid"], cn["outage_miss"],
                                                                      cn["outage_miss_golden"]))
    moved = [k for k, v in F["perturbations"].items() if v["bid"] != F["call_bid"]]
    check("forcing perturbations (plus and minus 10%) keep the call", not moved and len(F["perturbations"]) >= 6,
          "%d perturbations" % len(F["perturbations"]))
    fs = F["falsification"]
    check("held-out composite: golden beats reflex, rigorous and unsigned routes",
          fs["golden"] < min(fs["reflex"], fs["rigorous"], fs["unsigned"]),
          "golden %.3f, reflex %.2f, rigorous %.2f, unsigned %.2f" % (fs["golden"], fs["reflex"], fs["rigorous"],
                                                                     fs["unsigned"]))
    f1, f2, f3 = F["s1"]["falsification"], F["s2"]["falsification"], F["s3"]["falsification"]
    check("each step's own hold-out prefers the golden",
          f1["golden"] < min(f1["pooled"], f1["division"], f1["unsigned"])
          and f2["golden"] < min(f2["indexed_haircut"], f2["origination_indexed"])
          and f3["golden"] < min(f3["pilot"], f3["history"], f3["never_connected"]))
    check("mess neutrality: pack figures equal the generator's clean-record figures",
          F["parity_max_relative_drift"] < 1e-9, "drift %.1e" % F["parity_max_relative_drift"])
    m = {r["id"]: r for r in EFF.get("results", [])}
    check("effort.json: five results, each tied to a figures.json key",
          len(m) == 5 and all(r.get("figure") in F for r in m.values() if r.get("figure")))

    # ---------------- distractor deletion ----------------
    src_txt = open(os.path.join(HERE, "packio.py")).read() + open(os.path.join(HERE, "estimators.py")).read()
    check("positive control: the estimators' reader names a primary file", "trade_settlement_statistics" in src_txt
          or world.SETTLE in src_txt or "SETTLE" in src_txt)
    check("no estimator reads a distractor", not any(d in src_txt for d in world.DISTRACTOR_FILES))
    tmp = tempfile.mkdtemp(prefix="ag12_dd_")
    try:
        for f in files:
            if f not in world.DISTRACTOR_FILES:
                shutil.copy2(os.path.join(TARGET, f), tmp)
        w = packio.load(tmp)
        r1, r2, r3 = E.step1_all(w), E.step2_all(w), E.step3_all(w)
        drift = max(abs(r[ "golden"][l] - F[k][l]) / abs(F[k][l])
                    for r, k in ((r1, "pd_golden"), (r2, "lgd_golden"), (r3, "ead_golden")) for l in LOTS)
        check("deleting both distractors leaves every golden figure and the call unchanged",
              drift < 1e-12 and bidset(r1["golden"], r2["golden"], r3["golden"]) == F["call_bid"],
              "drift %.1e" % drift)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # ---------------- read-back: golden workbook and submission ----------------
    with zipfile.ZipFile(GOLDEN_ZIP) as z:
        gx = [n for n in z.namelist() if n.endswith(".xlsx")]
        check("golden.zip carries the one workbook the prompt asks for", [os.path.basename(n) for n in gx] == [
            world.GOLDEN_XLSX])
        wb = openpyxl.load_workbook(io.BytesIO(z.read(gx[0])), data_only=True)
    check("workbook opens on the Bid Call tab", wb.active.title == "Bid Call" and wb.sheetnames[0] == "Bid Call",
          ", ".join(wb.sheetnames))
    cells = [str(c.value) for row in wb["Bid Call"].iter_rows() for c in row if c.value is not None]
    nums = [c.value for row in wb["Bid Call"].iter_rows() for c in row if isinstance(c.value, (int, float))]
    miss = []
    for nm in ("pd_golden", "lgd_golden", "ead_golden"):
        for l in LOTS:
            if not any(abs(x - F[nm][l]) < 1e-9 * max(1, abs(F[nm][l])) for x in nums):
                miss.append("%s %s" % (nm, l))
    check("Bid Call tab carries every golden PD, LGD and EAD at full precision", not miss, ", ".join(miss))
    joined = " ".join(cells)
    check("Bid Call tab files BID and DECLINE as the call does", joined.count("Bid") + joined.count("BID") >= 4
          and ("Decline" in joined or "DECLINE" in joined or "Do not bid" in joined))
    fr = sub.split("## Final Recommendation", 1)[1].split("\n## ", 1)[0]
    check("Final Recommendation names the bid set", "Bid for Lot 2, Lot 4, Lot 5 and Lot 6" in fr
          and "do not bid for Lot 1 and Lot 3" in fr)
    shown = []
    for l, n in zip(LOTS, range(1, 7)):
        seg = fr.split("Lot %d (" % n, 1)[1][:260]
        want = ["%.2f%%" % F["pd_golden"][l], "%.1f%%" % F["lgd_golden"][l], "AUD %.1f million" % F["ead_golden"][l],
                "AUD %.2f million" % F["c_lot"][l]]
        shown += ["%s %s" % (l, x) for x in want if x not in seg]
    check("Final Recommendation figures match figures.json at display precision", not shown, ", ".join(shown))
    check("no ECL figure is asked or graded: the supplementary questions ask PD, LGD and EAD only",
          "expected credit loss by lot" not in sub.lower() and sub.count("\n1. ") >= 1 and "\n4. " not in
          sub.split("## Supplementary Questions", 1)[1].split("\n## ", 1)[0])
    print("checks.py: %d assertions PASS" % N)
    return 0


if __name__ == "__main__":
    sys.exit(main())
