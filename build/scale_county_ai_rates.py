#!/usr/bin/env python3
"""Scale committed county CDPR rates from main-AI pounds to the all-AI sum.

Reads CDPR PRODUCT / PROD_CHEM / CHEMICAL tables (PUR 2024 lookup_tables) and
rewrites lbs_ai_per_unit:

    new_rate = old_rate * sum(AI percents) / percent of the named ingredient

Single-ingredient products stay unchanged. Carbon dioxide rates are left
unchanged. A rate whose basis already contains +all_ai is skipped, so a second
run does not scale it again. An ingredient name that does not match the product
chemistry fails the run.

Alias lookup strips a trailing /from_UNIT and a trailing +all_ai from the basis.
Distributor registrations such as 8033-96-AA-101563 fall back to another
registration of the same product name.

2025 observed ingredient shares are not in the repo. The 2025 PUR archive is
not public, so multi-ingredient factors stay on the 2024 PROD_CHEM percents.
HOMEPLATE is the known gap: 2024 percents give about 1.82x, while the 2025
observed share is about 1.77x.

Usage:
  python build/scale_county_ai_rates.py <lookup_tables_dir>
"""
import csv, os, re, sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGETS = [
    os.path.join(ROOT, "data", "incoming", "2026-12", "ca1-county-ag-2026", "dpr-ai-rates.csv"),
    os.path.join(ROOT, "data", "incoming", "2026-12", "ca2-agency-mspur-2026", "dpr-ai-rates.csv"),
]
CO2_REGS = {"7173-313-AA", "91274-1-AA", "38719-5-ZB"}
FROM_UNIT = re.compile(r"/from_[A-Za-z0-9]+$")


def load_products(folder):
    chem = {r["chem_code"]: r["chemname"].strip()
            for r in csv.DictReader(open(os.path.join(folder, "CHEMICAL.txt"), encoding="latin-1"))}
    by_reg = defaultdict(list)
    by_name = defaultdict(list)
    for r in csv.DictReader(open(os.path.join(folder, "PRODUCT.txt"), encoding="latin-1")):
        reg = r["show_regno"].strip()
        by_reg[reg].append(r["prodno"])
        by_name[r["product_name"].strip().upper()].append(reg)
    pc = defaultdict(list)
    for r in csv.DictReader(open(os.path.join(folder, "PROD_CHEM.txt"), encoding="latin-1")):
        try:
            code = int(r["chem_code"])
            pct = float(r["prodchem_pct"] or 0)
        except ValueError:
            continue
        if code > 0 and pct > 0:
            pc[r["prodno"]].append((code, pct, chem.get(str(code), "")))
    return by_reg, pc, by_name


def basis_alias(basis):
    basis = (basis or "").strip()
    if basis.endswith("+all_ai"):
        basis = basis[: -len("+all_ai")]
    if ":" not in basis:
        return ""
    alias = basis.split(":", 1)[1]
    return FROM_UNIT.sub("", alias).strip()


def ingredients(reg, by_reg, pc):
    best = []
    for prodno in by_reg.get(reg, []):
        ais = pc.get(prodno) or []
        if len(ais) > len(best):
            best = ais
    seen, out = set(), []
    for code, pct, name in best:
        if code in seen:
            continue
        seen.add(code)
        out.append((code, pct, name))
    return out


def resolve(reg, basis, product, by_reg, pc, by_name):
    keys = [reg]
    alias = basis_alias(basis)
    if alias:
        keys.append(alias)
    stripped = re.sub(r"-\d+$", "", reg)
    if stripped != reg:
        keys.append(stripped)
    for key in keys:
        ais = ingredients(key, by_reg, pc)
        if ais:
            return key, ais
    name = (product or "").strip().upper()
    for other in by_name.get(name, []):
        ais = ingredients(other, by_reg, pc)
        if ais:
            return other, ais
    return None, []


def match_pct(ai, ais):
    names = {name.strip().upper(): pct for _, pct, name in ais}
    pct = names.get(ai.upper())
    if pct is not None:
        return pct
    hit = [p for n, p in names.items() if n.startswith(ai.upper()) or ai.upper().startswith(n)]
    if len(hit) == 1:
        return hit[0]
    return None


def scale_file(path, by_reg, pc, by_name):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    fields = list(rows[0].keys())
    missing, scaled, skipped, unchanged = [], 0, 0, 0
    for r in rows:
        ai = (r.get("active_ingredient") or "").strip()
        reg = (r.get("reg_no") or "").strip()
        basis = r.get("basis") or ""
        if "+all_ai" in basis:
            skipped += 1
            continue
        if not ai or reg in CO2_REGS or "CARBON DIOXIDE" in ai.upper():
            unchanged += 1
            continue
        key, ais = resolve(reg, basis, r.get("product"), by_reg, pc, by_name)
        if not ais:
            missing.append(reg)
            unchanged += 1
            continue
        pct = match_pct(ai, ais)
        if pct is None or pct <= 0:
            raise SystemExit("%s: ingredient %r does not match %s chemistry %s"
                             % (path, ai, key, [n for _, _, n in ais]))
        if len(ais) == 1:
            unchanged += 1
            continue
        factor = sum(p for _, p, _ in ais) / pct
        old = float(r["lbs_ai_per_unit"])
        r["lbs_ai_per_unit"] = repr(old * factor) if "e" in r["lbs_ai_per_unit"].lower() else ("%.12g" % (old * factor))
        r["basis"] = basis + "+all_ai"
        scaled += 1
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(path, "scaled", scaled, "skipped", skipped, "unchanged", unchanged, "missing", len(set(missing)))
    for reg in sorted(set(missing)):
        print("  missing", reg)


def main():
    folder = sys.argv[1]
    by_reg, pc, by_name = load_products(folder)
    for path in TARGETS:
        scale_file(path, by_reg, pc, by_name)


if __name__ == "__main__":
    main()
