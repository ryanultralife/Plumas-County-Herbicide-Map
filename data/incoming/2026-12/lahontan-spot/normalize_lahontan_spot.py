#!/usr/bin/env python3
"""Lahontan Water Board (Region 6) SPoT station chemistry schedule, 2018-2025 -> long CSV.

Source: "R6_2018-2025_Data Chemistry_SPoT.xlsx", first batch of the Lahontan Regional Water
Quality Control Board's records response (received 2026-12-10). One sheet,
"R6 2018-2025 Chemistry": 6 Stream Pollution Trends (SPoT) stations with coordinates, and for
each analyte group (merged header cells: Pyrethroids, Organochlorines, PCBs, PAHs, PBDEs,
Fipronil, PFAS, Metals, TOC) the years in which that group was analyzed.

The sheet is a sampling schedule, not results: it has no concentrations, units, detection
flags or sample dates. This script only reshapes it to one row per station, analyte group
and year. Nothing is estimated or filled in. No personal data is in the file.

Usage (from the repo root):
    python data/incoming/2026-12/lahontan-spot/normalize_lahontan_spot.py <raw workbook>
"""
import csv, io, os, sys, json, collections
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lahontan-spot-2018-2025-schedule.csv")
STATIONS = os.path.join(HERE, "lahontan-spot-stations.csv")

def main():
    if len(sys.argv) < 2:
        sys.exit("usage: normalize_lahontan_spot.py <raw workbook>")
    wb = openpyxl.load_workbook(sys.argv[1], data_only=True)
    ws = wb["R6 2018-2025 Chemistry"]
    rows = list(ws.iter_rows(values_only=True))
    # group label for every column, from the merged header ranges
    group = {}
    for rng in ws.merged_cells.ranges:
        if rng.min_row == 1:
            label = str(ws.cell(1, rng.min_col).value or "").strip()
            for c in range(rng.min_col, rng.max_col + 1):
                group[c - 1] = label
    for i, v in enumerate(rows[0]):
        if v and i >= 4 and i not in group:
            group[i] = str(v).strip()
    long, stations = [], []
    per_group = collections.Counter()
    for r in rows[1:]:
        if not r or not r[0]:
            continue
        code, name, lat, lon = (str(r[0]).strip(), str(r[1]).strip(), r[2], r[3])
        stations.append([code, name, lat, lon])
        for i, v in enumerate(r):
            if i in group and v not in (None, ""):
                long.append([code, name, lat, lon, group[i], int(v)])
                per_group[group[i]] += 1
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["station_code", "station_name", "lat", "lon", "analyte_group", "year_sampled"])
        w.writerows(long)
    with io.open(STATIONS, "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["station_code", "station_name", "lat", "lon"])
        w.writerows(stations)
    years = sorted({x[5] for x in long})
    summ = {"source_rows": len(stations), "schedule_rows": len(long), "stations": len(stations),
            "years": [years[0], years[-1]] if years else [],
            "station_years_by_group": dict(sorted(per_group.items())),
            "has_results": False,
            "herbicide_groups": [], "note": "Sampling schedule only; no concentrations, units or detection flags."}
    json.dump(summ, open(os.path.join(HERE, "normalize_summary.json"), "w"), indent=1)
    print(json.dumps(summ))

if __name__ == "__main__":
    main()
