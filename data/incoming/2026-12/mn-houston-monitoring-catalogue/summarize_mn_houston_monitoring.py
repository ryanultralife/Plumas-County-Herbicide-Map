#!/usr/bin/env python3
"""Catalogue Minnesota Cedar River headwaters and Houston Buffalo Bayou / Addicks / Barker
surface-water pesticide monitoring from the Water Quality Portal.

Monitoring only. Nothing here is a pesticide application and nothing is staged.
Writes mn_cedar_headwaters_monitoring_catalogue.csv,
houston_buffalo_bayou_monitoring_catalogue.csv and monitoring_sites.csv next to this script.
Herbicide counts use a fixed list of herbicide characteristic names (parents and degradates),
so they are approximate catalogue figures. Dioxins, furans and PCBs that WQP files under
"Organics, Pesticide" are excluded from pesticide counts.
"""
import csv
import io
import json
import os
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
WQP = "https://www.waterqualitydata.us/data"
WS_URL = ("https://services2.arcgis.com/nLl0k0Mja5hnSeSl/arcgis/rest/services/HCFCD_Watershed_Layer/"
          "FeatureServer/0/query?where=WTSHNAME+IN+(%27BUFFALO+BAYOU%27%2C%27ADDICKS+RESERVOIR%27%2C%27BARKER+RESERVOIR%27)"
          "&outFields=*&outSR=4326&f=geojson")

HERB = {
    '2,4-D', '2,4-D methyl ester', 'Silvex', 'Dichlorprop', 'Prometon', 'Propazine', 'Simazine', 'Atrazine',
    'Cyanazine', 'Ametryn', 'Bromacil', 'Metolachlor', 'Metolachlor OA', 'Butachlor', 'Butylate', 'Diphenamid',
    'Hexazinone', 'Propachlor', 'Terbacil', 'Vernolate', 'Trifluralin', 'Alachlor', 'Alachlor ESA', 'Alachlor OA',
    'Metribuzin', 'Metribuzin DA', 'Metribuzin DK', 'Metribuzin DADK', 'Atraton', 'Cyprazine', 'Simetone',
    'Desisopropyl atrazine', 'Simetryn', 'Prometryn', 'Propham', 'Cycloate', 'Carboxin', '2,4,5-T',
    'Chlorthal-dimethyl', 'MCPA', 'MCPB', 'Mecoprop', 'Glyphosate', 'Aminomethylphosphonic acid', 'Triclopyr',
    'Acetochlor', 'Acetochlor ESA', 'Acetochlor OA', 'Dimethenamid', 'Pendimethalin',
    'S-Ethyl dipropylthiocarbamate', '2-Chloro-4-isopropylamino-6-amino-s-triazine',
    '2-Chloro-6-ethylamino-4-amino-s-triazine', 'Dicamba', 'Diuron', 'Tebuthiuron', 'Imazapyr', 'Picloram',
    'Oryzalin', 'Aminopyralid', 'Bentazon', 'Clopyralid', 'Sulfentrazone', 'Isoxaflutole', 'Flumetsulam',
    'Acifluorfen', 'Lactofen', 'Imazethapyr', 'Imazamox', 'Imazaquin', 'Chlorimuron-ethyl', 'Halosulfuron-methyl',
    'Nicosulfuron', 'Metsulfuron-methyl', 'Chlorsulfuron', 'Linuron', 'Fluometuron', 'Siduron', 'Terbuthylazine',
    'Molinate', 'Thiobencarb', 'Napropamide', 'Pronamide', 'Bromoxynil', 'Benfluralin', 'Asulam',
    'Bensulfuron-methyl', 'Dinoseb', 'Ethalfluralin', 'Fenuron', 'Neburon', 'Oxyfluorfen', 'Pebulate', 'Propanil',
    'Sulfometuron methyl', 'Triallate', '2-Hydroxyatrazine', 'Cacodylic acid', 'Diflufenzopyr', 'Butralin',
    'Orthosulfamuron', 'Prosulfuron', 'Flumetralin', 'Hydroxysimazine', 'Deethylhydroxyatrazine',
    'Deisopropylhydroxyatrazine', 'Hydroxyacetochlor', 'Cloransulam-methyl', 'Dithiopyr', 'Ethofumesate',
    'Fomesafen', 'Mesotrione', 'Norflurazon', 'Oxadiazon', 'Pyroxasulfone', 'Saflufenacil', 'Tembotrione',
    'Thifensulfuron-methyl', 'Hydroxyalachlor', 'Hydroxymetolachlor',
    'Hydroxyfluometuron', 'Hydroxytebuthiuron',
}
NONPEST = ('dioxin', 'dibenzofuran', 'polychlorinated biphenyl', 'cocaine', 'sulfadimethoxine')


