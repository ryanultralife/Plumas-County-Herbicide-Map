#!/usr/bin/env python3
"""Re-check open public data for the MI / PA / IA area audit (2026-12-23).

Read-only. Queries public ArcGIS REST directories and layers, the federal Water
Quality Portal (WQP) and the SRBC Water Quality Portal, and writes
harvest_check_summary.json next to this script. Nothing is loaded or staged.

Monitoring results are monitoring results, not applications: they are only
catalogued here and never counted as applications, acres or pounds.

Only counts and category fields are read. Staff, comment, email and note fields
are never requested.
"""
import collections
import csv
import datetime
import hashlib
import html
import io
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import zipfile
import http.cookiejar

csv.field_size_limit(10**9)
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "harvest_check_summary.json")
UA = {"User-Agent": "Mozilla/5.0 (SprayMap open-data check)"}


def get(url, timeout=300, tries=3):
    """GET via curl (some state GIS hosts drop Python's TLS handshake)."""
    import subprocess
    last = None
    for i in range(tries):
        p = subprocess.run(["curl", "-s", "-L", "--fail", "-m", str(timeout), "-A", UA["User-Agent"], url],
                           capture_output=True)
        if p.returncode == 0:
            return p.stdout
        last = RuntimeError(f"curl exit {p.returncode} for {url.split('?')[0]}")
        time.sleep(3)
    raise last


def get_json(url, timeout=120):
    return json.loads(get(url, timeout=timeout).decode("utf-8", "ignore"))


def ago_search(q, limit=100):
    out, start = [], 1
    while start != -1 and len(out) < 1000:
        u = "https://www.arcgis.com/sharing/rest/search?" + urllib.parse.urlencode(
            {"q": q, "num": limit, "start": start, "f": "json"})
        d = get_json(u)
        out += d.get("results", [])
        start = d.get("nextStart", -1)
    return [{"title": r.get("title"), "type": r.get("type"), "url": r.get("url")} for r in out]


def count(layer_url, where="1=1"):
    d = get_json(layer_url.rstrip("/") + "/query?" + urllib.parse.urlencode(
        {"where": where, "returnCountOnly": "true", "f": "json"}))
    return d.get("count", d.get("error"))


def directory(url):
    d = get_json(url.rstrip("/") + "?f=json")
    return {"folders": d.get("folders", []),
            "services": sorted({s["name"] for s in d.get("services", [])})}


KW = re.compile(r"herb|spray|pestic|weed|mosq|invas|veget|chem|treat", re.I)

