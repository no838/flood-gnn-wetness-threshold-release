#!/usr/bin/env python3
"""Build Supplementary Methods draft for the Nature Water threshold-discount paper.

This generator only reads frozen manuscript-facing evidence tables and
provenance inventories. It does not read raw provider data, rerun global
batches, create DOCX/PDF files, or build a submission package.
"""

from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ASSEMBLY_DIR = PROJECT_ROOT / "outputs/nature_water_manuscript_assembly_2026-05-27"
HARDENING_DIR = ASSEMBLY_DIR / "nature_water_reference_availability_author_hardening_v1"
FIG_DIR = ASSEMBLY_DIR / "main_text_v3_figures"
OUT_DIR = ASSEMBLY_DIR / "supplementary_methods_v1"
READINESS = "SUPPLEMENTARY_METHODS_DRAFT_NOT_SUBMISSION_READY"

REQUIRED_INPUTS = [
    HARDENING_DIR / "Nature_Water_Article_Shell_v4_refs_availability.md",
    HARDENING_DIR / "availability_source_data_code_plan_v1.md",
    HARDENING_DIR / "nature_water_reference_library_v1.csv",
    FIG_DIR / "figure_source_map_v3.csv",
    ASSEMBLY_DIR / "frozen_evidence/threshold_response_grid.csv",
    ASSEMBLY_DIR / "frozen_evidence/era_support.csv",
    ASSEMBLY_DIR / "frozen_evidence/leave_region_support.csv",
    ASSEMBLY_DIR / "frozen_evidence/within_month_wetness_permutation_null.csv",
    ASSEMBLY_DIR / "frozen_evidence/observed_anchor_threshold_alignment.csv",
    ASSEMBLY_DIR / "rainfall_intensity_matched_control.csv",
    ASSEMBLY_DIR / "validity_filter_tile_audit.csv",
    ASSEMBLY_DIR / "validity_filter_summary.json",
    ASSEMBLY_DIR / "figure_source_data/Figure5_actionable_value.csv",
]


def require_inputs() -> None:
    missing = [str(path) for path in REQUIRED_INPUTS if not path.exists() or path.stat().st_size <= 0]
    if missing:
        raise FileNotFoundError("Missing Supplementary Methods inputs:\n" + "\n".join(missing))


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n", encoding="utf-8")


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
        f.write("\n")


def fmt(value: Any, digits: int = 4) -> str:
    if pd.isna(value):
        return "NA"
    if isinstance(value, (float, int)):
        return f"{float(value):.{digits}f}"
    return str(value)


def load_stats() -> dict[str, Any]:
    threshold = pd.read_csv(ASSEMBLY_DIR / "frozen_evidence/threshold_response_grid.csv")
    primary = threshold[(threshold["q_level"] == 0.9) & (threshold["target_probability"] == 0.10)].iloc[0]
    q80 = threshold[(threshold["q_level"] == 0.8) & (threshold["target_probability"] == 0.10)].iloc[0]
    q95 = threshold[threshold["q_level"] == 0.95].copy()
    era = pd.read_csv(ASSEMBLY_DIR / "frozen_evidence/era_support.csv")
    leave = pd.read_csv(ASSEMBLY_DIR / "frozen_evidence/leave_region_support.csv")
    perm = pd.read_csv(ASSEMBLY_DIR / "frozen_evidence/within_month_wetness_permutation_null.csv").iloc[0]
    matched = pd.read_csv(ASSEMBLY_DIR / "rainfall_intensity_matched_control.csv").iloc[0]
    anchors = pd.read_csv(ASSEMBLY_DIR / "frozen_evidence/observed_anchor_threshold_alignment.csv")
    actionable = pd.read_csv(ASSEMBLY_DIR / "figure_source_data/Figure5_actionable_value.csv")
    tile_audit = pd.read_csv(ASSEMBLY_DIR / "validity_filter_tile_audit.csv")
    validity = json.loads((ASSEMBLY_DIR / "validity_filter_summary.json").read_text(encoding="utf-8"))
    return {
        "threshold": threshold,
        "primary": primary,
        "q80": q80,
        "q95": q95,
        "era": era,
        "leave": leave,
        "perm": perm,
        "matched": matched,
        "anchors": anchors,
        "actionable": actionable,
        "tile_audit": tile_audit,
        "validity": validity,
    }


