"""Build ag_task4/target/ cleanly from core.simulate_world(SEED) with distinct pre-setting CET timestamps."""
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

CET = dt.timezone(dt.timedelta(hours=1))

MTIMES = {
    PK.FILES["xwalk"]: dt.datetime(2026, 11, 22, 10, 18, 12, tzinfo=CET),
    DC.FILES["standard"]: dt.datetime(2026, 12, 4, 14, 52, 11, tzinfo=CET),
    PK.FILES["tariffs"]: dt.datetime(2026, 12, 16, 11, 25, 44, tzinfo=CET),
    PK.FILES["works"]: dt.datetime(2027, 1, 4, 15, 33, 21, tzinfo=CET),
    PK.FILES["telemetry"]: dt.datetime(2027, 1, 7, 13, 47, 19, tzinfo=CET),
    PK.FILES["boardings"]: dt.datetime(2027, 1, 8, 16, 12, 53, tzinfo=CET),
    PK.FILES["ridership_sum"]: dt.datetime(2027, 1, 9, 9, 24, 38, tzinfo=CET),
    PK.FILES["ferry_csv"]: dt.datetime(2027, 1, 10, 11, 5, 42, tzinfo=CET),
    PK.FILES["lighting_xlsx"]: dt.datetime(2027, 1, 11, 15, 10, 4, tzinfo=CET),
    DC.FILES["ads"]: dt.datetime(2027, 1, 12, 13, 41, 19, tzinfo=CET),
    PK.FILES["schedule_xlsx"]: dt.datetime(2027, 1, 15, 14, 22, 36, tzinfo=CET),
    DC.FILES["brief"]: dt.datetime(2027, 1, 16, 15, 29, 44, tzinfo=CET),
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
