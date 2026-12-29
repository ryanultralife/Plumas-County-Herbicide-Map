#!/usr/bin/env python3
"""Build small display files from the committed state pesticide figures CSV."""
import csv, json, collections
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
CSV_PATH = ROOT / "data/incoming/2026-12/state-pesticide-figures/state_pesticide_figures.csv"
OUT = ROOT / "data/state_figures"

CHEM_SLUG = {
    "atrazine": "atrazine",
    "glyphosate": "glyphosate",
    "2,4-D": "2-4-d",
    "paraquat": "paraquat",
    "dicamba": "dicamba",
    "glufosinate": "glufosinate",
    "triclopyr": "triclopyr",
    "simazine": "simazine",
}
STATE_SLUG = {
    "HI": "hawaii",
    "MD": "maryland",
    "MN": "minnesota",
    "NJ": "new-jersey",
    "NY": "new-york",
    "VT": "vermont",
}
KIND_LABEL = {
    "sales": "Sales",
    "reported_use": "Reported use",
    "survey": "Survey",
}
SOURCE_NAME = {
    "HI": "Hawaii Department of Agriculture restricted-use pesticide report",
    "MN": "Minnesota Department of Agriculture pesticide sales database",
    "NJ": "New Jersey Department of Environmental Protection private-applicator survey",
    "VT": "Vermont Agency of Agriculture, Food and Markets pesticide usage report",
    "MD": "USDA NASS Maryland pesticide usage survey",
}

def source_name(row):
    if row["state"] == "NY":
        if "dec.ny.gov" in row["source"]:
            return "New York State Department of Environmental Conservation annual pesticide report"
        return "Cornell Pesticide Sales and Use Reporting"
    return SOURCE_NAME[row["state"]]

def county_key(state, county):
    name = county.strip()
    if state in ("NY", "MD"):
        name = name.title().replace("'S", "'s")
    return name

def caveats(row, geography):
    out = []
    st, kind = row["state"], row["kind"]
    if st == "HI":
        out.append("Restricted-use pesticide reports only.")
        if row["basis"] == "product":
            out.append("Product weight or volume, not active ingredient.")
        else:
            out.append("Pounds of active ingredient.")
    if st == "MN":
        out.append("Statewide sales of pesticide active ingredients.")
        out.append("Sales for formulating other products are not included.")
        out.append("A printed amount below 0.01 pound is not included.")
    if st == "NJ":
        out.append("Survey of private agricultural applicators. Response rate 73 percent.")
    if st == "NY":
        if kind == "sales":
            out.append("Sales to private applicators.")
        else:
            out.append("Commercial applicator applications.")
        if row["geography"] == "statewide" and row["year"] in ("2022", "2023", "2024"):
            out.append("Statewide top-ten list only. A chemical missing from the list is not zero.")
        if geography == "statewide" and row["year"] in ("2020", "2021"):
            out.append("Sum of county rows, including rows with no assigned county.")
    if st == "VT":
        out.append("Reported use by certified commercial, non-commercial, and government applicators.")
    if st == "MD":
        out.append("Survey estimate.")
        if geography == "county":
            out.append("County lists are the top 10 publishable pesticides only. A chemical missing from a county list is not zero.")
    if row["basis"] == "active ingredient":
        out.append("Forms are summed as reported, not converted to acid equivalent.")
    # unique preserve order
    seen = []
    for c in out:
        if c not in seen:
            seen.append(c)
    return seen

def usable(row):
    if row["include_in_chemical_total"] == "yes":
        return True
    # Product quantities are excluded from active-ingredient totals, but can be shown as product figures.
    if row["basis"] == "product" and row["value_status"] == "reported" and "mixture" not in row["ingredient_as_reported"].lower() and "acuron" not in (row["product_name"] + " " + row["ingredient_as_reported"]).lower():
        return True
    return False

def withheld_note(rows):
    statuses = {r["value_status"] for r in rows}
    if "suspect" in statuses:
        return "This county-year is withheld as suspect and is not shown as a number."
    if "archive_disagrees_with_dec_report" in statuses:
        return "This county-year is withheld because the archived 2022 county files disagree with the DEC 2022 annual report."
    if "does_not_match_later_statewide_revision" in statuses:
        return "This county-year is withheld because the county report does not match the later statewide revision."
    if "suspect_county_label" in statuses:
        return "This county-year is withheld because the county label is suspect."
    if "not_publishable" in statuses:
        return "This value was not publishable. It is missing, not zero."
    if "less_than_0.01_lb" in statuses:
        return "The source printed an amount below 0.01 pound, which is not a confirmed zero."
    if any("mixture" in r["ingredient_as_reported"].lower() or "acuron" in (r["product_name"] + " " + r["ingredient_as_reported"]).lower() for r in rows):
        return "The only listed product is a mixture, and it is not added to this chemical."
    return "This county-year is withheld and is not shown as a number."

def entry(year, amount, unit, basis, row, geography, extra=None):
    item = {
        "year": int(year),
        "amount": None if amount is None else round(amount, 2),
        "unit": unit,
        "basis": basis,
        "kind_label": KIND_LABEL[row["kind"]],
        "source_name": source_name(row),
        "source_url": row["source"],
        "caveats": caveats(row, geography),
    }
    if extra:
        item.update(extra)
    if amount is None:
        item.pop("amount")
    return item

