"""Build target/: Corvane's system exports written around core.py's world (pack.py), the documents exported by
LibreOffice Writer and the working files (docs.py), every workbook through postprocess, and each file stamped with
its own export or save time.

    python3 task30/generator/build.py                 -> writes task30/target/
    python3 task30/generator/build.py --out <folder>  -> writes into <folder> (gates.py's rebuild check)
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

# the exports' own times (a CSV carries no stamp of its own): the field service system, stores, telematics and the
# gateway exported in the first week of January 2026, the code lists and registers as last maintained
EXPORTED = {
    F["jobs"]:        dt.datetime(2026, 1, 6, 7, 42, 18, tzinfo=UTC),
    F["lines"]:       dt.datetime(2026, 1, 6, 7, 58, 51, tzinfo=UTC),
    F["kinds"]:       dt.datetime(2026, 1, 6, 8, 3, 9, tzinfo=UTC),
    F["close_codes"]: dt.datetime(2026, 1, 6, 8, 4, 37, tzinfo=UTC),
    F["stores"]:      dt.datetime(2026, 1, 5, 16, 21, 44, tzinfo=UTC),
    F["parts"]:       dt.datetime(2026, 1, 5, 16, 23, 2, tzinfo=UTC),
    F["vehicles"]:    dt.datetime(2026, 1, 7, 10, 15, 33, tzinfo=UTC),
    F["events"]:      dt.datetime(2026, 1, 7, 13, 48, 6, tzinfo=UTC),
    F["event_codes"]: dt.datetime(2026, 1, 7, 13, 50, 41, tzinfo=UTC),
    F["lifts"]:       dt.datetime(2026, 1, 5, 11, 32, 27, tzinfo=UTC),
    F["depots"]:      dt.datetime(2024, 3, 1, 9, 6, 15, tzinfo=UTC),
    D["training"]:    dt.datetime(2026, 1, 8, 14, 51, 2, tzinfo=UTC),
}


def build(target, W=None):
    if os.path.isdir(target):
        shutil.rmtree(target)
    os.makedirs(target)
    W = core.build() if W is None else W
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
