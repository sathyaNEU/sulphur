"""Build target/: the South hub's system exports written around core.py's world (pack.py), the quality standard
exported by LibreOffice Writer and the working files (docs.py), every workbook through postprocess, and each file
stamped with its own export or save time.

    python3 task32/generator/build.py                 -> writes task32/target/
    python3 task32/generator/build.py --out <folder>  -> writes into <folder> (gates.py's rebuild check)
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
import core  # noqa: E402
import docs  # noqa: E402
import pack  # noqa: E402

UTC = dt.timezone.utc
F, D = pack.FILES, docs.FILES

# the exports' own times (the systems write no stamp inside a CSV); the reversals ledger waits for the 60 days after
# the last release of 2026 to close
EXPORTED = {
    F["batches"]:   dt.datetime(2027, 3, 31, 16, 12, 47, tzinfo=UTC),
    F["rejections"]: dt.datetime(2027, 3, 31, 16, 19, 3, tzinfo=UTC),
    F["reversals"]: dt.datetime(2027, 3, 31, 16, 41, 26, tzinfo=UTC),
    F["watches"]:   dt.datetime(2027, 3, 30, 11, 5, 52, tzinfo=UTC),
    F["codes"]:     dt.datetime(2027, 3, 29, 9, 37, 14, tzinfo=UTC),
    D["outages"]:   dt.datetime(2027, 1, 11, 10, 24, 39, tzinfo=UTC),
    D["training"]:  dt.datetime(2027, 1, 8, 14, 51, 2, tzinfo=UTC),
}


def build(target, world=None):
    if os.path.isdir(target):
        shutil.rmtree(target)
    os.makedirs(target)
    W = core.simulate() if world is None else world
    P = pack.write_all(target, W)
    docs.write_all(target, W, P)
    for name, creator, last, created, modified in docs.OFFICE:
        postprocess.normalize_ooxml(os.path.join(target, name), creator, last, created, modified, excel=True,
                                    company=pack.ORG)
    postprocess.own_mtimes(target, EXPORTED)
    return W, P


if __name__ == "__main__":
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(os.path.dirname(HERE), "target")
    build(out)
    for name in sorted(os.listdir(out)):
        print("%11d  %s" % (os.path.getsize(os.path.join(out, name)), name))
