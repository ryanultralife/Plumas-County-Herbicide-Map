#!/usr/bin/env python3
"""Normalize San Francisco Environment Department CPRA pesticide use workbook (2020-2026).

Reads both disjoint data tabs ("01.01.2020-08.31.2020" historic system and
"01.14.2020-12.11.2026" current system) from the 4.7 MB workbook kept outside git.

Rules & privacy:
- Excludes all INERT INGREDIENTS rows (Chemical Code == 0 or Active Ingredient Indicator == 'I').
- Excludes SFPUC Peninsula Operations (PEN OP/) rows for Agency='PUC' in 2020-2025 to avoid
  double-counting 247 already-mapped SAN FRANCISCO WATER DEPARTMENT DPR PUR rows in San Mateo
  County (permits 41204100101-41254100101); retains PEN OP/ 2026 and CONTRACTOR rows.
- Keeps city-wide non-localized records (sewers, catch basins, general medians) unmapped
  (lat/lon blank, loc_quality='unmapped-citywide') rather than fabricating coordinates.
- Strips all street addresses from facility names.

Usage:
    python3 data/incoming/2026-12/normalize_sf_environment.py <path-to-xlsx>
"""
from __future__ import annotations

import csv
import datetime
import re
import sys
from collections import Counter
from pathlib import Path

import openpyxl

OUT_CSV = Path(__file__).resolve().parent / "san-francisco-environment" / "sf-environment-applications-2020-2026.csv"

AGENCY_OWNER = {
    "REC AND PARK": "San Francisco Recreation & Park Dept",
    "SFIA": "San Francisco International Airport (SFIA)",
    "PUC": "San Francisco Public Utilities Commission (SFPUC)",
    "DPW": "San Francisco Public Works",
    "CONTRACTOR": "CCSF Contractor (SF Environment IPM)",
    "DPH": "San Francisco Dept of Public Health",
    "PORT": "Port of San Francisco",
    "TIDA": "Treasure Island Development Authority",
}

CITYWIDE_RE = re.compile(
    r"catch basin|sewers?-rat|medians-general|city-?wide|various|general\s*$|all\s+sites|unassigned|unknown|^dph-sewers|^wwe\s*-\s*catch|^dpw-medians|^dpw-street",
    re.I,
)

