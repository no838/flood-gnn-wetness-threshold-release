#!/usr/bin/env python3
"""Build a lightweight Source Data draft folder for the Nature Water manuscript.

The script copies only small figure/source evidence tables already mapped in
the manuscript assembly package. It does not copy raw data, caches, model
outputs, provider archives, or any credential-bearing file.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ASSEMBLY_DIR = PROJECT_ROOT / "outputs/nature_water_manuscript_assembly_2026-05-27"
SI_DIR = ASSEMBLY_DIR / "supplementary_methods_v1"
OUT_DIR = ASSEMBLY_DIR / "source_data_v1"
SOURCE_DIR = OUT_DIR / "Source_Data"
READINESS = "SOURCE_DATA_DRAFT_NOT_SUBMISSION_READY"

SOURCE_MANIFEST = SI_DIR / "source_data_manifest_v1.csv"


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n", encoding="utf-8")


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
        f.write("\n")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def safe_stem(path: Path) -> str:
    stem = re.sub(r"[^A-Za-z0-9_.-]+", "_", path.stem)
    return stem[:120]


def require_inputs() -> None:
    if not SOURCE_MANIFEST.exists() or SOURCE_MANIFEST.stat().st_size <= 0:
        raise FileNotFoundError(f"Missing source-data manifest: {SOURCE_MANIFEST}")


def build_source_data() -> pd.DataFrame:
    require_inputs()
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    manifest = pd.read_csv(SOURCE_MANIFEST)
    rows = []
    seen: dict[str, str] = {}
    for _, row in manifest.iterrows():
        source = Path(row["source_file"])
        if not source.exists():
            raise FileNotFoundError(f"Mapped source file does not exist: {source}")
        if source.suffix.lower() not in {".csv", ".json", ".md", ".txt"}:
            raise ValueError(f"Blocked non-lightweight source-data suffix: {source}")
        key = str(source.resolve())
        if key not in seen:
            out_name = f"{len(seen)+1:02d}_{safe_stem(source)}{source.suffix.lower()}"
            target = SOURCE_DIR / out_name
            shutil.copy2(source, target)
            seen[key] = out_name
        copied_name = seen[key]
        copied_path = SOURCE_DIR / copied_name
        rows.append(
            {
                "figure": row["figure"],
                "claim": row["claim"],
                "source_basename": source.name,
                "copied_file": f"Source_Data/{copied_name}",
                "copied_suffix": copied_path.suffix.lower(),
                "copied_bytes": copied_path.stat().st_size,
                "sha256": sha256(copied_path),
                "rows": row.get("rows", ""),
                "columns": row.get("columns", ""),
                "readiness": READINESS,
            }
        )
    df = pd.DataFrame(rows)
    df.to_csv(OUT_DIR / "source_data_file_index_v1.csv", index=False)
    return df


def readme(index: pd.DataFrame) -> str:
    unique_files = index["copied_file"].nunique()
    figures = ", ".join(sorted(index["figure"].unique()))
    return f"""
# Source Data draft v1

Readiness: `{READINESS}`.

This folder contains lightweight figure source-data files for the current
Nature Water Article draft. It is designed for review and reproducibility
checking before final repository or archive release.

## Contents

- linked main figures: {figures}
- mapped source-data links: {len(index)}
- unique copied files: {unique_files}
- file index: `source_data_file_index_v1.csv`

## Boundary

The folder contains derived figure/source evidence tables only. It excludes raw
provider data, large caches, model checkpoints, provider archives and private
credentials. Provider data-use restrictions still apply to GloFAS, CHIRPS,
GLEAM, GSIM and GRDC source layers.
"""


def qa_report(index: pd.DataFrame) -> str:
    files = [OUT_DIR / p for p in sorted(index["copied_file"].unique())]
    all_exist = all(path.exists() for path in files)
    total_bytes = sum(path.stat().st_size for path in files if path.exists())
    forbidden_suffix = [str(path) for path in files if path.suffix.lower() not in {".csv", ".json", ".md", ".txt"}]
    text = "\n".join((OUT_DIR / "README_Source_Data_v1.md").read_text(encoding="utf-8").splitlines())
    cjk_hits = len(re.findall(r"[\u4e00-\u9fff]", text))
    forbidden_text = [token for token in ["TG_DN", "Line B", "daily flood timing", "global causality", "soil moisture causes floods", "Codex", "submission package"] if token.lower() in text.lower()]
    qa_pass = all_exist and not forbidden_suffix and cjk_hits == 0 and not forbidden_text and total_bytes < 10_000_000
    return f"""
# Source Data v1 QA

Generated at: `{datetime.now().isoformat(timespec='seconds')}`
Readiness: `{READINESS}`

## File gates

- mapped_source_links: `{len(index)}`
- unique_copied_files: `{index["copied_file"].nunique()}`
- all_copied_files_exist: `{all_exist}`
- total_copied_bytes: `{total_bytes}`
- forbidden_suffix_files: `{forbidden_suffix}`

## Text hygiene gates

- cjk_visible_text_hits: `{cjk_hits}`
- forbidden_text_hits: `{forbidden_text}`

## Overall

- qa_pass_for_source_data_v1: `{qa_pass}`
- submission_ready: `False`
"""


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    index = build_source_data()
    write_text(OUT_DIR / "README_Source_Data_v1.md", readme(index))
    write_text(OUT_DIR / "source_data_QA_v1.md", qa_report(index))
    write_json(
        OUT_DIR / "SOURCE_DATA_V1_MANIFEST.json",
        {
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "readiness": READINESS,
            "source_manifest": str(SOURCE_MANIFEST),
            "output_dir": str(OUT_DIR),
            "mapped_links": int(len(index)),
            "unique_copied_files": int(index["copied_file"].nunique()),
            "raw_data_copied": False,
            "large_cache_copied": False,
            "line_b_evidence_used": False,
            "docx_pdf_export_created": False,
            "submission_package_created": False,
        },
    )
    print(f"[OK] Source Data v1 written to {OUT_DIR}")
    print(f"[OK] Readiness: {READINESS}")


if __name__ == "__main__":
    main()
