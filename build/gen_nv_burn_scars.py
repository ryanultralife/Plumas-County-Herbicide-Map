"""Build data/nevada/burn_scars_2026.json: 2026 burn scars north of Reno where herbicide has been announced, reported or
discussed, each with its NIFC WFIGS Interagency Perimeter and a status that says how solid the herbicide claim is:
  announced    - the land agency itself announced the treatment (agency news release)
  reported     - a news report quotes someone describing a planned treatment; no agency document seen
  no_decision  - only an advocacy group's account; it says no herbicide decision has been made
No agency has published a treatment boundary for any of these, so the map draws whole fire perimeters and says so.
Staff and spokespeople are described by role, never by name. Needs services3.arcgis.com; requires shapely + pyproj.
  python build/gen_nv_burn_scars.py"""
import datetime as dt, json, os, urllib.parse, urllib.request
import numpy as np
from shapely.geometry import box, mapping, shape
from shapely import transform
from pyproj import Transformer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data/nevada/burn_scars_2026.json")
SVC = "https://services3.arcgis.com/T4QMspbfLg3qTGWY/arcgis/rest/services/WFIGS_Interagency_Perimeters/FeatureServer/0/query"
SIMPLIFY_DEG = 0.0005   # ~50 m; keeps the file small, area changes by <0.1%
BLM_BUG = "https://www.blm.gov/announcement/blm-begin-post-fire-herbicide-treatments-north-reno"
KOLO_HAWK = "https://www.kolotv.com/2026/10/30/new-treatment-aims-stop-cheatgrass-taking-over-hawk-fire-burn-area/"
PNV_POST = "https://www.protectnevada.us/news-updates/blog-post-title-three-y3peb-4lwnz-pd9y5-drh94-n6ns2"

FIRES = [
    {"id": "2026-NVCCD-030683", "name": "Bug Fire", "status": "announced",
     "headline": "aerial herbicide announced by BLM",
     "plan": {
         "agency": "Bureau of Land Management, Carson City District, with the Nevada Department of Wildlife",
         "date": "2026-10-20",
         "acres": 18600,
         "where": "BLM-administered public land inside the fire boundary: Petersen Mountains, portions of Antelope Valley, Bedell Flat, Dogskin Mountains",
         "method": "aerial, fixed-wing aircraft",
         "product": "a pre-emergent herbicide (product not named in the announcement)",
         "targets": "cheatgrass and medusahead",
         "notes": ["BLM: private lands and a surrounding half-mile buffer are not treated by aircraft.",
                   "Records requested: FOIA to BLM Nevada filed 2026-12-15 (tracker row blm-nv-bug-fire-foia)."]},
     "sources": [{"label": "BLM news release", "date": "2026-10-20", "url": BLM_BUG}]},
    {"id": "2026-NVTMFX-030739", "name": "Hawk Fire", "status": "reported",
     "headline": "aerial pre-emergent reported as planned (Nevada Department of Wildlife)",
     "plan": {
         "agency": "Nevada Department of Wildlife (as described by a Theodore Roosevelt Conservation Partnership representative)",
         "date": "2026-10-30",
         "acres": None,
         "where": "Likely the entire fire scar, per the account",
         "method": "aerial, by helicopter, followed by aerial seeding the next year",
         "product": "indaziflam, a pre-emergent herbicide that the account says controls cheatgrass for up to three years",
         "targets": "cheatgrass and medusahead",
         "notes": ["The account says treatment would begin soon and could be completed within months; the same product is also planned for the Stallion Fire scar and the Peavine area.",
                   "No agency announcement or decision document seen. Protect Nevada (an advocacy group), which points residents to the Forest Service's Carson Ranger District for this fire, says no herbicide treatment decision has been made for the Hawk and Bull fires and that spraying is not expected before fall 2027."]},
     "sources": [{"label": "KOLO 8 News Now", "date": "2026-10-30", "url": KOLO_HAWK},
                 {"label": "Protect Nevada post", "date": "2026-10-26", "url": PNV_POST}]},
    {"id": "2026-NVTMFX-030869", "name": "Bull Fire", "status": "no_decision",
     "headline": "no herbicide decision reported",
     "plan": {
         "agency": "USDA Forest Service, Humboldt-Toiyabe National Forest, Carson Ranger District (per Protect Nevada)",
         "date": "2026-10-26",
         "acres": None,
         "where": None,
         "method": None,
         "product": None,
         "targets": None,
         "notes": ["Protect Nevada (an advocacy group) says no herbicide treatment decision has been made for the Hawk and Bull fires, that herbicide is being considered, and that spraying is not expected before fall 2027.",
                   "No agency document seen. The fire burned west of, and partly into, the Hawk Fire scar."]},
     "sources": [{"label": "Protect Nevada post", "date": "2026-10-26", "url": PNV_POST}]},
]