EXTRA_SF_LANDMARKS: dict[str, tuple[float, float, str]] = {
    "WAR MEMORIAL OPERA HOUSE": (37.7786, -122.4209, "War Memorial Opera House"),
    "WAR MEMORIAL VETERAN'S BLDG": (37.7793, -122.4209, "War Memorial Veterans Building"),
    "DAVIES SYMPH HALL/ZELLERBACH HALL": (37.7779, -122.4209, "Davies Symphony Hall"),
    "MAIN LIBRARY": (37.7791, -122.4158, "San Francisco Main Library"),
    "CITY HALL": (37.7793, -122.4193, "San Francisco City Hall"),
    "HALL OF JUSTICE": (37.7753, -122.4036, "Hall of Justice"),
    "MISSION POLICE STATION": (37.7629, -122.422, "Mission Police Station"),
    "NORTHSHORE PUMP STATION": (37.8075, -122.4096, "SFPUC Northshore Pump Station"),
    "POTRERO DIVISION": (37.7647, -122.4092, "SFMTA Potrero Division"),
    "HALLIDIE PLAZA": (37.7844, -122.408, "Hallidie Plaza"),
    "MUNI - FLYNN DIV": (37.7676, -122.4136, "SFMTA Flynn Division"),
    "MUNI - METRO ANNEX - GENEVA": (37.7212, -122.4465, "SFMTA Geneva Yard"),
    "MUNI - MATERIALS DIV": (37.7568, -122.3935, "SFMTA Materials Division"),
    "MUNI - STATION-POWELL STREET": (37.7844, -122.4079, "Powell Street Station"),
    "POLICE PISTOL RANGE": (37.7176, -122.5015, "SFPD Lake Merced Range"),
    "POLICE ACADEMY": (37.7433, -122.4357, "SFPD Police Academy"),
    "DRUMM ST PUMP STATION": (37.7955, -122.3968, "SFPUC Drumm Pump Station"),
    "NORTHPOINT SED BLDG": (37.8065, -122.408, "SFPUC North Point Facility"),
    "PRESIDIO DIVISION": (37.7824, -122.4452, "SFMTA Presidio Division"),
    "KIRKLAND DIVISION": (37.8068, -122.4119, "SFMTA Kirkland Division"),
    "RICHMOND BRANCH LIBRARY": (37.7819, -122.4682, "Richmond Branch Library"),
    "MARINA BRANCH LIBRARY": (37.8007, -122.4342, "Marina Branch Library"),
    "PORTSMOUTH SQUARE": (37.7946, -122.405, "Portsmouth Square"),
    "RINCON PARK": (37.7915, -122.3895, "Rincon Park"),
    "CORONA HEIGHTS": (37.7654, -122.4384, "Corona Heights Park"),
    "FISHERMANS WHARF": (37.808, -122.4177, "Port of SF Fishermans Wharf"),
    "PIER 9 SHED": (37.8012, -122.3983, "Port of SF Pier 9"),
    "PORT - 22 ROUNDHOUSE": (37.803, -122.4021, "Port of SF Roundhouse"),
    "CURRY SENIOR": (37.7845, -122.415, "DPH Curry Senior Center"),
    "POTRERO HILL HEALTH": (37.7556, -122.398, "DPH Potrero Hill Health Center"),
    "SUNSET MENTAL HEALTH": (37.754, -122.4959, "DPH Sunset Mental Health"),
    "TOM WADDELL": (37.7798, -122.4156, "DPH Tom Waddell Clinic"),
    "DPH CENTRAL OFFICE": (37.7782, -122.4184, "DPH Central Office"),
    "525 GOLDEN GATE": (37.7815, -122.4191, "SFPUC Headquarters"),
    "1 SOUTH VAN NESS": (37.7749, -122.4194, "SFMTA Civic Center Offices"),
    "170 OTIS": (37.7712, -122.4203, "CCSF Human Services Offices"),
    "1235 MISSION": (37.7773, -122.4136, "CCSF Mission Offices"),
    "1440 HARRISON": (37.771, -122.4126, "CCSF Harrison Facility"),
    "FIRE STATION #8": (37.779, -122.3929, "SFFD Fire Station 8"),
    "FIRE STATION #19": (37.7376, -122.473, "SFFD Fire Station 19"),
    "FIRE STATION #20": (37.7647, -122.4666, "SFFD Fire Station 20"),
    "FIRE STATION #25": (37.7433, -122.3877, "SFFD Fire Station 25"),
}


