#!/usr/bin/env python3
"""Write card_data.json and outliers_for_county.md from the normalized Sonoma rows.

Run normalize_sonoma_ag.py first. Neither file holds names, permit numbers or site ids.
"""
import csv, datetime, json, math
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE.parents[3] / "data" / "raw" / "county-pur" / "sonoma"
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]

UNIT_NOTE = {
    9007: "Reported in gallons. If the quantity were fluid ounces, the rate would be 0.31 gal/acre, near the 2025 median of 0.19. The unit was not changed.",
    9037: "Reported in gallons. If the quantity were fluid ounces, the rate would be 0.31 gal/acre, near the 2025 median of 0.19. The unit was not changed.",
    11242: "Reported in gallons. If the quantity were fluid ounces, the rate would be 0.22 gal/acre, near the 2025 median of 0.19. The unit was not changed.",
    56389: "Reported in gallons. If the quantity were fluid ounces, the rate would be 0.375 gal/acre, the same as the 2025 median of 0.374. The unit was not changed.",
    48347: "Same report, date, section and 5.18 acres as sheet row 56389. Reported in gallons. If the quantity were fluid ounces, the rate would be 0.25 gal/acre, the same as the 2025 median of 0.25. The unit was not changed.",
}


def iso(d):
    return f"{d[6:]}-{d[:2]}-{d[3:5]}"


def top(rows, key, total, n=10):
    agg = defaultdict(lambda: [0.0, 0])
    for r in rows:
        if r["amount"] == "":
            continue
        a = agg[r[key] or "(blank)"]
        a[0] += float(r["amount"])
        a[1] += 1
    items = sorted(agg.items(), key=lambda kv: -kv[1][0])[:n]
    out = [{"name": k, "lbs_ai": round(v[0], 2), "share_pct": round(100 * v[0] / total, 1) if total else 0, "rows": v[1]} for k, v in items]
    return out


