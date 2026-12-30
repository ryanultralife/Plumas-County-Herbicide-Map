#!/usr/bin/env python3
"""Normalize the Irvine Ranch Water District IPM release (tracker ca-irvine-ranch-water-district-herbicide).

Reads the pdftotext -layout text of the released PDFs and writes:
  irwd-applications.csv          confirmed applications (annual or dated product amounts)
  irwd-planned-policy-reference.csv  IPM plan, memoranda, recommendations, comparison totals,
                                 zero-use rows and untranscribed handwritten form scans
  irwd-file-inventory.csv        one row per released PDF
  normalize_summary.json         counts and checks

Usage: python3 normalize_irwd.py <folder with the pdftotext -layout .txt files>

Rules followed: amounts stay in the units the reports use (gallons or fluid ounces of product).
No pounds are derived, because the reports give no product registration numbers or
active-ingredient rates. Nothing is estimated. San Joaquin Marsh and named reservoirs are placed at approximate points from OpenStreetMap.
Other rows, including all Natural Treatment System basin rows, are unmapped. Applicator and staff names are not written out.
"""
import csv, json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REQ = "ca-irvine-ranch-water-district-herbicide"

FILES = {
    "plan": ("irwd_ipm_092319b.txt", "Integrated Pest Management Plan/irwd_ipm_092319b.pdf", 31),
    "2019": ("sept-dec_2019_annual_report_final.txt", "IPM Annual Report/sept-dec_2019_annual_report_final.pdf", 77),
    "2020": ("ipm_2020_annual_report.txt", "IPM Annual Report/ipm_2020_annual_report.pdf", 358),
    "2021": ("IRWD_Annual_IPM_Monitoring_Report_2021_Final_2.txt", "IPM Annual Report/IRWD_Annual_IPM_Monitoring_Report_2021_Final_2.pdf", 344),
    "2023": ("IRWD-2023-Annual-Report.c.txt", "IPM Annual Report/IRWD-2023-Annual-Report.c.pdf", 239),
    "2024": ("2024_Annual-Report_IPM_Revised.txt", "IPM Annual Report/2024_Annual-Report_IPM_Revised.pdf", 244),
}

AI = {
    "Roundup Pro Max": "glyphosate",
    "Roundup Pro-Max": "glyphosate",
    "Roundup Custom Aquatic Herbicide": "glyphosate",
    "Roundup": "glyphosate",
    "Diquat SPC 2L": "diquat dibromide",
    "Lifeline": "glufosinate-ammonium",
    "Avenger": "d-limonene",
    "Fiesta": "iron HEDTA",
    "Finalsan": "ammoniated soap of fatty acids",
    "Mirimichi Green": "ammonium nonanoate",
    "Triclopyr-4": "",   # active ingredient not named in the report
    "Ranger": "",        # active ingredient not named in the report
    "Prosecutor": "",    # active ingredient not named in the report
}

COLS = ["record_id", "request_id", "report", "source_file", "source_location", "year", "period",
        "application_date", "date_as_written", "site_group", "site_as_written", "product_as_written",
        "product", "active_ingredient", "amount_as_written", "amount", "unit", "quantity_oz_as_written",
        "area_treated_sqft_as_written", "record_level", "county", "lat", "lon", "location_status", "location_basis", "location_source",
        "pounds_ai", "pounds_note", "in_totals", "confidence", "flags", "note"]


# Approximate points for named facilities, from OpenStreetMap features of the same name in Orange County.
# The 2019 IPM plan (sections 3.1-3.5) identifies these as IRWD facilities. NTS basin rows stay unmapped.
FACILITY_POINTS = {
    "San Joaquin Marsh": ("33.665406", "-117.843245", "https://www.openstreetmap.org/relation/10840802"),
    "San Joaquin Reservoir": ("33.617247", "-117.842094", "https://www.openstreetmap.org/way/172604734"),
    "Rattlesnake Reservoir": ("33.728317", "-117.739576", "https://www.openstreetmap.org/way/59430343"),
    "Syphon Reservoir": ("33.710367", "-117.730616", "https://www.openstreetmap.org/way/60419494"),
}

