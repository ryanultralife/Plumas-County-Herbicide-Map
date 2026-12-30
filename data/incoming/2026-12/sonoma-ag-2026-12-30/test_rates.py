
#!/usr/bin/env python3
"""Apply the Sonoma conversion rates to state CDPR PUR and compare pounds.

Usage: python3 test_rates.py <cdpr_dir>
Writes rate-test.json beside this script. No database is used.
"""
import json, statistics, sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import normalize_sonoma_ag as N


def compare(cdpr, year, rates, obs, obs25):
    groups = defaultdict(lambda: {"rows": 0, "calculated_lbs": 0.0, "state_lbs": 0.0,
                                  "absolute_difference_lbs": 0.0, "rows_differing_over_1pct": 0})
    for v in N.state_uses(cdpr, year):
        key = (v["reg"].upper(), N.UNIT.get(v["unit"], v["unit"]))
        calc, basis, ai = N.pounds(rates, obs, obs25, v["reg"], v["unit"], v["qty"])
        if basis == "cdpr2025_sonoma_observed" or (basis == "inconsistent_observed_rate" and key in obs25):
            subset = "observed_2025"
        elif basis == "cdpr2020_2024_sonoma_observed" or basis == "inconsistent_observed_rate":
            subset = "observed_2020_2024"
        elif key in rates:
            subset = "repo_with_amount" if calc is not None else "repo_no_amount"
        else:
            subset = basis
        labels = [subset, "all_state_rows"]
        if calc is not None:
            labels += ["all_converted", "observed_converted" if basis.endswith("_observed") else "repo_converted"]
        elif v["lbs"] > 0:
            labels.append("state_pounds_not_converted")
        for label in labels:
            g = groups[label]
            g["rows"] += 1
            g["state_lbs"] += v["lbs"]
            g["calculated_lbs"] += calc or 0.0
            diff = abs((calc or 0.0) - v["lbs"])
            g["absolute_difference_lbs"] += diff
            if diff > max(0.001, 0.01 * abs(v["lbs"])):
                g["rows_differing_over_1pct"] += 1
    out = {}
    for label, g in sorted(groups.items()):
        item = {k: (round(v, 2) if isinstance(v, float) else v) for k, v in g.items()}
        item["difference_lbs"] = round(g["calculated_lbs"] - g["state_lbs"], 2)
        item["difference_pct"] = round(100 * (g["calculated_lbs"] - g["state_lbs"]) / g["state_lbs"], 5) if g["state_lbs"] else None
        out[label] = item
    return out


def main():
    cdpr = Path(sys.argv[1])
    rates, obs, obs25, _, _ = N.load_rates(cdpr)
    result = {
        "note": "State 2025 Sonoma applications, including monthly summary records, one per use. Most observed rates are derived from this same 2025 data; observed_2020_2024 rates are also checked against 2020-2024.",
        "year_2025": compare(cdpr, 2025, rates, obs, obs25),
    }
    # Check earlier-year fallback rates against the years from which they were derived.
    old = {"rows": 0, "calculated_lbs": 0.0, "state_lbs": 0.0}
    for y in range(2020, 2025):
        for v in N.state_uses(cdpr, y):
            k = (v["reg"].upper(), N.UNIT.get(v["unit"], v["unit"]))
            if k not in rates and k not in obs25 and k in obs:
                calc, basis, _ = N.pounds(rates, obs, obs25, v["reg"], v["unit"], v["qty"])
                if calc is not None:
                    old["rows"] += 1
                    old["calculated_lbs"] += calc
                    old["state_lbs"] += v["lbs"]
    old["calculated_lbs"] = round(old["calculated_lbs"], 2)
    old["state_lbs"] = round(old["state_lbs"], 2)
    old["difference_lbs"] = round(old["calculated_lbs"] - old["state_lbs"], 2)
    result["observed_2020_2024_on_2020_2024"] = old

    used = set()
    import csv
    for name in ("sonoma-2026-rows.csv", "sonoma-2026-held-rows.csv", "sonoma-late-filed-rows.csv"):
        path = N.RAW / name
        if path.exists():
            for r in csv.DictReader(open(path, encoding="utf-8")):
                used.add((r["reg_no"].upper(), r["product_unit"]))
    repo_diffs = []
    for k, rt in sorted(rates.items()):
        vals = obs25.get(k)
        if not vals or not rt["rate"]:
            continue
        m = statistics.median(vals)
        if abs(rt["rate"] - m) > max(1e-12, 0.01 * max(abs(m), abs(rt["rate"]))):
            repo_diffs.append({"reg_no": k[0], "unit": k[1], "product": rt["product"],
                               "repo_lbs_ai_per_unit": rt["rate"], "sonoma_2025_median": float(f"{m:.8g}"),
                               "used_in_sonoma_2026_or_late_filed_applications": k in used})
    checked = {"observed": 0, "repo": 0}
    inconsistent_repo = []
    all_keys = set(obs) | set(rates)
    for k in sorted(all_keys):
        vals = obs25.get(k) or obs.get(k)
        if not vals:
            continue
        if k in rates:
            if not rates[k]["rate"]:
                continue
            checked["repo"] += 1
            dev = N.rate_deviation(vals)
            if dev > N.MATERIAL_RATE_DEVIATION:
                inconsistent_repo.append(k)
        elif statistics.median(vals) > 0 or max(vals) > 0:
            checked["observed"] += 1
    result["consistency"] = {
        "threshold": "More than 5% from the median of the same registration and unit",
        "observed_pairs_checked": checked["observed"],
        "observed_pairs_blanked": len(N.INCONSISTENT),
        "repo_pairs_checked": checked["repo"],
        "repo_pairs_with_sonoma_spread_over_5pct": len(inconsistent_repo),
        "repo_pairs_used_in_sonoma_applications_with_spread_over_5pct": sum(1 for k in inconsistent_repo if k in used),
        "repo_spread_pairs": [{"reg_no": k[0], "unit": k[1], "product": rates[k]["product"],
                               "repo_lbs_ai_per_unit": rates[k]["rate"],
                               "sonoma_min": float(f"{min(obs25.get(k) or obs[k]):.8g}"),
                               "sonoma_median": float(f"{statistics.median(obs25.get(k) or obs[k]):.8g}"),
                               "sonoma_max": float(f"{max(obs25.get(k) or obs[k]):.8g}"),
                               "used_in_sonoma_applications": k in used} for k in inconsistent_repo],
        "repo_rates_differing_over_1pct_from_sonoma_2025_median": repo_diffs,
        "repo_note": "Repo rate tables are unchanged. Their agreement with Sonoma state pounds is shown in year_2025.",
    }
    (HERE / "rate-test.json").write_text(json.dumps(result, indent=2) + "\n")
    for label, g in result["year_2025"].items():
        print(label, g)
    print("earlier", old)
    print({k: v for k, v in result["consistency"].items() if not isinstance(v, list)})


if __name__ == "__main__":
    main()
