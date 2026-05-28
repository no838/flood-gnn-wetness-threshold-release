# Flood_GNN Wetness Threshold Release Package

Created: 2026-05-28 18:45:50 UTC+08:00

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
https://github.com/no838/flood-gnn-wetness-threshold-release
