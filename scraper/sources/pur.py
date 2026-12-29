"""
Source module: California DPR Pesticide Use Reporting (PUR) -- PRIVATE/ag/utility/rail land.
Downloads the statewide annual archives, keeps only the region's counties, joins the
product + chemical lookup tables, derives lat/lon from the PLSS section, and normalizes.

PUR archive: https://files.cdpr.ca.gov/pub/outgoing/pur_archives/pur{YEAR}.zip
Each ~150-260 MB; latest posted year is 2023. Run locally (large download).

One output row per application (use_no). PUR emits one row per active ingredient;
pounds are the sum of lbs_chm_used. The named ingredient is the heaviest one.
Product weight (lbs_prd_used) is never substituted. Adjuvant-only applications
keep a blank AI and amount. Identical repeated ingredient lines count once.
lat/lon come from lib.plss_centroid (CDPR CO_MTRS table; approximation flagged).
"""
import sys, os, io, csv, zipfile, glob, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import lib
import pur_pounds

try:
    import requests
except ImportError:
    requests = None

ARCHIVE = "https://files.cdpr.ca.gov/pub/outgoing/pur_archives/pur{y}.zip"
YEARS = [2020, 2021, 2022, 2023]
RAW = os.path.join(lib.ROOT, "data", "raw", "pur")
csv.field_size_limit(10_000_000)


def _download(year):
    os.makedirs(RAW, exist_ok=True)
    z = os.path.join(RAW, f"pur{year}.zip")
    if not os.path.exists(z):
        url = ARCHIVE.format(y=year)
        print(f"  [pur] downloading {url}")
        with requests.get(url, stream=True, timeout=600) as r:
            r.raise_for_status()
            with open(z, "wb") as f:
                for chunk in r.iter_content(1 << 20):
                    f.write(chunk)
    d = os.path.join(RAW, f"pur{year}")
    if not os.path.isdir(d):
        with zipfile.ZipFile(z) as zf:
            zf.extractall(d)
    return d


def _load_lookup(folder, name, key, val):
    """Build {key: val} from a DPR lookup file (product.txt / chemical.txt) if present."""
    out = {}
    for path in glob.glob(os.path.join(folder, "**", name), recursive=True):
        for row in csv.DictReader(open(path, encoding="latin-1")):
            row = {k.lower(): v for k, v in row.items()}
            if key in row and val in row:
                out[row[key]] = row[val]
        break
    return out


def _col(row, *names):
    for n in names:
        if n in row and row[n] not in (None, ""):
            return row[n]
    return None


def _chem_code(row):
    raw = _col(row, "chem_code")
    if raw in (None, ""):
        return None
    try:
        return int(float(str(raw).strip()))
    except (TypeError, ValueError):
        return None


def _ai_lbs(row):
    """Active-ingredient pounds only. Never fall back to product weight."""
    v = _col(row, "lbs_chm_used")
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def collapse_applications(ai_rows):
    """Keep one row per use_no: sum of AI pounds; heaviest AI name; adjuvants blank.

    Identical ingredient lines (same chem_code and pounds) count once.
    """
    groups = {}
    order = []
    names = {}
    for row in ai_rows:
        use_no = _col(row, "use_no", "record_id")
        if not use_no:
            continue
        if use_no not in groups:
            groups[use_no] = [pur_pounds.ApplicationPounds(), row]
            order.append(use_no)
        code = _chem_code(row)
        lbs = _ai_lbs(row)
        name = _col(row, "chemname", "chem_name") or ""
        prev_best = groups[use_no][0].best_lbs
        if groups[use_no][0].add(code, name, lbs) and (prev_best is None or lbs > prev_best):
            groups[use_no][1] = row
            names[use_no] = name
    out = []
    for use_no in order:
        acc, row = groups[use_no]
        ai, amount = acc.result()
        rec = dict(row)
        if not ai:
            rec["chem_code"] = ""
            rec["chemname"] = ""
            rec["lbs_chm_used"] = ""
        else:
            rec["chemname"] = ai or names.get(use_no) or rec.get("chemname") or ""
            rec["lbs_chm_used"] = "" if amount is None else amount
        out.append(rec)
    return out


def pull(region_key, region):
    if requests is None:
        sys.exit("pip install requests")
    county_codes = {c["pur"]: c["name"] for c in region["counties"]}
    rows, pulled = [], time.strftime("%Y-%m-%d")
    n_approx = 0
    for year in YEARS:
        folder = _download(year)
        prod = _load_lookup(folder, "product.txt", "prodno", "product_name")
        chem = _load_lookup(folder, "chemical.txt", "chem_code", "chemname")
        # comprehensive use files; column names are header-driven (lowercased)
        data_files = [p for p in glob.glob(os.path.join(folder, "**", "*.txt"), recursive=True)
                      if os.path.basename(p).lower().startswith(("udc", "pur"))]
        year_ai = []
        for path in data_files:
            for row in csv.DictReader(open(path, encoding="latin-1")):
                row = {k.lower(): v for k, v in row.items()}
                cc = str(_col(row, "county_cd", "county_code") or "").zfill(2)
                if cc not in county_codes:
                    continue
                year_ai.append(row)
        for row in collapse_applications(year_ai):
            cc = str(_col(row, "county_cd", "county_code") or "").zfill(2)
            lat, lon, src = lib.plss_centroid(
                cc,
                _col(row, "base_ln_mer", "baseline_meridian"),
                _col(row, "township"), _col(row, "tship_dir", "township_dir"),
                _col(row, "range"), _col(row, "range_dir"),
                _col(row, "section"))
            if src == "approx":
                n_approx += 1
            prodno = _col(row, "prodno", "product_no")
            chemcd = _col(row, "chem_code")
            site = _col(row, "site_name", "site_code")
            owner = _col(row, "applic_name", "grower_id", "permit_holder")
            land = lib.classify(owner=owner, site=site) or "ag"
            code = _chem_code(row)
            lbs = _ai_lbs(row)
            ai = (row.get("chemname") or "").strip()
            if not ai and code not in (None, 0) and chemcd:
                ai = chem.get(str(chemcd), chemcd) or ""
            if pur_pounds.is_inert_name(ai):
                ai = ""
            amount = lbs if ai and lbs is not None else None
            if not ai:
                amount = None
            rows.append({
                "app_id": f"pur:{year}:{_col(row,'use_no','record_id')}",
                "source": "pur", "region": region_key,
                "date": _col(row, "applic_dt", "application_date"),
                "year": year, "lat": lat, "lon": lon, "county": county_codes[cc],
                "land_type": land, "owner": owner,
                "product": prod.get(prodno, prodno),
                "active_ingredient": ai,
                "amount": amount,
                "unit": "lbs", "method": lib.applic_method(_col(row, "aer_gnd_ind", "applic_method")),
                "activity": site, "project": None, "status": "completed",
                "url": "https://calpip.cdpr.ca.gov/", "pulled": pulled})
        print(f"  [pur] {year}: {sum(1 for r in rows if r['year']==year)} region records")
    if n_approx:
        print(f"  [pur] approximation fallback: {n_approx} rows")
    return rows
