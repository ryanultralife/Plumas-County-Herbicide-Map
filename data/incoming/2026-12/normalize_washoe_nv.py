#!/usr/bin/env python3
"""Inventory and classify Washoe County, NV (#26-3749) release as out of scope.

SprayMap California maps California's 58 counties. Washoe County, Nevada is
outside California and therefore classified as nv_only_out_of_scope. No Nevada
application records are transcribed or prepared for Supabase loading.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input-dir", required=True)
    ap.add_argument("--output-dir", required=True)
    args = ap.parse_args()

    in_dir = Path(args.input_dir)
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    manifest = []
    for p in sorted(in_dir.iterdir()):
        if not p.is_file():
            continue
        manifest.append(
            {
                "filename": p.name,
                "sha256": sha256_file(p),
                "size_bytes": p.stat().st_size,
                "extension": p.suffix.lower(),
                "state": "NV",
                "classification": "nv_only_out_of_scope",
            }
        )

    with (out_dir / "washoe-nv-file-manifest.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(manifest[0].keys()))
        w.writeheader()
        w.writerows(manifest)

    summary = {
        "agency": "Washoe County, Nevada",
        "request_id": "#26-3749",
        "state": "NV",
        "loaded": False,
        "total_files": len(manifest),
        "files_by_extension": dict(sorted(Counter(m["extension"] for m in manifest).items())),
        "classification_overall": "nv_only_out_of_scope",
        "scope_note": "SprayMap California covers California's 58 counties only. Washoe County, Nevada is out of scope for California map loads; files are inventoried by SHA-256 only and not transcribed.",
    }
    (out_dir / "normalize_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
