"""Build target/: Cressfield Homes' system exports written around core.py's world (pack.py), the strategy paper
exported by a word processor and the two workbooks (docs.py), every workbook through postprocess, and each file
stamped with its own export or save time.

    python3 task36/generator/build.py                 -> writes task36/target/
    python3 task36/generator/build.py --out <folder>  -> writes into <folder> (gates.py's rebuild check)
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
# the exports' own times (a CSV carries no stamp of its own): pulled in the second week of January 2025
EXPORTED = {
    F["register"]: dt.datetime(2025, 1, 13, 8, 41, 17, tzinfo=UTC),
    F["voids"]: dt.datetime(2025, 1, 13, 8, 52, 44, tzinfo=UTC),
    F["certs"]: dt.datetime(2025, 1, 13, 11, 6, 29, tzinfo=UTC),
    F["works"]: dt.datetime(2025, 1, 13, 11, 19, 3, tzinfo=UTC),
    F["props"]: dt.datetime(2025, 1, 13, 10, 58, 36, tzinfo=UTC),
    F["estates"]: dt.datetime(2024, 9, 4, 14, 33, 12, tzinfo=UTC),
    F["repairs"]: dt.datetime(2025, 1, 10, 7, 30, 55, tzinfo=UTC),
    F["rent"]: dt.datetime(2025, 1, 2, 6, 12, 40, tzinfo=UTC),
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