to_albers = Transformer.from_crs(4326, 5070, always_xy=True)   # CONUS Albers equal-area, for acreage
acres = lambda g: transform(g, lambda xy: np.column_stack(to_albers.transform(xy[:, 0], xy[:, 1]))).area / 4046.8564224
CA = box(-121, 39, -120.0, 41)   # north of Lake Tahoe the CA/NV line is the 120th meridian
rnd = lambda c: [round(c[0], 5), round(c[1], 5)]
day = lambda ms: dt.datetime.fromtimestamp(ms / 1000, dt.UTC).date().isoformat() if ms else None
today = dt.date.today().isoformat()

def perimeter(fire_id):
    q = urllib.parse.urlencode({"where": f"attr_UniqueFireIdentifier='{fire_id}'", "outSR": 4326, "f": "geojson",
        "outFields": "poly_IncidentName,poly_GISAcres,attr_UniqueFireIdentifier,attr_POOState,attr_POOCounty,"
                     "attr_FireDiscoveryDateTime,poly_PolygonDateTime,poly_MapMethod"})
    feats = json.load(urllib.request.urlopen(f"{SVC}?{q}", timeout=120))["features"]
    assert len(feats) == 1, f"expected one perimeter for {fire_id}, got {len(feats)}"
    return feats[0]["properties"], shape(feats[0]["geometry"]).buffer(0)

out = {"updated": today, "status_legend": {k.strip(): v.strip() for k, v in
       (l.split(" - ", 1) for l in __doc__.split("\n")[2:5])}, "fires": []}
for f in FIRES:
    p, geom = perimeter(f["id"])
    simp = mapping(geom.simplify(SIMPLIFY_DEG, preserve_topology=True))
    polys = simp["coordinates"] if simp["type"] == "MultiPolygon" else [simp["coordinates"]]
    nv = geom.difference(CA)
    lp = (nv if not nv.is_empty else geom).representative_point()
    out["fires"].append({**f,
        "perimeter": {"acres": round(p["poly_GISAcres"]), "date": day(p["poly_PolygonDateTime"]), "map_method": p["poly_MapMethod"],
                      "discovered": day(p["attr_FireDiscoveryDateTime"]),
                      "origin": f"{p['attr_POOCounty']} County, {p['attr_POOState'].replace('US-', '')}",
                      "acres_in_california": round(acres(geom.intersection(CA))), "acres_in_nevada": round(acres(nv)),
                      "source": f"NIFC WFIGS Interagency Perimeters ({f['id']}), retrieved {today}; simplified to ~50 m"},
        "label": [round(lp.y, 5), round(lp.x, 5)],
        "geometry": {"type": "MultiPolygon", "coordinates": [[[rnd(c) for c in ring] for ring in poly] for poly in polys]}})
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT + ".tmp", "w", encoding="utf-8", newline="\n") as fh:
    json.dump(out, fh, ensure_ascii=False, separators=(",", ":"))
    fh.write("\n")
os.replace(OUT + ".tmp", OUT)
for f in out["fires"]: print(f["name"], f["status"], f["perimeter"], f["label"])
print(OUT, os.path.getsize(OUT), "bytes")
