"""
Shared library for the region scraper: unified schema, SQLite I/O, GeoJSON export,
land-type classification, and PLSS section -> lat/lon centroid (for PUR data).

One row = one pesticide/herbicide application or chemical treatment, from any source.
"""
import sqlite3, json, os, math, re, csv, gzip

# ---- canonical columns every source normalizes to ----
COLUMNS = [
    "app_id", "source", "region", "date", "year", "lat", "lon", "county",
    "land_type", "owner", "product", "active_ingredient", "amount", "unit",
    "method", "activity", "project", "status", "url", "pulled",
]

# CDPR PUR field AER_GND_IND, plus the words already stored from county exports.
# Blank stays None so "not reported" stays distinct from Other.
_METHOD_LABEL = {
    "A": "Aerial", "AERIAL": "Aerial", "AIRCRAFT": "Aerial", "AIR": "Aerial",
    "G": "Ground", "GROUND": "Ground",
    "F": "Fumigation", "FUMIGATION": "Fumigation",
    "C": "Chemigation", "CHEMIGATION": "Chemigation",
    "O": "Other", "OTHER": "Other",
}


def applic_method(raw):
    """Canonical application-type label, or None when the record omits it."""
    key = str(raw or "").strip().upper()
    if not key:
        return None
    return _METHOD_LABEL.get(key, key.title())

DDL = """
CREATE TABLE IF NOT EXISTS applications (
  app_id TEXT PRIMARY KEY,
  source TEXT, region TEXT, date TEXT, year INTEGER,
  lat REAL, lon REAL, county TEXT, land_type TEXT, owner TEXT,
  product TEXT, active_ingredient TEXT, amount REAL, unit TEXT,
  method TEXT, activity TEXT, project TEXT, status TEXT, url TEXT, pulled TEXT
);
CREATE INDEX IF NOT EXISTS ix_region ON applications(region);
CREATE INDEX IF NOT EXISTS ix_year   ON applications(year);
CREATE INDEX IF NOT EXISTS ix_land   ON applications(land_type);
CREATE INDEX IF NOT EXISTS ix_ai     ON applications(active_ingredient);
"""

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# DB path can be overridden via SCRAPER_DB (useful if the repo lives on a network
# mount where SQLite journaling fails; build locally, then copy the .sqlite in).
DB_PATH = os.environ.get("SCRAPER_DB") or os.path.join(ROOT, "data", "db", "applications.sqlite")


def connect():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    cx = sqlite3.connect(DB_PATH)
    cx.executescript(DDL)
    return cx


def upsert(cx, rows):
    """rows = list of dicts using COLUMNS keys. Returns count written."""
    q = ("INSERT OR REPLACE INTO applications (%s) VALUES (%s)"
         % (",".join(COLUMNS), ",".join("?" * len(COLUMNS))))
    cx.executemany(q, [[r.get(c) for c in COLUMNS] for r in rows])
    cx.commit()
    return len(rows)


def export_geojson(cx, region, out_path):
    cur = cx.execute("SELECT * FROM applications WHERE region=?", (region,))
    cols = [d[0] for d in cur.description]
    feats = []
    for row in cur:
        r = dict(zip(cols, row))
        if r["lat"] is None or r["lon"] is None:
            continue
        props = {k: r[k] for k in r if k not in ("lat", "lon")}
        feats.append({"type": "Feature",
                      "geometry": {"type": "Point", "coordinates": [r["lon"], r["lat"]]},
                      "properties": props})
    fc = {"type": "FeatureCollection", "name": f"pesticide applications - {region}",
          "features": feats}
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    json.dump(fc, open(out_path, "w"), separators=(",", ":"))
    return len(feats)


