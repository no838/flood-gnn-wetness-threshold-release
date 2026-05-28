#!/usr/bin/env python3
"""Build a local release candidate for the Flood_GNN Nature Water Line A route.

The package is intentionally lightweight. It includes selected downstream code,
derived figure/source-data files, and package-facing documentation, while
excluding raw provider archives, large caches, and Line B artifacts.
"""

from __future__ import annotations

import csv
import hashlib
import json
import platform
import shutil
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "outputs" / "flood_gnn_wetness_threshold_release_2026-05-28"
ASSEMBLY_DIR = ROOT / "outputs" / "nature_water_manuscript_assembly_2026-05-27"
FULL45_DIR = ROOT / "outputs" / "nature_water_global_memory_threshold_1981_2024_2026-05-27_full45"
PUBLIC_REPO_URL = "https://github.com/no838/flood-gnn-wetness-threshold-release"
TZ = timezone(timedelta(hours=8))
NOW = datetime.now(TZ).strftime("%Y-%m-%d %H:%M:%S %Z")
MAX_FILE_BYTES = 10 * 1024 * 1024

SCRIPT_FILES = [
    "scripts/build_nature_water_manuscript_assembly_2026_05_27.py",
    "scripts/build_nature_water_main_figures_and_sections_2026_05_27.py",
    "scripts/build_nature_water_v3_polished_figures_2026_05_28.py",
    "scripts/build_nature_water_supplementary_methods_v1_2026_05_28.py",
    "scripts/build_nature_water_source_data_v1_2026_05_28.py",
    "scripts/build_flood_gnn_wetness_threshold_release_2026_05_28.py",
]

FIGURE_FILES = [
    "outputs/nature_water_manuscript_assembly_2026-05-27/main_text_v3_figures/figures/Figure1_v3_threshold_discount_evidence.pdf",
    "outputs/nature_water_manuscript_assembly_2026-05-27/main_text_v3_figures/figures/Figure1_v3_threshold_discount_evidence.png",
    "outputs/nature_water_manuscript_assembly_2026-05-27/main_text_v3_figures/figures/Figure1_v3_threshold_discount_evidence.svg",
    "outputs/nature_water_manuscript_assembly_2026-05-27/main_text_v3_figures/figures/Figure2_v3_input_and_ready_support.pdf",
    "outputs/nature_water_manuscript_assembly_2026-05-27/main_text_v3_figures/figures/Figure2_v3_input_and_ready_support.png",
    "outputs/nature_water_manuscript_assembly_2026-05-27/main_text_v3_figures/figures/Figure2_v3_input_and_ready_support.svg",
    "outputs/nature_water_manuscript_assembly_2026-05-27/main_text_v3_figures/figures/Figure3_v3_tail_specificity.pdf",
    "outputs/nature_water_manuscript_assembly_2026-05-27/main_text_v3_figures/figures/Figure3_v3_tail_specificity.png",
    "outputs/nature_water_manuscript_assembly_2026-05-27/main_text_v3_figures/figures/Figure3_v3_tail_specificity.svg",
    "outputs/nature_water_manuscript_assembly_2026-05-27/main_text_v3_figures/figures/Figure4_v3_reviewer_controls.pdf",
    "outputs/nature_water_manuscript_assembly_2026-05-27/main_text_v3_figures/figures/Figure4_v3_reviewer_controls.png",
    "outputs/nature_water_manuscript_assembly_2026-05-27/main_text_v3_figures/figures/Figure4_v3_reviewer_controls.svg",
    "outputs/nature_water_manuscript_assembly_2026-05-27/main_text_v3_figures/figures/Figure5_v3_actionable_value.pdf",
    "outputs/nature_water_manuscript_assembly_2026-05-27/main_text_v3_figures/figures/Figure5_v3_actionable_value.png",
    "outputs/nature_water_manuscript_assembly_2026-05-27/main_text_v3_figures/figures/Figure5_v3_actionable_value.svg",
]

