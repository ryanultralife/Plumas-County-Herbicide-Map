#!/usr/bin/env python3
"""Link existing Santa Clara PUR applications to county permitted-site boundaries.

Reads the committed county field layer, the PUR join files (one row per
application, app_id = pur:{year}:{use_no}), the CDPR udc file for the county and
year, and the CDPR Santa Clara PLSS shapefile. Only exact permit + site + year
matches are kept. Existing application coordinates are never changed.

Writes data/field_boundaries/santa_clara_fields.geojson and summary.json. The
row-level links go to a private output path outside the repository and are
loaded into staging.santa_clara_field_links.

Usage:
  python build_santa_clara_fields.py --join-dir DIR --plss SHP \
      --udc 2022=udc22_43.txt --udc 2024=udc24_43.txt --links OUT.csv
"""
import argparse, collections as C, csv, gzip, json, os, warnings
import shapefile, shapely
from shapely.geometry import shape, mapping, MultiPolygon
from shapely.ops import unary_union
from pyproj import Transformer
import numpy as np

warnings.filterwarnings("ignore")
csv.field_size_limit(10**9)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
SRC = os.path.join(HERE, "..", "santa-clara", "santa-clara-field-boundaries.geojson")
OUT = os.path.join(ROOT, "data", "field_boundaries", "santa_clara_fields.geojson")
MAX_FROM_SECTION_M = 1609.0  # one mile beyond the reported section
LABEL = "Permitted site boundary, not treated acres"

to_m = Transformer.from_crs(4326, 3310, always_xy=True)
to_ll = Transformer.from_crs(3310, 4326, always_xy=True)

