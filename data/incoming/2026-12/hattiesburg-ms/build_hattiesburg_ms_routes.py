#!/usr/bin/env python3
"""Build the ChemPro route atlas tables for Hattiesburg MS.

The five pages of "ChemPro Services Spray Contract Routes.pdf" were read from
the page images. Each page was aligned to TIGER road centerlines and the blue
route lines were matched to the 21 staged ditch spray areas. Nothing here is
staged: the routes repeat areas that are already staged.
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = "ChemPro Services Spray Contract Routes.pdf"

# area number -> route pages showing a blue route line on that area
ON_ROUTE = {
    2: "1; 2", 3: "1; 2", 4: "1; 2", 5: "1; 2", 6: "1; 2", 7: "1; 3", 8: "1; 3; 4",
    9: "1; 4", 10: "1; 4", 11: "1; 3; 4", 13: "1; 3", 14: "1; 3", 15: "1; 3",
    16: "1; 3", 18: "1; 5", 19: "1; 5", 20: "1; 5", 21: "1; 5",
}
PARTIAL = {6: "route_covers_part_of_area", 13: "route_covers_part_of_area",
           15: "route_covers_part_of_area", 21: "route_covers_part_of_area"}

# page, also on, instruction, area, nearby street as printed, approx lat, lon
NOTES = [
    (2, "1", "stop_at_walking_bridge", 3, "Lakeview Rd", 31.354, -89.339),
    (2, "1", "spray_both_sides_of_bridge", 5, "Beverly Hills Dr", 31.347, -89.350),
    (3, "1", "ground_cover", 11, "Hardy St at Eaton St", 31.326, -89.294),
    (3, "1", "ground_cover", 11, "Hardy St near N Main St", 31.325, -89.291),
    (4, "1", "no_spray_sign_with_groundcover", 11, "north of Lincoln Rd near Fairmont Pl", 31.306, -89.345),
    (1, "", "water_source_or_office", 15, "east of Edwards St", 31.308, -89.281),
]


def aid(n):
    return f"ms_hattiesburg_ditch_{n:02d}"


def write(name, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    with open(os.path.join(HERE, "hattiesburg-ms-ditch-spray-areas.csv")) as f:
        areas = list(csv.DictReader(f))
    assert len(areas) == 21
    cover = []
    for a in areas:
        n = int(a["record_id"][-2:])
        pages = ON_ROUTE.get(n, "")
        cover.append({
            "record_id": a["record_id"], "source_file": SRC, "on_route_atlas": "yes" if pages else "no",
            "route_pages": pages, "flags": PARTIAL.get(n, ""), "transcribed": "yes",
        })
    notes = [{
        "note_id": f"ms_hattiesburg_route_note_{i:02d}", "source_file": SRC, "page": p,
        "also_on_page": also, "instruction": ins, "record_id": aid(n), "near_street": st,
        "approx_lat": f"{la:.3f}", "approx_lon": f"{lo:.3f}", "staged": "no", "transcribed": "yes",
    } for i, (p, also, ins, n, st, la, lo) in enumerate(NOTES, 1)]
    unmatched = [{
        "mark_id": "ms_hattiesburg_route_mark_01", "source_file": SRC, "page": 4, "also_on_page": "1",
        "near_street": "US Hwy 98 between University Pl and Lakewood Dr", "county": "Lamar",
        "approx_lat": "31.322", "approx_lon": "-89.379", "nearest_record_id": aid(9),
        "flags": "not_in_staged_areas", "staged": "no", "transcribed": "yes",
    }]
    write("hattiesburg-ms-route-area-coverage.csv", cover)
    write("hattiesburg-ms-route-notes.csv", notes)
    write("hattiesburg-ms-route-unmatched-marks.csv", unmatched)
    path = os.path.join(HERE, "normalize_summary.json")
    with open(path) as f:
        d = json.load(f)
    d["route_atlas"] = {
        "pages": 5, "areas_on_route": len(ON_ROUTE),
        "areas_not_on_route": [aid(n) for n in range(1, 22) if n not in ON_ROUTE],
        "notes": len(notes), "unmatched_marks": len(unmatched), "staged": 0,
    }
    with open(path, "w") as f:
        json.dump(d, f, indent=1)
    print(json.dumps(d["route_atlas"]))


if __name__ == "__main__":
    main()
