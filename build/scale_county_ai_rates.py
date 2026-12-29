#!/usr/bin/env python3
"""Scale committed county CDPR rates from main-AI pounds to the all-AI sum.

Reads CDPR PRODUCT / PROD_CHEM / CHEMICAL tables (PUR 2024 lookup_tables) and
rewrites lbs_ai_per_unit:

    new_rate = old_rate * sum(AI percents) / percent of the named ingredient

Single-ingredient products stay unchanged. Carbon dioxide rates are left
unchanged. Registrations absent from the product table keep the old rate and
are listed on stdout.

Usage:
  python build/scale_county_ai_rates.py <lookup_tables_dir>
"""
import csv, os, sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGETS = [
    os.path.join(ROOT, "data", "incoming", "2026-12", "ca1-county-ag-2026", "dpr-ai-rates.csv"),
    os.path.join(ROOT, "data", "incoming", "2026-12", "ca2-agency-mspur-2026", "dpr-ai-rates.csv"),
]
CO2_REGS = {"7173-313-AA", "91274-1-AA", "38719-5-ZB"}


def load_products(folder):
    chem = {r["chem_code"]: r["chemname"].strip()
            for r in csv.DictReader(open(os.path.join(folder, "CHEMICAL.txt"), encoding="latin-1"))}
    by_reg = defaultdict(list)
    for r in csv.DictReader(open(os.path.join(folder, "PRODUCT.txt"), encoding="latin-1")):
        by_reg[r["show_regno"].strip()].append(r["prodno"])
    pc = defaultdict(list)
    for r in csv.DictReader(open(os.path.join(folder, "PROD_CHEM.txt"), encoding="latin-1")):
        try:
            code = int(r["chem_code"])
            pct = float(r["prodchem_pct"] or 0)
        except ValueError:
            continue
        if code > 0 and pct > 0:
            pc[r["prodno"]].append((code, pct, chem.get(str(code), "")))
    return by_reg, pc


def ingredients(reg, by_reg, pc):
    keys = [reg]
    if reg.count("-") == 1:
        keys.append(reg)  # caller may pass a suffixed alias separately
    best = []
    for key in keys:
        for prodno in by_reg.get(key, []):
            ais = pc.get(prodno) or []
            if len(ais) > len(best):
                best = ais
    # unique by chem code
    seen, out = set(), []
    for code, pct, name in best:
        if code in seen:
            continue
        seen.add(code)
        out.append((code, pct, name))
    return out


def scale_file(path, by_reg, pc):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    fields = list(rows[0].keys())
    missing, scaled, unchanged = [], 0, 0
    for r in rows:
        ai = (r.get("active_ingredient") or "").strip()
        reg = (r.get("reg_no") or "").strip()
        if not ai or reg in CO2_REGS or "CARBON DIOXIDE" in ai.upper():
            unchanged += 1
            continue
        lookup = reg
        basis = r.get("basis") or ""
        if lookup not in by_reg and ":" in basis:
            lookup = basis.split(":", 1)[1]
        ais = ingredients(lookup, by_reg, pc)
        if not ais:
            missing.append(reg)
            unchanged += 1
            continue
        names = {name.strip().upper(): pct for _, pct, name in ais}
        pct = names.get(ai.upper())
        if pct is None:
            # trailing spaces already stripped; try startswith
            hit = [p for n, p in names.items() if n == ai.upper() or n.startswith(ai.upper())]
            pct = hit[0] if len(hit) == 1 else None
        if pct is None or pct <= 0 or len(ais) == 1:
            unchanged += 1
            continue
        factor = sum(p for _, p, _ in ais) / pct
        old = float(r["lbs_ai_per_unit"])
        r["lbs_ai_per_unit"] = repr(old * factor) if "e" in r["lbs_ai_per_unit"].lower() else ("%.12g" % (old * factor))
        if "all_ai" not in (r.get("basis") or ""):
            r["basis"] = (r.get("basis") or "") + "+all_ai"
        scaled += 1
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(path, "scaled", scaled, "unchanged", unchanged, "missing", len(set(missing)))
    for reg in sorted(set(missing)):
        print("  missing", reg)


def main():
    folder = sys.argv[1]
    by_reg, pc = load_products(folder)
    for path in TARGETS:
        scale_file(path, by_reg, pc)


if __name__ == "__main__":
    main()
