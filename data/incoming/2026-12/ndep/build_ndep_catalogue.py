#!/usr/bin/env python3
"""Build the NDEP pesticide general permit file catalogue.

Usage: python3 build_ndep_catalogue.py --src SCAN_DIR --out OUTPUT_DIR
"""
import argparse, csv, hashlib, os, subprocess

CAT = [
("PGP-82_01","PGP-82","Discharge Monitoring Report","NDEP discharge monitoring report evaluation form","Humboldt-Toiyabe National Forest","2020-01-28","",1,"Compliance evaluation cover sheet. No product amounts.","reference"),
("PGP-82_02","PGP-82","Discharge Monitoring Report","NDEP discharge monitoring report evaluation form","Humboldt-Toiyabe National Forest","2020-01-28","",1,"Compliance evaluation cover sheet. No product amounts. Separate scan from PGP-82_01.","reference"),
("PGP-82_03","PGP-82","Discharge Monitoring Report","Evaluation form plus 2016 annual report transmittal","Humboldt-Toiyabe National Forest, Carson and Bridgeport Ranger Districts","2017-08-07","2016",2,"Evaluation form and transmittal letter for the 2016 annual report. The annual report itself is not in this file.","reference"),
("PGP-82_04","PGP-82","Discharge Monitoring Report","Evaluation form plus 2016 annual report transmittal","Humboldt-Toiyabe National Forest, Carson and Bridgeport Ranger Districts","2017-08-07","2016",2,"Evaluation form and transmittal letter for the 2016 annual report. The annual report itself is not in this file. Separate scan from PGP-82_03.","reference"),
("PGP-82_05","PGP-82","Annual Report","Pesticide Discharge Management Plan, adverse incident report, and treatment maps","Humboldt-Toiyabe National Forest","2015-04-06","",22,"Management plan covering PGP-75, PGP-81, PGP-82 and PGP-83, adverse incident report for PGP-81, and watershed treatment maps. Planned practices, not reported use.","reference_planned"),
("PGP-82_06","PGP-82","Correspondence","Email about delinquent annual reports","Humboldt-Toiyabe National Forest","2015-03-31","2014",1,"Correspondence about 2014 annual reports for PGP-82, PGP-83 and PGP-75. No product amounts.","reference"),
("PGP-82_07","PGP-82","Correspondence","Delinquent annual report notice","Carson and Bridgeport Ranger Districts","2015-03-24","2014",2,"NDEP notice that the 2014 annual report was delinquent. No product amounts.","reference"),
("PGP-82_08","PGP-82","Annual Report","Transmittal letter and treatment maps","Carson and Bridgeport Ranger Districts","2015-01-08","2014",7,"Transmittal for the 2014 annual report, plus watershed treatment maps. The product table is in PGP-82_09.","reference"),
("PGP-82_09","PGP-82","Annual Sampling","2014 annual pesticide discharge permit summary","Humboldt-Toiyabe National Forest, including Carson and Bridgeport Ranger Districts","2014","2014",5,"Forest-wide 2014 summary with product tables for PGP-81, PGP-82, PGP-83 and PGP-75, and a statement that groundwater samples were negative for herbicide. Filename says Annual Sampling; the pages are the annual summary.","annual_use_and_monitoring_note"),
("PGP-82_10","PGP-82","Annual Report","2012 annual pesticide discharge permit summary","Humboldt-Toiyabe National Forest, including Carson and Bridgeport Ranger Districts","2013-01-29","2012",15,"Forest-wide 2012 summary with product tables and treatment maps. Cover letter dated January 2013.","annual_use"),
("PGP-82_11","PGP-82","Correspondence","Permit approval letter","Carson and Bridgeport Ranger Districts","2012-05-01","",1,"Approval of the notice of intent, effective 2012-05-02. No product amounts.","reference"),
("PGP-82_12","PGP-82","Notice of Intent","Notice of intent","Carson and Bridgeport Ranger Districts","2012-04-26","",1,"Notice of intent. Planned coverage, not reported use.","reference_planned"),
("PGP-82_13","PGP-82","Notice of Intent","Notice of intent","Carson and Bridgeport Ranger Districts","2012-04-24","",1,"Notice of intent. Planned coverage, not reported use.","reference_planned"),
("PGP-84_01","PGP-84","Discharge Monitoring Report","Evaluation form plus Douglas County Mosquito Abatement District Annual Report for 2020","Douglas County Mosquito Abatement District","2021-01-21","2020",22,"Filed under the PGP-84 filename, but the report is the mosquito abatement district annual report for 2020, with a chemical-use summary, aerial applications, and a chemical-use detail appendix.","annual_use"),
("PGP-84_02","PGP-84","Correspondence","Delinquent annual report notice","Douglas County Weed Control","2015-03-24","2014",2,"Notice that the 2014 annual report for Douglas County Weed Control, PGP-84, was delinquent. No product amounts.","reference"),
("PGP-84_03","PGP-84","Correspondence","Permit approval letter","Douglas County Weed Control","2012-05-30","",1,"Approval effective 2012-05-31. No product amounts.","reference"),
("PGP-84_04","PGP-84","Notice of Intent","Notice of intent","Douglas County Weed Control","2012-04-25","",1,"Notice of intent for Douglas County Weed Control. Planned coverage, not reported use.","reference_planned"),
("PGP-91_01","PGP-91","Annual Report","Annual Report for 2025","Northern Nevada Public Health, Vector-Borne Diseases Program","2025-12-31","2025",57,"Cover letter, annual totals by product and method, photos, and Appendix B treatment log, records 1-479, on pages 10-57. Cover and reporting pages print Permit Number PGP-19; appendix pages print PGP-91.","annual_use_and_treatment_log"),
("PGP-91_02","PGP-91","Annual Report","Annual Report for 2024","Northern Nevada Public Health, Vector-Borne Diseases Program","2024-12-31","2024; 2023",28,"Cover letter and 2024 annual totals. Pages 9-12 are the 2024 Appendix B treatment log, records 1-40. Page 13 is blank. Pages 14-28 are the 2023 treatment log, records 1-89, headed 2023 and dated April 19 to October 17, 2023. No 2023 annual totals are in this file. Appendix pages are rotated. Cover prints Permit Number PGP-19.","annual_use_and_treatment_log"),
("PGP-91_03","PGP-91","Annual Report","Annual Report for 2022","Washoe County Health District, Vector-Borne Diseases Program","2022-12-31","2022",29,"Cover letter, annual totals, photos, and Appendix B treatment log on pages 9-29, 159 rows numbered 1-158 with record 6 printed twice. Cover prints Permit Number PGP-19.","annual_use_and_treatment_log"),
("PGP-91_04","PGP-91","Discharge Monitoring Report","Evaluation form plus 2021 treatment log","Washoe County Health District, Vector-Borne Disease Program","2021-12-29","2021",45,"Evaluation form and the 2021 treatment log labeled PGP-91 on pages 2-45, records 1-261.","treatment_log"),
("PGP-91_05","PGP-91","Annual Report","Annual Report for 2021","Washoe County Health District, Vector-Borne Diseases Program","2021-12-31","2021",4,"Cover letter and narrative. The annual product-total table (Section C.2.3.3.4) is not in these 4 pages. The 2021 log is PGP-91_04.","reference"),
("PGP-91_06","PGP-91","Annual Report","Annual Report for 2019","Washoe County Health District, Vector-Borne Diseases Program","2019-12-31","2019",28,"Cover letter, annual totals, photos, and appendix treatment log on pages 9-28, records 1-70. Cover prints Permit Number PGP-19.","annual_use_and_treatment_log"),
("PGP-91_07","PGP-91","Discharge Monitoring Report","Evaluation form","Washoe County Health District","2018-12-20","",1,"Compliance evaluation cover sheet. No product amounts.","reference"),
("PGP-91_08","PGP-91","Annual Report","Annual report cover letter for 2014","Washoe County Health District, Vector-Borne Diseases Program","2015-01-13","2014",1,"Cover letter only. No product amounts in this file.","reference"),
("PGP-91_09","PGP-91","Annual Report","NDEP review letter","Washoe County Health District, Vector-Borne Diseases Program","2014-03-26","2014",1,"Filename says Annual Report. The page is an NDEP letter asking for photographic evidence in future annual reports. No product amounts.","reference"),
("PGP-91_10","PGP-91","Correspondence","NDEP review letter","Washoe County Health District, Vector-Borne Diseases Program","2014-03-26","2014",1,"NDEP letter about missing annual-report items. No product amounts.","reference"),
("PGP-91_11","PGP-91","Annual Report","Annual report cover letter","Washoe County Health District, Vector-Borne Diseases Program","2014-01-13","",1,"Cover letter only. No product amounts in this file.","reference"),
("PGP-93_01","PGP-93","Annual Report","Annual report cover letter for 2025","Douglas County Mosquito Abatement District","2026-02-19","2025",1,"Cover letter only. No product amounts in this file.","reference"),
("PGP-93_02","PGP-93","Annual Report","Annual report cover letter for 2023","Douglas County Mosquito Abatement District","2024-02-18","2023",1,"Cover letter only. No product amounts in this file.","reference"),
("PGP-93_03","PGP-93","Annual Report","Annual Report for 2022","Douglas County Mosquito Abatement District","2023-01-20","2022",10,"Cover letter, annual product totals, aerial adulticide amounts, and photo appendix.","annual_use"),
("PGP-93_04","PGP-93","Annual Report","Annual report cover letter for 2019","Douglas County Mosquito Abatement District","2020-01-21","2019",1,"Cover letter only. No product amounts in this file.","reference"),
("PGP-93_05","PGP-93","Discharge Monitoring Report","Evaluation form","Douglas County Mosquito Abatement District","2020-01-28","",1,"Compliance evaluation cover sheet. No product amounts.","reference"),
("PGP-93_06","PGP-93","Annual Report","Annual report cover letter for 2017","Douglas County Mosquito Abatement District","2018-01-22","2017",1,"Cover letter only. No product amounts in this file.","reference"),
("PGP-93_07","PGP-93","Annual Report","Annual report cover letter for 2016","Douglas County Mosquito Abatement District","2017-01-19","2016",1,"Cover letter only. No product amounts in this file.","reference"),
("PGP-93_08","PGP-93","Annual Report","Annual report cover letter for 2015","Douglas County Mosquito Abatement District","2016-01-18","2015",1,"Cover letter only. No product amounts in this file.","reference"),
("PGP-93_09","PGP-93","Inspection Report","NPDES report for season 2014","Douglas County Mosquito Abatement District","2015-01-22","2014",1,"Filename says Inspection Report. The page is the season 2014 materials list and acres treated.","annual_use"),
("PGP-93_10","PGP-93","Correspondence","NDEP review letter","Douglas County Mosquito Abatement District","2014-03-26","2014",1,"NDEP letter about missing annual-report items. No product amounts.","reference"),
("PGP-93_11","PGP-93","Correspondence","NDEP review letter","Douglas County Mosquito Abatement District","2014-03-26","2014",1,"NDEP letter about missing annual-report items. No product amounts. Separate scan from PGP-93_10.","reference"),
("PGP-93_12","PGP-93","Annual Sampling","NPDES report, second year of treating","Douglas County Mosquito Abatement District","2014-01-24","2013",1,"Filename says Annual Sampling. The page is a use report for the second treatment year, received January 24, 2014, so the season is 2013.","annual_use"),
("PGP-93_13","PGP-93","Compliance Report","NPDES report, first year of treating","Douglas County Mosquito Abatement District","2013-02-04","2012",1,"Use report for the first treatment year, received February 4, 2013, so the season is 2012.","annual_use"),
("PGP-93_14","PGP-93","Correspondence","Permit approval letter","Douglas County Mosquito Abatement","2012-11-15","",1,"Approval letter. The letter says approval effective 2012-09-17. No product amounts.","reference"),
("PGP-93_15","PGP-93","Notice of Intent","Notice of intent and intended product list","Douglas County Mosquito Abatement District","2012-07-10","",4,"Notice of intent and list of products intended to be used. Planned use, outside totals.","reference_planned"),
]

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def page_count(path):
    if path.lower().endswith(".pdf"):
        out = subprocess.check_output(["pdfinfo", path], text=True, errors="ignore")
        for line in out.splitlines():
            if line.startswith("Pages:"):
                return int(line.split()[1])
    return 1

def find(src, prefix):
    hits = [f for f in os.listdir(src) if f.startswith(prefix + "_")]
    if len(hits) != 1:
        raise SystemExit(prefix + ": " + repr(hits))
    return hits[0]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    rows = []
    for rec in CAT:
        prefix = rec[0]
        fn = find(args.src, prefix)
        path = os.path.join(args.src, fn)
        n = page_count(path)
        if n != rec[7]:
            raise SystemExit("page mismatch %s: file %s catalogue %s" % (prefix, n, rec[7]))
        rows.append({
            "file_id": prefix,
            "source_filename": fn,
            "sha256": sha256(path),
            "bytes": os.path.getsize(path),
            "permit_folder": rec[1],
            "filename_type": rec[2],
            "content_type": rec[3],
            "permittee": rec[4],
            "document_date": rec[5],
            "reporting_year": rec[6],
            "pages": n,
            "contents": rec[8],
            "disposition": rec[9],
        })
    out = os.path.join(args.out, "ndep-file-catalogue.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "catalogue rows", sum(r["pages"] for r in rows), "pages")

if __name__ == "__main__":
    main()
