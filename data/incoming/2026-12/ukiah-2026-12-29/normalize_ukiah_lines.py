#!/usr/bin/env python3
"""Check the City of Ukiah PRA #26-261 product lines against earlier records.

Monthly report lines in ukiah-wwtp-mspur-2025-2026.csv must each match a CDPR
PUR line (pur-line-matches.csv) or a row from the earlier cpra-ukiah load
(earlier-load-matches.csv). Contractor invoice lines in
hunters-invoice-product-lines.csv are compared with the contractor's countywide
monthly CDPR PUR line for the same product. Pounds are the sum of all active
ingredients, from dpr-ai-rates.csv. Products with no CDPR rate keep a blank
ingredient and amount.

No line here is a new application row. The script stops if one would be.

Usage: python3 normalize_ukiah_lines.py
"""
import csv, json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def pounds(rates, reg, unit, qty):
    rt = rates.get((reg, unit))
    if not rt or not rt["active_ingredient"]:
        return "", ""
    return rt["active_ingredient"], round(float(qty) * float(rt["lbs_ai_per_unit"]), 6)


def main():
    rates = {(r["reg_no"], r["unit"]): r for r in read("dpr-ai-rates.csv")}
    pur = {(r["document"], r["line"]): r for r in read("pur-line-matches.csv")}
    earlier = {(r["document"], r["line"]): r for r in read("earlier-load-matches.csv")}
    if len({r["pur_app_id"] for r in pur.values()}) != len(pur):
        raise SystemExit("a CDPR line is matched twice")
    st, seen = Counter(), set()
    for x in read("ukiah-wwtp-mspur-2025-2026.csv"):
        key = (x["document"], x["line"])
        if key in seen:
            raise SystemExit(f"repeated line {key}")
        seen.add(key)
        st["mspur_lines"] += 1
        if (x["reg_no"], x["unit"]) not in rates:
            raise SystemExit(f"no rate for {key}")
        if key in pur:
            st["in_pur:" + pur[key]["match_basis"]] += 1
        elif key in earlier:
            st["in_cpra_ukiah"] += 1
        else:
            raise SystemExit(f"unmatched monthly line {key}")
    if set(pur) - seen or set(earlier) - seen:
        raise SystemExit("match list names a missing line")

    out = []
    for x in read("hunters-invoice-product-lines.csv"):
        key = (x["document"], x["line"])
        if key in seen:
            raise SystemExit(f"repeated line {key}")
        seen.add(key)
        st["contractor_lines"] += 1
        st["contractor:" + x["match_basis"]] += 1
        if x["pur_app_id"]:
            if float(x["quantity"]) > float(x["pur_month_quantity"]):
                raise SystemExit(f"line exceeds its PUR month {key}")
        elif x["match_basis"] != "no_pur_line_unregistered_product":
            raise SystemExit(f"unexplained contractor line {key}")
        ai, amt = pounds(rates, x["reg_no"], x["unit"], x["quantity"])
        out.append(dict(document=x["document"], line=x["line"], service_date=x["service_date"],
                        product=x["product"], reg_no=x["reg_no"], product_qty=x["quantity"],
                        product_unit=x["unit"], active_ingredient=ai, lbs_ai=amt,
                        pur_app_id=x["pur_app_id"], match_basis=x["match_basis"]))
    with (HERE / "hunters-invoice-line-pounds.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    summary = {"new_application_rows": 0,
               "contractor_lbs_ai_within_pur": round(sum(r["lbs_ai"] or 0 for r in out), 6),
               "counts": dict(st)}
    (HERE / "normalize_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
