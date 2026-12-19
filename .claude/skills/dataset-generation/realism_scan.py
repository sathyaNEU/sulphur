#!/usr/bin/env python3
"""Generator signs in a cut pack: the tells the client's reviewers quoted when they returned a task as generated
data (guidelines/client/send-backs-2026-12-19.md): round row counts, exact round baselines in the documents, every
unit holding the same number of rows, clocks with no gaps, large files with nothing missing, and textbook-normal
amounts. Real exports have none of these by accident.

    python3 .claude/skills/dataset-generation/realism_scan.py taskNN          # target/ of the build
    python3 .claude/skills/dataset-generation/realism_scan.py taskNN --json   # machine-readable
    python3 .claude/skills/dataset-generation/realism_scan.py taskNN --asof 2026-12-19

It also carries the reviewer's analysis of 2026-12-19: records or file stamps dated after the as-of day (metadata.json
`as_of`, else today; never later than the submission), identifiers that fail their check digit (ISIN), standardised
indices where a reading belongs, one column mixing date formats, golden files with blank or late metadata, and a
document that declares a shipped file out of scope.

Exit 1 on any FAIL. A FAIL is fixed in the generator (the process that writes the file), never by trimming rows.
"""
import datetime as dt
import glob
import json
import os
import re
import sys

import numpy as np
import pandas as pd

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
ROUND_WORDS = re.compile(
    r"\b(\d{1,3}(?:,000)+|\d+000|\d+\.0 ?(?:thousand|million|k))\s+(?:[A-Za-z-]+\s+){0,2}(rows|records|sessions|events|audits|extracts|"
    r"parcels|baskets|tickets|households|dwellings|transactions|claims|accounts|samples|readings|meters|bays)\b", re.I)
EXACT_BASELINE = re.compile(r"\b(exactly|precisely)\s+\d[\d,]*(\.0+)?\b", re.I)
AMOUNT_COL = re.compile(r"(amount|cost|value|price|load|kwh|mwh|volume|duration|minutes|hours|spend|revenue|flow|"
                        r"conc|rent|income|balance|qty|quantity)", re.I)


def rows_out(path, df, out):
    name = os.path.relpath(path)
    n = len(df)
    if n >= 2000 and n % 1000 == 0:
        out.append(("FAIL", name, "round row count %d (real exports are not cut at round numbers)" % n))
    elif n >= 1000 and n % 100 == 0:
        out.append(("WARN", name, "row count %d is a multiple of 100" % n))
    # uniform counts per unit
    for c in df.columns:
        s = df[c]
        if s.dtype == object or str(s.dtype).startswith("int"):
            k = s.nunique(dropna=True)
            if 3 <= k <= 400 and n >= 300 and k < n / 5:
                vc = s.value_counts()
                if vc.max() == vc.min():
                    out.append(("FAIL", name, "every %s holds exactly %d rows (%d units)" % (c, vc.max(), k)))
                elif vc.std() / max(vc.mean(), 1e-9) < 0.01:
                    out.append(("WARN", name, "%s row counts nearly identical across %d units" % (c, k)))
    # missingness
    if n >= 5000 and df.shape[1] >= 8 and not df.isna().any().any() and not (df.astype(str) == "").any().any():
        out.append(("WARN", name, "%d rows by %d columns with no missing value anywhere" % (n, df.shape[1])))
    # clocks
    for c in df.columns:
        if not re.search(r"(time|date|_at$|^ts$|timestamp|period|hour)", c, re.I) or n < 1000:
            continue
        t = pd.to_datetime(df[c], errors="coerce", utc=True, format="mixed")
        if t.notna().mean() < 0.9:
            continue
        u = np.sort(t.dropna().drop_duplicates().astype("int64").to_numpy())
        if len(u) < 500:
            continue
        d = np.diff(u)
        if len(d) == 0:
            continue
        mode = pd.Series(d).mode().iloc[0]
        if mode > 0 and (d == mode).mean() > 0.999 and t.duplicated().sum() == 0:
            out.append(("FAIL", name, "%s is a gapless regular clock (%d stamps, one step, no gap or repeat)" % (c, len(u))))
    # textbook-normal amounts
    for c in df.columns:
        if not AMOUNT_COL.search(c):
            continue
        x = pd.to_numeric(df[c], errors="coerce").dropna()
        if len(x) < 2000 or (x <= 0).mean() > 0.01:
            continue
        sk = float(((x - x.mean()) ** 3).mean() / (x.std() ** 3 + 1e-12))
        ku = float(((x - x.mean()) ** 4).mean() / (x.std() ** 4 + 1e-12))
        if abs(sk) < 0.15 and abs(ku - 3) < 0.3:
            out.append(("WARN", name, "%s is symmetric and normal-shaped (skew %.2f, kurtosis %.2f); positive "
                        "amounts in operations are skewed" % (c, sk, ku)))