# ---- land-type classification (shared across sources) ----
def classify(owner="", activity="", project="", site=""):
    s = " ".join(str(x or "").upper() for x in (owner, activity, project, site))
    if re.search(r"RAILROAD|RAILWAY|UNION PACIFIC|\bBNSF\b|BURLINGTON NORTHERN", s): return "railroad"
    # local special districts (CSDs, water/irrigation/vector/fire/reclamation, etc.)
    if re.search(r"COMMUNITY SERVICES? DISTRICT|\bCSD\b|WATER DISTRICT|IRRIGATION DISTRICT|"
                 r"RECLAMATION DISTRICT|VECTOR CONTROL|MOSQUITO|FIRE PROTECTION DISTRICT|"
                 r"RESOURCE CONSERVATION DISTRICT|CEMETERY DISTRICT|RECREATION (AND )?PARK|"
                 r"PUBLIC UTILITY DISTRICT|MUNICIPAL UTILITY DISTRICT|\bPUD\b|\bMUD\b|"
                 r"SANITATION DISTRICT|FLOOD CONTROL|LEVEE DISTRICT", s):
        return "special_district"
    if re.search(r"\bCITY OF\b|\bTOWN OF\b|COUNTY OF|\bMUNICIPAL\b", s):    return "municipal"
    if re.search(r"PG&E|PACIFIC GAS|EDISON|\bSCE\b|SOUTHERN CALIFORNIA EDISON|ELECTRIC|"
                 r"TRANSMISSION|POWERLINE|GAS CO|UTILITY", s):             return "utility"
    if re.search(r"CALTRANS|ROADSIDE|RIGHT OF WAY|ROAD MAINT|HIGHWAY", s): return "roadside"
    if re.search(r"FOREST|TIMBER|SILVICULTUR|REFOREST|PLANTATION", s):     return "forestry"
    # whole words only: "RANGE" also matched ORANGE groves and RANGER DISTRICT
    if re.search(r"\bRANGE(LANDS?)?\b|PASTURE|\bGRAZ(E|ED|ING)\b", s):       return "rangeland"
    if re.search(r"LANDSCAPE|STRUCTURAL|RIGHTS|N-PRODUCTION|REGULATORY", s): return "other"
    return ""  # caller sets a default (federal for FACTS, ag for PUR commodity sites)


# ---- PLSS section centroid (for PUR COMTRS / CO_MTRS) ----
# California base & meridian origins (lat, lon of the initial point), fitted to the
# CDPR PLSS centroid table. Humboldt was ~2.7 km off the previous published origin.
MERIDIANS = {
    "M": (37.882213, -121.910252),  # Mount Diablo
    "S": (34.121606, -116.927092),  # San Bernardino
    "H": (40.418063, -124.122701),  # Humboldt
}
PLSS_TABLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cdpr_plss_centroids.csv.gz")
_PLSS = None
_COUNTY_CD = None
_CO_MTRS_RE = re.compile(r"^(\d{2})([MSH])(\d{2})([NS])(\d{2})([EW])(\d{2})$")


def _section_offset(sec):
    """Section (1-36) center offset in miles east/north of the township SW corner."""
    sec = int(sec)
    if not 1 <= sec <= 36:
        return None
    idx = sec - 1
    row = idx // 6                     # 0 = top (north)
    col = idx % 6
    # PLSS sections number from the NE corner boustrophedonically: the top row is
    # 6 5 4 3 2 1 (east<-west), so EVEN rows (0/2/4 = sec 1-6,13-18,25-30) run
    # east->west and must be mirrored; odd rows already run west->east.
    if row % 2 == 0:                   # serpentine numbering (was inverted -> ~5 mi error)
        col = 5 - col
    east = col + 0.5                   # miles from west edge
    north = (5 - row) + 0.5            # miles from south edge
    return east, north


def _county_codes():
    global _COUNTY_CD
    if _COUNTY_CD is None:
        out = {}
        for region in load_regions().values():
            for c in region.get("counties", []):
                code = str(c["pur"]).zfill(2)
                out[code] = code
                out[c["name"].strip().upper()] = code
        _COUNTY_CD = out
    return _COUNTY_CD


def county_code(county):
    """CDPR 2-digit county code from a code or county name, or None."""
    if county is None:
        return None
    raw = str(county).strip()
    if not raw:
        return None
    if raw.isdigit():
        code = raw.zfill(2)
        return code if code in _county_codes() else None
    return _county_codes().get(raw.upper())


def _is_dir(num, direction, letter):
    d = str(direction or "").strip().upper()[:1]
    if d in "NSEW":
        return d == letter
    return str(num or "").strip().upper().endswith(letter)


def _split_trs(num, direction, allowed):
    """Return (nn, dir) from '21'+'N' or a combined '21N'."""
    text = str(num or "").strip().upper()
    direc = str(direction or "").strip().upper()[:1]
    m = re.match(r"0*(\d+)\s*([NSEW]?)$", text)
    if not m:
        return None
    n = int(m.group(1))
    d = m.group(2) or direc
    if d not in allowed or n < 1:
        return None
    return f"{n:02d}", d