def main():
    rows = list(csv.DictReader(open(RAW / "sonoma-2026-rows.csv", encoding="utf-8")))
    held = list(csv.DictReader(open(RAW / "sonoma-2026-held-rows.csv", encoding="utf-8")))
    assert all(r["decision"] in ("load_accepted", "load_unsettled_repeat_commodity")
               and r["source_status"] in ("ACC/DPR", "ACC/CTY") for r in rows)
    summary = json.load(open(HERE / "normalize_summary.json"))
    monthly = json.load(open(HERE / "sonoma-2026-monthly-summary.json"))
    outliers = json.load(open(RAW / "scratch_card_inputs.json"))["outliers"]
    dates = sorted(iso(r["date"]) for r in rows)
    lbs = round(math.fsum(float(r["amount"]) for r in rows if r["amount"] != ""), 2)
    reasons = Counter()
    for r in rows:
        if r["amount"] == "":
            if r["amount_flag"].startswith("withheld"):
                reasons["withheld_implausible_quantity"] += 1
            elif r["rate_basis"] == "adjuvant_no_active_ingredient":
                reasons["adjuvant_no_active_ingredient"] += 1
            elif r["rate_basis"] == "no_rate":
                reasons["no_conversion_available"] += 1
            elif r["rate_basis"] == "inconsistent_observed_rate":
                reasons["inconsistent_observed_rate"] += 1
            else:
                reasons["other"] += 1
    by_month = []
    for m in sorted({iso(r["date"])[:7] for r in rows}):
        rr = [r for r in rows if iso(r["date"])[:7] == m]
        by_month.append({"month": m, "label": MONTHS[int(m[5:]) - 1], "rows": len(rr),
                         "lbs_ai": round(sum(float(r["amount"]) for r in rr if r["amount"] != ""), 2),
                         "rows_without_amount": sum(1 for r in rr if r["amount"] == "")})
    def longdate(d):
        x = datetime.date.fromisoformat(d)
        return f"{MONTHS[x.month - 1]} {x.day}"

    start, end = dates[0], dates[-1]
    period = (f"Accepted permit use reports cover {longdate(start)} to {longdate(end)}, {end[:4]}. "
              "Reported volume drops sharply after July, so the later months are probably incomplete.")

    def withheld_lbs(rr):
        return round(math.fsum(float(r["lbs_reported"]) for r in rr
                          if r["amount_flag"].startswith("withheld") and r["lbs_reported"] != ""), 2)

    def held_block(decision, reason):
        rr = [r for r in held if r["decision"] == decision]
        ds = sorted(iso(r["date"]) for r in rr)
        return {
            "rows": len(rr),
            "lbs_ai": round(math.fsum(float(r["amount"]) for r in rr if r["amount"] != ""), 2),
            "rows_without_amount": sum(1 for r in rr if r["amount"] == ""),
            "date_start": ds[0] if ds else None,
            "date_end": ds[-1] if ds else None,
            "hold_reason": reason,
            "added_to_application_total": False,
            "amounts_withheld_rows_kept": sum(1 for r in rr if r["amount_flag"].startswith("withheld")),
            "pounds_withheld": withheld_lbs(rr),
        }

    accepted_wh = sum(1 for r in rows if r["amount_flag"].startswith("withheld"))
    dec = summary["pur_2026"]["decisions"]
    by_dec = summary["pur_2026"]["loaded_by_decision"]
    uns = by_dec["load_unsettled_repeat_commodity"]
    card = {
        "title": "Sonoma County 2026 pesticide use (all pesticides)",
        "county": "Sonoma",
        "year": 2026,
        "source": "Sonoma County Agricultural Commissioner pesticide use reports, received December 30, 2026",
        "generated": "2026-12-30",
        "status": "Not yet shown on the map",
        "unit": "pounds of active ingredient",
        "coverage": {
            "application_dates": {"start": dates[0], "end": dates[-1]},
            "months": [b["month"] for b in by_month],
            "note": period
        },
        "totals": {
            "rows": len(rows),
            "lbs_ai": lbs,
            "date_start": dates[0],
            "date_end": dates[-1],
            "rows_with_amount": sum(1 for r in rows if r["amount"] != ""),
            "rows_without_amount": sum(1 for r in rows if r["amount"] == ""),
            "rows_without_amount_by_reason": dict(sorted(reasons.items())),
        },
        "totals_by_status": {
            k: {"rows": v["rows"], "lbs_ai": v["lbs_ai"], "rows_without_amount": v["rows_without_amount"]}
            for k, v in by_dec.items()
            if k in ("load_accepted", "load_unsettled_repeat_commodity")
        },
        "by_month": by_month,
        "top_products": top(rows, "product", lbs),
        "top_ingredients": top(rows, "active_ingredient", lbs),
        "left_out": {
            "draft": dec["draft"],
            "incomplete_or_error": dec["incomplete_or_error"],
            "duplicate_resubmission": dec["duplicate_resubmission"],
            "duplicate_same_document_reentered": dec["duplicate_same_document_reentered"],
            "superseded_by_accepted_report": dec["superseded_by_accepted_report"],
            "amounts_withheld_rows_kept": summary["pur_2026"]["loaded_total"]["amount_withheld"],
            "pounds_withheld": summary["pur_2026"]["loaded_total"]["lbs_withheld"],
            "note": "Left-out lines are not in the totals. Withheld amounts stay on their rows as reported, but the pounds are left out of the totals."
        },
        "unsettled_repeat_commodity": {
            "rows": uns["rows"],
            "lbs_ai": uns["lbs_ai"],
            "included_in_totals": True,
            "totals_if_excluded": {"rows": len(rows) - uns["rows"], "lbs_ai": round(lbs - uns["lbs_ai"], 2)},
            "note": "These are accepted reports that match another accepted report except for the crop or site, and are counted as reported."
        },
        "not_yet_accepted": held_block("load_not_yet_accepted", "sonoma_2026_not_yet_accepted"),
        "rejected_no_accepted_report": held_block("load_rejected_no_accepted_report", "sonoma_2026_rejected_no_accepted_report"),
        "withheld_outliers": {
            "rows": sum(1 for r in rows + held if r["amount_flag"].startswith("withheld")),
            "in_headline": accepted_wh,
            "outside_headline": sum(1 for r in held if r["amount_flag"].startswith("withheld")),
            "pounds_withheld_in_headline": withheld_lbs(rows),
        },
        "monthly_summaries": {
            "note": "Monthly summary reports. Countywide only, never placed as points, and never added to the application totals above.",
            "added_to_application_total": False,
            "months_covered": monthly["accepted"]["months_covered"],
            "accepted": {k: monthly["accepted"][k] for k in ("rows", "lbs_ai", "rows_without_amount", "applications_reported", "months_covered", "by_month", "top_products")},
            "not_yet_accepted_not_in_summary": {k: monthly["not_yet_accepted"][k] for k in ("rows", "lbs_ai", "rows_without_amount", "applications_reported", "months_covered")},
            "left_out": {k: v for k, v in monthly["left_out"].items() if k not in ("summary_accepted", "summary_not_yet_accepted")},
        },
        "unresolved_ingredients": summary.get("unresolved_ingredients", {}),
        "method": {
            "rows": "Each row is one product line on an accepted permit use report.",
            "ingredients": "Each row names the heaviest active ingredient for its registration.",
            "pounds": "Pounds are the sum of every active ingredient in each product, using standard product rates first and, where those have no rate, the median rate state records show for the same product and unit in Sonoma County.",
            "placement": "Every row is placed at the centroid of its reported section. These are section centroids, not field locations.",
            "rounding": "Pounds are rounded to two decimals.",
        },
        "caveats": [
            "These 2026 reports are not on the map yet.",
            period,
            f"Only accepted reports are counted. {sum(1 for r in held if r['decision'] == 'load_not_yet_accepted'):,} reports not yet accepted and {sum(1 for r in held if r['decision'] == 'load_rejected_no_accepted_report'):,} rejected reports with no accepted replacement are held separately, outside the totals and the map.",
            f"{accepted_wh} accepted reports have amounts kept on their rows but left out of the pounds because the rate per acre is far above the county's 2025 reports for the same product. {sum(1 for r in held if r['amount_flag'].startswith('withheld'))} more such amounts are on reports held outside the total.",
            "The monthly summary section contains accepted monthly summaries only. They are shown separately and are not part of the application total. Monthly summaries that are not yet accepted are in no total.",
            "These rows are replaced when the state publishes 2026 pesticide use.",
        ],
    }
    json.dump(card, open(HERE / "card_data.json", "w"), indent=2)

    flag = {r["source_row"]: r["amount_flag"] for r in rows + held}
    lines = ["# Sonoma County 2026 amounts to check", "",
             "These lines are listed as reported in `PURs 2026.xlsx`, sheet `PermitUseReport`. Nothing was changed or dropped.",
             "The screen compares the product per acre with the median for the same registration and unit in the county's accepted 2025 permit reports, and lists lines at 20 times that median or more.",
             "",
             "Sheet row is the row number in the workbook, counting the header as row 1. Section is township, range and section as reported.",
             "",
             f"Of the {len([o for o in outliers if flag.get(str(o['sheet_row'])) == 'withheld_implausible_rate_per_acre'])} amounts withheld, "
             f"{accepted_wh} are on accepted reports included in the headline and "
             f"{sum(1 for r in held if r['amount_flag'].startswith('withheld'))} are on reports held outside the headline.",
             ""]
    held = [o for o in outliers if flag.get(str(o["sheet_row"])) == "withheld_implausible_rate_per_acre"]
    review = [o for o in outliers if flag.get(str(o["sheet_row"])) == "review_treated_area"]
    lines += ["## Amounts kept out of the totals", "",
              f"{len(held)} lines. Each row stays in the data as reported. Its pounds are left out of the totals until the county confirms the amount and unit.", "",
              "| Sheet row | Date | Section | Product | Amount | Unit | Acres | Per acre | 2025 median per acre | Times median | Status | Unit check |",
              "| ---: | --- | --- | --- | ---: | --- | ---: | ---: | ---: | ---: | --- | --- |"]
    for o in held:
        lines.append(f"| {o['sheet_row']} | {o['date']} | {o['section']} | {o['product']} | {o['amount']} | {o['unit']} | {o['treated']} | {o['rate_per_acre']} | {o['median_2025']} | {o['times_median']} | {o['status']} | {UNIT_NOTE.get(o['sheet_row'], 'No other unit brings the rate near the 2025 median.')} |")
    lines += ["", "## Treated area to check, amounts kept in the totals", "",
              f"{len(review)} lines report 0.1 acre or less. The rate per acre is high because the treated area is small, and the reported amount itself is small. "
              f"{sum(1 for r in rows if r['amount_flag'] == 'review_treated_area')} are on accepted reports and their pounds stay in the totals; "
              f"{sum(1 for o in review if o['decision'] not in ('load_accepted', 'load_unsettled_repeat_commodity'))} are on reports held outside the totals.", "",
              "| Sheet row | Date | Section | Product | Amount | Unit | Acres |",
              "| ---: | --- | --- | --- | ---: | --- | ---: |"]
    for o in review:
        lines.append(f"| {o['sheet_row']} | {o['date']} | {o['section']} | {o['product']} | {o['amount']} | {o['unit']} | {o['treated']} |")
    lines += ["", "## Checked and not an outlier", "",
              "| Sheet row | Date | Section | Product | Amount | Unit | Acres | Note |",
              "| ---: | --- | --- | --- | ---: | --- | ---: | --- |",
              "| 52489 | 2026-04-29 | 49M07N06W33 | SPECIAL ELECTRIC REFINED SUPER-ADHESIVE DUSTING SULFUR | 10191 | Pounds | 430 | About 23.7 lb per acre. Other 2026 sulfur dust lines on 285 to 430 acres are about 15 lb per acre, and the county's 2025 reports for this product reach higher rates. Kept in the totals. |",
              ""]
    (HERE / "outliers_for_county.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"rows": card["totals"]["rows"], "lbs": lbs, "held": len(held), "review": len(review),
                      "months": card["coverage"]["months"], "top": card["top_products"][:3]}))


if __name__ == "__main__":
    main()