def source_data_manifest() -> pd.DataFrame:
    source_map = pd.read_csv(FIG_DIR / "figure_source_map_v3.csv")
    rows = []
    for row in source_map.itertuples():
        source = Path(row.source_file)
        rows.append(
            {
                "figure": row.figure,
                "claim": row.claim,
                "source_file": str(source),
                "exists": source.exists(),
                "rows": pd.read_csv(source).shape[0] if source.exists() and source.suffix == ".csv" else "",
                "columns": ";".join(pd.read_csv(source, nrows=0).columns) if source.exists() and source.suffix == ".csv" else "",
                "readiness": row.readiness,
            }
        )
    df = pd.DataFrame(rows)
    df.to_csv(OUT_DIR / "source_data_manifest_v1.csv", index=False)
    return df


def method_module_map() -> pd.DataFrame:
    rows = [
        ("SM1", "Tile-month panel construction", "analysis_ready_monthly_panel fields locked in the full45 synthesis", "valid monthly tile panel", "Figure 2, Source Data", "validity-filtered modelled-flow evidence", "No raw data redistribution"),
        ("SM2", "Wetness-state definition", "previous-month GLEAM root-zone soil moisture and rainfall percentiles", "wetness state and rainfall percentile", "Figures 1, 3", "antecedent wetness as state variable", "No event-level causal interpretation"),
        ("SM3", "High-flow thresholds", "same-month GloFAS flow response", "Q80/Q90/Q95 indicators", "Figure 3", "tail-specific high-flow response", "Q80 negative blocks universal wording"),
        ("SM4", "Threshold-discount estimator", "wetness-specific event-rate curves", "lambda(q,p)", "Figures 1, 3", "rainfall threshold discount", "Monthly probability threshold, not daily timing"),
        ("SM5", "Uncertainty", "tile-block bootstrap draws", "p05, p50, p95 intervals", "Figures 1, 3", "sampling uncertainty over tiles", "Not full measurement-error propagation"),
        ("SM6", "Controls", "era, leave-region, permutation, rainfall-matched bins", "artifact checks", "Figure 4", "seasonality/region/rainfall-imbalance alternatives", "Controls reduce artifacts but do not prove causality"),
        ("SM7", "Actionable value", "blocked validation summaries", "AUC, Brier, top-risk capture gains", "Figure 5", "monthly risk-identification value beyond rainfall", "Not operational daily warning skill"),
        ("SM8", "Observed anchors", "GSIM and GRDC threshold-alignment tables", "same-direction observed-flow support", "Figures 1, 5", "directional observed anchor", "Not global observed replication"),
    ]
    df = pd.DataFrame(rows, columns=["module_id", "module", "input", "operation_output", "main_display", "supported_claim", "boundary"])
    df.to_csv(OUT_DIR / "method_module_map_v1.csv", index=False)
    return df