def format_co_mtrs(county, base_mer, twp, twp_dir, rng, rng_dir, sec):
    """Build an 11-character CO_MTRS key, or None when a part is missing/invalid."""
    cc = county_code(county)
    mer = str(base_mer or "").strip().upper()[:1]
    t = _split_trs(twp, twp_dir, "NS")
    r = _split_trs(rng, rng_dir, "EW")
    try:
        s = int(float(str(sec).strip()))
    except (TypeError, ValueError):
        return None
    if not cc or mer not in MERIDIANS or not t or not r or not 1 <= s <= 99:
        return None
    return f"{cc}{mer}{t[0]}{t[1]}{r[0]}{r[1]}{s:02d}"


def load_plss_centroids(path=None):
    """Load the committed CDPR table. First key wins if a rebuild ever repeats one."""
    table = {}
    with gzip.open(path or PLSS_TABLE, "rt", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            key = (row.get("co_mtrs") or "").strip()
            if not key or key in table:
                continue
            try:
                table[key] = (float(row["cen_lat84"]), float(row["cen_lon84"]))
            except (TypeError, ValueError, KeyError):
                continue
    return table


def plss_table():
    global _PLSS
    if _PLSS is None:
        _PLSS = load_plss_centroids()
    return _PLSS


def comtrs_centroid(base_mer, twp, twp_dir, rng, rng_dir, sec):
    """Approximate section-center lat/lon from the meridian origin.

    South townships and west ranges are measured from the township edges that
    face the origin, matching build/process.py. This is a fallback only;
    loaders should call plss_centroid / co_mtrs_centroid.
    """
    try:
        b = MERIDIANS.get(str(base_mer).upper()[:1])
        if not b:
            return (None, None)
        blat, blon = b
        t = int(re.match(r"\d+", str(twp)).group())
        r = int(re.match(r"\d+", str(rng)).group())
        twp_south = _is_dir(twp, twp_dir, "S")
        rng_west = _is_dir(rng, rng_dir, "W")
        off = _section_offset(sec)
        if off is None:
            return (None, None)
        e_mi, n_mi = off
        # SW corner of township tN is (t-1)*6 miles north of the baseline;
        # SW corner of township tS is t*6 miles south. Section offsets are
        # always measured from that SW corner, so south/west must not negate
        # the whole distance (that mirrored the layout).
        if twp_south:
            north_mi = -((t - 1) * 6 + (6 - n_mi))
        else:
            north_mi = (t - 1) * 6 + n_mi
        if rng_west:
            east_mi = -((r - 1) * 6 + (6 - e_mi))
        else:
            east_mi = (r - 1) * 6 + e_mi
        lat = blat + north_mi / 69.0
        # Longitude scale must use the POINT's latitude, not the meridian base latitude —
        # cos(blat) drifts east-west with distance from the origin (median ~1 mi, up to many
        # miles at the zone edges), pushing shoreline sections onto water. cos(lat) matches
        # the original validated Plumas reconstruction (process.py, ~0.3 mi to known dots).
        lon = blon + east_mi / (69.0 * math.cos(math.radians(lat)))
        return (round(lat, 5), round(lon, 5))
    except Exception:
        return (None, None)


def plss_centroid(county, base_mer, twp, twp_dir, rng, rng_dir, sec):
    """Place a California section.

    Returns (lat, lon, source):
      source 'cdpr'   true CDPR CEN_LAT84/CEN_LONG84 for this CO_MTRS
      source 'approx' corrected meridian approximation (flagged fallback)
      (None, None, None) when the section cannot be placed
    """
    key = format_co_mtrs(county, base_mer, twp, twp_dir, rng, rng_dir, sec)
    if key:
        hit = plss_table().get(key)
        if hit:
            return (hit[0], hit[1], "cdpr")
    lat, lon = comtrs_centroid(base_mer, twp, twp_dir, rng, rng_dir, sec)
    if lat is None:
        return (None, None, None)
    return (lat, lon, "approx")


def co_mtrs_centroid(co_mtrs):
    """Place from an 11-character CO_MTRS / COMTRS key. Same return as plss_centroid."""
    key = str(co_mtrs or "").strip().upper()
    hit = plss_table().get(key)
    if hit:
        return (hit[0], hit[1], "cdpr")
    m = _CO_MTRS_RE.match(key)
    if not m:
        return (None, None, None)
    return plss_centroid(m.group(1), m.group(2), m.group(3), m.group(4),
                         m.group(5), m.group(6), m.group(7))


def load_regions():
    return json.load(open(os.path.join(os.path.dirname(__file__), "regions.json")))["regions"]