ISIN = re.compile(r"\b([A-Z]{2})([A-Z0-9]{9})(\d)\b")
OUT_OF_SCOPE = re.compile(r"(out[- ]of[- ]scope|outside (the )?scope|not (to be )?used|excluded|disregard\w*)[^.\n]{0,120}"
                          r"\b[\w-]+\.(csv|xlsx|json|jsonl|ndjson|db|sqlite|pdf|docx|tsv|xml|txt)\b|"
                          r"\b[\w-]+\.(csv|xlsx|json|jsonl|ndjson|db|sqlite|pdf|docx|tsv|xml|txt)\b[^.\n]{0,120}"
                          r"(out[- ]of[- ]scope|outside (the )?scope|not (to be )?used|is excluded|are excluded)", re.I)
DATE_TOKEN = re.compile(r"\b(20\d\d)-(\d\d)-(\d\d)\b")


def isin_ok(code):
    digits = "".join(str(int(c, 36)) for c in code[:-1])
    total, dbl = 0, True
    for ch in reversed(digits):
        d = int(ch) * (2 if dbl else 1)
        total += d // 10 + d % 10
        dbl = not dbl
    return (10 - total % 10) % 10 == int(code[-1])


def asof_day(d, argv):
    if "--asof" in argv:
        return dt.date.fromisoformat(argv[argv.index("--asof") + 1][:10])
    try:
        a = json.load(open(os.path.join(d, "metadata.json"))).get("as_of")
        if a:
            return min(dt.date.fromisoformat(str(a)[:10]), dt.date.today())
    except Exception:
        pass
    return dt.date.today()


def table_extra(path, df, asof, out):
    name = os.path.relpath(path)
    for c in df.columns:
        s = df[c]
        if s.dtype == object:
            v = s.dropna().astype(str)
            if len(v) >= 50 and re.search(r"(date|time|_at$|^ts$|period|day)", str(c), re.I):
                iso = v.str.match(r"^\d{4}-\d\d-\d\d").mean()
                dayfirst = v.str.match(r"^\d{1,2}[/.]\d{1,2}[/.]\d{2,4}").mean()
                if iso > 0.02 and dayfirst > 0.02:
                    out.append(("WARN", name, "%s mixes ISO and day-first dates (%.0f%% / %.0f%%): real exports change "
                                "format at a dated cutover, never row by row" % (c, 100 * iso, 100 * dayfirst)))
            if len(v) and v.str.fullmatch(r"[A-Z]{2}[A-Z0-9]{9}\d").mean() > 0.5:
                bad = [x for x in v.unique()[:5000] if not isin_ok(x) or re.search(r"0{6,}", x)]
                if bad:
                    out.append(("FAIL", name, "%s holds %d identifiers that fail the ISIN check digit or are filler "
                                "(e.g. %s)" % (c, len(bad), bad[0])))
        if re.search(r"(date|time|_at$|^ts$|timestamp|period|day)", str(c), re.I):
            t = pd.to_datetime(s, errors="coerce", format="mixed")
            if t.notna().mean() > 0.8:
                late = t[t.dt.date > asof] if hasattr(t, "dt") else []
                if len(late):
                    out.append(("FAIL", name, "%s has %d records dated after the as-of day %s (latest %s): records "
                                "cannot come from the future" % (c, len(late), asof, str(late.max())[:10])))
        if pd.api.types.is_numeric_dtype(s) and re.search(r"(index|_idx$|^idx|z_?score|standardi[sz]ed|anomaly)", str(c), re.I):
            x = s.dropna()
            if len(x) >= 200 and abs(x.mean()) < 0.1 and abs(x.std() - 1) < 0.1:
                out.append(("WARN", name, "%s is a standardised index (mean %.2f, sd %.2f): ship the reading in its "
                            "physical unit, as the publisher does" % (c, x.mean(), x.std())))


