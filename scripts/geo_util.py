"""Small GIS helpers for the watershed and drinking-water builds.

Uses shapely. No GDAL required. ArcGIS JSON rings are converted to GeoJSON
and simplified before they are written into the public site files.
"""
from __future__ import annotations

import json
import math
import time
import urllib.parse
import urllib.request

from shapely.geometry import MultiPolygon, Polygon, mapping, shape
from shapely.ops import unary_union
from shapely.validation import make_valid


UA = {"User-Agent": "SprayMap public-data builder"}


def fetch_json(url, timeout=180, retries=6):
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as exc:  # noqa: BLE001 - retry any network/HTTP failure
            last = exc
            time.sleep(min(32, 2 ** attempt))
    raise RuntimeError("fetch failed: %s (%s)" % (url, last))


def esri_rings_to_geom(rings):
    """Convert ArcGIS rings to a shapely polygon or multipolygon.

    ArcGIS outer rings are clockwise; holes are counter-clockwise.
    """
    if not rings:
        return None
    outers = []
    holes = []
    for ring in rings:
        if len(ring) < 4:
            continue
        coords = [(float(p[0]), float(p[1])) for p in ring]
        area = 0.0
        for i in range(len(coords) - 1):
            area += coords[i][0] * coords[i + 1][1] - coords[i + 1][0] * coords[i][1]
        if area < 0:
            outers.append(coords)
        else:
            holes.append(coords)
    if not outers and holes:
        outers, holes = holes, []
    polys = []
    for outer in outers:
        poly = Polygon(outer)
        contained = []
        for hole in holes:
            hp = Polygon(hole)
            if poly.contains(hp.representative_point()):
                contained.append(hole)
        try:
            geom = Polygon(outer, contained)
        except Exception:
            geom = poly
        if not geom.is_valid:
            geom = make_valid(geom)
        if geom.is_empty:
            continue
        polys.append(geom)
    if not polys:
        return None
    geom = polys[0] if len(polys) == 1 else unary_union(polys)
    if not geom.is_valid:
        geom = make_valid(geom)
    return geom


def round_coords(obj, nd=5):
    if isinstance(obj, (list, tuple)):
        if obj and isinstance(obj[0], (int, float)):
            return [round(float(obj[0]), nd), round(float(obj[1]), nd)]
        return [round_coords(x, nd) for x in obj]
    return obj


def simplify_geom(geom, tolerance):
    if geom is None or geom.is_empty:
        return None
    simple = geom.simplify(tolerance, preserve_topology=True)
    if simple.is_empty:
        simple = geom
    if not simple.is_valid:
        simple = make_valid(simple)
    return simple


def polygonal_only(geom):
    if geom is None or geom.is_empty:
        return None
    if geom.geom_type in ("Polygon", "MultiPolygon"):
        return geom
    parts = []
    if hasattr(geom, "geoms"):
        for part in geom.geoms:
            kept = polygonal_only(part)
            if kept is None:
                continue
            if kept.geom_type == "Polygon":
                parts.append(kept)
            else:
                parts.extend(list(kept.geoms))
    if not parts:
        return None
    return parts[0] if len(parts) == 1 else MultiPolygon(parts)


def geom_to_geojson(geom, nd=5):
    geom = polygonal_only(geom)
    if geom is None or geom.is_empty:
        return None
    gj = mapping(geom)
    if "coordinates" not in gj:
        return None
    gj["coordinates"] = round_coords(gj["coordinates"], nd)
    return gj


def query_arcgis(layer_url, where, out_fields, page=1000, geometry=True, order_field=None, offset_tol=None):
    """Yield ArcGIS features from a MapServer/FeatureServer layer.

    Some USGS layers return HTTP 500 when geometry and resultOffset are
    combined. When geometry is requested, fetch object IDs first and then
    pull those IDs in batches.
    """
    if geometry:
        id_url = layer_url.rstrip("/") + "/query?" + urllib.parse.urlencode({
            "where": where,
            "returnIdsOnly": "true",
            "f": "json",
        })
        id_data = fetch_json(id_url)
        if id_data.get("error"):
            raise RuntimeError("%s: %s" % (id_url, id_data["error"]))
        ids = id_data.get("objectIds") or []
        batch = max(1, min(page, 40 if offset_tol is None else page))
        for i in range(0, len(ids), batch):
            chunk = ids[i:i + batch]
            params = {
                "objectIds": ",".join(str(x) for x in chunk),
                "outFields": out_fields,
                "returnGeometry": "true",
                "outSR": "4326",
                "f": "json",
            }
            if offset_tol is not None:
                params["maxAllowableOffset"] = str(offset_tol)
            url = layer_url.rstrip("/") + "/query?" + urllib.parse.urlencode(params)
            data = fetch_json(url)
            if data.get("error"):
                raise RuntimeError("%s: %s" % (url, data["error"]))
            for feat in data.get("features") or []:
                yield feat
        return

    offset = 0
    while True:
        params = {
            "where": where,
            "outFields": out_fields,
            "returnGeometry": "false",
            "outSR": "4326",
            "f": "json",
            "resultOffset": str(offset),
            "resultRecordCount": str(page),
        }
        if order_field:
            params["orderByFields"] = order_field
        url = layer_url.rstrip("/") + "/query?" + urllib.parse.urlencode(params)
        data = fetch_json(url)
        if data.get("error"):
            raise RuntimeError("%s: %s" % (url, data["error"]))
        feats = data.get("features") or []
        if not feats:
            break
        for feat in feats:
            yield feat
        if len(feats) < page and not data.get("exceededTransferLimit"):
            break
        offset += len(feats)


def load_geojson(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(path, obj, compact=True):
    with open(path, "w", encoding="utf-8") as f:
        if compact:
            json.dump(obj, f, separators=(",", ":"), ensure_ascii=True)
        else:
            json.dump(obj, f, indent=2, ensure_ascii=True)
            f.write("\n")


def feature_shape(feature):
    geom = feature.get("geometry")
    if not geom:
        return None
    g = shape(geom)
    if not g.is_valid:
        g = make_valid(g)
    return g


def almost_degree_metres(lat, metres):
    dlat = metres / 111_320.0
    dlon = metres / (111_320.0 * max(0.2, math.cos(math.radians(lat))))
    return dlat, dlon
