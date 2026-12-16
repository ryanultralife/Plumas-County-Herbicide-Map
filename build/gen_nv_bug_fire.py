"""Build data/nevada/bug_fire_2026.json: the 2026 Bug Fire burn perimeter (NIFC WFIGS Interagency Perimeters,
2026-NVCCD-030683) plus the facts of BLM Carson City District's 2026-10-20 announcement of aerial pre-emergent
herbicide on 18,600 acres of BLM land inside it. BLM has not published the treatment boundary, so the map draws
the whole fire perimeter and says so. Needs network access to services3.arcgis.com; requires shapely + pyproj.
  python build/gen_nv_bug_fire.py"""
import datetime as dt, json, os, urllib.parse, urllib.request
import numpy as np
from shapely.geometry import box, mapping, shape
from shapely import transform
from pyproj import Transformer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data/nevada/bug_fire_2026.json")
SVC = "https://services3.arcgis.com/T4QMspbfLg3qTGWY/arcgis/rest/services/WFIGS_Interagency_Perimeters/FeatureServer/0/query"
FIRE_ID = "2026-NVCCD-030683"
BLM_URL = "https://www.blm.gov/announcement/blm-begin-post-fire-herbicide-treatments-north-reno"
SIMPLIFY_DEG = 0.0005   # ~50 m; keeps the file small, area changes by <0.1%

q = urllib.parse.urlencode({"where": f"attr_UniqueFireIdentifier='{FIRE_ID}'", "outSR": 4326, "f": "geojson",
    "outFields": "poly_IncidentName,poly_GISAcres,attr_UniqueFireIdentifier,attr_POOState,attr_POOCounty,"
                 "attr_FireDiscoveryDateTime,poly_PolygonDateTime,poly_MapMethod"})
feats = json.load(urllib.request.urlopen(f"{SVC}?{q}", timeout=120))["features"]
assert len(feats) == 1, f"expected one perimeter for {FIRE_ID}, got {len(feats)}"
p, geom = feats[0]["properties"], shape(feats[0]["geometry"]).buffer(0)

to_albers = Transformer.from_crs(4326, 5070, always_xy=True)   # CONUS Albers equal-area, for acreage
acres = lambda g: transform(g, lambda xy: np.column_stack(to_albers.transform(xy[:, 0], xy[:, 1]))).area / 4046.8564224
ca = geom.intersection(box(-121, 39, -120.0, 41))   # north of Lake Tahoe the CA/NV line is the 120th meridian
nv = geom.difference(box(-121, 39, -120.0, 41))
simp = geom.simplify(SIMPLIFY_DEG, preserve_topology=True)
rnd = lambda c: [round(c[0], 5), round(c[1], 5)]
gj = mapping(simp)
gj = {"type": gj["type"], "coordinates": [[[rnd(c) for c in ring] for ring in poly] for poly in
      (gj["coordinates"] if gj["type"] == "MultiPolygon" else [gj["coordinates"]])]}
if gj["type"] == "Polygon": gj["coordinates"] = gj["coordinates"][0]
day = lambda ms: dt.datetime.fromtimestamp(ms / 1000, dt.UTC).date().isoformat() if ms else None
lp = nv.representative_point()

out = {
    "updated": dt.date.today().isoformat(),
    "fire": {"name": "Bug Fire", "id": p["attr_UniqueFireIdentifier"], "discovered": day(p["attr_FireDiscoveryDateTime"]),
             "origin": f"{p['attr_POOCounty']} County, {p['attr_POOState'].replace('US-', '')}",
             "perimeter_acres": round(p["poly_GISAcres"]), "perimeter_date": day(p["poly_PolygonDateTime"]),
             "map_method": p["poly_MapMethod"], "acres_in_california": round(acres(ca)), "acres_in_nevada": round(acres(nv))},
    "treatment": {
        "status": "announced",
        "announced": "2026-10-20",
        "agency": "Bureau of Land Management, Carson City District, with the Nevada Department of Wildlife",
        "acres": 18600,
        "land": "BLM-administered public land inside the Bug Fire boundary",
        "areas": ["Petersen Mountains", "portions of Antelope Valley", "Bedell Flat", "Dogskin Mountains"],
        "method": "aerial, fixed-wing aircraft",
        "product": "a pre-emergent herbicide (product not named in the announcement)",
        "targets": ["cheatgrass", "medusahead"],
        "excluded": "private lands and a surrounding half-mile buffer are not treated by aircraft",
        "duration": "about three to five days, starting within the following few weeks",
        "boundary_published": False,
        "source_url": BLM_URL,
    },
    "label": [round(lp.y, 5), round(lp.x, 5)],
    "geometry": gj,
    "sources": {"perimeter": f"NIFC WFIGS Interagency Perimeters ({FIRE_ID}), retrieved {dt.date.today().isoformat()}; "
                             f"simplified to ~50 m", "treatment": f"BLM news release, 2026-10-20: {BLM_URL}"},
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT + ".tmp", "w", encoding="utf-8", newline="\n") as f:
    json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    f.write("\n")
os.replace(OUT + ".tmp", OUT)
print(OUT, out["fire"], os.path.getsize(OUT), "bytes")
