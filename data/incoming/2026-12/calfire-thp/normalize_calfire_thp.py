#!/usr/bin/env python3
"""Normalize CAL FIRE Timber Harvesting Plans (public view, layers 0 and 2) into a
context CSV of approved harvest-plan polygons. NOT pesticide applications: the layer
carries no herbicide or spray detail. Private-individual owners are withheld."""
import json, csv, re, sys, datetime, collections, hashlib

RAW = {0: sys.argv[1], 2: sys.argv[2]}  # GeoJSON pulls of layers 0 and 2
OUT = sys.argv[3]
WITHHELD = "Private landowner (withheld)"
COUNTY = {'ALA':'Alameda','ALP':'Alpine','AMA':'Amador','BUT':'Butte','CAL':'Calaveras','COL':'Colusa','CCA':'Contra Costa','DEL':'Del Norte','ELD':'El Dorado','FRE':'Fresno','GLE':'Glenn','HUM':'Humboldt','IMP':'Imperial','INY':'Inyo','KER':'Kern','KIN':'Kings','LAK':'Lake','LAS':'Lassen','LAN':'Los Angeles','MAD':'Madera','MAN':'Marin','MAR':'Mariposa','MEN':'Mendocino','MER':'Merced','MOD':'Modoc','MOO':'Mono','MON':'Monterey','NAP':'Napa','NEV':'Nevada','ORA':'Orange','PLA':'Placer','PLU':'Plumas','RIV':'Riverside','SAC':'Sacramento','SBO':'San Benito','SBR':'San Bernardino','SDO':'San Diego','SFO':'San Francisco','SJN':'San Joaquin','SLO':'San Luis Obispo','SMO':'San Mateo','SBA':'Santa Barbara','SCL':'Santa Clara','SCR':'Santa Cruz','SHA':'Shasta','SIE':'Sierra','SIS':'Siskiyou','SOL':'Solano','SON':'Sonoma','STA':'Stanislaus','SUT':'Sutter','TEH':'Tehama','TRI':'Trinity','TUL':'Tulare','TUO':'Tuolumne','VEN':'Ventura','YOL':'Yolo','YUB':'Yuba'}

STRONG = r"\b(co|company|inc|incorporated|llc|lp|llp|corp|corporation|ltd|limited|timber\w*|lumber\w*|logg\w*|industr\w*|products?|resources?|holdings?|partners\w*|partnership|associates|association|assoc|invest\w*|properties|enterprises?|management|development|ventures?|capital|fund|foundation|conservancy|conservation|bank|insurance|electric|utility|utilities|district|dist|county|city|town|state|dept|department|usfs|forest service|blm|bureau|united states|federal|university|univ|college|uc|regents|tribe|tribal|rancheria|church\w*|council|scouts|bsa|school|academy|park|parks|recreation|commission|authority|agency|service|services|sawmill\w*|mills|vineyards?|community|institute|reserve|cemetery|museum|hospital|group|realty|real estate|construction|mining|mines|consultants|resort|railroad|ministries|club|clubs)\b"
# Components whose words match an organization marker but are private individuals.
PERSON_OVERRIDE = {"alice garrett & bernard parks jr","andrew park","chris mills","evelyn g church trust","glen mills","jay park","jill mills","karen & park henning trust","keith mills","linda l parks","mike mills","russel park","arley mills","velda mills","park place","greg amaral ltd pension plan & trust"}
# Organizations and agencies without an organization marker.
ORG_EXTRA = {"alta vista ocean view estates","arens brothers ent","arlie land & cattle","baywood golf and country club","bear butte ranch","beckett & beckett christmas trees","berkeley forests","big tree village property","bohemian club","boulder creek golf and country club","c & c ranches","ca jackson demonstration forest","cab ranch dba lone pine ranch","carroll ranch","chalk mountain ranch & tree farm","chalk mountain ranch and tree farm","charles mountain ranch","cross my heart ranch","crystal creek ranch","cyo-mcgucken center","d & d ranch","e j louie & sons","english mountain ranch","feather river inn","forest technology research","fort seward ranch","frost fire vinyards","fruit growers supply","general board of global ministries","general board of ministries - umc","gianoli ranch","gift ranch pt","greenhorn guest ranch","hearst forests","hiouchi estates","humboldt hill farms","lawson ranch","lone pine ranch","love's country stores of california","mailliard ranch","martis camp club","mccloud meadows ranch","n ca conference of seventh day adventists","native sons of the golden west","ohio presbyterian homes","pacific power & light","parker family forest","parker ten mile ranch","perry gulch ranch","pine forest truckee","rancho monterey","rcm pacific materials","red river forests","redwood glen","reservation ranch","rgsb lands","rk lands","rmc pacific materials","robertson family ranch","russian river redwoods","scott valley ranch","shaffer ranch","shamrock ranch","shasta land preserve","shasta trinity national forest","sierra conference assn","sierra mountain tree farm & nursery","sierra pacific indjustries","sierra pacific industires","siller brothers","simpco lands","sky forest","smith land & livestock","south feather water & power","st francis youth center","sugar pine christian camps","tierra del oro girl scout","titus ranch","townshend tree farm","union pacific railroad","young life","victoria center","campfire boys & girls"}