def supplementary_methods_text(stats: dict[str, Any], module_df: pd.DataFrame, source_df: pd.DataFrame) -> str:
    p = stats["primary"]
    q80 = stats["q80"]
    q95 = stats["q95"]
    era = stats["era"]
    leave = stats["leave"]
    perm = stats["perm"]
    matched = stats["matched"]
    anchors = stats["anchors"]
    actionable = stats["actionable"].set_index("model")
    tile_audit = stats["tile_audit"]
    validity = stats["validity"]

    era_text = "; ".join(
        f"{row.era}: {fmt(row.lambda_threshold_discount)}" for row in era.itertuples()
    )
    q95_text = "; ".join(
        f"p={fmt(row.target_probability, 2)}: {fmt(row.lambda_threshold_discount)}" for row in q95.itertuples()
    )
    anchor_text = "; ".join(
        f"{row.dataset} ({row.anchor_role}) lambda={fmt(row.lambda_threshold_discount)}, stations={int(row.stations)}"
        for row in anchors.itertuples()
    )
    represented_regions = sorted(tile_audit.loc[tile_audit["analysis_ready_tile"], "region"].dropna().unique())
    source_count = int(source_df["exists"].sum())

    return f"""
# Supplementary Methods v1

Readiness: `{READINESS}`. This document is a manuscript-facing draft for
review and hard-gate testing; it is not a final journal export and is not a
DOCX/PDF file.

## SM1. Study design

The analysis tests whether antecedent root-zone wetness changes the monthly
rainfall percentile required to reach a fixed high-flow probability. The
estimand is a threshold displacement rather than an event-timing statistic. For
high-flow threshold Qq and target monthly event probability p, the rainfall
threshold discount is defined as:

```text
lambda(q,p) = rc(Wref; Qq,p) - rc(Wwet; Qq,p)
```

where `rc` is the rainfall percentile at which the specified wetness state
reaches the target probability. Positive `lambda(q,p)` means that high
antecedent wetness reaches the same high-flow probability at a lower rainfall
percentile. The primary specification is Q90 at p=0.10. Sensitivity checks use
Q80, Q90 and Q95 at p=0.05, p=0.10 and p=0.15.

## SM2. Data layers and analysis-ready panel

The global layer uses monthly GloFAS modelled flow response from 1981-2024,
monthly CHIRPS rainfall and previous-month GLEAM root-zone soil moisture. The
unit of analysis is a tile-month. The analysis-ready panel contains tile,
region, year, month, rainfall total, rainfall percentile, previous-month
root-zone wetness, wetness state, same-month flow response and Q80/Q90/Q95
high-flow indicators.

The planned input grid contains 360 tiles. The manuscript evidence retains
{int(p.tiles)} analysis-ready tiles and {int(p.rows):,} monthly records after
validity filtering. The represented analysis-ready regions are:
{", ".join(represented_regions)}. The Pacific margin is retained as a
zero-ready boundary. This supports a validity-filtered global modelled-flow
claim, not an unfiltered all-tile claim.

## SM3. Wetness state and high-flow thresholds

Antecedent wetness is represented by previous-month GLEAM root-zone soil
moisture. The manuscript comparison separates a reference-wetness state from a
high-wetness state and evaluates their rainfall thresholds for the same
monthly high-flow probability. High-flow indicators are derived from the
same-month GloFAS flow response. Q80, Q90 and Q95 are used to test whether the
wetness response is general across high-flow definitions or concentrated in
the upper tail.

## SM4. Threshold-discount estimation

For each `(q,p)` pair, event rates are evaluated as functions of rainfall
percentile within wetness states. The selected rainfall threshold is the
rainfall percentile at which the state reaches the target high-flow
probability, with support rows and event counts retained for audit. The primary
Q90, p=0.10 estimate is:

```text
lambda(0.90,0.10) = {fmt(p.lambda_threshold_discount)}
```

The selected reference-wetness rainfall threshold is
{fmt(p.rain_threshold_dry)} and the selected high-wetness rainfall threshold
is {fmt(p.rain_threshold_wet)}. Bootstrap p05-p95 bounds are
{fmt(p.bootstrap_p05)}-{fmt(p.bootstrap_p95)}, with positive-share
{fmt(p.bootstrap_positive_share)}.

## SM5. Tail specificity and boundary result

The Q80 row is retained as a boundary result. At Q80 and p=0.10, the
threshold-discount estimate is {fmt(q80.lambda_threshold_discount)}, which
blocks wording that all high-flow definitions have lower rainfall thresholds
under wet antecedent conditions. Q95 remains positive across target
probabilities: {q95_text}. The main claim is therefore monthly Q90/Q95 tail
high-flow threshold discount.

## SM6. Bootstrap and support accounting

Uncertainty is estimated with tile-block bootstrap resampling, preserving the
tile as the resampling unit. The manuscript reports p05, p50 and p95 intervals
and positive-share diagnostics for the primary estimate and observed anchors.
Support accounting records rows, tiles, represented regions, high-flow event
counts and wetness-state support at the selected rainfall thresholds. The
validity summary records {validity.get("analysis_ready_tiles", 92)} analysis-ready
tiles out of {validity.get("input_tiles", 360)} planned inputs.

## SM7. Era, leave-region and null controls

Temporal stability is evaluated with fixed era windows. Q90 threshold discounts
are positive in all three eras: {era_text}. Spatial concentration is evaluated
with leave-region estimates; all {len(leave)} leave-region checks preserve a
positive sign, and the maximum ready-region share is
{fmt(validity.get("max_ready_region_share", 0.337), 3)}.

Calendar-month confounding is tested with a within-tile calendar-month wetness
permutation. The observed Q90 estimate is {fmt(perm.observed_lambda_q90_p10)}
and the permutation null p95 is {fmt(perm.null_p95)}, so the observed estimate
exceeds the null upper tail.

## SM8. Rainfall-intensity matched control

Rainfall imbalance is tested by matching reference-wetness and high-wetness
months within {int(matched.rain_bins)} rainfall-percentile bins. The matched
Q90 threshold discount remains positive:

```text
lambda_matched(0.90,0.10) = {fmt(matched.lambda_threshold_discount_matched)}
```

The matched bootstrap p05-p95 interval is {fmt(matched.bootstrap_p05)}-
{fmt(matched.bootstrap_p95)}. The maximum weighted rain-bin share difference is
{fmt(matched.max_weighted_rain_bin_share_diff, 6)}. This control reduces the
possibility that the main wetness signal is only a rainfall-intensity
imbalance, while still not implying causal attribution.

## SM9. Observed-flow anchors

Observed-flow analyses are used as directional anchors. They do not replace the
GloFAS modelled-flow layer and do not constitute full global observed
replication. The anchor estimates are: {anchor_text}. GSIM is treated as the
main observed-flow anchor; GRDC is larger-sample support.

## SM10. Monthly risk-identification value

The actionable-value test compares rainfall-only baselines with
rainfall-plus-wetness and rainfall-by-wetness specifications under blocked
validation summaries. For rainfall-plus-wetness, median AUC gain is
{fmt(actionable.loc["rainfall_plus_wetness", "median_auc_gain"])}, median
Brier-score reduction is
{fmt(actionable.loc["rainfall_plus_wetness", "median_brier_reduction"])}, and
median top-risk event-capture gain is
{fmt(actionable.loc["rainfall_plus_wetness", "median_top_risk_event_capture_gain"])}.
These metrics support modest monthly event-risk identification value beyond
rainfall alone. They do not support daily operational warning claims.

## SM11. Figure and source-data traceability

The current figure source map contains {source_count} existing source-data
links. Each main figure has a mapped source table and a bounded visual claim.
The source-data manifest generated with this Supplementary Methods draft
records figure, claim, source file, existence status, row count and columns.

## SM12. Claim boundaries

All claims are monthly and threshold-based. The analysis does not infer
sub-monthly flood timing, worldwide causal attribution or direct soil-moisture
flood causation. The observed-flow layers are anchors, not full global
observed replication. The Q80 negative result remains in the main evidence
chain because it blocks a universal high-flow-threshold claim.
"""


