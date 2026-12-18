#!/usr/bin/env python3
"""Napa County Flood Control & Water Conservation District (NCFCWCD):
CPRA #26-2007 (released 2026-12-18).

Inputs (raw folder, kept out of the repo):
  * 7 Annual Monitoring Reports (2020-2026) under Statewide General NPDES Permit CAG990005
    (Residual Aquatic Pesticide Discharges - Aquatic Weed Control), each with:
      - Table 1: Annual Herbicide Use Summary
      - Appendix A: Aquatic Weed Control NPDES Pesticide Application Log
        (text layer in 2020-2022 and 2024-2026; 1 crisp 17-row table image in 2023 p7)
      - Receiving Water Chemical Monitoring summary tables (Glyphosate & Imazapyr)
  * 3 scanned contractor agreements (Hanford A.R.C., Recon Environmental, Frye Restoration)
  * 1 scanned 2014 Aquatic Pesticide Application Plan (APAP)

Outputs (data/incoming/2026-12/napa-ncfcwcd/):
  napa-ncfcwcd-file-manifest.csv                 sha256, pages, text layer & category for all 11 PDFs
  napa-ncfcwcd-applications-2020-2026.csv        dated, named-waterbody application rows (Appendix A)
  napa-ncfcwcd-annual-summaries-2020-2026.csv    Table 1 annual totals + Appendix A sum reconciliation
  napa-ncfcwcd-receiving-water-monitoring.csv    Pre/During/Post treatment receiving water results
  normalize_summary.json

Privacy:
  * Staff names, contact emails/phones, and laboratory Attn/street addresses are not read into
    outputs. Every written cell is checked against email, phone, and street-address patterns.
  * Quantities are preserved in delivered units (mix_gallons, concentrate_oz) without conversion.
  * Nothing is geocoded and nothing is loaded.

Usage (from repo root):
    python data/incoming/2026-12/normalize_napa_ncfcwcd.py <raw folder>
"""
import os
import sys
import re
import csv
import json
import hashlib
import warnings
import collections

warnings.filterwarnings("ignore", category=FutureWarning)
import pymupdf as fitz

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "napa-ncfcwcd")

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE = re.compile(r"\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b")
STREET = re.compile(
    r"\b\d{1,6}\s+(?:[NSEW]\.?\s+)?(?:[A-Z][A-Za-z]*\s+){0,3}"
    r"(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd|Way|Court|Ct)\b\.?",
    re.I,
)
DATE_RE = re.compile(r"^(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?$")