def norm(x): return re.sub(r"\s+", " ", x.strip().lower())

def is_org(x):
    k = norm(x)
    k2 = re.sub(r"\s+et al\.?$", "", k)
    if k in PERSON_OVERRIDE or k2 in PERSON_OVERRIDE: return False
    if k in ORG_EXTRA or k2 in ORG_EXTRA: return True
    return bool(re.search(STRONG, x, re.I))

stats = collections.Counter()
def redact(v):
    if v is None or not str(v).strip():
        return "", ""
    comps = [c.strip() for c in re.split(r"\s*[,;]\s*", str(v)) if c.strip()]
    out, kinds = [], set()
    for c in comps:
        if re.fullmatch(r"et al\.?", c, re.I):
            continue
        c_clean = re.sub(r"\s+et al\.?$", "", c, flags=re.I).strip()
        if is_org(c_clean):
            kinds.add("organization_or_agency")
            if c_clean not in out: out.append(c_clean)
        else:
            kinds.add("private_individual")
            if WITHHELD not in out: out.append(WITHHELD)
    kind = "mixed" if len(kinds) == 2 else (kinds.pop() if kinds else "")
    stats[kind] += 1
    return "; ".join(out), kind

def iso(ms):
    if ms in (None, ""): return ""
    return datetime.datetime.fromtimestamp(ms/1000, datetime.timezone.utc).strftime("%Y-%m-%d")

def centroid(g):
    if not g: return None, None
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    best, ba = None, -1
    for poly in polys:
        ring = poly[0]
        a = cx = cy = 0.0
        for i in range(len(ring)-1):
            x0,y0 = ring[i][:2]; x1,y1 = ring[i+1][:2]
            cr = x0*y1 - x1*y0
            a += cr; cx += (x0+x1)*cr; cy += (y0+y1)*cr
        if abs(a) < 1e-12:
            xs=[p[0] for p in ring]; ys=[p[1] for p in ring]
            c = (sum(xs)/len(xs), sum(ys)/len(ys)); area = 0
        else:
            c = (cx/(3*a), cy/(3*a)); area = abs(a/2)
        if area > ba: best, ba = c, area
    return (round(best[1], 6), round(best[0], 6)) if best else (None, None)

COLS = ["record_id","source_layer","record_type","hd_num","thp_year","thp_num","county_code","county",
        "region","gis_acres","timber_owner","timber_owner_type","landowner","landowner_type","landowner_category",
        "silviculture_category","silviculture","yarding","plan_status","approved_date","completed_date",
        "expiration_date","centroid_lat","centroid_lon","global_id"]
LAYER_NAME = {0: "THPs (approved, most recent 15 years)", 2: "THPs_Historical (1997-2010)"}
summary = {"layers": {}}
with open(OUT, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=COLS); w.writeheader()
    for layer in (2, 0):
        feats = json.load(open(RAW[layer]))["features"]
        hds = set(); yrs = collections.Counter()
        for f in sorted(feats, key=lambda f: f["properties"]["OBJECTID"]):
            p = f["properties"]
            to, tt = redact(p.get("TIMBEROWNR")); lo, lt = redact(p.get("LANDOWNER"))
            lat, lon = centroid(f.get("geometry"))
            hds.add(p["HD_NUM"]); yrs[p["THP_YEAR"]] += 1
            w.writerow({
                "record_id": f"calfire-thp:{layer}:{p['OBJECTID']}",
                "source_layer": LAYER_NAME[layer],
                "record_type": "approved_timber_harvest_plan_polygon (planned/permitted harvest; not a pesticide application)",
                "hd_num": p["HD_NUM"], "thp_year": p["THP_YEAR"], "thp_num": p["THP_NUM"],
                "county_code": p["COUNTY"], "county": COUNTY.get(p["COUNTY"], p["COUNTY"] or ""),
                "region": p["REGION"], "gis_acres": round(p["GIS_ACRES"], 4) if p["GIS_ACRES"] is not None else "",
                "timber_owner": to, "timber_owner_type": tt, "landowner": lo, "landowner_type": lt,
                "landowner_category": p["LANDOWNCAT"] or "",
                "silviculture_category": p["SILVI_CAT"] or "", "silviculture": p["SILVI_1"] or "",
                "yarding": p["YARD"] or "", "plan_status": p["PLAN_STAT"] or "",
                "approved_date": iso(p["APPROVED"]), "completed_date": iso(p["COMPLETED"]),
                "expiration_date": iso(p.get("EXPIRATION")),
                "centroid_lat": lat if lat is not None else "", "centroid_lon": lon if lon is not None else "",
                "global_id": p["GlobalID"]})
        summary["layers"][layer] = {"polygons": len(feats), "distinct_hd_num": len(hds),
                                    "years": [min(yrs), max(yrs)]}
summary["owner_field_classification_counts"] = dict(stats)
print(json.dumps(summary, indent=1))