def get(url):
    import time
    last = None
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "SprayMapMonitoringCatalogue/1.0"})
            with urllib.request.urlopen(req, timeout=600) as resp:
                return resp.read()
        except Exception as e:  # transient connection resets
            last = e
            time.sleep(3 * (attempt + 1))
    raise last


def rows(url):
    return list(csv.DictReader(io.StringIO(get(url).decode("utf-8-sig", errors="replace"))))


def is_nonpest(c):
    return any(k in c.lower() for k in NONPEST)


PEST_KEYS = set()


def load_pest_keys():
    """(site, activity, characteristic) keys WQP returns for characteristicType=Organics, Pesticide."""
    queries = [
        "organization=MNDA_PESTICIDE&countycode=US%3A27%3A039",
        "organization=MNPCA&countycode=US%3A27%3A039",
        "organization=USGS-MN&countycode=US%3A27%3A039",
        "organization=MNDA_PESTICIDE&huc=07080201",
        "organization=MNPCA&huc=07080201",
        "organization=USGS-MN&huc=07080201",
        "bBox=-95.97%2C29.66%2C-95.27%2C29.96",
    ]
    for q in queries:
        for r in rows(f"{WQP}/Result/search?{q}&characteristicType=Organics%2C%20Pesticide&mimeType=csv&zip=no"):
            PEST_KEYS.add((r["MonitoringLocationIdentifier"], r["ActivityIdentifier"], r["CharacteristicName"]))


def summarize(res, pesticide_subset=False):
    pest = [r for r in res if not is_nonpest(r["CharacteristicName"])]
    if pesticide_subset:
        pest = [r for r in pest if (r["MonitoringLocationIdentifier"], r["ActivityIdentifier"], r["CharacteristicName"]) in PEST_KEYS]
    herb = [r for r in pest if r["CharacteristicName"] in HERB]
    pd = sorted(r["ActivityStartDate"] for r in pest)
    hd = sorted(r["ActivityStartDate"] for r in herb)
    return {
        "sites": len({r["MonitoringLocationIdentifier"] for r in pest}),
        "pesticide_results": len(pest),
        "pesticide_site_dates": len({(r["MonitoringLocationIdentifier"], r["ActivityStartDate"]) for r in pest}),
        "herbicide_results": len(herb),
        "herbicide_numeric_results": sum(1 for r in herb if r["ResultMeasureValue"].strip()),
        "herbicide_analytes": len({r["CharacteristicName"] for r in herb}),
        "first_date": pd[0] if pd else "",
        "last_date": pd[-1] if pd else "",
        "herbicide_first_date": hd[0] if hd else "",
        "herbicide_last_date": hd[-1] if hd else "",
        "top_herbicides": "; ".join(f"{c} ({n})" for c, n in
                                   __import__("collections").Counter(r["CharacteristicName"] for r in herb).most_common(6)),
        "_sites": sorted({r["MonitoringLocationIdentifier"] for r in pest}),
    }


def point_in_ring(x, y, ring):
    inside = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i][0], ring[i][1]
        xj, yj = ring[j][0], ring[j][1]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def point_in_geom(x, y, geom):
    polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
    for poly in polys:
        if point_in_ring(x, y, poly[0]) and not any(point_in_ring(x, y, h) for h in poly[1:]):
            return True
    return False


