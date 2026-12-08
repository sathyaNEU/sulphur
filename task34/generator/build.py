"""Build target/: the bank's records rendered around core.py's world (render.py), the governing documents exported by
LibreOffice Writer (docs.py), the two working files (sheets.py), every workbook through postprocess, and each file
stamped with its own export time.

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
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import postprocess  # noqa: E402
import docs  # noqa: E402
import render  # noqa: E402
import sheets  # noqa: E402

UTC = dt.timezone.utc
F = render.FILES

EXPORTED = {
    F["tape"]:       dt.datetime(2027, 1, 4, 23, 41, 17, tzinfo=UTC),
    F["register"]:   dt.datetime(2027, 1, 4, 23, 58, 2, tzinfo=UTC),
    F["ledger"]:     dt.datetime(2027, 1, 5, 0, 22, 45, tzinfo=UTC),
    F["valuations"]: dt.datetime(2027, 1, 5, 3, 7, 19, tzinfo=UTC),
    F["recoveries"]: dt.datetime(2027, 1, 5, 5, 36, 50, tzinfo=UTC),
    F["rates"]:      dt.datetime(2027, 1, 3, 22, 15, 8, tzinfo=UTC),
    F["index"]:      dt.datetime(2027, 1, 4, 4, 20, 11, tzinfo=UTC),
    F["codes"]:      dt.datetime(2026, 11, 26, 2, 33, 40, tzinfo=UTC),
    F["broker"]:     dt.datetime(2027, 1, 6, 1, 52, 29, tzinfo=UTC),
}

OFFICE = [
    (sheets.FILES["carried"], "Melanie Sanchez", "Melanie Sanchez", "2027-01-05T00:40:00Z", "2027-01-05T02:13:27Z"),
    (sheets.FILES["labour"], "Tina Williams", "Tina Williams", "2026-12-17T22:05:00Z", "2026-12-18T03:31:44Z"),
]


def build(target):
    if os.path.isdir(target):
        shutil.rmtree(target)
    os.makedirs(target)
    P = render.write_all(target)
    docs.write_all(target)
    sheets.write_all(target)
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
