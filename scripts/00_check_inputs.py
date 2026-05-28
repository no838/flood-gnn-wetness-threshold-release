#!/usr/bin/env python3
from pathlib import Path
import csv
import sys

root = Path(__file__).resolve().parents[1]
manifest = root / "manifests" / "release_file_index.csv"
missing = []
with manifest.open("r", encoding="utf-8") as fh:
    for row in csv.DictReader(fh):
        rel = row["release_relative_path"]
        if rel and not (root / rel).exists():
            missing.append(rel)
if missing:
    print("Missing release files:")
    for item in missing:
        print("-", item)
    sys.exit(1)
print("Input check passed for wetness-threshold release package.")