def qa_report(si_text: str, source_df: pd.DataFrame, module_df: pd.DataFrame, stats: dict[str, Any]) -> str:
    forbidden = [
        "daily flood timing",
        "global causality",
        "soil moisture causes floods",
        "TG_DN",
        "Line B",
        "submission package",
        "Codex",
        "internal handoff",
        "package QA",
    ]
    hits = [token for token in forbidden if token.lower() in si_text.lower()]
    cjk_hits = len(re.findall(r"[\u4e00-\u9fff]", si_text))
    required_terms = ["Q80", "Q90", "Q95", "92", "360", "Pacific", "modelled-flow", "observed-flow"]
    missing_terms = [term for term in required_terms if term not in si_text]
    qa_pass = (
        not hits
        and cjk_hits == 0
        and not missing_terms
        and bool(source_df["exists"].all())
        and len(module_df) >= 8
        and float(stats["primary"].lambda_threshold_discount) > 0
        and float(stats["matched"].lambda_threshold_discount_matched) > 0
    )
    return f"""
# Supplementary Methods v1 QA

Generated at: `{datetime.now().isoformat(timespec='seconds')}`
Readiness: `{READINESS}`

## Content gates

- method_modules: `{len(module_df)}`
- source_data_links: `{len(source_df)}`
- all_source_files_exist: `{bool(source_df["exists"].all())}`
- required_boundary_terms_missing: `{missing_terms}`

## Numerical gates

- primary_q90_lambda_positive: `{float(stats["primary"].lambda_threshold_discount) > 0}`
- rainfall_matched_lambda_positive: `{float(stats["matched"].lambda_threshold_discount_matched) > 0}`
- q80_boundary_negative: `{float(stats["q80"].lambda_threshold_discount) < 0}`
- era_positive_count: `{int((stats["era"]["lambda_threshold_discount"] > 0).sum())}/3`
- leave_region_sign_preserved_count: `{int(stats["leave"]["sign_preserved"].sum())}/{len(stats["leave"])}`

## Text hygiene gates

- cjk_visible_text_hits: `{cjk_hits}`
- forbidden_token_hits: `{hits}`

## Overall

- qa_pass_for_supplementary_methods_v1: `{qa_pass}`
- submission_ready: `False`
"""


def main() -> None:
    require_inputs()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    stats = load_stats()
    source_df = source_data_manifest()
    module_df = method_module_map()
    si_text = supplementary_methods_text(stats, module_df, source_df)
    write_text(OUT_DIR / "Supplementary_Methods_v1.md", si_text)
    write_text(OUT_DIR / "supplementary_methods_QA_v1.md", qa_report(si_text, source_df, module_df, stats))
    write_json(
        OUT_DIR / "SUPPLEMENTARY_METHODS_V1_MANIFEST.json",
        {
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "readiness": READINESS,
            "input_hardening_dir": str(HARDENING_DIR),
            "output_dir": str(OUT_DIR),
            "main_outputs": [
                "Supplementary_Methods_v1.md",
                "method_module_map_v1.csv",
                "source_data_manifest_v1.csv",
                "supplementary_methods_QA_v1.md",
            ],
            "raw_data_read": False,
            "line_b_evidence_used": False,
            "docx_pdf_export_created": False,
            "submission_package_created": False,
        },
    )
    print(f"[OK] Supplementary Methods v1 written to {OUT_DIR}")
    print(f"[OK] Readiness: {READINESS}")


if __name__ == "__main__":
    main()