SOURCE_DATA_FILES = [
    "outputs/nature_water_manuscript_assembly_2026-05-27/source_data_v1/Source_Data/01_threshold_response_grid.csv",
    "outputs/nature_water_manuscript_assembly_2026-05-27/source_data_v1/Source_Data/02_observed_anchor_threshold_alignment.csv",
    "outputs/nature_water_manuscript_assembly_2026-05-27/source_data_v1/Source_Data/03_Figure1_evidence_hierarchy.csv",
    "outputs/nature_water_manuscript_assembly_2026-05-27/source_data_v1/Source_Data/04_validity_filter_tile_audit.csv",
    "outputs/nature_water_manuscript_assembly_2026-05-27/source_data_v1/Source_Data/05_Figure2_regional_validity_support.csv",
    "outputs/nature_water_manuscript_assembly_2026-05-27/source_data_v1/Source_Data/06_validity_filter_summary.json",
    "outputs/nature_water_manuscript_assembly_2026-05-27/source_data_v1/Source_Data/07_era_support.csv",
    "outputs/nature_water_manuscript_assembly_2026-05-27/source_data_v1/Source_Data/08_leave_region_support.csv",
    "outputs/nature_water_manuscript_assembly_2026-05-27/source_data_v1/Source_Data/09_within_month_wetness_permutation_null.csv",
    "outputs/nature_water_manuscript_assembly_2026-05-27/source_data_v1/Source_Data/10_rainfall_intensity_matched_control.csv",
    "outputs/nature_water_manuscript_assembly_2026-05-27/source_data_v1/Source_Data/11_Figure5_actionable_value.csv",
    "outputs/nature_water_manuscript_assembly_2026-05-27/source_data_v1/Source_Data/12_observed_anchor_actionable_value.csv",
]

DOC_FILES = [
    "outputs/nature_water_manuscript_assembly_2026-05-27/FULL45_EVIDENCE_FREEZE.md",
    "outputs/nature_water_manuscript_assembly_2026-05-27/observed_anchor_boundary_note.md",
    "outputs/nature_water_manuscript_assembly_2026-05-27/validity_filter_audit.md",
    "outputs/nature_water_manuscript_assembly_2026-05-27/rainfall_intensity_matched_control.md",
    "outputs/nature_water_manuscript_assembly_2026-05-27/article_shell_v3/Nature_Water_Article_Shell_v3.md",
    "outputs/nature_water_manuscript_assembly_2026-05-27/article_shell_v3/Results_v3.md",
    "outputs/nature_water_manuscript_assembly_2026-05-27/article_shell_v3/Methods_v3.md",
    "outputs/nature_water_manuscript_assembly_2026-05-27/main_text_v3_figures/figure_captions_v3.md",
    "outputs/nature_water_manuscript_assembly_2026-05-27/source_data_v1/README_Source_Data_v1.md",
    "outputs/nature_water_manuscript_assembly_2026-05-27/supplementary_methods_v1/Supplementary_Methods_v1.md",
]

MANIFEST_FILES = [
    "outputs/nature_water_manuscript_assembly_2026-05-27/validity_filter_summary.json",
    "outputs/nature_water_manuscript_assembly_2026-05-27/validity_filter_region_audit.csv",
    "outputs/nature_water_manuscript_assembly_2026-05-27/validity_filter_tile_audit.csv",
    "outputs/nature_water_manuscript_assembly_2026-05-27/claim_evidence_matrix_nature_water.csv",
    "outputs/nature_water_manuscript_assembly_2026-05-27/source_data_v1/source_data_file_index_v1.csv",
    "outputs/nature_water_manuscript_assembly_2026-05-27/supplementary_methods_v1/method_module_map_v1.csv",
    "outputs/nature_water_global_memory_threshold_1981_2024_2026-05-27_full45/coverage_audit.csv",
]