def classify_location(loc: str, agency: str, cat: str) -> tuple[float | None, float | None, str, str, str, str, str]:
    """Return (lat, lon, county, region, loc_quality, land_type, clean_project)."""
    u = loc.upper()
    ag = agency.upper()
    c = cat.upper()

    if not loc or CITYWIDE_RE.search(loc):
        return (None, None, "San Francisco", "bay-area", "unmapped-citywide", "other", "Citywide / Non-Site-Specific")

    # SFIA (San Mateo County)
    if u.startswith("SFIA") or ag == "SFIA":
        return (37.621313, -122.378955, "San Mateo", "bay-area", "approx-facility-centroid", "other", "San Francisco International Airport (SFIA)")

    # Golf courses
    if "HARDING GOLF" in u or "HARDING PARK" in u:
        return (37.7253, -122.4936, "San Francisco", "bay-area", "approx-facility-centroid", "other", "TPC Harding Park Golf Course")
    if "FLEMING GOLF" in u:
        return (37.7248, -122.4875, "San Francisco", "bay-area", "approx-facility-centroid", "other", "Fleming 9 Golf Course")
    if "GOLDEN GATE PARK GOLF" in u:
        return (37.7689, -122.5071, "San Francisco", "bay-area", "approx-facility-centroid", "other", "Golden Gate Park Golf Course")
    if "LINCOLN PARK GOLF" in u:
        return (37.7834, -122.5015, "San Francisco", "bay-area", "approx-facility-centroid", "other", "Lincoln Park Golf Course")
    if "SHARP PARK GOLF" in u:
        return (37.6267, -122.4883, "San Mateo", "bay-area", "approx-facility-centroid", "other", "Sharp Park Golf Course")
    if "GLENEAGLES" in u:
        return (37.7176, -122.4239, "San Francisco", "bay-area", "approx-facility-centroid", "other", "Gleneagles Golf Course")

    # Sunol Watershed (Alameda County)
    if "SUNOL" in u:
        lt = "rangeland" if "RANGELAND" in u or "LEASEE" in u else "other"
        return (37.5944, -121.8886, "Alameda", "bay-area", "low-watershed-centroid", lt, "SFPUC Sunol Watershed")

    # HHWP / Tuolumne / Stanislaus / San Joaquin
    if "WARNERVILLE" in u:
        return (37.7524, -120.7135, "Stanislaus", "san-joaquin-valley", "approx-facility-centroid", "other", "HHWP Warnerville Switchyard")
    if "OAKDALE" in u and ("HHWP" in u or ag == "PUC"):
        return (37.7666, -120.8471, "Stanislaus", "san-joaquin-valley", "approx-facility-centroid", "other", "HHWP Oakdale Facility")
    if "TESLA CHLORINATION" in u or "TESLA VALVE" in u or "TESLA PORTAL" in u:
        return (37.6489, -121.5194, "San Joaquin", "san-joaquin-valley", "approx-facility-centroid", "other", "SFPUC Tesla Portal / Chlorination Facility")
    if "SAN JOAQUIN VALVE" in u or "SAN JOAQUIN COUNTY" in u or "SAN JAOQUIN" in u:
        return (37.6805, -121.2583, "San Joaquin", "san-joaquin-valley", "low-corridor-midpoint", "roadside", "HHWP San Joaquin Pipeline / Valve House")
    if "CAMP MATHER" in u:
        return (37.8824, -119.8568, "Tuolumne", "central-sierra", "approx-facility-centroid", "other", "Camp Mather")
    if any(k in u for k in ("KIRKWOOD", "EARLY INTAKE", "CHERRY", "O'SHAUGHNESSY", "OSH DAM")):
        return (37.8788, -119.9685, "Tuolumne", "central-sierra", "approx-facility-centroid", "other", "HHWP Kirkwood / Early Intake")
    if "PRIEST" in u:
        return (37.8135, -120.2738, "Tuolumne", "central-sierra", "approx-facility-centroid", "other", "HHWP Priest Reservoir")
    if "MOCCASIN" in u or "MOCASSIN" in u or c in ("MOCCASIN", "MOCASSIN") or u.startswith("HHWP"):
        is_row = "ROW" in u or "TRANSMISSION" in u
        return (37.8108, -120.3016, "Tuolumne", "central-sierra", "low-corridor-midpoint" if is_row else "approx-facility-centroid", "roadside" if is_row else "other", "HHWP Moccasin / Tuolumne Facility")

    # Peninsula Operations (San Mateo County)
    if u.startswith("PEN OP") or u.startswith("PENINSULA OP") or "PEN OP/" in u or any(k in u for k in ("SAN ANDREAS DAM", "CRYSTAL SPRINGS", "PULGAS TEMPLE", "SAWYER RIDGE", "TROUSDALE OAKS", "MILLBRAE", "1000 EL CAMINO REAL")):
        if "PULGAS" in u:
            return (37.4841, -122.3133, "San Mateo", "bay-area", "approx-facility-centroid", "other", "SFPUC Pulgas Water Temple")
        if "CRYSTAL SPRINGS" in u:
            return (37.5283, -122.3611, "San Mateo", "bay-area", "low-watershed-centroid", "other", "SFPUC Crystal Springs Watershed")
        if "1000 EL CAMINO" in u or "MILLBRAE" in u:
            return (37.5993, -122.3936, "San Mateo", "bay-area", "approx-facility-centroid", "other", "SFPUC Peninsula Administration")
        return (37.5800, -122.4119, "San Mateo", "bay-area", "low-watershed-centroid", "other", "SFPUC Peninsula Watershed")

    # Golden Gate Park & major SF parks
    if "GOLDEN GATE PARK" in u:
        sec_coords = {
            "SEC 1": (37.7705, -122.4580, "Golden Gate Park (Section 1)"),
            "SEC 2": (37.7695, -122.4680, "Golden Gate Park (Section 2)"),
            "SEC 3": (37.7690, -122.4780, "Golden Gate Park (Section 3)"),
            "SEC 4": (37.7685, -122.4880, "Golden Gate Park (Section 4)"),
            "SEC 5": (37.7680, -122.4980, "Golden Gate Park (Section 5)"),
            "SEC 6": (37.7675, -122.5050, "Golden Gate Park (Section 6)"),
        }
        for sk, (la, lo, nm) in sec_coords.items():
            if sk in u:
                return (la, lo, "San Francisco", "bay-area", "approx-facility-centroid", "other", nm)
        return (37.7694, -122.4862, "San Francisco", "bay-area", "approx-facility-centroid", "other", "Golden Gate Park")

    if "CONSERVATORY" in u or "GGP NURSERY" in u:
        return (37.7726, -122.4603, "San Francisco", "bay-area", "approx-facility-centroid", "other", "Conservatory of Flowers / GGP Nursery")
    if "MCLAREN" in u or "MCCLAREN" in u:
        return (37.7176, -122.4198, "San Francisco", "bay-area", "approx-facility-centroid", "other", "John McLaren Park")
    if "TWIN PEAKS" in u:
        return (37.7544, -122.4477, "San Francisco", "bay-area", "approx-facility-centroid", "other", "Twin Peaks")
    if "GLEN PARK" in u:
        return (37.7372, -122.4414, "San Francisco", "bay-area", "approx-facility-centroid", "other", "Glen Canyon Park")
    if "BAYVIEW HILL" in u:
        return (37.7155, -122.3886, "San Francisco", "bay-area", "approx-facility-centroid", "other", "Bayview Hill Natural Area")
    if "MT DAVIDSON" in u or "MOUNT DAVIDSON" in u:
        return (37.7383, -122.4533, "San Francisco", "bay-area", "approx-facility-centroid", "other", "Mount Davidson Park")
    if "LAKE MERCED" in u:
        return (37.7219, -122.4945, "San Francisco", "bay-area", "approx-facility-centroid", "other", "Lake Merced Park")
    if "SOUTHEAST PLANT" in u or "EVANS" in u:
        return (37.7438, -122.3853, "San Francisco", "bay-area", "approx-facility-centroid", "other", "SFPUC Southeast Treatment Plant")
    if "OCEANSIDE PLANT" in u:
        return (37.7336, -122.5050, "San Francisco", "bay-area", "approx-facility-centroid", "other", "SFPUC Oceanside Treatment Plant")
    if "SAN FRANCISCO GENERAL" in u or "ZSFG" in u or "SFGH" in u:
        return (37.7555, -122.4045, "San Francisco", "bay-area", "approx-facility-centroid", "other", "San Francisco General Hospital")
    if "LAGUNA HONDA" in u:
        return (37.7484, -122.4586, "San Francisco", "bay-area", "approx-facility-centroid", "other", "Laguna Honda Hospital / Reservoir")
    if "TREASURE ISLAND" in u or ag == "TIDA":
        return (37.8235, -122.3706, "San Francisco", "bay-area", "approx-facility-centroid", "other", "Treasure Island")

    # DPW road corridors
    if "SUNSET BLVD" in u:
        return (37.7518, -122.4950, "San Francisco", "bay-area", "low-corridor-midpoint", "roadside", "Sunset Blvd Corridor")
    if "ALEMANY BLVD" in u:
        return (37.7277, -122.4319, "San Francisco", "bay-area", "low-corridor-midpoint", "roadside", "Alemany Blvd Corridor")
    if "EMBARCADERO" in u:
        return (37.7955, -122.3937, "San Francisco", "bay-area", "low-corridor-midpoint", "roadside", "The Embarcadero Corridor")
    if "CESAR CHAVEZ" in u:
        return (37.7483, -122.4036, "San Francisco", "bay-area", "low-corridor-midpoint", "roadside", "Cesar Chavez St Corridor")

    # Extra SF civic landmarks
    for key, (la, lo, nm) in EXTRA_SF_LANDMARKS.items():
        if key in u:
            return (la, lo, "San Francisco", "bay-area", "approx-facility-centroid", "other", nm)

    return (None, None, "San Francisco", "bay-area", "unmapped-minor-site", "other", "CCSF Public Facility")