def main():
    load_pest_keys()
    site_rows = []
    # ---------- Minnesota ----------
    mn_st = {}
    for org in ("MNDA_PESTICIDE", "MNPCA", "USGS-MN"):
        for q in ("countycode=US%3A27%3A039", "huc=07080201"):
            for s in rows(f"{WQP}/Station/search?organization={org}&{q}&mimeType=csv&zip=no"):
                mn_st[s["MonitoringLocationIdentifier"]] = s
    dodge_cedar = sorted(s for s, m in mn_st.items()
                         if m.get("CountyCode") == "039" and m.get("HUCEightDigitCode") == "07080201"
                         and "Well" not in m.get("MonitoringLocationTypeName", ""))
    mn_out = []
    # MPCA / USGS / MDA results at Dodge County Cedar headwater surface sites (all characteristics)
    for org in ("MNPCA", "USGS-MN", "MNDA_PESTICIDE"):
        ids = [s for s in dodge_cedar if mn_st[s]["OrganizationIdentifier"] == org]
        res = []
        for s in ids:
            res += rows(f"{WQP}/Result/search?siteid={s}&mimeType=csv&zip=no")
        sm = summarize(res, pesticide_subset=True)
        allres_sites = sorted({r["MonitoringLocationIdentifier"] for r in res})
        dates = sorted(r["ActivityStartDate"] for r in res)
        mn_out.append({
            "area": "Cedar River headwaters, Dodge County MN (HUC 07080201)",
            "wqp_organization": org,
            "medium": "surface water",
            "stations_in_area": len(ids),
            "stations_with_any_results": len(allres_sites),
            "all_results_any_analyte": len(res),
            "all_results_first_date": dates[0] if dates else "",
            "all_results_last_date": dates[-1] if dates else "",
            **{k: v for k, v in sm.items() if k != "_sites"},
            "site_ids": "; ".join(ids),
        })
        for s in ids:
            m = mn_st[s]
            site_rows.append(["MN", "Cedar River headwaters, Dodge County", org, s, m["MonitoringLocationName"],
                              m["MonitoringLocationTypeName"], m["CountyCode"], m["LatitudeMeasure"], m["LongitudeMeasure"]])
    # MDA in Dodge County overall (the only MDA pesticide site there is on the Zumbro, not the Cedar)
    res = rows(f"{WQP}/Result/search?organization=MNDA_PESTICIDE&countycode=US%3A27%3A039&characteristicType=Organics%2C%20Pesticide&mimeType=csv&zip=no")
    sm = summarize(res)
    mn_out.append({
        "area": "Dodge County MN, all watersheds (site is on the Zumbro River, not the Cedar)",
        "wqp_organization": "MNDA_PESTICIDE",
        "medium": "surface water",
        "stations_in_area": len(sm["_sites"]),
        "stations_with_any_results": len(sm["_sites"]),
        "all_results_any_analyte": "",
        "all_results_first_date": "",
        "all_results_last_date": "",
        **{k: v for k, v in sm.items() if k != "_sites"},
        "site_ids": "; ".join(sm["_sites"]),
    })
    for s in sm["_sites"]:
        m = mn_st.get(s, {})
        site_rows.append(["MN", "Dodge County, Zumbro River watershed", "MNDA_PESTICIDE", s, m.get("MonitoringLocationName", ""),
                          m.get("MonitoringLocationTypeName", ""), m.get("CountyCode", ""), m.get("LatitudeMeasure", ""), m.get("LongitudeMeasure", "")])
    # Downstream context: Upper Cedar HUC 07080201 outside Dodge County
    for org in ("MNDA_PESTICIDE", "MNPCA", "USGS-MN"):
        res = rows(f"{WQP}/Result/search?organization={org}&huc=07080201&characteristicType=Organics%2C%20Pesticide&mimeType=csv&zip=no")
        res = [r for r in res if r["ActivityMediaName"] == "Water"
               and "Well" not in mn_st.get(r["MonitoringLocationIdentifier"], {}).get("MonitoringLocationTypeName", "")
               and mn_st.get(r["MonitoringLocationIdentifier"], {}).get("CountyCode") != "039"]
        sm = summarize(res)
        mn_out.append({
            "area": "Upper Cedar watershed HUC 07080201 downstream of Dodge County (Mower and Freeborn counties), context only",
            "wqp_organization": org,
            "medium": "surface water",
            "stations_in_area": len(sm["_sites"]),
            "stations_with_any_results": len(sm["_sites"]),
            "all_results_any_analyte": "",
            "all_results_first_date": "",
            "all_results_last_date": "",
            **{k: v for k, v in sm.items() if k != "_sites"},
            "site_ids": "; ".join(sm["_sites"]),
        })
        for s in sm["_sites"]:
            m = mn_st.get(s, {})
            site_rows.append(["MN", "Upper Cedar HUC 07080201 downstream of Dodge County", org, s, m.get("MonitoringLocationName", ""),
                              m.get("MonitoringLocationTypeName", ""), m.get("CountyCode", ""), m.get("LatitudeMeasure", ""), m.get("LongitudeMeasure", "")])

    # ---------- Houston ----------
    ws = json.loads(get(WS_URL).decode("utf-8"))
    tx_st = {}
    for c in ("201", "157", "473"):
        for org in ("TCEQMAIN", "USGS-TX", "TXSTRMTM_WQX"):
            for s in rows(f"{WQP}/Station/search?organization={org}&countycode=US%3A48%3A{c}&mimeType=csv&zip=no"):
                tx_st[s["MonitoringLocationIdentifier"]] = s
    where = {}
    for sid, m in tx_st.items():
        try:
            x, y = float(m["LongitudeMeasure"]), float(m["LatitudeMeasure"])
        except ValueError:
            continue
        for f in ws["features"]:
            if point_in_geom(x, y, f["geometry"]):
                where[sid] = f["properties"]["WTSHNAME"]
                break
    bbox = rows(f"{WQP}/Result/search?bBox=-95.97%2C29.66%2C-95.27%2C29.96&characteristicType=Organics%2C%20Pesticide&mimeType=csv&zip=no")
    tx_out = []
    areas = ["BUFFALO BAYOU", "ADDICKS RESERVOIR", "BARKER RESERVOIR"]
    for area in areas:
        # TCEQ: all characteristics at every TCEQ station inside the watershed
        ids = sorted(s for s, a in where.items() if a == area and s.startswith("TCEQMAIN"))
        res = []
        for s in ids:
            res += rows(f"{WQP}/Result/search?siteid={s}&mimeType=csv&zip=no")
        sm = summarize(res, pesticide_subset=True)
        dates = sorted(r["ActivityStartDate"] for r in res)
        tx_out.append({
            "area": area.title() + " watershed (HCFCD watershed boundary)",
            "wqp_organization": "TCEQMAIN",
            "medium": "all media (TCEQ media code is mostly 'Other')",
            "stations_in_area": len(ids),
            "stations_with_any_results": len({r["MonitoringLocationIdentifier"] for r in res}),
            "all_results_any_analyte": len(res),
            "all_results_first_date": dates[0] if dates else "",
            "all_results_last_date": dates[-1] if dates else "",
            **{k: v for k, v in sm.items() if k != "_sites"},
            "site_ids": "; ".join(sm["_sites"]),
        })
        for org, medium, keep in (
            ("USGS-TX", "surface water", lambda r: r["ActivityMediaSubdivisionName"] == "Surface Water"),
            ("USGS-TX", "groundwater (wells)", lambda r: r["ActivityMediaSubdivisionName"] == "Groundwater"),
        ):
            res = [r for r in bbox if r["OrganizationIdentifier"] == org
                   and where.get(r["MonitoringLocationIdentifier"]) == area and keep(r)]
            sm = summarize(res)
            tx_out.append({
                "area": area.title() + " watershed (HCFCD watershed boundary)",
                "wqp_organization": org,
                "medium": medium,
                "stations_in_area": "",
                "stations_with_any_results": "",
                "all_results_any_analyte": "",
                "all_results_first_date": "",
                "all_results_last_date": "",
                **{k: v for k, v in sm.items() if k != "_sites"},
                "site_ids": "; ".join(sm["_sites"]),
            })
            for s in sm["_sites"]:
                m = tx_st.get(s, {})
                site_rows.append(["TX", area.title() + " watershed, " + medium, org, s, m.get("MonitoringLocationName", ""),
                                  m.get("MonitoringLocationTypeName", ""), m.get("CountyCode", ""), m.get("LatitudeMeasure", ""), m.get("LongitudeMeasure", "")])
        for s in ids:
            m = tx_st[s]
            site_rows.append(["TX", area.title() + " watershed, TCEQ station", "TCEQMAIN", s, m["MonitoringLocationName"],
                              m["MonitoringLocationTypeName"], m["CountyCode"], m["LatitudeMeasure"], m["LongitudeMeasure"]])
    # Downstream Buffalo Bayou / Houston Ship Channel turning basin (outside the three watersheds)
    res = rows(f"{WQP}/Result/search?siteid=TCEQMAIN-11292&characteristicType=Organics%2C%20Pesticide&mimeType=csv&zip=no")
    sm = summarize(res)
    tx_out.append({
        "area": "Houston Ship Channel / Buffalo Bayou turning basin, downstream of the Buffalo Bayou watershed",
        "wqp_organization": "TCEQMAIN",
        "medium": "mostly 'Other' media, 3 sediment",
        "stations_in_area": 1,
        "stations_with_any_results": 1,
        "all_results_any_analyte": "",
        "all_results_first_date": "",
        "all_results_last_date": "",
        **{k: v for k, v in sm.items() if k != "_sites"},
        "site_ids": "TCEQMAIN-11292",
    })

    status = "Monitoring, not applications; catalogue only, not staged"
    for name, data in (("mn_cedar_headwaters_monitoring_catalogue.csv", mn_out),
                       ("houston_buffalo_bayou_monitoring_catalogue.csv", tx_out)):
        fields = list(data[0].keys()) + ["status"]
        with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            for d in data:
                d["status"] = status
                w.writerow(d)
    with open(os.path.join(HERE, "monitoring_sites.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["state", "area", "wqp_organization", "site_id", "site_name", "site_type", "county_fips", "lat", "lon"])
        seen = set()
        for r in site_rows:
            key = tuple(r[:5])
            if key in seen:
                continue
            seen.add(key)
            w.writerow(r)
    for d in mn_out + tx_out:
        print(d["area"], "|", d["wqp_organization"], "|", d["medium"], "| pest", d["pesticide_results"],
              "| herb", d["herbicide_results"], "|", d["first_date"], d["last_date"])


if __name__ == "__main__":
    main()