SOURCE_DATA_MAP = [
    ("Figure1_v3_threshold_discount_evidence", "source_data/01_threshold_response_grid.csv"),
    ("Figure1_v3_threshold_discount_evidence", "source_data/02_observed_anchor_threshold_alignment.csv"),
    ("Figure1_v3_threshold_discount_evidence", "source_data/03_Figure1_evidence_hierarchy.csv"),
    ("Figure2_v3_input_and_ready_support", "source_data/04_validity_filter_tile_audit.csv"),
    ("Figure2_v3_input_and_ready_support", "source_data/05_Figure2_regional_validity_support.csv"),
    ("Figure2_v3_input_and_ready_support", "source_data/06_validity_filter_summary.json"),
    ("Figure3_v3_tail_specificity", "source_data/01_threshold_response_grid.csv"),
    ("Figure4_v3_reviewer_controls", "source_data/07_era_support.csv"),
    ("Figure4_v3_reviewer_controls", "source_data/08_leave_region_support.csv"),
    ("Figure4_v3_reviewer_controls", "source_data/09_within_month_wetness_permutation_null.csv"),
    ("Figure4_v3_reviewer_controls", "source_data/10_rainfall_intensity_matched_control.csv"),
    ("Figure5_v3_actionable_value", "source_data/11_Figure5_actionable_value.csv"),
    ("Figure5_v3_actionable_value", "source_data/12_observed_anchor_actionable_value.csv"),
]

