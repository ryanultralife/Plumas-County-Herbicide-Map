#!/usr/bin/env python3
"""San Mateo County ag 2026 monthly lines left out of the 2026-12-24 load.

Reads ../san-mateo-ag/san-mateo-mspur-nonprod-2020-2026.csv and writes the 2026 use lines
on permits with several sections as unmapped countywide rows, in the same format as the
earlier cpra-san-mateo-ag rows. Exact repeats of an earlier line are left out, as before.
The export has no quantities, so amount and acres stay blank.
"""
import argparse, collections, csv, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(os.path.dirname(HERE), "san-mateo-ag", "san-mateo-mspur-nonprod-2020-2026.csv")
COLS = ["app_id", "source", "region", "date", "year", "county", "owner", "product", "activity", "project",
        "status", "loc_quality", "reg_no", "source_line"]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--src", default=SRC)
    ap.add_argument("--out", default=os.path.join(HERE, "san-mateo-2026-unmapped.csv"))
    a = ap.parse_args()
    seq = collections.Counter()
    out, repeats = [], 0
    with open(a.src, encoding="utf-8", newline="") as fh:
        for line, r in enumerate(csv.DictReader(fh), 2):
            month, permit = r["Month/Year"][:7], r["Permit #"].strip()
            if not month.startswith("2026-") or not r["placement"].startswith("unplaced") or r["Zero Use"] != "U":
                continue
            if not r["Product"].strip() or r["Permittee"].startswith("Private individual"):
                continue
            if r["export_occurrence"] != "1":
                repeats += 1
                continue
            seq[(permit, month)] += 1
            out.append(["san-mateo-ag:%s:%s:%02d" % (permit, month, seq[(permit, month)]), "cpra-san-mateo-ag",
                        "bay-area", month + "-01", "2026", "San Mateo", r["Permittee"], r["Product"],
                        r["Commodity"], "permit " + permit, "completed", "unmapped-countywide", r["EPA Reg No"], line])
    with open(a.out, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(COLS)
        w.writerows(out)
    print(json.dumps({"rows": len(out), "repeats_left_out": repeats,
                      "by_permit": dict(collections.Counter(o[9][7:] for o in out))}))


if __name__ == "__main__":
    main()
