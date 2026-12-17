#!/usr/bin/env python3
"""El Dorado County Department of Transportation: scanned daily spraying reports (P010477-120326).

Partial production of 2026-12-16 (tracker row eldorado-dot-roadside): four image-only PDF scans
of the Department's paper "Daily Spraying Report" forms for west slope county roads, 2025-01-01 to
2026-12. The PDFs have no text layer and are not in git (data/incoming/**/*.pdf is ignored);
this script records each file's size, page count, text-layer pages and SHA256 so the off-repo
copies can be verified, and writes a per-file page inventory.

Writes into el-dorado-dot/: el-dorado-dot-file-manifest.csv, normalize_summary.json

Usage (from the repo root, needs poppler):
    python data/incoming/2026-12/normalize_el_dorado_dot.py <raw folder>
"""
import csv, hashlib, io, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "el-dorado-dot")
PERIOD = {
    "1-1-25 to 4-21-25.pdf": ("2025-01-01", "2025-04-21"),
    "4-22-25 to year end.pdf": ("2025-04-22", "2025-12-31"),
    "1-1-26 to 4-19-26.pdf": ("2026-01-01", "2026-04-19"),
    "4-20-26 to present.pdf": ("2026-04-20", "2026-12-16"),
}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    raw = sys.argv[1]
    os.makedirs(OUT, exist_ok=True)
    rows = []
    for fn in sorted(PERIOD, key=lambda k: PERIOD[k][0]):
        p = os.path.join(raw, fn)
        n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", p], capture_output=True, text=True).stdout).group(1))
        tp = sum(1 for i in range(1, n + 1)
                 if len(subprocess.run(["pdftotext", "-f", str(i), "-l", str(i), p, "-"],
                                       capture_output=True, text=True).stdout.strip()) > 20)
        rows.append([fn, os.path.getsize(p), n, tp, sha(p), PERIOD[fn][0], PERIOD[fn][1],
                     "scanned handwritten Daily Spraying Report forms, about one page per spray day; transcription pending"])
    with io.open(os.path.join(OUT, "el-dorado-dot-file-manifest.csv"), "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["file", "bytes", "pages", "pages_with_text_layer", "sha256", "period_start", "period_end", "content"])
        w.writerows(rows)
    s = {"request": "P010477-120326", "files": len(rows), "pages": sum(r[2] for r in rows),
         "pages_with_text_layer": sum(r[3] for r in rows), "bytes": sum(r[1] for r in rows),
         "transcribed_rows": 0}
    json.dump(s, open(os.path.join(OUT, "normalize_summary.json"), "w"), indent=1)
    print(json.dumps(s))


if __name__ == "__main__":
    main()