def row(**k):
    r = {c: "" for c in COLS}
    r.update(request_id=REQ, county="Orange", location_status="unmapped; site named, no coordinates in the reports",
             pounds_note="not derived: product gallons or ounces, no registration number or AI rate in the reports",
             in_totals="yes", confidence="medium")
    r.update(k)
    r["product"] = r["product"] or r["product_as_written"]
    if not r["active_ingredient"]:
        r["active_ingredient"] = AI.get(r["product"], "")
    return r


def parse_2020_table_d(text):
    lines = text.split("\n")
    start = next(i for i, l in enumerate(lines) if "Table D: Pesticide Usage in the NTS Basins" in l and i > 500)
    prods, labels = [], []
    for raw in lines[start:start + 90]:
        l = raw.rstrip()
        if not l.strip():
            continue
        s = re.sub(r"\s+", " ", l).strip()
        if "Total Pesticides" in s:
            total = re.findall(r"\d+\.\d+", s)[-1]
            break
        ind = len(l) - len(l.lstrip())
        if ind not in (5, 46):
            continue
        prod = re.search(r"(Roundup|Diquat SPC 2L|Lifeline)", s)
        nums = re.findall(r"\d+\.\d+", s)
        name = re.sub(r"(Roundup|Diquat SPC 2L|Lifeline)|\d+\.\d+", "", s).strip() if ind == 5 else ""
        if prod:
            prods.append((prod.group(1), nums[0]))
        if name:
            labels.append((name, nums[-1]))
    # Basin labels are vertically centred beside their product lines, so groups are cut where the
    # running sum of product amounts reaches the printed basin total (within 0.011 gal for rounding).
    rows, i = [], 0
    for name, tot in labels:
        grp, acc = [], 0.0
        while i < len(prods):
            grp.append(prods[i]); acc += float(prods[i][1]); i += 1
            if abs(acc - float(tot)) < 0.011:
                break
        if abs(acc - float(tot)) >= 0.011:
            raise SystemExit(f"2020 Table D: {name} total {tot} not matched by {grp}")
        for p, a in grp:
            rows.append((name, p, a, tot))
    if i != len(prods):
        raise SystemExit("2020 Table D: unassigned product lines")
    return rows, total


def parse_simple_table(text, product_re):
    lines = text.split("\n")
    start = next(i for i, l in enumerate(lines) if "Table 3. Pesticide Usage in the NTS as reported by LandCare" in l and i > 300)
    out, pend_name, pend_amt, total = [], None, None, None
    prod_only = re.compile(r"^(.*?)\s*" + product_re + r"$")
    for raw in lines[start + 1:start + 120]:
        s = re.sub(r"\s+", " ", raw).strip()
        if s.startswith("Total Usage"):
            total = re.findall(r"[\d.]+", s)[-1]
            break
        if (not s or re.fullmatch(r"\d+", s) or "ANNUAL REPORT" in s or s == "Irvine, CA"
                or s.startswith(("Basin Name", "from ", "ingredients")) or "(gal)" in s):
            continue
        if re.fullmatch(r"[\d.]+", s):          # amount printed on the line above its basin
            pend_amt = s
            continue
        m = re.match(r"^(.*?)\s*" + product_re + r"\s+([\d.]+)$", s)
        if m and m.group(1):
            out.append([m.group(1).strip(), m.group(2), m.group(3)])
            continue
        m = prod_only.match(s)
        if m and pend_name:                      # second line of a wrapped basin name, with the product
            out.append([pend_name + " " + m.group(1).strip(), m.group(2), pend_amt])
            pend_name = pend_amt = None
            continue
        if m and pend_amt:                       # basin and product, amount was on the line above
            out.append([m.group(1).strip(), m.group(2), pend_amt])
            pend_amt = None
            continue
        m = re.match(r"^(.*?)\s+([\d.]+)$", s)
        if m and m.group(1).endswith("/"):        # first line of a wrapped basin name, with the amount
            pend_name, pend_amt = m.group(1).strip(), m.group(2)
            continue
        raise SystemExit(f"unparsed table line: {s}")
    return out, total


