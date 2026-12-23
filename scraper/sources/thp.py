"""
Source module: CAL FIRE Timber Harvest Plans (THP/NTMP) -- private timberland.
THPs frequently specify site-prep / release herbicide use. Queries the CAL FIRE
Timber Harvest ArcGIS service by county.

NOTE: confirm ENDPOINT against the current CAL FIRE Timber Harvest Viewer (ds816)
before a production run; field names below are mapped defensively.
Viewer: https://www.fire.ca.gov/what-we-do/natural-resource-management/forest-practice
"""
import sys, os, time, datetime, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import lib
try:
    import requests
except ImportError:
    requests = None

# CAL FIRE Timber Harvesting Plans, public view, layer 0 "THPs" (approved plans,
# most recent 15 years; layer 2 "THPs_Historical" holds 1997-2010). The previous
# CAL_FIRE_Timber_Harvesting_Plans_All_WGS84 layer [ds816] now returns
# {"error":{"code":400,"message":"Invalid URL"}}.
# Verified 2026-12-23; fields: COUNTY, THP_YEAR, THP_NUM, HD_NUM, TIMBEROWNR/LANDOWNER,
# GIS_ACRES, SILVI_CAT/SILVI_1 (silviculture), PLAN_STAT, APPROVED.
# THP polygons carry no herbicide or spray detail: reference/context only.
ENDPOINT = ("https://services1.arcgis.com/jUJYIo9tSA7EHvfZ/ArcGIS/rest/services/"
            "CAL_FIRE_Timber_Harvest_Plans_Service_view_Public/FeatureServer/0/query")
MIN_YEAR = 2020

# regions.json county name -> CAL FIRE COUNTY code. Codes are the layer's COUNTY
# coded-value domain (identical on layers 0 and 2), checked 2026-12-23 against the
# distinct COUNTY values in the service. The first three letters of the name are
# wrong for 15 counties: El Dorado, Marin, Contra Costa, Los Angeles, Mono, and the
# San/Santa counties. El Dorado also picked up a trailing space ("EL ").
COUNTY_CODES = {
    "Alameda": "ALA", "Alpine": "ALP", "Amador": "AMA", "Butte": "BUT",
    "Calaveras": "CAL", "Colusa": "COL", "Contra Costa": "CCA", "Del Norte": "DEL",
    "El Dorado": "ELD", "Fresno": "FRE", "Glenn": "GLE", "Humboldt": "HUM",
    "Imperial": "IMP", "Inyo": "INY", "Kern": "KER", "Kings": "KIN",
    "Lake": "LAK", "Lassen": "LAS", "Los Angeles": "LAN", "Madera": "MAD",
    "Marin": "MAN", "Mariposa": "MAR", "Mendocino": "MEN", "Merced": "MER",
    "Modoc": "MOD", "Mono": "MOO", "Monterey": "MON", "Napa": "NAP",
    "Nevada": "NEV", "Orange": "ORA", "Placer": "PLA", "Plumas": "PLU",
    "Riverside": "RIV", "Sacramento": "SAC", "San Benito": "SBO",
    "San Bernardino": "SBR", "San Diego": "SDO", "San Francisco": "SFO",
    "San Joaquin": "SJN", "San Luis Obispo": "SLO", "San Mateo": "SMO",
    "Santa Barbara": "SBA", "Santa Clara": "SCL", "Santa Cruz": "SCR",
    "Shasta": "SHA", "Sierra": "SIE", "Siskiyou": "SIS", "Solano": "SOL",
    "Sonoma": "SON", "Stanislaus": "STA", "Sutter": "SUT", "Tehama": "TEH",
    "Trinity": "TRI", "Tulare": "TUL", "Tuolumne": "TUO", "Ventura": "VEN",
    "Yolo": "YOL", "Yuba": "YUB",
}


def _iso_date(ms):
    """ArcGIS epoch milliseconds (UTC) -> 'YYYY-MM-DD'; None stays None."""
    if ms is None or ms == "":
        return None
    return datetime.datetime.fromtimestamp(int(ms) / 1000, datetime.timezone.utc).strftime("%Y-%m-%d")


def _page(where, offset):
    params = {"where": where, "outFields": "*", "returnGeometry": "true",
              "outSR": "4326", "f": "json", "resultOffset": offset, "resultRecordCount": 1000}
    params["orderByFields"] = "OBJECTID"  # stable paging
    r = requests.get(ENDPOINT + "?" + urllib.parse.urlencode(params), timeout=180)
    r.raise_for_status()
    d = r.json()
    if "error" in d:  # ArcGIS reports failures in a 200 response body
        raise RuntimeError(f"ArcGIS error: {d['error']}")
    return d


def pull(region_key, region):
    if requests is None:
        sys.exit("pip install requests")
    # this layer stores COUNTY as a 3-letter code (Plumas->PLU, Butte->BUT, ...)
    missing = [c["name"] for c in region["counties"] if c["name"] not in COUNTY_CODES]
    if missing:
        sys.exit(f"[thp] no CAL FIRE county code for: {', '.join(missing)}")
    codes = "','".join(COUNTY_CODES[c["name"]] for c in region["counties"])
    where = f"COUNTY IN ('{codes}') AND THP_YEAR>={MIN_YEAR}"
    rows, pulled, offset = [], time.strftime("%Y-%m-%d"), 0
    while True:
        try:
            d = _page(where, offset)
        except Exception as e:
            print(f"  [thp] skipped ({e}); verify ENDPOINT")
            return rows
        feats = d.get("features", [])
        for ft in feats:
            a = {k.lower(): v for k, v in ft.get("attributes", {}).items()}
            g = ft.get("geometry", {})
            lon = lat = None
            if g.get("rings"):
                ring = g["rings"][0]
                lon = sum(p[0] for p in ring) / len(ring)
                lat = sum(p[1] for p in ring) / len(ring)
            silvi = " / ".join(x for x in (a.get("silvi_cat"), a.get("silvi_1")) if x)
            rows.append({
                # One row per plan polygon. THP_NUM repeats across counties and years,
                # and a plan (HD_NUM) has many polygons, so the id is the plan number
                # plus the polygon's GlobalID, which is unique and stable across
                # service refreshes (OBJECTID can be renumbered on republish).
                "app_id": f"thp:{a.get('hd_num') or 'nohd'}:{a.get('globalid') or a.get('objectid')}", "source": "thp",
                "region": region_key, "date": _iso_date(a.get("approved")), "year": a.get("thp_year"),
                "lat": lat, "lon": lon, "county": a.get("county"), "land_type": "forestry",
                "owner": a.get("timberownr") or a.get("landowner"),
                "product": None, "active_ingredient": None, "amount": a.get("gis_acres"),
                "unit": "acres", "method": None,
                "activity": "Timber Harvest Plan" + (f" ({silvi})" if silvi else ""),
                "project": str(a.get("hd_num") or a.get("thp_num") or ""), "status": a.get("plan_stat") or "plan",
                "url": "https://caltreesplans.resources.ca.gov/caltrees/", "pulled": pulled})
        if not d.get("exceededTransferLimit") and len(feats) < 1000:
            break
        offset += len(feats)
        if not feats:
            break
    print(f"  [thp] {len(rows)} plans")
    return rows