# 2023 Appendix A (page 7) is a single embedded raster table image (17 rows).
# Verified visually against the printed totals:
#   Imazapyr (Polaris):          289.92 oz (2.27 gal) — matches Table 1 exactly.
#   Glyphosate (Roundup Custom): 7 rows sum to 293.12 oz (2.29 gal); the PDF's own Excel SUM
#   printed 241.92 oz (1.89 gal), which omits the final 51.2 oz row on 2023-09-27.
NAPA_2023_APP_A = [
    ("2023-06-01", "Napa River (Oxbow)", "Perennial Pepperweed", "Polaris", "14", "1", "17.92", "Backpacks", "6-9", "Partly Cloudy", "Flowing"),
    ("2023-06-05", "Napa River (Upstream of Imola Ave)", "Perennial Pepperweed", "Polaris", "10", "1", "12.8", "Backpacks", "6-9", "Partly Cloudy", "Flowing"),
    ("2023-06-06", "Napa River (JFK Park)", "Perennial Pepperweed", "Polaris", "9", "1", "11.52", "Backpacks", "1-3", "Overcast", "Flowing"),
    ("2023-06-07", "Napa River (JFK Park)", "Perennial Pepperweed", "Polaris", "26.5", "1", "33.92", "Backpacks", "3-6", "Overcast/Partly Cloudy", "Flowing"),
    ("2023-06-08", "Napa River (JFK Park / Stanley Ranch)", "Perennial Pepperweed", "Polaris", "18", "1", "23.04", "Backpacks", "6-9", "Overcast/Partly Cloudy", "Flowing"),
    ("2023-06-13", "Napa River (South Wetlands)", "Perennial Pepperweed", "Polaris", "28", "1", "35.84", "Backpacks", "1-3", "Overcast/Partly Cloudy", "Flowing"),
    ("2023-06-13", "Napa River (South Wetlands)", "Perennial Pepperweed", "Roundup Custom", "28", "1", "35.84", "Backpacks", "1-3", "Overcast/Partly Cloudy", "Flowing"),
    ("2023-06-14", "Napa River (South Wetlands)", "Perennial Pepperweed", "Polaris", "20", "1", "25.6", "Backpacks", "3-6", "Partly Cloudy", "Flowing"),
    ("2023-06-14", "Napa River (South Wetlands)", "Perennial Pepperweed", "Roundup Custom", "20", "1", "25.6", "Backpacks", "3-6", "Partly Cloudy", "Flowing"),
    ("2023-06-19", "Napa River (South Wetlands)", "Perennial Pepperweed", "Polaris", "16", "1", "20.48", "Backpacks", "6-9", "Sunny", "Flowing"),
    ("2023-06-19", "Napa River (South Wetlands)", "Perennial Pepperweed", "Roundup Custom", "16", "1", "20.48", "Backpacks", "6-9", "Sunny", "Flowing"),
    ("2023-06-20", "Napa River (South Wetlands)", "Perennial Pepperweed", "Polaris", "20", "1", "25.6", "Backpacks", "6-9", "Sunny", "Flowing"),
    ("2023-06-20", "Napa River (South Wetlands)", "Perennial Pepperweed", "Roundup Custom", "20", "1", "25.6", "Backpacks", "6-9", "Sunny", "Flowing"),
    ("2023-06-27", "Napa River (South Wetlands / Stanley Ranch / JFK Park)", "Perennial Pepperweed", "Polaris", "65", "1", "83.2", "Backpacks", "6-9", "Sunny", "Flowing"),
    ("2023-06-27", "Napa River (South Wetlands / Stanley Ranch / JFK Park)", "Perennial Pepperweed", "Roundup Custom", "65", "1", "83.2", "Backpacks", "6-9", "Sunny", "Flowing"),
    ("2023-09-25", "Bear Creek / Bale Slough", "Arundo Donax", "Roundup Custom", "8", "5", "51.2", "Backpacks", "1-3", "Overcast", "Dry"),
    ("2023-09-27", "Napa River Oxbow / Bale Slough", "Arundo Donax", "Roundup Custom", "8", "5", "51.2", "Backpacks", "1-3", "Overcast", "Flowing"),
]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def clean(s):
    if s is None:
        return ""
    return " ".join(str(s).replace("\u00a0", " ").split()).strip()


def iso_date(s, default_year=None):
    s = clean(s)
    m = DATE_RE.match(s)
    if not m:
        return ""
    mo, da = int(m.group(1)), int(m.group(2))
    if not (1 <= mo <= 12 and 1 <= da <= 31):
        return ""
    if m.group(3):
        yr = int(m.group(3))
        if yr < 100:
            yr += 2000
    elif default_year is not None:
        yr = int(default_year)
    else:
        return ""
    return f"{yr:04d}-{mo:02d}-{da:02d}"


def norm_product(prod):
    p = clean(prod)
    if p.lower() in ("roundup custo", "roundup custom", "round up custom"):
        return "Roundup Custom"
    return p


def product_to_ai(prod):
    p = prod.lower()
    if "roundup" in p or "round up" in p or "aquamaster" in p or "glyphosate" in p:
        return "Glyphosate"
    if "polaris" in p or "habitat" in p or "imazapyr" in p:
        return "Imazapyr"
    if "competitor" in p or "hasten" in p or "pro spreader" in p or "surfactant" in p or "agri-dex" in p:
        return "Surfactant / Adjuvant"
    return ""


def product_role(prod):
    ai = product_to_ai(prod)
    if ai == "Surfactant / Adjuvant":
        return "adjuvant"
    if ai in ("Glyphosate", "Imazapyr"):
        return "herbicide"
    return "other"