# ---------------------------------------------------------------- spray / GIS
def check_gis():
    res = {}
    # Michigan: Ingham County Drain Commissioner / Road Department org and City of Lansing org
    ingham = directory("https://services3.arcgis.com/ySzhFSJfYeginRjx/arcgis/rest/services")
    lansing = directory("https://services1.arcgis.com/pNPbgWy7hpfFGWoZ/arcgis/rest/services")
    meridian = directory("https://services3.arcgis.com/HRPzojnqx690rKLQ/arcgis/rest/services")
    res["mi_ingham_org_services"] = {"url": "https://services3.arcgis.com/ySzhFSJfYeginRjx/arcgis/rest/services",
                                     "count": len(ingham["services"]),
                                     "keyword_hits": [s for s in ingham["services"] if KW.search(s)]}
    res["mi_lansing_org_services"] = {"url": "https://services1.arcgis.com/pNPbgWy7hpfFGWoZ/arcgis/rest/services",
                                      "count": len(lansing["services"]),
                                      "keyword_hits": [s for s in lansing["services"] if KW.search(s)]}
    res["mi_meridian_twp_org_services"] = {"url": "https://services3.arcgis.com/HRPzojnqx690rKLQ/arcgis/rest/services",
                                           "count": len(meridian["services"]),
                                           "keyword_hits": [s for s in meridian["services"] if KW.search(s)]}
    res["mi_lansing_mow_count"] = count("https://services1.arcgis.com/pNPbgWy7hpfFGWoZ/arcgis/rest/services/MOW/FeatureServer/0")
    res["mi_meridian_2024_spray_treatment_count"] = count(
        "https://services3.arcgis.com/HRPzojnqx690rKLQ/arcgis/rest/services/2024_Spray_Treatment/FeatureServer/1")
    res["mi_ago_searches"] = {q: ago_search(q) for q in [
        "Ingham County herbicide", "Lansing herbicide", "Ingham County spray", "Lansing spray",
        "Ingham mosquito", "Lansing mosquito", "MDOT herbicide"]}
    res["mi_ago_searches"] = {q: {"count": len(v), "titles": [x["title"] for x in v][:15]}
                              for q, v in res["mi_ago_searches"].items()}
    egle = directory("https://gisagoegle.state.mi.us/arcgis/rest/services/EGLE")
    res["mi_egle_services"] = egle["services"]

    # Pennsylvania: PennDOT
    pd = directory("https://gis.penndot.gov/arcgis/rest/services")
    pd_op = directory("https://gis.penndot.gov/arcgis/rest/services/opendata")
    res["pa_penndot_folders"] = pd["folders"]
    res["pa_penndot_opendata_services"] = pd_op["services"]
    res["pa_penndot_keyword_hits"] = [s for s in pd_op["services"] if KW.search(s)]
    res["pa_ago_searches"] = {q: {"count": len(ago_search(q))} for q in
                              ["PennDOT herbicide", "PennDOT spray", "PennDOT roadside", "SRBC pesticide", "SRBC herbicide"]}

    # Iowa DOT
    ia = directory("https://services.arcgis.com/8lRhdTsQyJpO52F1/arcgis/rest/services")
    res["ia_dot_services"] = {"count": len(ia["services"]),
                              "keyword_hits": [s for s in ia["services"] if KW.search(s)]}
    base = "https://services.arcgis.com/8lRhdTsQyJpO52F1/arcgis/rest/services"
    res["ia_dot_spray_locations_count"] = count(base + "/WeedSprayLocations_NonEditable/FeatureServer/0")
    res["ia_dot_weed_locations_count"] = count(base + "/WeedSprayLocations_NonEditable/FeatureServer/1")
    res["ia_dot_weed_locations_by_district"] = ia_weed_locations_by_district(base)
    for s in ("Weed_Spray", "WeedSpray2022"):
        try:
            d = get_json(f"{base}/{s}/FeatureServer?f=json")
            res[f"ia_dot_{s}"] = d.get("error", "accessible")
        except Exception as e:
            res[f"ia_dot_{s}"] = str(e)
    return res


def ia_weed_locations_by_district(base):
    """Assign Iowa DOT Weed Locations (layer 1, a weed-patch inventory) to DOT maintenance districts."""
    try:
        from shapely.geometry import shape, Polygon
    except ImportError:
        return "shapely not installed; district split skipped"
    feats, offset = [], 0
    while True:
        d = get_json(base + "/WeedSprayLocations_NonEditable/FeatureServer/1/query?" + urllib.parse.urlencode(
            {"where": "1=1", "outFields": "OBJECTID,InventoryD", "returnGeometry": "true", "outSR": "4326",
             "resultOffset": offset, "resultRecordCount": 1000, "f": "json"}))
        fs = d.get("features", [])
        feats += fs
        if not d.get("exceededTransferLimit") or not fs:
            break
        offset += len(fs)
    dist = get_json(base + "/Maintenance_District_View/FeatureServer/0/query?" + urllib.parse.urlencode(
        {"where": "1=1", "outFields": "DISTRICT_NUMBER", "returnGeometry": "true", "outSR": "4326", "f": "geojson"}))
    polys = [(f["properties"]["DISTRICT_NUMBER"], shape(f["geometry"])) for f in dist["features"]]
    by_d = collections.Counter()
    by_dy = collections.Counter()
    for f in feats:
        g = f.get("geometry") or {}
        p = Polygon(g["rings"][0]).representative_point() if g.get("rings") else None
        hit = [n for n, poly in polys if p is not None and poly.contains(p)]
        dnum = str(hit[0]) if hit else "outside"
        t = f["attributes"].get("InventoryD")
        yr = datetime.datetime.fromtimestamp(t / 1000, datetime.UTC).year if t else None
        by_d[dnum] += 1
        by_dy[f"{dnum}|{yr}"] += 1
    return {"features": len(feats), "unique_objectids": len({f["attributes"]["OBJECTID"] for f in feats}),
            "by_district": dict(sorted(by_d.items())), "by_district_year": dict(sorted(by_dy.items()))}


