"""Build target/: Kowhai Mutual Bank's system exports written around core.py's world (pack.py), the policy exported
by a word processor and the two workbooks (docs.py), every workbook through postprocess, and each file stamped with
its own export or save time.

    python3 task34/generator/build.py                 -> writes task34/target/
    python3 task34/generator/build.py --out <folder>  -> writes into <folder> (gates.py's rebuild check)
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
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.dont_write_bytecode = True
import postprocess  # noqa: E402
import docs  # noqa: E402
import pack  # noqa: E402
import world as WD  # noqa: E402

UTC = dt.timezone.utc
F = WD.FILES
# the exports' own times (a CSV carries no stamp of its own): the lending extracts ran once the December month end
# was closed; Business Banking's summary, the index and the lookups were pulled for the review in the days after
EXPORTED = {
    F["ledger"]: dt.datetime(2027, 1, 6, 14, 37, 21, tzinfo=UTC),
    F["register"]: dt.datetime(2027, 1, 6, 14, 52, 8, tzinfo=UTC),
    F["flows"]: dt.datetime(2027, 1, 7, 2, 18, 44, tzinfo=UTC),
    F["twi"]: dt.datetime(2027, 1, 7, 21, 4, 39, tzinfo=UTC),
    F["decl"]: dt.datetime(2027, 1, 7, 21, 11, 2, tzinfo=UTC),
    F["branch"]: dt.datetime(2026, 11, 3, 1, 26, 55, tzinfo=UTC),
    F["anzsic"]: dt.datetime(2026, 8, 19, 23, 47, 13, tzinfo=UTC),
    F["mkt"]: dt.datetime(2026, 12, 2, 3, 9, 31, tzinfo=UTC),
}


def build(target):
    if os.path.isdir(target):
        shutil.rmtree(target)
    os.makedirs(target)
    n = pack.write_all(target)
    docs.write_all(target)
    for name, creator, last, created, modified in docs.OFFICE:
        postprocess.normalize_ooxml(os.path.join(target, name), creator, last, created, modified, excel=True,
                                    company=WD.ORG)
    postprocess.own_mtimes(target, EXPORTED)
    return n


if __name__ == "__main__":
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(os.path.dirname(HERE), "target")
    n = build(out)
    for name in sorted(os.listdir(out)):
        print("%11d  %s" % (os.path.getsize(os.path.join(out, name)), name))
    print(n)
