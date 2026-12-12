#!/usr/bin/env python3
"""task33/generator/metadata.py: Write task33/metadata.json outside target/ with per-file
source, pull date, license, distractor_files, as_of, stated_inputs, and field_terms.
Zero graded figures and zero method vocabulary (leak.py sweep 13 clean).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TASK_DIR = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import world as WD  # noqa: E402

F = WD.FILES
SOURCE = (
    "Generated deterministically by the Alpine Hydro-Chemical Monitoring Institute (AHMI) "
    "Swiss alpine river catchment hydrology, optical telemetry, and hydropower operations "
    "process simulator (no external or public downloads)."
)
LIC = "proprietary, internal Swiss alpine hydro-chemical monitoring and statutory compliance simulation"


def write_metadata():
    meta = {
        "as_of": WD.AS_OF,
        "decision": (
            "Identifying which Swiss alpine river catchments monitored by the Alpine Hydro-Chemical "
            "Monitoring Institute reach or exceed the annual statutory compliance limit "
            "for calendar 2027 under Standard AHMI-WQM-2027"
        ),
        "deliverables": [
            WD.GOLDEN_FILES["xlsx"],
            WD.GOLDEN_FILES["pptx"],
        ],
        "distractor_files": [WD.FILES[k] for k in WD.DISTRACTOR_KEYS],
        "stated_inputs": [
            "2022", "2023", "2024", "2025", "2026", "2027",
            "340", "340.0", "45", "45.0", "5.6", "650", "650.0", "48", "365", "180",
            "9810", "9,810", "1000", "1,000", "9.81", "0.88", "4.68",
            "1825", "1,825", "7300", "7,300", "900", "5400", "5,400", "840", "120", "180",
        ],
        "field_terms": [
            "AHMI", "AHMI-WQM-2027", "NTU", "NO3-N", "GSchG", "SCADA", "TTL",
            "CHF", "Pelton", "Francis", "Schwall", "Sunk",
        ],
        "files": {
            F["standard_pdf"]: {
                "covers": "Binding statutory compliance standard AHMI-WQM-2027 defining catchment perimeter, scope exclusions, permit supersession, three water-quality compliance streams, SCADA 48-hour cache TTL hardware specification, SI hydraulic convention, and annual designation rule",
                "pulled": "2026-12-19",
                "source": SOURCE,
                "license": LIC,
            },
            F["notice_docx"]: {
                "covers": "Q4 2026 cantonal filing transmittal notice summarizing the 2027 statutory submission schedule, seven cantonal monitoring offices, FY2027 CHF operating budget allocation, 2024 SCADA historian migration date, and responsible AHMI officers",
                "pulled": "2026-12-22",
                "source": SOURCE,
                "license": LIC,
            },
            F["crosswalk_csv"]: {
                "covers": "Canonical station registry mapping AHMI ALP catchment station identifiers to cantons, pre-2024 legacy cantonal codes, SCADA concentrator hubs, elevation, and catchment area",
                "pulled": "2026-11-24",
                "source": SOURCE,
                "license": LIC,
            },
            F["turbidity_csv"]: {
                "covers": "2022 to 2026 daily river turbidity exceedance-hours above the statutory NTU limit and daily mean NTU readings across seven alpine catchment stations",
                "pulled": "2027-01-05",
                "source": SOURCE,
                "license": LIC,
            },
            F["flushing_csv"]: {
                "covers": "2022 to 2026 upstream hydropower reservoir sediment-flushing campaign records covering reservoir identifiers, campaign dates, duration, sediment mass, and flushing outflow",
                "pulled": "2027-01-04",
                "source": SOURCE,
                "license": LIC,
            },
            F["reservoir_csv"]: {
                "covers": "Catchment register linking upstream alpine hydropower reservoirs to downstream AHMI compliance monitoring stations, storage volume, crest elevation, and concession holder",
                "pulled": "2026-11-26",
                "source": SOURCE,
                "license": LIC,
            },
            F["hydrology_csv"]: {
                "covers": "2022 to 2026 daily catchment river discharge, water temperature, and hydrometric gauge quality across seven alpine monitoring stations",
                "pulled": "2027-01-05",
                "source": SOURCE,
                "license": LIC,
            },
            F["flush_plan_xlsx"]: {
                "covers": "Calendar-2027 cantonal reservoir sediment-flushing concession schedule containing signed APPROVED_2027 campaigns and superseded DRAFT_2026 working tables",
                "pulled": "2026-12-18",
                "source": SOURCE,
                "license": LIC,
            },
            F["nitrate_csv"]: {
                "covers": "2022 to 2026 six-hour flow-weighted composite optical nitrate telemetry readings from catchment SCADA concentrators",
                "pulled": "2027-01-06",
                "source": SOURCE,
                "license": LIC,
            },
            F["refresh_csv"]: {
                "covers": "2022 to 2026 wireless optical sub-sonde telemetry refresh transition log recording REFRESH_FAIL and REFRESH_OK events per sub-sonde",
                "pulled": "2027-01-06",
                "source": SOURCE,
                "license": LIC,
            },
            F["weights_csv"]: {
                "covers": "Sub-catchment hydrological flow weights, relative concentration calibration ratios, and commissioning years for six optical micro-sondes per station",
                "pulled": "2026-12-02",
                "source": SOURCE,
                "license": LIC,
            },
            F["lab_csv"]: {
                "covers": "2022 to 2026 accredited central-laboratory ISO 10304-1 ion-chromatography dissolved nitrate reference split assays across seven catchments",
                "pulled": "2027-01-07",
                "source": SOURCE,
                "license": LIC,
            },
            F["nitrate_plan_xlsx"]: {
                "covers": "Calendar-2027 cantonal agricultural catchment nitrogen load index schedule containing signed APPROVED_2027 orders and superseded DRAFT_2026 tables",
                "pulled": "2026-12-18",
                "source": SOURCE,
                "license": LIC,
            },
            F["cond_csv"]: {
                "covers": "WY2022 to WY2026 winter salting-season daily river discharge, road-salt load, flow-weighted mean specific conductance, and daily conductance exceedance-hours above the statutory winter threshold",
                "pulled": "2027-01-08",
                "source": SOURCE,
                "license": LIC,
            },
            F["dispatch_csv"]: {
                "covers": "WY2022 to WY2026 four-hour winter electrical power generation dispatch across fourteen upstream alpine Pelton and Francis hydropower plants",
                "pulled": "2027-01-08",
                "source": SOURCE,
                "license": LIC,
            },
            F["powerhouse_csv"]: {
                "covers": "Upstream alpine hydropower station register listing turbine type, rated hydraulic head, rated plant efficiency, installed MW capacity, and operator per catchment",
                "pulled": "2026-12-04",
                "source": SOURCE,
                "license": LIC,
            },
            F["peaking_plan_xlsx"]: {
                "covers": "Calendar-2027 Art. 39a GSchG winter hydropeaking operating permit schedule containing signed APPROVED_2027 weekday and weekend profiles and superseded DRAFT_2026 tables",
                "pulled": "2026-12-18",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_gw_csv"]: {
                "covers": "2022 to 2026 monthly alpine groundwater piezometer borehole temperature and water-table depth observations across seven cantons",
                "pulled": "2027-01-11",
                "source": SOURCE,
                "license": LIC,
            },
            F["dist_lake_csv"]: {
                "covers": "2025 multi-beam sonar cantonal alpine lake bathymetry transect depth, bed slope, and acoustic backscatter survey",
                "pulled": "2025-10-17",
                "source": SOURCE,
                "license": LIC,
            },
        },
    }
    out = os.path.join(TASK_DIR, "metadata.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")
    return out


if __name__ == "__main__":
    p = write_metadata()
    print("metadata.json written:", p)