# ---------------------------------------------------------------- monitoring
HERB = ["glyc", "atraz", "2,4-d", "simaz", "metol", "diur", "tricl", "prometon", "dicamba", "imazapyr",
        "aminopyralid", "clopyralid", "acetochlor", "alachlor", "pendimethalin", "hexazinone", "tebuthiuron",
        "bromacil", "bentazon", "mcpa", "picloram", "fluridone", "endothal", "diquat", "cyanazine",
        "metribuzin", "propazine"]


def is_herb(name):
    n = (name or "").lower()
    if "phenol" in n:
        return False
    return any(h in n for h in HERB)


def detected(r):
    if (r.get("ResultDetectionConditionText") or "").strip():
        return False
    try:
        return float((r.get("ResultMeasureValue") or "").strip()) > 0
    except ValueError:
        return False


def wqp_state(st_fips):
    url = ("https://www.waterqualitydata.us/data/Result/search?statecode=US%3A" + st_fips +
           "&characteristicType=Organics%2C%20Pesticide&mimeType=csv&zip=yes")
    raw = get(url, timeout=900)
    z = zipfile.ZipFile(io.BytesIO(raw))
    name = [n for n in z.namelist() if n.lower().endswith("result.csv") or "result" in n.lower()][0]
    data = z.read(name)
    rows = list(csv.DictReader(io.StringIO(data.decode("utf-8-sig", "ignore"))))
    return url, hashlib.sha256(data).hexdigest(), rows


def summarize_org(rows, org):
    rs = [r for r in rows if r["OrganizationIdentifier"] == org]
    if not rs:
        return {"org": org, "pesticide_results": 0}
    yrs = sorted(r["ActivityStartDate"][:4] for r in rs)
    water = [r for r in rs if r["ActivityMediaName"] == "Water"]
    hw = [r for r in water if is_herb(r["CharacteristicName"])]
    hyrs = sorted(r["ActivityStartDate"][:4] for r in hw)
    return {
        "org": org,
        "org_name": rs[0].get("OrganizationFormalName"),
        "pesticide_results_all_media": len(rs),
        "sites_all_media": len({r["MonitoringLocationIdentifier"] for r in rs}),
        "media": dict(collections.Counter(r["ActivityMediaName"] for r in rs)),
        "years": [yrs[0], yrs[-1]],
        "water_results": len(water),
        "herbicide_water_results": len(hw),
        "herbicide_water_sites": len({r["MonitoringLocationIdentifier"] for r in hw}),
        "herbicide_water_years": [hyrs[0], hyrs[-1]] if hyrs else None,
        "herbicide_water_by_year": dict(sorted(collections.Counter(r["ActivityStartDate"][:4] for r in hw).items())),
        "herbicide_analytes": len({r["CharacteristicName"] for r in hw}),
        "top_herbicide_analytes": collections.Counter(r["CharacteristicName"] for r in hw).most_common(12),
        "herbicide_water_detections_numeric_gt0": sum(1 for r in hw if detected(r)),
        "top_detected_herbicides": collections.Counter(
            r["CharacteristicName"] for r in hw if detected(r)).most_common(8),
        "top_water_analytes": collections.Counter(r["CharacteristicName"] for r in water).most_common(12),
    }


