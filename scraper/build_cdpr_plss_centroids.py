#!/usr/bin/env python3
"""Rebuild scraper/cdpr_plss_centroids.csv.gz from CDPR county PLSS shapefiles.

Source (one zip per county; spaces in the county name become underscores):
  https://calpip.cdpr.ca.gov/content/groundwater/shapefiles/{County}_County_PLSS_NAD83AlbersCA.zip

Each DBF ships CO_MTRS plus precomputed CEN_LAT84 / CEN_LONG84. The assembled
table keeps one row per CO_MTRS:
  * counties are read in CDPR county-code order (01-58), then shapefile order;
  * the first row for a key wins (split-section duplicates are usually ~1 km apart);
  * non-standard keys such as 01BAY/DELTA are kept;
  * coordinates are rounded to 6 decimal places.

Usage:
  python scraper/build_cdpr_plss_centroids.py
  python scraper/build_cdpr_plss_centroids.py --from-dir /path/to/zips --out /tmp/out.csv.gz
"""
import argparse, csv, gzip, io, json, os, struct, sys, urllib.request, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DEFAULT_OUT = os.path.join(HERE, "cdpr_plss_centroids.csv.gz")
URL = "https://calpip.cdpr.ca.gov/content/groundwater/shapefiles/{slug}_County_PLSS_NAD83AlbersCA.zip"


def counties():
    reg = json.load(open(os.path.join(HERE, "regions.json"), encoding="utf-8"))
    out = []
    for region in reg["regions"].values():
        for c in region.get("counties", []):
            out.append((str(c["pur"]).zfill(2), c["name"]))
    out.sort()
    return out


def parse_dbf(data):
    nrec = struct.unpack("<I", data[4:8])[0]
    hlen = struct.unpack("<H", data[8:10])[0]
    rlen = struct.unpack("<H", data[10:12])[0]
    fields, off = [], 32
    while data[off] != 0x0D:
        name = data[off:off + 11].split(b"\x00", 1)[0].decode("ascii")
        fields.append((name, data[off + 16]))
        off += 32
    rows = []
    pos = hlen
    for _ in range(nrec):
        rec = data[pos:pos + rlen]
        pos += rlen
        if not rec or rec[0:1] == b"*":
            continue
        p, vals = 1, {}
        for name, flen in fields:
            vals[name] = rec[p:p + flen].decode("latin-1").strip()
            p += flen
        rows.append(vals)
    return rows


def rows_from_zip(zpath):
    with zipfile.ZipFile(zpath) as z:
        dbf = next(n for n in z.namelist() if n.lower().endswith(".dbf"))
        return parse_dbf(z.read(dbf))


def assemble(records):
    """records: iterable of dicts with co_mtrs, cen_lat84, cen_lon84 in visit order.
    First key wins. Returns a sorted list of (co_mtrs, lat, lon) rounded to 6 decimals.
    """
    table = {}
    extras = 0
    for rec in records:
        key = (rec.get("co_mtrs") or "").strip()
        if not key:
            continue
        if key in table:
            extras += 1
            continue
        try:
            lat = round(float(rec["cen_lat84"]), 6)
            lon = round(float(rec["cen_lon84"]), 6)
        except (TypeError, ValueError, KeyError):
            continue
        table[key] = (lat, lon)
    return sorted((k, v[0], v[1]) for k, v in table.items()), extras


def download(code, name, dest_dir):
    slug = name.replace(" ", "_")
    zpath = os.path.join(dest_dir, f"{code}_{slug}.zip")
    if os.path.exists(zpath) and os.path.getsize(zpath) > 1000:
        return zpath
    url = URL.format(slug=slug)
    print("download", url, flush=True)
    urllib.request.urlretrieve(url, zpath)
    return zpath


def find_zip(from_dir, code, name):
    slug = name.replace(" ", "_")
    candidates = [
        os.path.join(from_dir, f"{code}_{slug}.zip"),
        os.path.join(from_dir, f"{slug}_County_PLSS_NAD83AlbersCA.zip"),
        os.path.join(from_dir, f"{name}_County_PLSS_NAD83AlbersCA.zip"),
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    raise FileNotFoundError("no PLSS zip for %s in %s" % (name, from_dir))


def write_table(path, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["co_mtrs", "cen_lat84", "cen_lon84"])
    for key, lat, lon in rows:
        w.writerow([key, lat, lon])
    data = buf.getvalue().encode("utf-8")
    with gzip.GzipFile(path, "wb", mtime=0) as gz:
        gz.write(data)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from-dir", help="directory of already-downloaded county zips")
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--keep-zips", help="directory to store downloaded zips")
    args = ap.parse_args()

    zip_dir = args.from_dir or args.keep_zips or os.path.join(ROOT, "data", "raw", "cdpr-plss")
    os.makedirs(zip_dir, exist_ok=True)

    records = []
    for code, name in counties():
        zpath = find_zip(args.from_dir, code, name) if args.from_dir else download(code, name, zip_dir)
        n = 0
        for rec in rows_from_zip(zpath):
            records.append({
                "co_mtrs": rec.get("CO_MTRS", ""),
                "cen_lat84": rec.get("CEN_LAT84", ""),
                "cen_lon84": rec.get("CEN_LONG84", ""),
            })
            n += 1
        print("%s %s: %d sections" % (code, name, n), flush=True)

    rows, extras = assemble(records)
    write_table(args.out, rows)
    print("wrote %s  keys=%d  duplicate rows skipped=%d" % (args.out, len(rows), extras))


if __name__ == "__main__":
    main()