def is_pen_op_puc(loc: str, agency: str, year: int) -> bool:
    if agency.upper() != "PUC" or year > 2025:
        return False
    u = loc.upper()
    return u.startswith("PEN OP") or u.startswith("PENINSULA OP") or "PEN OP/" in u or any(
        k in u for k in ("SAN ANDREAS DAM", "CRYSTAL SPRINGS", "PULGAS TEMPLE", "SAWYER RIDGE", "TROUSDALE OAKS")
    )


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: normalize_sf_environment.py <path-to-xlsx>", file=sys.stderr)
        sys.exit(2)

    wb = openpyxl.load_workbook(sys.argv[1], read_only=True, data_only=True)
    out_rows = []
    raw_total = 0
    skipped_inert = 0
    skipped_pen_op_dup = 0
    lq_counts = Counter()
    county_counts = Counter()
    county_lbs = Counter()

    seq = 0
    for s_idx, sname in enumerate(("01.01.2020-08.31.2020", "01.14.2020-12.11.2026"), 1):
        ws = wb[sname]
        it = ws.iter_rows(values_only=True)
        hdr = list(next(it))
        idx = {h: i for i, h in enumerate(hdr) if h is not None}
        for r in it:
            if not any(r):
                continue
            raw_total += 1
            cc = r[idx["Chemical Code"]]
            cn = str(r[idx["Chemical Name"]] or "").strip().upper()
            ai = r[idx["Active Ingredient Indicator"]]
            if cc == 0 or cn == "INERT INGREDIENTS" or ai == "I":
                skipped_inert += 1
                continue

            d = r[idx["Application Date"]]
            date_s = d.strftime("%Y-%m-%d") if isinstance(d, datetime.datetime) else str(d or "")[:10]
            year = int(date_s[:4]) if date_s[:4].isdigit() else int(r[idx["Application Year"]])
            if year < 2020 or year > 2026:
                continue

            ag = str(r[idx["Agency Name"]] or "").strip()
            cat = str(r[idx["Location Category"]] or "").strip()
            loc = str(r[idx["Location Description"]] or "").strip()

            if is_pen_op_puc(loc, ag, year):
                skipped_pen_op_dup += 1
                continue

            lbs_raw = r[idx["Ingredient (Pound AI)"]]
            lbs = round(float(lbs_raw), 6) if lbs_raw not in (None, "") else 0.0
            prod = str(r[idx["Product Name"]] or "").strip().upper()
            ptype = str(r[idx["Pesticide Type"]] or "").strip()

            lat, lon, county, region, lq, land_type, project = classify_location(loc, ag, cat)
            owner = AGENCY_OWNER.get(ag.upper(), "City and County of San Francisco")

            seq += 1
            lq_counts[lq] += 1
            if lat is not None:
                county_counts[county] += 1
                county_lbs[county] += lbs

            out_rows.append({
                "app_id": f"cpra:sf-env:s{s_idx}:{seq:06d}",
                "source": "cpra-sf-environment",
                "region": region,
                "date": date_s,
                "year": year,
                "lat": lat if lat is not None else "",
                "lon": lon if lon is not None else "",
                "county": county,
                "land_type": land_type,
                "owner": owner,
                "product": prod,
                "active_ingredient": cn,
                "amount": lbs,
                "unit": "lbs",
                "method": "",
                "activity": ptype.lower() if ptype else "city ipm application",
                "project": project,
                "status": "completed",
                "acres": "",
                "loc_quality": lq,
            })
    wb.close()

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "app_id", "source", "region", "date", "year", "lat", "lon", "county",
        "land_type", "owner", "product", "active_ingredient", "amount", "unit",
        "method", "activity", "project", "status", "acres", "loc_quality",
    ]
    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(out_rows)

    mapped = sum(1 for r in out_rows if r["lat"] != "")
    mapped_lbs = sum(float(r["amount"]) for r in out_rows if r["lat"] != "")
    total_lbs = sum(float(r["amount"]) for r in out_rows)
    dates = [r["date"] for r in out_rows if r["date"]]
    print(f"SF Env: raw_total={raw_total}, skipped_inert={skipped_inert}, skipped_pen_op_puc_2020_2025={skipped_pen_op_dup}")
    print(f"  normalized={len(out_rows)}, mapped={mapped} ({mapped_lbs:.2f} lb), unmapped={len(out_rows)-mapped} ({total_lbs-mapped_lbs:.2f} lb)")
    print(f"  total_lbs_ai={total_lbs:.2f}, date_range={min(dates)}..{max(dates)}")
    print(f"  loc_quality={dict(lq_counts)}")
    print(f"  mapped_by_county={ {k: (county_counts[k], round(county_lbs[k], 2)) for k in sorted(county_counts)} }")


if __name__ == "__main__":
    main()