BLOCKED_TEXT_PATTERNS = [
    "/Users/",
    "/Volumes/",
    "sk-proj-",
    "sk-live-",
    "sk-svc-",
]
REQUIRED_BOUNDARY_TERMS = ["Q80", "92/360", "observed anchor", "modelled-flow"]
TEXT_SUFFIXES = {".md", ".txt", ".csv", ".json", ".py", ".svg"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def require(path: Path) -> Path:
    if not path.exists():
        raise FileNotFoundError(path)
    return path


def reset_out_dir() -> None:
    if OUT_DIR.exists():
        for child in OUT_DIR.iterdir():
            if child.name == ".git":
                continue
            if child.is_dir():
                shutil.rmtree(child)
            else:
                child.unlink()
    else:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
    for subdir in ["scripts", "source_data", "figures", "docs", "environment", "manifests", "logs"]:
        (OUT_DIR / subdir).mkdir(parents=True, exist_ok=True)


def copy_group(files: list[str], group: str, rows: list[dict[str, object]]) -> None:
    dest_dir = OUT_DIR / group
    for rel in files:
        src = require(ROOT / rel)
        if src.stat().st_size > MAX_FILE_BYTES:
            raise RuntimeError(f"File too large for release candidate: {src}")
        dest = dest_dir / src.name
        shutil.copy2(src, dest)
        rows.append(
            {
                "group": group,
                "source_relative_path": rel,
                "release_relative_path": str(dest.relative_to(OUT_DIR)),
                "size_bytes": dest.stat().st_size,
                "sha256": sha256(dest),
            }
        )


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        raise ValueError("No rows to write")
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def write_text(path: Path, text: str) -> None:
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def build_release_docs(rows: list[dict[str, object]]) -> None:
    readme = f"""# Flood_GNN Wetness Threshold Release Package

Created: {NOW}

## Purpose

This local release candidate organizes the current Flood_GNN Nature Water Line A
workflow into a compact upload-ready package. It contains selected downstream
code, derived figure/source-data files, and package-facing documentation for the
monthly wetness-threshold route.

## Scientific Boundary

- Allowed claim: antecedent root-zone wetness discounts rainfall thresholds for
  monthly Q90/Q95 tail high-flow risk in global modelled-flow evidence, with
  observed anchors showing the same direction.
- Required boundary: Q80 remains a negative boundary.
- Required boundary: only 92/360 input tiles are analysis-ready.
- Required boundary: observed anchor wording remains bounded.
- Forbidden claim: daily flood timing, universal causality, or Line B mixing.

## Contents

- `scripts/`: selected downstream builders that use frozen Nature Water route outputs.
- `source_data/`: 12 lightweight derived source-data files used by the five main figures.
- `figures/`: v3 main-figure exports in PDF, SVG and PNG.
- `docs/`: bounded article shell, methods text, release notes and evidence-boundary files.
- `environment/`: lightweight environment notes for package validation.
- `manifests/`: release index, checksums, sanitized source-data map and supporting manifests.

## Exclusions

- Raw CHIRPS, GLEAM, GloFAS, GSIM or GRDC archives.
- Analysis caches, joined panels, checkpoints and external-drive working directories.
- Line B `TG_DN` results as evidence.
- Submission-system files, portal metadata, credentials and private machine paths.

## Reproduction Status

This package supports review of downstream figure/source-data assembly and
release hygiene. It is not a full raw-data rerun archive. Upstream provider
data must still be accessed from official sources for complete regeneration.

## Public Repository

The current public repository for this release package is:
{PUBLIC_REPO_URL}
"""
    release_scope = """# Release Scope

## Included

- Selected Line A Nature Water route scripts that are relative-path clean.
- Five manuscript figures in PDF/SVG/PNG.
- Derived figure source-data tables and lightweight supporting manifests.
- Bounded manuscript/method text and evidence-freeze notes.

## Excluded

- Raw provider datasets and any files that require license review for redistribution.
- Files with local absolute-path assumptions that were not cleaned for release.
- Draft DOCX/PDF exports, cover letters and submission-facing portal materials.
- Any artifact whose only role is a local cache, checkpoint or queue state.

## Release Label

Local upload-ready candidate. Not uploaded yet.
"""
    requirements_text = """numpy
pandas
matplotlib
scipy
"""
    gitignore_text = """.DS_Store
Thumbs.db
"""
    boundary_note = """# Citation And Reuse Note

This package contains original project code and derived figure/source-data
tables. Provider-controlled source datasets are not redistributed here. Public
upload should preserve provider citations and should not imply redistribution
rights for raw CHIRPS, GLEAM, GloFAS, GSIM or GRDC archives.
"""
    public_repo_note = f"""# Public Repository Note

Public repository:

- {PUBLIC_REPO_URL}

This repository contains a bounded Line A release package only. It does not
redistribute raw CHIRPS, GLEAM, GloFAS, GSIM or GRDC archives, and it should
not be cited as a full raw-data rerun archive.
"""
    mit_license = """MIT License

Copyright (c) 2026

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
    citation_cff = f"""cff-version: 1.2.0
message: "If you use this release package, please cite the associated manuscript and repository."
title: "Flood_GNN Wetness Threshold Release Package"
repository-code: "{PUBLIC_REPO_URL}"
type: software
license: MIT
abstract: >
  Bounded Line A release package for the Flood_GNN Nature Water wetness-threshold
  route, containing selected downstream scripts, derived figure/source-data files,
  and release manifests without raw provider archives.
"""
    runtime_context = {
        "created_at": NOW,
        "python_version": sys.version,
        "platform": platform.platform(),
        "package_root_name": OUT_DIR.name,
        "project_root_name": ROOT.name,
        "full45_source_dir_name": FULL45_DIR.name,
        "assembly_source_dir_name": ASSEMBLY_DIR.name,
        "public_repo_url": PUBLIC_REPO_URL,
    }
    figure_map_rows = [
        {
            "figure_id": figure_id,
            "release_source_data_path": rel_path,
        }
        for figure_id, rel_path in SOURCE_DATA_MAP
    ]
    write_text(OUT_DIR / "README.md", readme)
    write_text(OUT_DIR / ".gitignore", gitignore_text)
    write_text(OUT_DIR / "LICENSE", mit_license)
    write_text(OUT_DIR / "CITATION.cff", citation_cff)
    write_text(OUT_DIR / "docs" / "RELEASE_SCOPE.md", release_scope)
    write_text(OUT_DIR / "docs" / "CITATION_AND_REUSE.md", boundary_note)
    write_text(OUT_DIR / "docs" / "PUBLIC_REPOSITORY_NOTE.md", public_repo_note)
    write_text(OUT_DIR / "environment" / "requirements_release_candidate.txt", requirements_text)
    write_text(
        OUT_DIR / "environment" / "runtime_context.json",
        json.dumps(runtime_context, indent=2),
    )
    write_csv(OUT_DIR / "manifests" / "figure_source_map_release.csv", figure_map_rows)


def append_generated_records(rows: list[dict[str, object]], rel_paths: list[str], group: str) -> None:
    for rel in rel_paths:
        path = OUT_DIR / rel
        rows.append(
            {
                "group": group,
                "source_relative_path": f"[generated] {rel}",
                "release_relative_path": rel,
                "size_bytes": path.stat().st_size,
                "sha256": sha256(path),
            }
        )


def build_generated_manifests() -> None:
    threshold = require(
        ASSEMBLY_DIR / "source_data_v1" / "Source_Data" / "01_threshold_response_grid.csv"
    )
    validity = require(ASSEMBLY_DIR / "validity_filter_summary.json")
    source_manifest_rows = []
    for figure_id, rel_path in SOURCE_DATA_MAP:
        source_manifest_rows.append(
            {
                "figure_id": figure_id,
                "release_source_data_path": rel_path,
                "exists": (OUT_DIR / rel_path).exists(),
            }
        )
    threshold_rows = list(csv.DictReader(threshold.open("r", encoding="utf-8")))
    primary = next(
        row for row in threshold_rows
        if row["q_level"] == "0.9" and row["target_probability"] == "0.1"
    )
    validity_payload = json.loads(validity.read_text(encoding="utf-8"))
    package_summary = {
        "completed_batches": 45,
        "input_tiles": int(validity_payload["input_tiles"]),
        "analysis_ready_tiles": int(validity_payload["analysis_ready_tiles"]),
        "analysis_ready_monthly_rows": int(float(primary["rows"])),
        "primary_q_level": float(primary["q_level"]),
        "primary_target_probability": float(primary["target_probability"]),
        "primary_lambda_threshold_discount": float(primary["lambda_threshold_discount"]),
        "q80_negative_boundary": True,
        "line_b_evidence_used": False,
        "raw_data_read": False,
    }
    write_csv(OUT_DIR / "manifests" / "source_data_manifest_release.csv", source_manifest_rows)
    write_text(
        OUT_DIR / "manifests" / "package_summary_release.json",
        json.dumps(package_summary, indent=2),
    )


def build_checker_scripts() -> None:
    checker = """#!/usr/bin/env python3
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
"""
    runner = """#!/usr/bin/env python3
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
subprocess.check_call([sys.executable, str(root / "scripts" / "00_check_inputs.py")])
print("Release candidate smoke test complete. Full raw-data rerun still requires provider data access.")
"""
    write_text(OUT_DIR / "scripts" / "00_check_inputs.py", checker)
    write_text(OUT_DIR / "run_reproduction.py", runner)
    write_text(OUT_DIR / "logs" / ".gitkeep", "")


def scan_text_files() -> tuple[list[dict[str, str]], str]:
    hits: list[dict[str, str]] = []
    corpus_parts: list[str] = []
    for path in OUT_DIR.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if path.name == "build_flood_gnn_wetness_threshold_release_2026_05_28.py":
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        corpus_parts.append(text.lower())
        for pattern in BLOCKED_TEXT_PATTERNS:
            if pattern.lower() in text.lower():
                hits.append(
                    {
                        "release_relative_path": str(path.relative_to(OUT_DIR)),
                        "blocked_pattern": pattern,
                    }
                )
    return hits, "\n".join(corpus_parts)


def write_sanitization_report(rows: list[dict[str, object]], hits: list[dict[str, str]], corpus: str) -> None:
    missing_boundary = [term for term in REQUIRED_BOUNDARY_TERMS if term.lower() not in corpus]
    report_lines = [
        "# Sanitization Report",
        "",
        f"Created: {NOW}",
        "",
        f"- copied files: `{len(rows)}`",
        f"- blocked text hits: `{len(hits)}`",
        f"- missing required boundary terms: `{missing_boundary}`",
        f"- max file threshold bytes: `{MAX_FILE_BYTES}`",
        "- raw provider archives copied: `False`",
        "- Line B evidence copied: `False`",
        "",
        "## Boundary terms checked",
        "",
        f"- required terms: `{', '.join(REQUIRED_BOUNDARY_TERMS)}`",
    ]
    if hits:
        report_lines.extend(["", "## Blocked text hits", ""])
        for hit in hits:
            report_lines.append(
                f"- `{hit['release_relative_path']}` contains `{hit['blocked_pattern']}`"
            )
    else:
        report_lines.extend(["", "## Blocked text hits", "", "- none"])
    if missing_boundary:
        report_lines.extend(["", "## Missing boundary terms", ""])
        for item in missing_boundary:
            report_lines.append(f"- `{item}`")
    else:
        report_lines.extend(["", "## Missing boundary terms", "", "- none"])
    write_text(OUT_DIR / "manifests" / "sanitization_report.md", "\n".join(report_lines))
    if hits:
        raise RuntimeError("Blocked text patterns found in release package")
    if missing_boundary:
        raise RuntimeError("Required claim-boundary terms missing from release package")


def write_manifest(rows: list[dict[str, object]]) -> None:
    manifest = {
        "created_at": NOW,
        "release_label": "local upload-ready candidate",
        "package_root": str(OUT_DIR),
        "line": "Line A only",
        "file_count": len(rows),
        "groups": sorted({row["group"] for row in rows}),
        "excluded_content": [
            "raw provider archives",
            "large caches and joined panels",
            "draft DOCX/PDF exports",
            "submission-system files",
            "Line B TG_DN artifacts",
            "credentials and local absolute paths",
        ],
        "claim_ceiling": (
            "monthly Q90/Q95 tail high-flow threshold discount in modelled-flow evidence "
            "with bounded observed anchors; Q80 negative boundary retained"
        ),
    }
    write_text(OUT_DIR / "manifests" / "reproduction_manifest.json", json.dumps(manifest, indent=2))


def main() -> None:
    reset_out_dir()
    rows: list[dict[str, object]] = []
    copy_group(SCRIPT_FILES, "scripts", rows)
    copy_group(FIGURE_FILES, "figures", rows)
    copy_group(SOURCE_DATA_FILES, "source_data", rows)
    copy_group(DOC_FILES, "docs", rows)
    copy_group(MANIFEST_FILES, "manifests", rows)
    build_release_docs(rows)
    build_generated_manifests()
    build_checker_scripts()
    append_generated_records(
        rows,
        [
            "README.md",
            ".gitignore",
            "LICENSE",
            "CITATION.cff",
            "docs/RELEASE_SCOPE.md",
            "docs/CITATION_AND_REUSE.md",
            "docs/PUBLIC_REPOSITORY_NOTE.md",
            "environment/requirements_release_candidate.txt",
            "environment/runtime_context.json",
            "manifests/figure_source_map_release.csv",
            "manifests/source_data_manifest_release.csv",
            "manifests/package_summary_release.json",
            "scripts/00_check_inputs.py",
            "run_reproduction.py",
            "logs/.gitkeep",
        ],
        "generated",
    )
    write_csv(OUT_DIR / "manifests" / "release_file_index.csv", rows)
    hits, corpus = scan_text_files()
    write_sanitization_report(rows, hits, corpus)
    write_manifest(rows)
    print(json.dumps({"package_root": str(OUT_DIR), "copied_files": len(rows), "blocked_hits": len(hits)}, indent=2))


if __name__ == "__main__":
    main()
