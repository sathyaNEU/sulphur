#!/usr/bin/env python3
"""The portfolio as the client's duplicate reviewer sees it: per build, its portal status, its prompt and the titles
and first sub-step of each independent step in submission.md's Step-by-Step. The send-back reviewer reads this
digest, never the builds' design notes, cores or cards, because the reviewer compares submitted tasks, not our
vocabulary.

    python3 .claude/skills/fingerprint/portfolio_digest.py              # every build but the candidate
    python3 .claude/skills/fingerprint/portfolio_digest.py --skip task23 # leave the candidate out

Builds in flight (drawn side by side, not yet submitted) also print the insufficient analyses their solving
paths say each step defeats, so the reviewer can see a lesson two siblings spend. Only the reviewer reads this;
an architect never reads another build's design.
"""
import importlib.util
import glob
import json
import os
import re
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
LEDGER = os.path.join(REPO, ".claude", "skills", "stumping", "references", "shipped-ledger.md")


def approved():
    out = set()
    for line in open(LEDGER, encoding="utf-8"):
        m = re.match(r"\|\s*((?:ag_|dr_)?(?:task)?\d+)\s", line)
        if m and "approved" in line:
            t = m.group(1)
            out.add(t if t.startswith(("ag_", "dr_", "task")) else "task" + t)
    return out


def steps(sub):
    """Independent step titles with their first numbered sub-step, from the Step-by-Step block only."""
    m = re.search(r"^##\s+Step-by-Step.*?$(.*?)(?=^##\s)", sub, re.M | re.S)
    body = m.group(1) if m else ""
    out = []
    for sm in re.finditer(r"^#{2,4}\s*(Independent step \d+[^\n]*)\n(.*?)(?=^#{2,4}\s|\Z)", body, re.M | re.S):
        first = re.search(r"^\s*1[.)]\s*(.+)$", sm.group(2), re.M)
        out.append((sm.group(1).strip(), (first.group(1).strip() if first else "")[:260]))
    return out


def _precut():
    spec = importlib.util.spec_from_file_location(
        "precut", os.path.join(REPO, ".claude", "skills", "stumping", "precut.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main(argv):
    pc = _precut()
    skip = set(argv[argv.index("--skip") + 1].split(",")) if "--skip" in argv else set()
    ok = approved()
    dirs = sorted(d for d in glob.glob(os.path.join(REPO, "*task*")) if os.path.isdir(d))
    for d in dirs:
        t = os.path.basename(d)
        if t in skip:
            continue
        try:
            pj = json.load(open(os.path.join(d, "pipeline.json")))
        except Exception:
            pj = {}
        status = "APPROVED" if t in ok else str(pj.get("status") or "?")
        prompt = ""
        if os.path.exists(os.path.join(d, "prompt.txt")):
            prompt = " ".join(open(os.path.join(d, "prompt.txt"), encoding="utf-8").read().split())
        st = []
        if os.path.exists(os.path.join(d, "submission.md")):
            st = steps(open(os.path.join(d, "submission.md"), encoding="utf-8").read())
        if not prompt and not st:
            continue
        print("## %s  [%s]" % (t, status))
        print("Prompt: %s" % (prompt[:700] or "(none)"))
        for title, first in st:
            print("- %s :: %s" % (title[:160], first))
        note = os.path.join(d, "DESIGN_NOTE.md")
        if status.upper() in pc.SIBLING_STATUS and os.path.exists(note):
            for line in pc.lesson_lines(open(note, encoding="utf-8").read()):
                print("  in flight, defeats: %s" % line[:220])
        print()


if __name__ == "__main__":
    main(sys.argv[1:])