def reproj(g, t):
    return shapely.transform(g, lambda a: np.column_stack(t.transform(a[:, 0], a[:, 1])))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--join-dir", required=True)
    ap.add_argument("--plss", required=True)
    ap.add_argument("--udc", action="append", required=True)
    ap.add_argument("--links", required=True)
    a = ap.parse_args()
    if os.path.abspath(a.links).startswith(ROOT + os.sep):
        raise SystemExit("--links must be outside the repository")

    layer = json.load(open(SRC))["features"]
    fields = C.defaultdict(list)
    for f in layer:
        p = f["properties"]
        if p["most_recent_for_year"]:
            fields[(p["permit_num"], p["site_id"], int(p["permit_year"]))].append(f)

    sec = C.defaultdict(list)
    for sr in shapefile.Reader(a.plss).iterShapeRecords():
        sec[sr.record["CO_MTRS"]].append(shape(sr.shape.__geo_interface__).buffer(0))
    sec = {k: unary_union(v) if len(v) > 1 else v[0] for k, v in sec.items()}

    summary, kept, links = {}, [], []
    for spec in sorted(a.udc):
        ys, path = spec.split("=", 1)
        y = int(ys)
        udc = {}
        for r in csv.DictReader(open(path, encoding="latin-1", newline="")):
            u = r["use_no"].strip()
            v = (r["grower_id"].strip(), r["site_loc_id"].strip(), r["comtrs"].strip())
            if udc.setdefault(u, v) != v:
                raise SystemExit("conflicting udc rows for " + u)
        J = os.path.join(a.join_dir, f"santa_clara_pur_field_join_{y}.csv.gz")
        rows = list(csv.DictReader(gzip.open(J, "rt")))
        kinds = C.Counter(r["match"] for r in rows)
        M = [r for r in rows if r["match"] == "permit_site_year_match"]
        n = C.Counter()
        bysite = {}
        for r in M:
            if r["app_id"] != f"pur:{y}:{r['use_no']}":
                raise SystemExit("bad app_id")
            gid, sid, comtrs = udc[r["use_no"]]
            permit, site = r["permit_num"], r["site_loc_id"]
            if gid[:2] != "43" or gid[4:].upper() != permit or sid != site or comtrs != r["comtrs"]:
                raise SystemExit("join row disagrees with udc: " + r["app_id"])
            key = (permit, site, y)
            if key not in fields:
                n["skipped_not_exact_site"] += 1; continue
            if gid[2:4] != f"{y % 100:02d}":
                n["skipped_grower_id_other_year"] += 1; continue
            if not comtrs or comtrs not in sec:
                n["skipped_no_reported_section"] += 1; continue
            if key not in bysite:
                fs = fields[key]
                g = unary_union([reproj(shape(f["geometry"]), to_m).buffer(0) for f in fs])
                bysite[key] = {"g": g, "fs": fs, "rows": []}
            s = bysite[key]
            d = s["g"].distance(sec[comtrs])
            if d > MAX_FROM_SECTION_M:
                n["skipped_far_from_reported_section"] += 1; continue
            s["rows"].append((r["app_id"], round(d)))
        sites = 0
        for key, s in bysite.items():
            if s["rows"]:
                kept.append((key, s)); sites += 1; n["linked"] += len(s["rows"])
        summary[str(y)] = {
            "pur_rows_with_permit": len(rows),
            "exact_matches": len(M),
            "linked": n["linked"],
            "skipped": {k[8:]: v for k, v in sorted(n.items()) if k.startswith("skipped_")},
            "linked_fields": sites,
            "not_exact_matches": {k: v for k, v in sorted(kinds.items()) if k != "permit_site_year_match"},
        }

    # Opaque ids in geographic order, so ids do not follow permit order.
    kept.sort(key=lambda t: (t[0][2], round(t[1]["g"].centroid.y), round(t[1]["g"].centroid.x), t[1]["g"].area))
    feats, seq = [], C.Counter()
    for (permit, site, y), s in kept:
        seq[y] += 1
        fid = f"scc{y}-{seq[y]:04d}"
        g = s["g"].simplify(2.0, preserve_topology=True)
        ll = reproj(g, to_ll)
        if ll.geom_type == "Polygon":
            ll = MultiPolygon([ll])
        ll = shapely.set_precision(ll, 0.00001)
        if ll.geom_type == "Polygon":
            ll = MultiPolygon([ll])
        geo = mapping(ll)
        coords = [[[[round(x, 5), round(yy, 5)] for x, yy in ring] for ring in poly] for poly in geo["coordinates"]]
        far = max(d for _, d in s["rows"])
        dist = "overlaps" if far == 0 else "within_1_mile"
        feats.append({"type": "Feature", "id": fid, "properties": {
            "field_id": fid, "county": "Santa Clara", "year": y,
            "boundary_acres": round(s["g"].area / 4046.8564224, 2),
            "parts": len(coords),
            "linked_applications": len(s["rows"]),
            "reported_section_relation": dist,
            "confidence": "Moderate",
            "record_type": "permitted_site_boundary", "label": LABEL,
        }, "geometry": {"type": "MultiPolygon", "coordinates": coords}})
        for app_id, d in sorted(s["rows"]):
            links.append((app_id, fid, y, permit, site, d))

    meta = {
        "label": LABEL,
        "record_type": "permitted_site_boundary",
        "description": "Boundaries of permitted pesticide-use sites in Santa Clara County that match existing 2022 and 2024 PUR applications on permit, site and year. A boundary shows where a site is permitted. It does not show that the whole area was treated.",
        "acres_note": "boundary_acres is the area inside the permitted site boundary, not treated acres. The same land can appear in both years, so do not add years together.",
        "count_note": "linked_applications counts existing applications that are already on the map. They are not new applications.",
        "coverage": "Santa Clara County, 2022 and 2024 only.",
        "confidence": "Moderate. Applications match on permit, site and year, and each boundary is in or within one mile of the reported survey section. The boundary is the permitted site, not the treated spot.",
        "fields": len(feats),
        "by_year": {k: {"fields": v["linked_fields"], "linked_applications": v["linked"]} for k, v in summary.items()},
        "source": "Santa Clara County Division of Agriculture permitted-site boundaries (release 26-2393), linked to CDPR pesticide use reports.",
        "request_ids": ["scc-ag-sites"],
        "records": "data/incoming/2026-12/santa-clara-fields-2026-12-28/",
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump({"type": "FeatureCollection", "metadata": meta, "features": feats}, f, separators=(",", ":"))
        f.write("\n")
    with open(os.path.join(HERE, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2); f.write("\n")
    with open(a.links, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["app_id", "field_id", "year", "permit_num", "site_id", "section_distance_m"])
        w.writerows(links)
    print(json.dumps(summary, indent=1))

if __name__ == "__main__":
    main()