def add_amount(bucket, row):
    key = (row["year"], row["unit"], row["basis"])
    bucket[key]["amount"] += float(row["amount"])
    bucket[key]["row"] = row

rows = list(csv.DictReader(CSV_PATH.open(newline="")))

# group
by = collections.defaultdict(list)
for r in rows:
    if r["chemical"] not in CHEM_SLUG or r["state"] not in STATE_SLUG:
        continue
    by[(r["chemical"], r["state"])].append(r)

index = {"files": [], "note": "Each file is one chemical and one state. County keys match the ?county= value on the state chemical pages, which is the county name without the word County."}

for (chemical, state), group in sorted(by.items()):
    kinds = {}
    for kind in sorted(set(r["kind"] for r in group)):
        krows = [r for r in group if r["kind"] == kind]
        statewide = []
        counties = collections.defaultdict(list)

        years = sorted(set(r["year"] for r in krows), reverse=True)
        for year in years:
            yrows = [r for r in krows if r["year"] == year]
            published = [r for r in yrows if r["geography"] == "statewide"]
            if published:
                usable_pub = [r for r in published if usable(r) and r["amount"] != ""]
                buckets = collections.defaultdict(lambda: {"amount": 0.0, "row": None})
                for r in usable_pub:
                    add_amount(buckets, r)
                if buckets:
                    for (yy, unit, basis), info in buckets.items():
                        statewide.append(entry(yy, info["amount"], unit, basis, info["row"], "statewide"))
                elif published:
                    statewide.append(entry(year, None, published[0]["unit"], published[0]["basis"], published[0], "statewide", {"note": withheld_note(published)}))
            else:
                countyish = [r for r in yrows if r["geography"] in ("county", "unassigned")]
                if not countyish:
                    continue
                # Do not sum New York 2022 county rows.
                if state == "NY" and year == "2022":
                    continue
                usable_c = [r for r in countyish if usable(r) and r["amount"] != ""]
                excluded = [r for r in countyish if not usable(r)]
                # If any excluded numeric row exists, the county sum is not a complete statewide total.
                if excluded and any(r["amount"] != "" for r in excluded):
                    # still allow sum only if excluded rows are below precision or formulating, which are intentionally omitted
                    blocking = [r for r in excluded if r["value_status"] not in ("less_than_0.01_lb",) and r["product_type"] != "FORMULATING" and r["basis"] != "product"]
                    if blocking:
                        sample = excluded[0]
                        statewide.append(entry(year, None, sample["unit"], sample["basis"], sample, "statewide", {"note": "A statewide total is not shown because some county rows for this year are withheld."}))
                        continue
                buckets = collections.defaultdict(lambda: {"amount": 0.0, "row": None})
                for r in usable_c:
                    add_amount(buckets, r)
                for (yy, unit, basis), info in buckets.items():
                    statewide.append(entry(yy, info["amount"], unit, basis, info["row"], "statewide"))

        # county lists
        for r in krows:
            if r["geography"] != "county":
                continue
            counties[county_key(state, r["county"])].append(r)
        county_out = {}
        for cname, crows in sorted(counties.items()):
            items = []
            for year in sorted(set(r["year"] for r in crows), reverse=True):
                yrows = [r for r in crows if r["year"] == year]
                usable_c = [r for r in yrows if usable(r) and r["amount"] != ""]
                buckets = collections.defaultdict(lambda: {"amount": 0.0, "row": None})
                for r in usable_c:
                    add_amount(buckets, r)
                if buckets:
                    for (yy, unit, basis), info in buckets.items():
                        items.append(entry(yy, info["amount"], unit, basis, info["row"], "county"))
                else:
                    items.append(entry(year, None, yrows[0]["unit"], yrows[0]["basis"], yrows[0], "county", {"note": withheld_note(yrows)}))
            county_out[cname] = items

        statewide.sort(key=lambda e: (-e["year"], e["unit"], e["basis"]))
        kinds[kind] = {
            "kind_label": KIND_LABEL[kind],
            "statewide": statewide,
            "counties": county_out,
        }

    slug = CHEM_SLUG[chemical]
    st = STATE_SLUG[state]
    payload = {
        "chemical": slug,
        "chemical_name": chemical,
        "state": st,
        "state_abbr": state,
        "county_key": "County name without the word County, matching ?county= on the state chemical page.",
        "kinds": kinds,
    }
    dest = OUT / slug / (st + ".json")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(payload, separators=(",", ":"), ensure_ascii=False) + "\n")
    index["files"].append({
        "chemical": slug,
        "state": st,
        "state_abbr": state,
        "path": f"data/state_figures/{slug}/{st}.json",
        "kinds": sorted(kinds),
    })

index["files"].sort(key=lambda f: (f["chemical"], f["state"]))
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "index.json").write_text(json.dumps(index, indent=2) + "\n")
print("files", len(index["files"]))
for f in index["files"]:
    print(f["path"], ",".join(f["kinds"]))