def container_meta(path, asof, golden, out):
    name = os.path.relpath(path)
    meta = {}
    try:
        if path.endswith(".docx"):
            import docx
            cp = docx.Document(path).core_properties
            meta = {"author": cp.author, "created": cp.created, "modified": cp.modified}
        elif path.endswith(".xlsx"):
            import openpyxl
            pr = openpyxl.load_workbook(path, read_only=True).properties
            meta = {"author": pr.creator, "created": pr.created, "modified": pr.modified}
        elif path.endswith(".pptx"):
            import pptx
            cp = pptx.Presentation(path).core_properties
            meta = {"author": cp.author, "created": cp.created, "modified": cp.modified}
        elif path.endswith(".pdf"):
            from pypdf import PdfReader
            info = PdfReader(path).metadata or {}
            raw = str(info.get("/CreationDate") or "")
            m = re.search(r"D:(\d{4})(\d\d)(\d\d)", raw)
            meta = {"author": info.get("/Author"), "created": dt.datetime(int(m.group(1)), int(m.group(2)),
                                                                          int(m.group(3))) if m else None}
    except Exception:
        return
    if not meta:
        return
    for k in ("created", "modified"):
        v = meta.get(k)
        if v is not None and hasattr(v, "date") and v.date() > asof:
            out.append(("FAIL", name, "file %s date %s is after the as-of day %s" % (k, v.date(), asof)))
    if golden and not (meta.get("author") or "").strip():
        out.append(("FAIL", name, "golden file with blank author metadata (the reviewer flagged blank answer-file "
                    "metadata); set the analyst's name through writers/postprocess.py"))
    if golden and meta.get("created") is None and not path.endswith(".pdf"):
        out.append(("FAIL", name, "golden file with no created date"))

def read_table(path):
    try:
        if path.endswith((".csv", ".tsv", ".txt")):
            sep = "\t" if path.endswith(".tsv") else None
            return pd.read_csv(path, sep=sep, engine="python", dtype=None, on_bad_lines="skip")
        if path.endswith((".jsonl", ".ndjson")):
            return pd.read_json(path, lines=True)
    except Exception:
        return None
    return None


def doc_text(path):
    try:
        if path.endswith(".pdf"):
            from pypdf import PdfReader
            return "\n".join((p.extract_text() or "") for p in PdfReader(path).pages)
        if path.endswith(".docx"):
            import docx
            return "\n".join(p.text for p in docx.Document(path).paragraphs)
        if path.endswith(".xlsx"):
            import openpyxl
            wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
            return "\n".join(" ".join(str(v) for v in r if v is not None) for ws in wb.worksheets
                             for r in ws.iter_rows(values_only=True))
        if path.endswith((".md", ".txt", ".json", ".xml", ".html")):
            return open(path, encoding="utf-8", errors="ignore").read()
    except Exception:
        return ""
    return ""


def scan(task, argv=()):
    d = task if os.path.isdir(task) else os.path.join(REPO, task)
    tgt = os.path.join(d, "target")
    out = []
    if not os.path.isdir(tgt):
        return [("SKIP", task, "no target/ yet (the scan runs on the cut pack)")]
    asof = asof_day(d, list(argv))
    gold = os.path.join(d, "golden")
    for path in sorted(glob.glob(os.path.join(gold, "**", "*"), recursive=True)):
        if not os.path.isdir(path):
            container_meta(path, asof, True, out)
    for path in sorted(glob.glob(os.path.join(tgt, "**", "*"), recursive=True)):
        if os.path.isdir(path):
            continue
        container_meta(path, asof, False, out)
        df = read_table(path)
        if df is not None and len(df):
            rows_out(path, df, out)
            table_extra(path, df, asof, out)
        txt = doc_text(path)
        for m in OUT_OF_SCOPE.finditer(txt or ""):
            out.append(("FAIL", os.path.relpath(path), "a document declares a shipped file out of scope ('%s'): a "
                        "distractor is found by reading it, never named by the governing text" % m.group(0)[:90]))
        for m in DATE_TOKEN.finditer(txt or ""):
            try:
                if dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3))) > asof:
                    out.append(("WARN", os.path.relpath(path), "document carries a date after the as-of day: %s "
                                "(a plan may name a future date; a record or a sign-off may not)" % m.group(0)))
                    break
            except ValueError:
                pass
        for m in ROUND_WORDS.finditer(txt or ""):
            out.append(("FAIL", os.path.relpath(path), "document states a round count: '%s'" % m.group(0)))
        for m in EXACT_BASELINE.finditer(txt or ""):
            out.append(("WARN", os.path.relpath(path), "document states an exact figure: '%s'" % m.group(0)))
    return out


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    out = scan(argv[0], argv)
    if "--json" in argv:
        print(json.dumps(out, indent=1))
    else:
        for lvl, name, msg in out:
            print("%-4s  %s: %s" % (lvl, name, msg))
        nf = sum(1 for o in out if o[0] == "FAIL")
        print("realism_scan: %d FAIL, %d WARN" % (nf, sum(1 for o in out if o[0] == "WARN")))
    return 1 if any(o[0] == "FAIL" for o in out) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