def check_monitoring():
    res = {}
    plan = {"MI": ("26", ["21MICH", "21MICH_WRD", "USGS-MI"]),
            "PA": ("42", ["21PA_WQX", "USGS-PA"]),
            "IA": ("19", ["21IOWA_WQX", "21IOWA", "USGS-IA", "IOWAST_WQX", "NEIARCD_WQX"])}
    for st, (fips, orgs) in plan.items():
        url, sha, rows = wqp_state(fips)
        res[st] = {"wqp_query_url": url, "raw_result_csv_sha256": sha, "rows_all_orgs": len(rows),
                   "orgs_present": sorted({r["OrganizationIdentifier"] for r in rows}),
                   "orgs": {o: summarize_org(rows, o) for o in orgs}}
    return res


# ---------------------------------------------------------------- SRBC portal
def check_srbc():
    """Read-only export of every SRBC Water Quality Portal project (water chemistry) and a parameter scan."""
    cj = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    op.addheaders = list(UA.items())
    base = "https://mdw.srbc.net/waterqualityportal"

    def post(u, data):
        return op.open(u, data=urllib.parse.urlencode(data).encode(), timeout=300).read().decode("utf-8", "ignore")

    page = op.open(base + "/Project/Index?DataType=Water%20Chemistry&QueryType=Project", timeout=120).read().decode("utf-8", "ignore")
    ids = sorted(set(re.findall(r'name="SelectedProjectID" type="radio" value="([^"]+)"', page)))
    seen, params, pest = set(), collections.Counter(), 0
    zero_station_projects, per_project = [], {}
    for proj in ids:
        t = post(base + "/Project/Index?DataType=Water%20Chemistry&QueryType=Project", {"SelectedProjectID": proj})
        names = re.findall(r'name="(ListStationFilesViewModel\[\d+\]\.[A-Za-z_]+)"[^>]*value="([^"]*)"', t)
        data = [(n, html.unescape(v)) for n, v in names]
        idx = sorted({int(re.search(r"\[(\d+)\]", n).group(1)) for n, _ in names})
        if not idx:
            zero_station_projects.append(proj)
            continue
        for i in idx:
            data.append((f"ListStationFilesViewModel[{i}].IsSelected", "true"))
            data.append((f"ListStationFilesViewModel[{i}].IsSelected", "false"))
        res = post(base + "/WQPStationFile/Index?DataType=Water+Chemistry&QueryType=Project&QueryValue="
                   + urllib.parse.quote(proj), data)
        m = re.search(r'href="([^"]*ExportToCSV[^"]*)"', res)
        if not m:
            zero_station_projects.append(proj)
            continue
        body = op.open("https://mdw.srbc.net" + html.unescape(m.group(1)), timeout=300).read().decode("utf-8-sig", "ignore")
        rows = list(csv.DictReader(io.StringIO(body)))
        new = 0
        for r in rows:
            rid = r.get("ResultID")
            if rid in seen:
                continue
            seen.add(rid)
            new += 1
            p = (r.get("SampleDescription") or "").strip()
            params[p] += 1
            if re.search(r"(?i)pest|herbic|atraz|glyph|alachlor|metolach|simaz|dicamba|acetochlor|insectic", p):
                pest += 1
        per_project[proj] = {"stations": len(idx), "rows": len(rows), "new_unique_rows": new}
    return {"portal": "https://mdw.srbc.net/waterqualityportal",
            "projects_listed": len(ids),
            "projects_with_zero_water_chemistry_stations": zero_station_projects,
            "unique_water_chemistry_results": len(seen),
            "distinct_parameters": len(params),
            "pesticide_or_herbicide_results": pest,
            "parameters": sorted(params)}


def main():
    summary = {"checked_at_utc": datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds"),
               "note": "Monitoring results, not applications. Catalogue only; nothing loaded or staged."}
    summary["gis"] = check_gis()
    summary["monitoring_wqp"] = check_monitoring()
    if "--skip-srbc" not in sys.argv:
        summary["srbc_portal"] = check_srbc()
    with open(OUT + ".tmp", "w") as f:
        json.dump(summary, f, indent=1, sort_keys=False)
    os.replace(OUT + ".tmp", OUT)
    print("wrote", os.path.basename(OUT))


if __name__ == "__main__":
    main()
