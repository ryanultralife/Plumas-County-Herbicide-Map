#!/usr/bin/env python3
"""Refresh check for the staged Oregon ODF FERNS notifications source.

Source already staged: staging.sources id 6, source_key 'or_ferns_2020_2026'
(staging.state_records, state_abbr 'OR'). These are notifications of planned
operations, not confirmed applications.

This script only reads. It pulls the live public ODF FERNS service and, if an
export of the staged rows is supplied, compares the two by feature key
("<geom kind>:<Id>") and by notification ID (NoapID). It never writes to the
database.

Usage:
  python3 refresh_or_ferns.py --out live_ferns.json
  python3 refresh_or_ferns.py --out live_ferns.json --staged staged_or_ferns.json

The staged export is a JSON list with record_id, year, activity, helicopter,
noap_id, unit_id, noap_identifier, start_date and end_date, for example from:
  select record_id, year, activity, helicopter, raw_props->>'noap_id' noap_id,
         raw_props->>'unit_id' unit_id, raw_props->>'noap_identifier' noap_identifier,
         raw_props->>'start_date' start_date, raw_props->>'end_date' end_date
  from staging.state_records where source_key = 'or_ferns_2020_2026';
"""
import argparse, datetime, hashlib, json, subprocess, time, urllib.parse

SERVICE = "https://gis.odf.oregon.gov/ags1/rest/services/Public/FERNSNotifications/MapServer"
LAYERS = {0: "polygon", 1: "line", 2: "point"}
# Same filter as the 2026-12-18 staging pull: chemical activities or helicopter spray.
WHERE = ("ActType LIKE '%erbicide%' OR ActType LIKE '%nsecticide%' OR ActType LIKE '%ungicide%' "
         "OR ActType LIKE '%odenticide%' OR ActType LIKE '%epellent%' OR IsHeliSpray=1")
FIELDS = ("Id,NoapID,UnitID,NoapIdentifier,ActType,NoapYear,StartDate,EndDate,"
          "SubmitDate,IsHeliSpray,created_date,last_edited_date")
YEARS = ("2020", "2026")
PAGE = 1000  # service maxRecordCount is 2000


def post(layer, params):
    data = urllib.parse.urlencode(params)
    err = None
    for _ in range(6):
        p = subprocess.run(["curl", "-s", "-m", "150", "-X", "POST",
                            f"{SERVICE}/{layer}/query", "--data", data],
                           capture_output=True, text=True)
        try:
            d = json.loads(p.stdout)
            if "error" in d:
                raise RuntimeError(str(d["error"]))
            return d
        except Exception as e:  # transient SSL/EOF errors happen on this host
            err = str(e)
            time.sleep(4)
    raise RuntimeError(err)


def harvest():
    out = {}
    for layer, kind in LAYERS.items():
        ids = sorted(post(layer, {"where": WHERE, "returnIdsOnly": "true", "f": "json"})["objectIds"])
        feats = []
        for k in range(0, len(ids), PAGE):
            chunk = ids[k:k + PAGE]
            d = post(layer, {"objectIds": ",".join(map(str, chunk)), "outFields": FIELDS,
                             "returnGeometry": "false", "f": "json"})
            feats += [f["attributes"] for f in d["features"]]
        out[kind] = feats
        print(f"{kind}: ids={len(ids)} features={len(feats)}")
    return out


def utc_date(ms):
    if ms is None:
        return None
    return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc).strftime("%F")


def in_window(f):
    y = f.get("NoapYear")
    return y is not None and YEARS[0] <= str(y) <= YEARS[1]


def compare(live, staged):
    L = {f"{kind}:{f['Id']}": f for kind, feats in live.items() for f in feats}
    Lw = {k: f for k, f in L.items() if in_window(f)}
    E = {r["record_id"]: r for r in staged}
    new = sorted(k for k in Lw if k not in E)
    gone = sorted(k for k in E if k not in Lw)
    changed = {}
    for k in Lw:
        if k not in E:
            continue
        e, f = E[k], Lw[k]
        c = []
        if str(e.get("noap_id")) != str(f["NoapID"]): c.append("noap_id")
        if str(e.get("unit_id")) != str(f["UnitID"]): c.append("unit_id")
        if e.get("noap_identifier") != f["NoapIdentifier"]: c.append("noap_identifier")
        if (e.get("start_date") or "")[:10] != utc_date(f["StartDate"]): c.append("start_date")
        if (e.get("end_date") or "")[:10] != utc_date(f["EndDate"]): c.append("end_date")
        if e.get("activity") != f["ActType"]: c.append("activity")
        if str(e.get("year")) != str(f["NoapYear"]): c.append("year")
        # helicopter: staged true only when IsHeliSpray = 1; -1 and null are not aerial
        if bool(e.get("helicopter")) != (f["IsHeliSpray"] == 1): c.append("helicopter")
        if c:
            changed[k] = c
    en = {str(r.get("noap_id")) for r in E.values()}
    ln = {str(f["NoapID"]) for f in Lw.values()}
    outside = [f for f in L.values() if not in_window(f)]
    res = {
        "staged_features": len(E),
        "live_features_2020_2026": len(Lw),
        "new_feature_keys": len(new),
        "staged_feature_keys_missing_live": len(gone),
        "changed_features": len(changed),
        "staged_notification_ids": len(en),
        "live_notification_ids_2020_2026": len(ln),
        "new_notification_ids": len(ln - en),
        "staged_notification_ids_missing_live": len(en - ln),
        "live_features_outside_2020_2026": len(outside),
        "live_notification_ids_outside_2020_2026": len({str(f["NoapID"]) for f in outside} - ln),
    }
    return res, new, gone, changed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="live_ferns.json")
    ap.add_argument("--staged")
    a = ap.parse_args()
    live = harvest()
    blob = json.dumps(live, sort_keys=True).encode()
    with open(a.out, "wb") as fh:
        fh.write(blob)
    print("service:", SERVICE)
    print("where:", WHERE)
    print("sha256:", hashlib.sha256(blob).hexdigest())
    if a.staged:
        staged = json.load(open(a.staged))
        res, new, gone, changed = compare(live, staged)
        print(json.dumps(res, indent=2))
        if new or gone or changed:
            print("Differences found. Update or_ferns_2020_2026 in place by feature key; do not add a second source.")
        else:
            print("Staged source is current for notification years 2020-2026.")


if __name__ == "__main__":
    main()