def main():
    src = Path(sys.argv[1])
    txt = {k: (src / v[0]).read_text(encoding="utf-8") for k, v in FILES.items()}
    apps, ref = [], []
    n = [0]

    def add(**k):
        n[0] += 1
        k["record_id"] = f"irwd-{n[0]:03d}"
        apps.append(row(**k))

    # ---- Sept-Dec 2019: narrative and one application form
    t = txt["2019"]
    assert "Approximately 0.72 gal of Roundup Pro Max" in t and "Six ounces of Roundup" in t
    f = FILES["2019"][1]
    add(report="2019 annual report (Sept-Dec 2019)", source_file=f, source_location="Summary of IPM Usages, San Joaquin Reservoir; Appendix C form",
        year="2019", period="2019-08-27 to 2019-12-31", date_as_written="8/27/2019 - 12/31/2019", site_group="Other IRWD facilities (reservoir)",
        site_as_written="San Joaquin Reservoir", product_as_written="Roundup Pro Max", amount_as_written="Approximately 0.72 gal", amount="0.72", unit="gal",
        area_treated_sqft_as_written="0.25 ac (form: .25 Acre)", record_level="period total for the site",
        flags="period starts 2019-08-27, before the September 2019 IPM start; amount written as approximate",
        note="Mixed to 8 gal of 9 percent solution and applied with a backpack sprayer on the downstream dam face. Table B lists 0.72 gal glyphosate for Other IRWD facilities, Sept-Dec 2019.")
    add(report="2019 annual report (Sept-Dec 2019)", source_file=f, source_location="Summary of IPM Usages, San Joaquin Marsh",
        year="2019", period="2019-11-14", application_date="2019-11-14", date_as_written="November 14, 2019", site_group="San Joaquin Marsh",
        site_as_written="San Joaquin Marsh", product_as_written="Roundup Custom Aquatic Herbicide", amount_as_written="Six ounces", amount="6", unit="oz",
        record_level="single application", note="Spot-sprayed with a backpack sprayer on edible fig and giant reed. Table B lists 0.05 gal glyphosate for SJM/NTS, Sept-Dec 2019; 6 oz is 0.046875 gal, which rounds to 0.05 gal.")
    for prod, amt in (("Avenger", "64"), ("Fiesta", "10"), ("Finalsan", "41"), ("Mirimichi Green", "39")):
        add(report="2019 annual report (Sept-Dec 2019)", source_file=f, source_location="Summary of IPM Usages, Natural Treatment Systems",
            year="2019", period="2019-12-12", application_date="2019-12-12", date_as_written="December 12, 2019", site_group="NTS basin",
            site_as_written="Lower Eastfoot", product_as_written=prod, amount_as_written=f"{amt} ounces (oz)", amount=amt, unit="oz",
            record_level="single application, organic test plot", flags="organic product",
            note="Organic test plots on upland slopes. The report says there were no visible results. Table B lists 1.20 gal organic pesticides; 154 oz is 1.203125 gal.")

    # ---- 2020
    t = txt["2020"]; f = FILES["2020"][1]
    assert "2.08 gal of Roundup Custom Aquatic Herbicide" in t and "1.77 gal of Diquat" in t
    for prod, amt in (("Roundup Custom Aquatic Herbicide", "2.08"), ("Diquat SPC 2L", "1.77")):
        add(report="2020 annual report", source_file=f, source_location="Summary of IPM usages, San Joaquin Marsh (report p. 13)",
            year="2020", period="January-December 2020", site_group="San Joaquin Marsh", site_as_written="San Joaquin Marsh",
            product_as_written=prod, amount_as_written=f"{amt} gal", amount=amt, unit="gal", record_level="annual total for the site and product")
    rows20, tot20 = parse_2020_table_d(t)
    for basin, prod, amt, btot in rows20:
        flags = []
        if prod == "Roundup":
            flags.append("product written only as Roundup; the narrative names Roundup Custom Aquatic Herbicide for the NTS basins")
        add(report="2020 annual report", source_file=f, source_location="Table D: Pesticide Usage in the NTS Basins (report pp. 15-16)",
            year="2020", period="January-December 2020", site_group="NTS basin", site_as_written=basin, product_as_written=prod,
            amount_as_written=amt, amount=amt, unit="gal", record_level="annual total for the basin and product",
            flags="; ".join(flags), note=f"Basin total printed {btot} gal. Table note: the numbers have been rounded.")
    assert "Rattlesnake Reservoir (0.25 gal), Syphon Reservoir (1.00 gal), and San Joaquin Reservoir (1.00 gal)" in re.sub(r"\s+", " ", t)
    for site, amt in (("Rattlesnake Reservoir", "0.25"), ("Syphon Reservoir", "1.00"), ("San Joaquin Reservoir", "1.00")):
        add(report="2020 annual report", source_file=f, source_location="Summary of IPM usages, Other Irvine Ranch Water District Facilities (report p. 14)",
            year="2020", period="January-December 2020", site_group="Other IRWD facilities (reservoir)", site_as_written=site,
            product_as_written="Roundup Pro Max", amount_as_written=f"{amt} gal", amount=amt, unit="gal", record_level="annual total for the site and product",
            note="Applied inside the reservoir to weeds in cracks of the reservoir liner; at San Joaquin Reservoir also on the downstream dam face.")

    # ---- 2021
    t = txt["2021"]; f = FILES["2021"][1]
    rows21, tot21 = parse_simple_table(t, r"(Lifeline \(Glufosinate\)|N/A)")
    for basin, prod, amt in rows21:
        add(report="2021 annual report", source_file=f, source_location="Table 3: Pesticide Usage in the NTS (report pp. 16-17)",
            year="2021", period="January-December 2021", site_group="NTS basin", site_as_written=basin, product_as_written=prod,
            product="Lifeline", amount_as_written=amt, amount=amt, unit="gal", record_level="annual total for the basin and product",
            note="As reported by LandCare in the Chemical Pesticide Usage Reports. The report says no pesticides were used at the San Joaquin Marsh in 2021.")
    t21 = re.sub(r"\s+", " ", t)
    assert "the only additional site where herbicide was applied was the San Joaquin Reservoir" in t21
    assert "A total of 3 gallons of Roundup Pro Max Herbicide was used at the reservoir for the period of January-December 2021." in t21
    add(report="2021 annual report", source_file=f, source_location="Table 2: Pesticide Usage Comparison (report p. 15); San Joaquin Reservoir (report p. 10)",
        year="2021", period="January-December 2021", site_group="Other IRWD facilities (reservoir)", site_as_written="San Joaquin Reservoir",
        product_as_written="Roundup Pro Max Herbicide", product="Roundup Pro Max", amount_as_written="3 gallons", amount="3", unit="gal", record_level="annual total for a group of facilities",
        in_totals="yes", flags="",
        note="Report p. 10: a total of 3 gallons of Roundup Pro Max Herbicide was used at San Joaquin Reservoir in January-December 2021, along the dam face and around the reservoir. Table 2 reports the same amount for Other IRWD Facilities. The 2021 report does not state the active ingredient. The site comes from pages 6 and 10 of the same 2021 report; the product comes from page 10.")
    # The 2021 report does not state the active ingredient.
    apps[-1]["active_ingredient"] = ""

    # ---- 2023
    t = txt["2023"]; f = FILES["2023"][1]
    rows23, tot23 = parse_simple_table(t, r"(Roundup \(glyphosate\)|Lifeline \(glufosinate\)|N/A)")
    zero23 = []
    for basin, prod, amt in rows23:
        if float(amt) == 0:
            zero23.append(basin)
            continue
        add(report="2023 annual report", source_file=f, source_location="Table 3: Pesticide Usage in the NTS (report pp. 16-17)",
            year="2023", period="January-November 2023", site_group="NTS basin", site_as_written=basin, product_as_written=prod,
            product=prod.split(" (")[0], amount_as_written=amt, amount=amt, unit="gal", record_level="annual total for the basin and product",
            note="As reported by LandCare in the Chemical Pesticide Usage Reports.")
    assert "approximately 5.891 gallons of Roundup" in re.sub(r"\s+", " ", t)
    add(report="2023 annual report", source_file=f, source_location="Discussion, Chemical Treatment Methods (report p. 15); Table 2",
        year="2023", period="January-November 2023", site_group="San Joaquin Marsh", site_as_written="San Joaquin Marsh",
        product_as_written="Roundup (glyphosphate)", product="Roundup", amount_as_written="approximately 5.891 gallons", amount="5.891", unit="gal",
        record_level="period total for the site and product", flags="amount written as approximate")

    # ---- 2024: Appendix C-2 herbicide data summary, digital text verified visually (PDF pp. 199-200)
    f = FILES["2024"][1]
    C2 = [
        # date, site, product, sqft, oz, gal, site total
        ("10/31/2024", "Marshburn", "Triclopyr-4", "2800", "200", "1.5625", "2.1875"),
        ("10/31/2024", "Marshburn", "Roundup Pro-Max", "700", "32", "0.25", ""),
        ("10/31/2024", "Marshburn", "Ranger", "620", "24", "0.1875", ""),
        ("10/31/2024", "Marshburn", "Roundup Pro-Max", "800", "24", "0.1875", ""),
        ("10/10/2024", "Orchard Retarding Basin", "Triclopyr-4", "1200", "16", "0.125", "0.328125"),
        ("10/10/2024", "Orchard Retarding Basin", "Roundup Pro-Max", "1900", "26", "0.203125", ""),
        ("10/9/2024", "Cypress Meadow A", "Triclopyr-4", "8510", "64", "0.5", "0.96875"),
        ("10/9/2024", "Cypress Meadow A", "Roundup Pro-Max", "1700", "20", "0.15625", ""),
        ("10/4/2024", "Cypress Meadow A", "Triclopyr-4", "1100", "16", "0.125", ""),
        ("10/4/2024", "Cypress Meadow A", "Roundup Pro-Max", "1100", "16", "0.125", ""),
        ("05/01/2024", "Cypress Meadow A", "Roundup Pro-Max", "800", "8", "0.0625", ""),
        ("09/16/2024", "Los Olivos Meadow", "Roundup Pro-Max", "4060", "30", "0.234375", "0.484375"),
        ("09/16/2024", "Los Olivos Meadow", "Triclopyr-4", "4250", "32", "0.25", ""),
        ("12/19/2024", "Upper Agua Chinon B", "Ranger", "950", "10", "0.078125", "0.078125"),
        ("05/17/2024", "Lower Agua Chinon C", "Roundup Pro-Max", "600", "8", "0.0625", "0.21875"),
        ("06/14/2024", "Lower Agua Chinon C", "Roundup Pro-Max", "700", "8", "0.0625", ""),
        ("12/10/2024", "Lower Agua Chinon C", "Ranger", "1100", "12", "0.09375", ""),
        ("06/12/2024", "Aquila Springs", "Roundup Pro-Max", "700", "8", "0.0625", "0.0625"),
        ("12/06/2024", "Quail Springs", "Ranger", "1400", "16", "0.125", "0.125"),
        ("12/28/2024", "Floral View", "Triclopyr-4", "700", "16", "0.125", "0.1875"),
        ("12/28/2024", "Floral View", "Ranger", "700", "8", "0.0625", ""),
        ("12/23/2024", "Laguna Altura South", "Ranger", "550", "8", "0.0625", "0.0625"),
        ("05/02/2024", "SJM Zone 1", "Roundup Pro-Max", "36800", "200", "1.5625", "5.078125"),
        ("05/01/2024", "SJM Zone 1", "Roundup Pro-Max", "79650", "450", "3.515625", ""),
        ("05/10/2024", "SJM Zone 2", "Roundup Pro-Max", "36000", "200", "1.5625", "2.234375"),
        ("04/11/2024", "SJM Zone 2", "Triclopyr-4", "7130", "46", "0.359375", ""),
        ("04/10/2024", "SJM Zone 2", "Triclopyr-4", "6320", "40", "0.3125", ""),
        ("04/19/2024", "SJM Zone 3", "Triclopyr-4", "7130", "46", "0.359375", "3.015625"),
        ("04/18/3034", "SJM Zone 3", "Triclopyr-4", "6200", "40", "0.3125", ""),
        ("05/16/2024", "SJM Zone 3", "Roundup Pro-Max", "54000", "300", "2.34375", ""),
        ("04/24/2024", "SJM Zone 4", "Roundup Pro-Max", "43200", "300", "2.34375", "2.34375"),
        ("04/18/2024", "San Joaquin Reservoir", "Prosecutor", "54,000", "225", "1.7578125", "19.5"),
        ("05/08/2024", "San Joaquin Reservoir", "Prosecutor", "96,300", "450", "3.515625", ""),
        ("5/15/2024", "San Joaquin Reservoir", "Prosecutor", "47,250", "225", "1.7578125", ""),
        ("5/30/2024", "San Joaquin Reservoir", "Prosecutor", "72,240", "300", "2.34375", ""),
        ("6/11/2024", "San Joaquin Reservoir", "Prosecutor", "18,000", "75", "0.5859375", ""),
        ("6/12/2024", "San Joaquin Reservoir", "Prosecutor", "34,500", "150", "1.171875", ""),
        ("07/02/2024", "San Joaquin Reservoir", "Prosecutor", "47,250", "225", "1.7578125", ""),
        ("8/9/2024", "San Joaquin Reservoir", "Prosecutor", "72,240", "300", "2.34375", ""),
        ("8/13/2024", "San Joaquin Reservoir", "Prosecutor", "10,080", "42", "0.328125", ""),
        ("8/12/2024", "San Joaquin Reservoir", "Prosecutor", "72,240", "300", "2.34375", ""),
        ("9/4/2024", "San Joaquin Reservoir", "Prosecutor", "7,200", "30", "0.234375", ""),
        ("9/20/2024", "San Joaquin Reservoir", "Prosecutor", "5,760", "24", "0.1875", ""),
        ("10/29/2024", "San Joaquin Reservoir", "Prosecutor", "32,700", "150", "1.171875", ""),
    ]
    for d, site, prod, sqft, oz, gal, stot in C2:
        m, dd, y = d.split("/")
        grp = "San Joaquin Marsh" if site.startswith("SJM") else ("Recycled Water Reservoir Sites (Other IRWD facilities)" if site == "San Joaquin Reservoir" else "NTS basin")
        flags, note = [], "Appendix C-2 gives ounces and gallons; gallons = ounces / 128 on every row."
        if site == "SJM Zone 3" and d == "04/18/3034":
            flags.append("application date unclear: both Table 3 and Appendix C-2 print 04/18/3034; normalized application date left blank")
        if site == "Marshburn" and prod == "Roundup Pro-Max" and sqft == "800":
            note += " Table 3 lists this 0.1875 gal Roundup Pro-Max line on a second 10/31/2024 entry with the Ranger line."
        add(report="2024 annual report (revised)", source_file=f, source_location="Appendix C-2 Herbicide Data Summary (PDF pp. 199-200)",
            year="2024", period="unclear" if y != "2024" else d, application_date="" if y != "2024" else f"{y}-{int(m):02d}-{int(dd):02d}", date_as_written=d, site_group=grp, site_as_written=site,
            product_as_written=prod, amount_as_written=gal, amount=gal, unit="gal", quantity_oz_as_written=oz, area_treated_sqft_as_written=sqft,
            record_level="single dated application line", confidence="medium",
            flags="; ".join(flags), note=note + (f" Site total printed {stot} gal." if stot else ""))

    # ---- reference material kept outside totals
    R = lambda **k: ref.append(k)
    R(report="2019 IPM plan", source_file=FILES["plan"][1], pages="1-31", kind="IPM policy",
      content="Integrated Pest Management Plan (September 2019): guiding principles, coverage area, thresholds, nonchemical, organic and chemical control methods, records and reporting. No application amounts.")
    R(report="2019 annual report (Sept-Dec 2019)", source_file=f.replace("2024", "x"), pages="", kind="", content="")
    ref.pop()
    R(report="2019 annual report (Sept-Dec 2019)", source_file=FILES["2019"][1], pages="Appendix B (PDF pp. 63-67)", kind="chemical-pesticide memoranda",
      content="Treatment justification memoranda (for example giant reed, edible fig). Recommendations, not applications.")
    R(report="2019 annual report (Sept-Dec 2019)", source_file=FILES["2019"][1], pages="Table B (report p. 10)", kind="pesticide usage comparison",
      content="Comparison totals in gallons: 2018 SJM/NTS 78.34, Other IRWD facilities 84.00, total 162.34; Jan-Jun 2019 SJM/NTS 60.53, Other IRWD facilities N/A; Sept-Dec 2019 SJM/NTS glyphosate 0.05 and organic 1.20, Other IRWD facilities 0.72, total 1.97. Pre-program and comparison totals, not application rows.")
    R(report="2020 annual report", source_file=FILES["2020"][1], pages="Appendix B (PDF pp. 97-105)", kind="chemical-pesticide memoranda",
      content="Treatment justification memoranda. Recommendations, not applications.")
    R(report="2020 annual report", source_file=FILES["2020"][1], pages="Appendix C (PDF pp. 106-358)", kind="handwritten application forms, not transcribed",
      content="Scanned pesticide application field-monitoring forms (two pages each), handwritten, with maps. They give dates and application rates, while Table D gives annual basin totals. Not transcribed; large handwritten transcription sets wait for approval.")
    R(report="2020 annual report", source_file=FILES["2020"][1], pages="Table C (report p. 14)", kind="pesticide usage comparison",
      content="Comparison totals in gallons: 2020 SJM/NTS 13.45, Other IRWD facilities 2.25, total 15.70.")
    R(report="2021 annual report", source_file=FILES["2021"][1], pages="Appendix B (PDF pp. 109-344)", kind="memoranda and handwritten application forms, not transcribed",
      content="Memoranda, then scanned handwritten field-monitoring forms and pest control operation records that give dates, rates and areas. Not transcribed.")
    R(report="2021 annual report", source_file=FILES["2021"][1], pages="Table 2 (report pp. 14-15); Table 4 (report pp. 17-18)", kind="pesticide usage comparison; top-ten sites",
      content="Table 2: 2021 SJM/NTS 14.41, Other IRWD facilities 3, total 17.41. Table 4 lists the ten NTS sites with the highest use, with treatment counts, average rates and areas; the amounts repeat Table 3.")
    R(report="2023 annual report", source_file=FILES["2023"][1], pages="Appendix B (PDF pp. 113-239)", kind="memoranda and handwritten application forms, not transcribed",
      content="Memoranda and scanned handwritten field-monitoring forms and pest control operation records. Not transcribed.")
    R(report="2023 annual report", source_file=FILES["2023"][1], pages="Table 2 (report pp. 13-14)", kind="pesticide usage comparison",
      content="Table 2 includes Jan-Nov 2022: SJM/NTS 14.34 gal, Other IRWD facilities none, total 14.34. The 2022 annual report itself is not in this release, so no 2022 application rows are made from this comparison figure. 2023: SJM 5.891, NTS 6.484, total 12.375.")
    R(report="2023 annual report", source_file=FILES["2023"][1], pages="Table 3 (report pp. 16-17)", kind="zero-use basin rows",
      content="Basins listed with N/A and 0 gal: " + "; ".join(zero23) + ".")
    R(report="2024 annual report (revised)", source_file=FILES["2024"][1], pages="Appendix C-1 (PDF pp. 155-197)", kind="herbicide memoranda",
      content="Memoranda on treatment methods. Recommendations, not applications.")
    R(report="2024 annual report (revised)", source_file=FILES["2024"][1], pages="Appendix C-3 (PDF pp. 201-238)", kind="handwritten application forms, not transcribed",
      content="Scanned pest control operation records, handwritten, with applicator names. Not transcribed. Appendix C-2 already lists the dated applications.")
    R(report="2024 annual report (revised)", source_file=FILES["2024"][1], pages="Appendix D (PDF pp. 239-244)", kind="recommended methods per site",
      content="Species identified for maintenance and all methods advised per site. Recommendations, not applications.")
    R(report="2024 annual report (revised)", source_file=FILES["2024"][1], pages="Table 2 (report p. 14)", kind="pesticide usage comparison",
      content="Table 2 labels 2024 as Jan-Oct, total 36.875 gal (SJM/NTS 17.375, Other IRWD facilities 19.5), while Appendix C-2 dates run from 04/10/2024 to 12/28/2024. Table 2 also restates Jan-Dec 2019 SJM/NTS as 60.58 gal chemical plus 1.2 gal organic.")

    for r in apps:
        place = None
        if r["site_group"] == "San Joaquin Marsh":
            place = "San Joaquin Marsh"
        elif r["site_group"] != "NTS basin" and r["site_as_written"] in FACILITY_POINTS:
            place = r["site_as_written"]
        if place:
            r["lat"], r["lon"], r["location_source"] = FACILITY_POINTS[place]
            r["location_status"] = f"approximate location: point for {place}"
            r["location_basis"] = "named facility, placed at an approximate point for that place (OpenStreetMap)"
            if r["site_as_written"].startswith("SJM Zone"):
                r["location_basis"] += "; the whole marsh point is used because the zone itself is not located"
        elif r["site_group"] == "NTS basin":
            r["location_status"] = "unmapped; Natural Treatment System basin"

    with (HERE / "irwd-applications.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, COLS); w.writeheader(); w.writerows(apps)
    with (HERE / "irwd-planned-policy-reference.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, ["report", "source_file", "pages", "kind", "content"]); w.writeheader(); w.writerows(ref)

    # checks
    from collections import defaultdict
    by = defaultdict(lambda: defaultdict(float))
    cnt = defaultdict(int)
    for r in apps:
        gal = float(r["amount"]) / (128 if r["unit"] == "oz" else 1)
        by[r["year"]][r["site_group"]] += gal
        cnt[r["year"]] += 1
    summ = {
        "rows_by_year": dict(cnt),
        "gallons_by_year_site_group": {y: {g: round(v, 6) for g, v in d.items()} for y, d in by.items()},
        "mapped_rows": sum(1 for r in apps if r["lat"]),
        "rows_held_out_of_totals": sum(1 for r in apps if r["in_totals"] == "no"),
        "pounds_derived": 0,
        "checks": {
            "2020_table_d_total": tot20,
            "2020_table_d_rows": len(rows20),
            "2021_table_3_total": tot21,
            "2021_table_3_rows": len(rows21),
            "2023_table_3_total": tot23,
            "2023_zero_rows": len(zero23),
            "2024_c2_rows": len(C2),
        },
    }
    (HERE / "normalize_summary.json").write_text(json.dumps(summ, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summ, indent=2))


if __name__ == "__main__":
    main()
