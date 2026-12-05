"""Build ag_task3/target/ cleanly from core.simulate_world(SEED) with distinct pre-setting NZDT timestamps."""
import datetime as dt
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WRITERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), ".claude", "skills", "reduce-house-fixes", "scripts",
                       "writers")
sys.path.insert(0, HERE)
sys.path.insert(0, WRITERS)
import core as C  # noqa: E402
import docs as DC  # noqa: E402
import pack as PK  # noqa: E402
import postprocess  # noqa: E402

NZDT = dt.timezone(dt.timedelta(hours=13))

MTIMES = {
    PK.FILES["xwalk"]: dt.datetime(2026, 11, 18, 9, 14, 22, tzinfo=NZDT),
    DC.FILES["standard"]: dt.datetime(2026, 12, 11, 15, 42, 18, tzinfo=NZDT),
    PK.FILES["aliquots"]: dt.datetime(2026, 12, 18, 11, 8, 41, tzinfo=NZDT),
    PK.FILES["tripartite"]: dt.datetime(2027, 1, 6, 10, 27, 15, tzinfo=NZDT),
    PK.FILES["wastewater"]: dt.datetime(2027, 1, 9, 14, 51, 33, tzinfo=NZDT),
    PK.FILES["swabs"]: dt.datetime(2027, 1, 12, 16, 19, 48, tzinfo=NZDT),
    PK.FILES["clinic_sum"]: dt.datetime(2027, 1, 13, 9, 44, 12, tzinfo=NZDT),
    PK.FILES["serology"]: dt.datetime(2027, 1, 14, 15, 3, 29, tzinfo=NZDT),
    DC.FILES["immun"]: dt.datetime(2027, 1, 15, 14, 5, 11, tzinfo=NZDT),
    PK.FILES["ambulance_csv"]: dt.datetime(2027, 1, 18, 10, 32, 54, tzinfo=NZDT),
    PK.FILES["bed_xlsx"]: dt.datetime(2027, 1, 19, 15, 22, 5, tzinfo=NZDT),
    PK.FILES["outlook_xlsx"]: dt.datetime(2027, 1, 24, 17, 41, 12, tzinfo=NZDT),
    DC.FILES["brief"]: dt.datetime(2027, 1, 25, 16, 12, 44, tzinfo=NZDT),
}


def build(out_dir):
    if os.path.isdir(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir, exist_ok=True)
    data = C.simulate_world(C.SEED)
    PK.write_all(out_dir, data)
    DC.write_all(out_dir)
    postprocess.own_mtimes(out_dir, MTIMES)
    return data
