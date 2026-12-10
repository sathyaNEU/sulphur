#!/usr/bin/env python3
"""task6/generator/build.py (Architecture 9): Build task6/target/ from pack.py and docs.py,
normalize every OOXML/DOCX container through postprocess.py, and stamp distinct per-file mtimes.

    python3 task6/generator/build.py                 -> writes task6/target/
    python3 task6/generator/build.py --out <folder>  -> writes into <folder> (gates.py rebuild check)
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
WRITERS = os.path.join(
    os.path.dirname(os.path.dirname(HERE)),
    ".claude", "skills", "reduce-house-fixes", "scripts", "writers",
)
if WRITERS not in sys.path:
    sys.path.insert(0, WRITERS)

os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.dont_write_bytecode = True

import docs         # noqa: E402
import pack         # noqa: E402
import postprocess  # noqa: E402
import world as WD  # noqa: E402


def build(target):
    if os.path.isdir(target):
        shutil.rmtree(target)
    os.makedirs(target)
    pack.write_all(target)
    docs.write_all(target)
    for name, creator, last_by, created, modified in WD.OFFICE_STAMPS:
        postprocess.normalize_ooxml(
            os.path.join(target, name),
            creator,
            last_by,
            created,
            modified,
            excel=True,
            company=WD.ORG,
        )
    name, creator, last_by, created, modified = WD.DOCX_STAMP
    postprocess.normalize_docx(
        os.path.join(target, name),
        creator,
        last_by,
        created,
        modified,
        revision=3,
        total_time=44,
        seed=WD.SEED,
        title="Q4 2026 Data Freeze and Pre-Audit Closeout for 2027 Grade-1 Line Qualification",
        company=WD.ORG,
    )
    postprocess.own_mtimes(target, WD.EXPORTED)


if __name__ == "__main__":
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(os.path.dirname(HERE), "target")
    build(out)
    for name in sorted(os.listdir(out)):
        print("%11d  %s" % (os.path.getsize(os.path.join(out, name)), name))