def write_csv(filename, rows, cols=None):
    if not rows:
        return
    cols = cols or list(rows[0].keys())
    for r in rows:
        for k, v in r.items():
            sv = str(v or "")
            assert not EMAIL.search(sv), f"Email leak in {filename}.{k}: {sv}"
            assert not PHONE.search(sv), f"Phone leak in {filename}.{k}: {sv}"
            assert not STREET.search(sv), f"Street leak in {filename}.{k}: {sv}"
    outp = os.path.join(OUT, filename)
    with open(outp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def make_row(yr, d, site, target, prod, mix_gal="", pct="", conc_oz="", equip="", wb="", app="", wind="", weather="", chan="", fn="", method="text_layer"):
    prod = norm_product(prod)
    return {
        "report_year": int(yr),
        "application_date": d,
        "site": clean(site),
        "target_species": clean(target),
        "product": prod,
        "active_ingredient": product_to_ai(prod),
        "product_role": product_role(prod),
        "mix_gallons": clean(mix_gal),
        "mix_percent": clean(pct),
        "concentrate_oz": clean(conc_oz),
        "equipment": clean(equip),
        "water_body_description": clean(wb),
        "appearance": clean(app),
        "wind": clean(wind),
        "weather": clean(weather),
        "channel_condition": clean(chan),
        "source_file": fn,
        "extraction_method": method,
    }


def extract_2020_2021(doc, yr, fn):
    """2020 and 2021 have 36-col tables (12 logical columns x 3 sub-columns each)."""
    out = []
    for pno in (5, 6):
        tabs = doc[pno].find_tables().tables
        if not tabs:
            continue
        raw = tabs[0].extract()
        for r in raw[1:]:
            # Collapse every 3 sub-columns into 1 logical column
            cols = [clean(" ".join(clean(r[i + j]) for j in range(3) if i + j < len(r))) for i in range(0, 36, 3)]
            d = iso_date(cols[0], yr)
            if not d:
                continue
            if yr == "2020":
                # Date, Site, Target, Product, MixGal, %, ConcOz, Equip, WaterBody, Appearance, Wind, Weather
                out.append(make_row(yr, d, cols[1], cols[2], cols[3], cols[4], cols[5], cols[6], cols[7], cols[8], cols[9], cols[10], cols[11], "", fn))
            else:
                # 2021: Date, Site, Target, Product, MixGal, %, ConcOz, Equip, Wind, Weather, WaterBody, Appearance
                out.append(make_row(yr, d, cols[1], cols[2], cols[3], cols[4], cols[5], cols[6], cols[7], cols[10], cols[11], cols[8], cols[9], "", fn))
    return out


def extract_2022(doc, fn):
    """2022 has clean 11-column tables on pages 6-7; p7 rows 1-2 omit year in date (5/9, 5/10)."""
    out = []
    for pno in (5, 6):
        tabs = doc[pno].find_tables().tables
        if not tabs:
            continue
        raw = tabs[0].extract()
        for r in raw[1:]:
            cols = [clean(c) for c in r]
            if len(cols) < 11:
                continue
            d = iso_date(cols[0], 2022)
            if not d:
                continue
            out.append(make_row(2022, d, cols[1], cols[2], cols[3], cols[4], cols[5], cols[6], cols[7], "", "", cols[8], cols[9], cols[10], fn))
    return out


def extract_2024(doc, fn):
    """2024 has a clean 10-column table on page 6 (no mix_gal or % columns)."""
    out = []
    tabs = doc[5].find_tables().tables
    if not tabs:
        return out
    raw = tabs[0].extract()
    for r in raw[1:]:
        cols = [clean(c) for c in r]
        if len(cols) < 10:
            continue
        d = iso_date(cols[0], 2024)
        if not d:
            continue
        # Date, Site, Target, Product, ConcOz, Equip, Notes, Wind, Weather, Channel
        out.append(make_row(2024, d, cols[1], cols[2], cols[3], "", "", cols[4], cols[5], "", "", cols[7], cols[8], cols[9], fn))
    return out


def extract_2025(doc, fn):
    """2025 Appendix A spans pages 7-8; parse via word x-coordinates calibrated from page 7 header."""
    out = []
    # Fixed x-coordinate bands verified from 2025 p7-p8 layout
    col_xs = [
        ("date", 0, 78),
        ("site", 78, 225),
        ("target", 225, 345),
        ("product", 345, 422),
        ("conc_oz", 422, 478),
        ("equip", 478, 565),
        ("wind", 565, 625),
        ("weather", 625, 900),
    ]
    for pno in (6, 7):
        words = doc[pno].get_text("words")
        words.sort(key=lambda w: (w[1], w[0]))
        lines = []
        for w in words:
            if not lines or abs(w[1] - lines[-1][0][1]) > 4.5:
                lines.append([w])
            else:
                lines[-1].append(w)
        # Calibrate dynamically if header line is present on p7
        if pno == 6:
            for ln in lines:
                ltxt = " ".join(w[4] for w in ln).lower()
                if "date" in ltxt and "site" in ltxt and "product" in ltxt:
                    hp = {}
                    for w in ln:
                        t = w[4].lower()
                        if t == "date": hp["date"] = w[0]
                        elif t == "site": hp["site"] = w[0]
                        elif t.startswith("target"): hp["target"] = w[0]
                        elif t == "product": hp["product"] = w[0]
                        elif t.startswith("conc"): hp["conc_oz"] = w[0]
                        elif t.startswith("equip"): hp["equip"] = w[0]
                        elif t.startswith("wind"): hp["wind"] = w[0]
                        elif t.startswith("weath"): hp["weather"] = w[0]
                    if len(hp) >= 5:
                        ordered = sorted(hp.items(), key=lambda kv: kv[1])
                        col_xs = []
                        for i, (name, x0) in enumerate(ordered):
                            lo = 0 if i == 0 else x0 - 4
                            hi = ordered[i+1][1] - 4 if i + 1 < len(ordered) else 9999
                            col_xs.append((name, lo, hi))
                    break
        for ln in lines:
            ln.sort(key=lambda w: w[0])
            buckets = collections.defaultdict(list)
            for w in ln:
                xc = (w[0] + w[2]) / 2.0
                for cname, lo, hi in col_xs:
                    if lo <= xc < hi:
                        buckets[cname].append(w[4])
                        break
            d = iso_date(" ".join(buckets["date"]), 2025)
            if not d:
                continue
            prod = clean(" ".join(buckets["product"]))
            conc = clean(" ".join(buckets["conc_oz"]))
            equip = clean(" ".join(buckets["equip"]))
            # Handle trailing numeric bleeding into product or equip
            m_pc = re.match(r"^(.+?)\s+([\d.]+)$", prod)
            if m_pc and not conc:
                prod, conc = m_pc.group(1), m_pc.group(2)
            m_ce = re.match(r"^([\d.]+)\s+([A-Za-z].*)$", conc)
            if m_ce and not equip:
                conc, equip = m_ce.group(1), m_ce.group(2)
            out.append(make_row(2025, d, " ".join(buckets["site"]), " ".join(buckets["target"]), prod, "", "", conc, equip, "", "", " ".join(buckets["wind"]), " ".join(buckets["weather"]), "", fn))
    return out


def extract_2026(doc, fn):
    """2026 has a 6-col PyMuPDF table on page 8 where col4='mix_gal pct' and col5='conc_oz equip'."""
    out = []
    tabs = doc[7].find_tables().tables
    if not tabs:
        return out
    raw = tabs[0].extract()
    for r in raw[2:]:
        cols = [clean(c) for c in r]
        if len(cols) < 6:
            continue
        d = iso_date(cols[0], 2026)
        if not d:
            continue
        mix_gal, pct = "", ""
        if cols[4]:
            parts = cols[4].split()
            if len(parts) == 2:
                mix_gal, pct = parts[0], parts[1]
            elif len(parts) == 1:
                mix_gal = parts[0]
        conc_oz, equip = "", ""
        if cols[5]:
            m_ce = re.match(r"^([\d.]+)\s+(.*)$", cols[5])
            if m_ce:
                conc_oz, equip = m_ce.group(1), m_ce.group(2)
            else:
                equip = cols[5]
        out.append(make_row(2026, d, cols[1], cols[2], cols[3], mix_gal, pct, conc_oz, equip, "", "", "", "", "", fn))
    return out


def main(raw):
    os.makedirs(OUT, exist_ok=True)
    manifest = []
    all_apps = []
    annual_summaries = []
    water_mon = []

    for fn in sorted(os.listdir(raw)):
        if not fn.lower().endswith(".pdf"):
            continue
        fp = os.path.join(raw, fn)
        doc = fitz.open(fp)
        n_pages = len(doc)
        txt_pages = sum(1 for i in range(n_pages) if len(doc[i].get_text("text").strip()) > 20)
        if "Annual" in fn:
            cat = "annual_monitoring_report_npdes_cag990005"
            yr = fn[:4]
        elif fn.startswith("A-"):
            cat = "contractor_agreement_scanned"
            yr = ""
        elif fn.startswith("APAP"):
            cat = "aquatic_pesticide_application_plan_2014_scanned"
            yr = "2014"
        else:
            cat = "other"
            yr = ""

        manifest.append({
            "filename": fn,
            "sha256": sha256_file(fp),
            "size_bytes": os.path.getsize(fp),
            "pages": n_pages,
            "text_layer_pages": txt_pages,
            "report_year": yr,
            "category": cat,
            "privacy_status": "public_agency_record_scrubbed_of_staff_contacts",
        })

        if cat == "annual_monitoring_report_npdes_cag990005":
            # Table 1 (page 4)
            p4_tabs = doc[3].find_tables().tables
            if p4_tabs:
                for r in p4_tabs[0].extract():
                    cells = [clean(c) for c in r]
                    if len(cells) >= 4 and cells[0] and cells[0].lower() not in ("aquatic herbicide", ""):
                        annual_summaries.append({
                            "report_year": int(yr),
                            "product_reported": cells[0],
                            "active_ingredient": cells[1],
                            "total_quantity_reported": cells[2],
                            "total_area_reported": cells[3],
                            "source_file": fn,
                        })
            # Receiving water summary tables (page 5)
            p5_tabs = doc[4].find_tables().tables
            mon_tables = [t.extract() for t in p5_tabs if t.extract() and len(t.extract()[0]) == 2 and "sample" in clean(t.extract()[0][0]).lower()]
            for ti, mt in enumerate(mon_tables):
                units = clean(mt[0][1])
                analyte = "Glyphosate" if ti == 0 else "Imazapyr"
                for r in mt[1:]:
                    phase = clean(r[0])
                    val = clean(r[1])
                    if phase:
                        water_mon.append({
                            "report_year": int(yr),
                            "analyte": analyte,
                            "sample_phase": phase,
                            "result": val,
                            "units": units,
                            "is_detect": "false" if val.upper().startswith("ND") else "true",
                            "source_file": fn,
                        })

            if yr in ("2020", "2021"):
                all_apps.extend(extract_2020_2021(doc, yr, fn))
            elif yr == "2022":
                all_apps.extend(extract_2022(doc, fn))
            elif yr == "2023":
                for row in NAPA_2023_APP_A:
                    all_apps.append(make_row(2023, row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7], "", "", row[8], row[9], row[10], fn, "transcribed_from_table_image"))
            elif yr == "2024":
                all_apps.extend(extract_2024(doc, fn))
            elif yr == "2025":
                all_apps.extend(extract_2025(doc, fn))
            elif yr == "2026":
                all_apps.extend(extract_2026(doc, fn))

        doc.close()

    all_apps.sort(key=lambda r: (r["report_year"], r["application_date"], r["site"], r["product"], r["concentrate_oz"]))

    by_yr_ai = collections.defaultdict(lambda: {"rows": 0, "oz": 0.0})
    for r in all_apps:
        k = (r["report_year"], r["active_ingredient"] or r["product"])
        by_yr_ai[k]["rows"] += 1
        try:
            by_yr_ai[k]["oz"] += float(r["concentrate_oz"])
        except Exception:
            pass

    for s in annual_summaries:
        k = (s["report_year"], s["active_ingredient"])
        rec = by_yr_ai.get(k, {"rows": 0, "oz": 0.0})
        s["appendix_a_rows"] = rec["rows"]
        s["appendix_a_sum_oz"] = round(rec["oz"], 2)
        s["appendix_a_sum_gal_calc"] = round(rec["oz"] / 128.0, 2)

    write_csv("napa-ncfcwcd-file-manifest.csv", manifest)
    write_csv("napa-ncfcwcd-applications-2020-2026.csv", all_apps)
    write_csv("napa-ncfcwcd-annual-summaries-2020-2026.csv", annual_summaries)
    write_csv("napa-ncfcwcd-receiving-water-monitoring.csv", water_mon)

    summary = {
        "agency": "Napa County Flood Control and Water Conservation District (NCFCWCD)",
        "request_id": "CPRA #26-2007",
        "permit": "Statewide General NPDES Permit CAG990005 (Water Quality Order 2013-0002-DWQ)",
        "classification": "loadable_applications",
        "loaded": False,
        "files_total": len(manifest),
        "annual_reports": 7,
        "years_covered": "2020-2026",
        "application_rows_total": len(all_apps),
        "application_rows_by_year": dict(sorted(collections.Counter(r["report_year"] for r in all_apps).items())),
        "herbicide_rows_total": sum(1 for r in all_apps if r["product_role"] == "herbicide"),
        "adjuvant_rows_total": sum(1 for r in all_apps if r["product_role"] == "adjuvant"),
        "receiving_water_rows": len(water_mon),
        "pur_overlap_note": "2026 rows (81 rows) are 100% net-new (not in CDPR PUR 2020-2025). 2020-2025 rows provide named-waterbody precision lacking in non-ag PUR county summaries; check for county-total overlap before loading 2020-2025 alongside PUR.",
        "location_precision": "named_waterbody_and_reach",
        "confidence": "high",
        "privacy_withheld": ["staff names", "contact emails and phone numbers", "laboratory Attn lines and street addresses"],
    }
    with open(os.path.join(OUT, "normalize_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
        f.write("\n")

    print(json.dumps(summary, indent=2))
    print("\n=== RECONCILIATION (Table 1 vs Appendix A) ===")
    for s in annual_summaries:
        print(f"  {s['report_year']} {s['active_ingredient']:12s}: Table1={s['total_quantity_reported']:15s} | AppA={s['appendix_a_rows']:2d} rows, {s['appendix_a_sum_oz']:7.2f} oz ({s['appendix_a_sum_gal_calc']:.2f} gal)")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(f"usage: python {os.path.basename(sys.argv[0])} <raw folder>")
    main(sys.argv[1])
