"""Build target/: the lender's records rendered around core.py's world (render.py), the governing documents exported
by LibreOffice Writer (docs.py), the two working files (sheets.py), every workbook through postprocess, and each file
stamped with its own export time.

    python3 task29/generator/build.py                 -> writes task29/target/
    python3 task29/generator/build.py --out <folder>  -> writes into <folder> (gates.py's rebuild check)
"""
import datetime as dt
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, WRITERS)
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import postprocess  # noqa: E402
import docs  # noqa: E402
import render  # noqa: E402
import sheets  # noqa: E402

UTC = dt.timezone.utc
F = render.FILES

EXPORTED = {
    F["apps"]:        dt.datetime(2027, 1, 6, 15, 12, 41, tzinfo=UTC),
    F["loans"]:       dt.datetime(2027, 1, 4, 13, 47, 9, tzinfo=UTC),
    F["starter"]:     dt.datetime(2027, 1, 4, 14, 2, 33, tzinfo=UTC),
    F["hub"]:         dt.datetime(2027, 1, 5, 16, 28, 54, tzinfo=UTC),
    F["rota"]:        dt.datetime(2027, 1, 5, 17, 3, 18, tzinfo=UTC),
    F["fraud"]:       dt.datetime(2027, 1, 7, 14, 39, 26, tzinfo=UTC),
    F["intro"]:       dt.datetime(2026, 12, 15, 19, 21, 7, tzinfo=UTC),
    F["branches"]:    dt.datetime(2026, 9, 30, 15, 55, 12, tzinfo=UTC),
    F["collections"]: dt.datetime(2027, 1, 8, 12, 16, 45, tzinfo=UTC),
}

OFFICE = [
    (sheets.FILES["pricing"], "Pricing Committee", "Katie Phelps", "2024-01-08T15:20:00Z", "2025-03-27T18:42:51Z"),
    (sheets.FILES["monitoring"], "Brian Glover", "Brian Glover", "2026-01-12T16:05:00Z", "2026-02-03T21:14:37Z"),
]


def build(target, world=None):
    if os.path.isdir(target):
        shutil.rmtree(target)
    os.makedirs(target)
    P = render.write_all(target, W=world)
    docs.write_all(target)
    sheets.write_all(target, P)
    for name, creator, last, created, modified in OFFICE:
        postprocess.normalize_ooxml(os.path.join(target, name), creator, last, created, modified, excel=True,
                                    company=render.ORG)
    postprocess.own_mtimes(target, EXPORTED)
    return P


if __name__ == "__main__":
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(os.path.dirname(HERE), "target")
    build(out)
    for name in sorted(os.listdir(out)):
        print("%11d  %s" % (os.path.getsize(os.path.join(out, name)), name))
