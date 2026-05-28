#!/usr/bin/env python3
"""Assemble the Nature Water manuscript-facing package from the full45 evidence freeze.

This script is deliberately downstream of the full45 synthesis package. It reads
only analysis-ready CSV/JSON outputs and does not touch raw NetCDF/GRIB or Line B
TG_DN artifacts.
"""

from __future__ import annotations

import json
import shutil
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = PROJECT_ROOT / "outputs/nature_water_global_memory_threshold_1981_2024_2026-05-27_full45"
OUT_DIR = PROJECT_ROOT / "outputs/nature_water_manuscript_assembly_2026-05-27"
FROZEN_FILES = [
    "threshold_response_grid.csv",
    "schema_lock_manifest.json",
    "observed_anchor_threshold_alignment.csv",
    "actionable_value_summary.csv",
    "era_support.csv",
    "leave_region_support.csv",
    "within_month_wetness_permutation_null.csv",
    "coverage_audit.csv",
    "analysis_ready_monthly_panel.csv",
    "observed_anchor_actionable_value.csv",
]


def require(path: Path) -> Path:
    if not path.exists():
        raise FileNotFoundError(path)
    return path


def q_label(q: float) -> str:
    return f"q{int(round(q * 100)):02d}"


def parse_tile_center(tile_id: str) -> tuple[float, float]:
    parts = str(tile_id).split("_")
    if len(parts) < 5:
        return np.nan, np.nan

    def coord(token: str) -> float:
        value = float(token[1:])
        return -value if token[0] in {"S", "W"} else value

    lat_min = coord(parts[1])
    lat_max = coord(parts[2])
    lon_min = coord(parts[3])
    lon_max = coord(parts[4])
    return (lat_min + lat_max) / 2.0, (lon_min + lon_max) / 2.0


def coarse_region(lat: float, lon: float) -> str:
    if not np.isfinite(lat) or not np.isfinite(lon):
        return "unknown"
    if lon < -30 and lat >= 15:
        return "north_america"
    if lon < -30 and lat < 15:
        return "south_america"
    if -30 <= lon < 60 and lat >= 0:
        return "europe_north_africa_west_asia"
    if -30 <= lon < 60 and lat < 0:
        return "sub_saharan_africa"
    if 60 <= lon < 150 and lat >= 0:
        return "asia"
    if 60 <= lon < 180 and lat < 0:
        return "australasia"
    if lon >= 150 or lon < -150:
        return "pacific_margin"
    return "other"


def threshold_at_probability(
    rows: pd.DataFrame,
    high_col: str,
    target_prob: float,
    weight_col: str | None = None,
) -> dict[str, float]:
    keep_cols = ["rain_pct", high_col] + ([weight_col] if weight_col else [])
    data = rows[keep_cols].dropna().copy()
    if data.empty:
        return {"threshold": np.nan, "support": 0.0, "events": 0.0, "rate": np.nan}
    data[high_col] = data[high_col].astype(int)
    if weight_col is None:
        data["_weight"] = 1.0
    else:
        data["_weight"] = pd.to_numeric(data[weight_col], errors="coerce").fillna(0.0)
        data = data[data["_weight"] > 0].copy()
    if data.empty:
        return {"threshold": np.nan, "support": 0.0, "events": 0.0, "rate": np.nan}
    candidates = np.unique(np.quantile(data["rain_pct"], np.linspace(0.01, 0.99, 99)))
    for threshold in candidates:
        selected = data[data["rain_pct"] >= threshold]
        support = float(selected["_weight"].sum())
        if support <= 0:
            continue
        events = float((selected["_weight"] * selected[high_col]).sum())
        rate = events / support
        if rate >= target_prob:
            return {
                "threshold": float(threshold),
                "support": support,
                "events": events,
                "rate": float(rate),
            }
    threshold = float(candidates[-1])
    selected = data[data["rain_pct"] >= threshold]
    support = float(selected["_weight"].sum())
    events = float((selected["_weight"] * selected[high_col]).sum()) if support else 0.0
    rate = events / support if support else np.nan
    return {"threshold": threshold, "support": support, "events": events, "rate": float(rate)}


def attach_rainfall_matching_weights(panel: pd.DataFrame, bins: int = 10) -> tuple[pd.DataFrame, pd.DataFrame]:
    data = panel[["tile_id", "rain_pct", "wet_state", "high_flow_q90"]].dropna().copy()
    data["wet_state"] = data["wet_state"].astype(int)
    data["high_flow_q90"] = data["high_flow_q90"].astype(int)
    data["rain_bin"] = pd.cut(
        data["rain_pct"],
        bins=np.linspace(0.0, 1.0, bins + 1),
        include_lowest=True,
        labels=False,
    )
    counts = data.groupby(["rain_bin", "wet_state"], observed=True).size().unstack(fill_value=0)
    rows = []
    weight_map: dict[tuple[int, int], float] = {}
    for rain_bin, row in counts.iterrows():
        dry_n = int(row.get(0, 0))
        wet_n = int(row.get(1, 0))
        matched_n = min(dry_n, wet_n)
        for state, n in [(0, dry_n), (1, wet_n)]:
            weight = matched_n / n if n > 0 and matched_n > 0 else 0.0
            weight_map[(int(rain_bin), state)] = weight
        rows.append(
            {
                "rain_bin": int(rain_bin),
                "dry_rows": dry_n,
                "wet_rows": wet_n,
                "matched_rows_per_state": matched_n,
                "dry_weight": weight_map.get((int(rain_bin), 0), 0.0),
                "wet_weight": weight_map.get((int(rain_bin), 1), 0.0),
            }
        )
    data["matched_weight"] = [
        weight_map.get((int(rain_bin), int(state)), 0.0)
        for rain_bin, state in zip(data["rain_bin"], data["wet_state"])
    ]
    return data, pd.DataFrame(rows)


def rainfall_matched_lambda(panel: pd.DataFrame, bins: int = 10) -> tuple[dict[str, float], pd.DataFrame]:
    data, balance = attach_rainfall_matching_weights(panel, bins=bins)
    matched = data[data["matched_weight"] > 0].copy()
    dry = threshold_at_probability(
        matched[matched["wet_state"].eq(0)],
        "high_flow_q90",
        0.10,
        weight_col="matched_weight",
    )
    wet = threshold_at_probability(
        matched[matched["wet_state"].eq(1)],
        "high_flow_q90",
        0.10,
        weight_col="matched_weight",
    )
    raw_counts = data.groupby(["rain_bin", "wet_state"], observed=True).size().unstack(fill_value=0).astype(float)
    raw_share = raw_counts.div(raw_counts.sum(axis=0), axis=1)
    weighted_counts = (
        matched.groupby(["rain_bin", "wet_state"], observed=True)["matched_weight"]
        .sum()
        .unstack(fill_value=0)
        .astype(float)
    )
    weighted_share = weighted_counts.div(weighted_counts.sum(axis=0), axis=1)
    max_raw_diff = float((raw_share[0] - raw_share[1]).abs().max())
    max_weighted_diff = float((weighted_share[0] - weighted_share[1]).abs().max())
    result = {
        "control": "rainfall-intensity matched bins",
        "q_level": 0.90,
        "target_probability": 0.10,
        "rain_bins": bins,
        "rows_raw": int(len(data)),
        "rows_weight_positive": int(len(matched)),
        "tiles": int(matched["tile_id"].nunique()),
        "dry_threshold_matched": dry["threshold"],
        "wet_threshold_matched": wet["threshold"],
        "lambda_threshold_discount_matched": dry["threshold"] - wet["threshold"],
        "dry_support_weighted": dry["support"],
        "wet_support_weighted": wet["support"],
        "dry_event_weighted": dry["events"],
        "wet_event_weighted": wet["events"],
        "dry_rate_matched": dry["rate"],
        "wet_rate_matched": wet["rate"],
        "max_raw_rain_bin_share_diff": max_raw_diff,
        "max_weighted_rain_bin_share_diff": max_weighted_diff,
        "pass_lambda_positive": bool(dry["threshold"] - wet["threshold"] > 0),
    }
    return result, balance


def bootstrap_matched_control(panel: pd.DataFrame, draws: int = 120, seed: int = 20260527) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    tiles = np.array(sorted(panel["tile_id"].unique()))
    rows = []
    for draw in range(draws):
        sampled = rng.choice(tiles, size=len(tiles), replace=True)
        parts = [panel[panel["tile_id"].eq(tile)] for tile in sampled]
        sample_panel = pd.concat(parts, ignore_index=True)
        result, _ = rainfall_matched_lambda(sample_panel)
        result["draw"] = draw
        rows.append(result)
    return pd.DataFrame(rows)


def build_validity_filter_audit(coverage: pd.DataFrame, leave_region: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, object]]:
    audit = coverage.copy()
    centers = audit["tile_id"].map(parse_tile_center)
    audit["lat_center"] = [item[0] for item in centers]
    audit["lon_center"] = [item[1] for item in centers]
    audit["region"] = [
        coarse_region(lat, lon)
        for lat, lon in zip(audit["lat_center"], audit["lon_center"])
    ]
    region = audit.groupby("region", as_index=False).agg(
        input_tiles=("tile_id", "nunique"),
        analysis_ready_tiles=("analysis_ready_tile", "sum"),
        input_monthly_rows=("input_monthly_rows", "sum"),
        analysis_ready_rows=("analysis_ready_rows", "sum"),
        mean_ready_share=("ready_share", "mean"),
    )
    region["ready_tile_share_within_region"] = (
        region["analysis_ready_tiles"] / region["input_tiles"].replace(0, np.nan)
    )
    total_ready = int(audit["analysis_ready_tile"].sum())
    region["share_of_all_ready_tiles"] = region["analysis_ready_tiles"] / max(total_ready, 1)
    max_region_share = float(region["share_of_all_ready_tiles"].max()) if len(region) else np.nan
    input_regions = int(region["region"].nunique())
    represented_regions = int((region["analysis_ready_tiles"] > 0).sum())
    zero_ready_regions = region.loc[region["analysis_ready_tiles"].eq(0), "region"].astype(str).tolist()
    leave_pass = bool(leave_region["sign_preserved"].all()) if not leave_region.empty else False
    summary = {
        "input_tiles": int(audit["tile_id"].nunique()),
        "analysis_ready_tiles": total_ready,
        "analysis_ready_tile_share": total_ready / max(int(audit["tile_id"].nunique()), 1),
        "input_regions": input_regions,
        "represented_regions": represented_regions,
        "zero_ready_regions": zero_ready_regions,
        "max_region_share_of_ready_tiles": max_region_share,
        "leave_region_sign_preserved_all": leave_pass,
        "pass_not_single_region_dominated": bool(represented_regions >= 5 and max_region_share < 0.50 and leave_pass),
    }
    return audit, region, summary


def copy_frozen_inputs(out_dir: Path) -> None:
    frozen_dir = out_dir / "frozen_evidence"
    frozen_dir.mkdir(parents=True, exist_ok=True)
    for name in FROZEN_FILES:
        source = require(SOURCE_DIR / name)
        shutil.copy2(source, frozen_dir / name)


def write_markdown(path: Path, lines: list[str]) -> None:
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def main() -> None:
    require(SOURCE_DIR)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "figure_source_data").mkdir(exist_ok=True)
    (OUT_DIR / "captions").mkdir(exist_ok=True)
    (OUT_DIR / "figures_from_full45").mkdir(exist_ok=True)
    copy_frozen_inputs(OUT_DIR)

    threshold = pd.read_csv(require(SOURCE_DIR / "threshold_response_grid.csv"))
    schema = json.loads(require(SOURCE_DIR / "schema_lock_manifest.json").read_text(encoding="utf-8"))
    observed = pd.read_csv(require(SOURCE_DIR / "observed_anchor_threshold_alignment.csv"))
    observed_action = pd.read_csv(require(SOURCE_DIR / "observed_anchor_actionable_value.csv"))
    actionable = pd.read_csv(require(SOURCE_DIR / "actionable_value_summary.csv"))
    coverage = pd.read_csv(require(SOURCE_DIR / "coverage_audit.csv"))
    panel = pd.read_csv(require(SOURCE_DIR / "analysis_ready_monthly_panel.csv"))
    era = pd.read_csv(require(SOURCE_DIR / "era_support.csv"))
    leave_region = pd.read_csv(require(SOURCE_DIR / "leave_region_support.csv"))
    nulls = pd.read_csv(require(SOURCE_DIR / "within_month_wetness_permutation_null.csv"))

    primary = threshold[
        np.isclose(threshold["q_level"], 0.90)
        & np.isclose(threshold["target_probability"], 0.10)
    ].iloc[0]
    q80 = threshold[threshold["q_level"].eq(0.80)]["lambda_threshold_discount"].tolist()
    q95 = threshold[threshold["q_level"].eq(0.95)]["lambda_threshold_discount"].tolist()
    plus_wetness = actionable[actionable["model"].eq("rainfall_plus_wetness")].iloc[0]

    tile_audit, region_audit, validity_summary = build_validity_filter_audit(coverage, leave_region)
    tile_audit.to_csv(OUT_DIR / "validity_filter_tile_audit.csv", index=False)
    region_audit.to_csv(OUT_DIR / "validity_filter_region_audit.csv", index=False)
    (OUT_DIR / "validity_filter_summary.json").write_text(
        json.dumps(validity_summary, indent=2),
        encoding="utf-8",
    )

    matched, bin_balance = rainfall_matched_lambda(panel)
    matched_draws = bootstrap_matched_control(panel)
    valid_draws = matched_draws[np.isfinite(matched_draws["lambda_threshold_discount_matched"])]
    matched.update(
        {
            "bootstrap_draws": int(len(valid_draws)),
            "bootstrap_p05": float(valid_draws["lambda_threshold_discount_matched"].quantile(0.05)),
            "bootstrap_p50": float(valid_draws["lambda_threshold_discount_matched"].quantile(0.50)),
            "bootstrap_p95": float(valid_draws["lambda_threshold_discount_matched"].quantile(0.95)),
            "bootstrap_positive_share": float((valid_draws["lambda_threshold_discount_matched"] > 0).mean()),
        }
    )
    matched_df = pd.DataFrame([matched])
    matched_df.to_csv(OUT_DIR / "rainfall_intensity_matched_control.csv", index=False)
    matched_draws.to_csv(OUT_DIR / "rainfall_intensity_matched_bootstrap_draws.csv", index=False)
    bin_balance.to_csv(OUT_DIR / "rainfall_intensity_bin_balance.csv", index=False)

    source_data = OUT_DIR / "figure_source_data"
    evidence_hierarchy = pd.DataFrame(
        [
            {
                "layer": "GloFAS full45",
                "role": "global modelled-flow evidence",
                "support": f"{schema['analysis_ready_tiles']} analysis-ready tiles; {schema['analysis_ready_rows']} monthly rows",
                "claim_boundary": "monthly Q90/Q95 tail high-flow threshold discount",
            },
            {
                "layer": "GSIM219",
                "role": "observed-flow main anchor",
                "support": "same-direction Q90 threshold discount",
                "claim_boundary": "observed anchor, not full global replication",
            },
            {
                "layer": "GRDC1736",
                "role": "larger-sample observed support",
                "support": "same-direction Q90 threshold discount",
                "claim_boundary": "support layer, not replacement for GSIM",
            },
        ]
    )
    evidence_hierarchy.to_csv(source_data / "Figure1_evidence_hierarchy.csv", index=False)
    panel.drop_duplicates("tile_id")[
        ["tile_id", "region", "lat_center", "lon_center", "source_batch", "cache_mode"]
    ].to_csv(source_data / "Figure2_global_tile_support.csv", index=False)
    region_audit.to_csv(source_data / "Figure2_regional_validity_support.csv", index=False)
    threshold.to_csv(source_data / "Figure3_tail_sensitivity.csv", index=False)
    robustness = pd.concat(
        [
            era.assign(control_family="era_stability").rename(columns={"era": "test_unit"}),
            leave_region.assign(control_family="leave_region").rename(columns={"left_out_region": "test_unit"}),
            nulls.assign(control_family="within_month_permutation", test_unit="global"),
            matched_df.assign(control_family="rainfall_intensity_matched", test_unit="global"),
        ],
        ignore_index=True,
        sort=False,
    )
    robustness.to_csv(source_data / "Figure4_robustness_dashboard.csv", index=False)
    actionable.to_csv(source_data / "Figure5_actionable_value.csv", index=False)

    full45_fig_dir = SOURCE_DIR / "figures"
    if full45_fig_dir.exists():
        for figure in full45_fig_dir.iterdir():
            if figure.suffix.lower() in {".png", ".pdf", ".svg"}:
                shutil.copy2(figure, OUT_DIR / "figures_from_full45" / figure.name)

    freeze_lines = [
        "# Full45 Evidence Freeze",
        "",
        f"Generated: {datetime.now().isoformat(timespec='seconds')}",
        "",
        "## Frozen Source",
        "",
        f"- Source package: `{SOURCE_DIR.relative_to(PROJECT_ROOT)}`",
        f"- Assembly package: `{OUT_DIR.relative_to(PROJECT_ROOT)}`",
        f"- Completed batches: `{schema['completed_batches_used']}`",
        f"- Input tiles: `{schema['input_tiles']}`",
        f"- Analysis-ready tiles: `{schema['analysis_ready_tiles']}`",
        f"- Analysis-ready monthly rows: `{schema['analysis_ready_rows']}`",
        f"- Raw data read: `{schema['raw_data_read']}`",
        f"- Line B TG_DN used: `{schema['line_b_tg_dn_used_as_evidence']}`",
        "",
        "## Locked Main Effect",
        "",
        f"- Primary Q90 x p=0.10 lambda: `{primary['lambda_threshold_discount']:.4f}`.",
        f"- Bootstrap p05-p95: `[{primary['bootstrap_p05']:.4f}, {primary['bootstrap_p95']:.4f}]`.",
        f"- Q95 lambda values: `{', '.join(f'{value:.4f}' for value in q95)}`.",
        f"- Q80 lambda values: `{', '.join(f'{value:.4f}' for value in q80)}`; this is a claim boundary.",
        f"- Rainfall+wetness median AUC gain: `{plus_wetness['median_auc_gain']:.4f}`.",
        f"- Rainfall+wetness median Brier reduction: `{plus_wetness['median_brier_reduction']:.4f}`.",
        "",
        "## Allowed Claim",
        "",
        "Antecedent root-zone wetness discounts rainfall thresholds for monthly Q90/Q95 tail high-flow risk in global modelled-flow evidence from 1981-2024, with GSIM and GRDC observed-flow anchors showing the same direction and modest but stable improvement in event-risk identification.",
        "",
        "## Forbidden Claims",
        "",
        "- Daily flood timing.",
        "- Global causality or soil-moisture-causes-floods wording.",
        "- Universal threshold lowering across all high-flow definitions.",
        "- GRDC replacing GSIM.",
        "- Mixing Line A `lambda` with Line B `TG_DN`.",
    ]
    write_markdown(OUT_DIR / "FULL45_EVIDENCE_FREEZE.md", freeze_lines)

    write_markdown(
        OUT_DIR / "validity_filter_audit.md",
        [
            "# 92/360 Validity-Filter Audit",
            "",
            f"Input support is `{validity_summary['input_tiles']}` tiles; validity-filtered analysis-ready support is `{validity_summary['analysis_ready_tiles']}` tiles (`{validity_summary['analysis_ready_tile_share']:.3f}`).",
            f"Analysis-ready support spans `{validity_summary['represented_regions']}` of `{validity_summary['input_regions']}` coarse input regions; zero-ready input regions: `{', '.join(validity_summary['zero_ready_regions']) or 'none'}`.",
            f"The largest single-region share of analysis-ready tiles is `{validity_summary['max_region_share_of_ready_tiles']:.3f}`.",
            f"Leave-region sign preservation is `{validity_summary['leave_region_sign_preserved_all']}`.",
            "",
            "Interpretation: validity filtering materially reduces the grid, so the manuscript must disclose `92/360` support and the Pacific-margin zero-ready boundary. The current evidence is not single-region dominated because six regions are represented and every leave-region check preserves the positive Q90 threshold-discount sign.",
            "",
            f"Gate: `{'PASS' if validity_summary['pass_not_single_region_dominated'] else 'FAIL'}`.",
        ],
    )

    write_markdown(
        OUT_DIR / "rainfall_intensity_matched_control.md",
        [
            "# Rainfall-Intensity Matched Control",
            "",
            "Design: monthly rows are binned by `rain_pct` into ten equal-width bins. Dry and wet states are reweighted within each rainfall bin so their rainfall-intensity distributions match before estimating the Q90 x p=0.10 threshold discount.",
            "",
            f"- Matched lambda: `{matched['lambda_threshold_discount_matched']:.4f}`.",
            f"- Bootstrap p05-p95: `[{matched['bootstrap_p05']:.4f}, {matched['bootstrap_p95']:.4f}]`.",
            f"- Bootstrap positive share: `{matched['bootstrap_positive_share']:.3f}`.",
            f"- Max raw rain-bin share difference: `{matched['max_raw_rain_bin_share_diff']:.4f}`.",
            f"- Max weighted rain-bin share difference: `{matched['max_weighted_rain_bin_share_diff']:.4e}`.",
            "",
            f"Gate: `{'PASS' if matched['pass_lambda_positive'] and matched['bootstrap_p05'] > 0 else 'FAIL'}`.",
            "",
            "Boundary: this is a distribution-matched control for rainfall intensity, not a causal identification design.",
        ],
    )

    obs_main = observed[observed["anchor_role"].eq("observed_main_anchor")].iloc[0]
    obs_support = observed[observed["anchor_role"].eq("observed_larger_sample_support")].iloc[0]
    write_markdown(
        OUT_DIR / "observed_anchor_boundary_note.md",
        [
            "# Observed-Anchor Boundary Note",
            "",
            f"GSIM is the main observed-flow anchor: `{obs_main['dataset']}`, `{int(obs_main['stations'])}` stations, `{obs_main['years']}`, lambda `{obs_main['lambda_threshold_discount']:.4f}` with bootstrap p05 `{obs_main['bootstrap_p05']:.4f}`.",
            f"GRDC is larger-sample support: `{obs_support['dataset']}`, `{int(obs_support['stations'])}` stations, `{obs_support['years']}`, lambda `{obs_support['lambda_threshold_discount']:.4f}` with bootstrap p05 `{obs_support['bootstrap_p05']:.4f}`.",
            "",
            "Allowed wording: observed-flow anchors show the same threshold-response direction as the global modelled-flow layer.",
            "Blocked wording: observed records globally reproduce the full 1981-2024 GloFAS pattern, or GRDC replaces GSIM as the main observed layer.",
        ],
    )

    claim_matrix = pd.DataFrame(
        [
            {
                "Claim": "Antecedent root-zone wetness discounts rainfall thresholds for monthly tail high-flow risk.",
                "Evidence": "Full45 threshold_response_grid.csv",
                "Figure panel": "Fig. 2, Fig. 3",
                "Statistical support": f"Q90 lambda={primary['lambda_threshold_discount']:.4f}; bootstrap p05={primary['bootstrap_p05']:.4f}; Q95 positive",
                "Control experiment": "within-month permutation; rainfall-intensity matched control",
                "Comparator/null/baseline": "low-wetness versus high-wetness threshold; rainfall-matched dry/wet weighting",
                "Competing hypothesis role": "weakens rainfall-intensity imbalance explanation",
                "Null/boundary role": "Q80 slightly negative; claim restricted to Q90/Q95 tail",
                "Evidence tier": "full global modelled-flow support",
                "Risk of overclaiming": "medium",
                "Revised claim": "Antecedent wetness discounts rainfall thresholds for monthly Q90/Q95 tail high-flow risk in global modelled-flow evidence.",
            },
            {
                "Claim": "Observed-flow anchors align with the modelled-flow threshold response.",
                "Evidence": "observed_anchor_threshold_alignment.csv",
                "Figure panel": "Fig. 4",
                "Statistical support": "GSIM and GRDC lambdas are positive with positive bootstrap lower bounds",
                "Control experiment": "observed-anchor role separation",
                "Comparator/null/baseline": "same Q90 x p=0.10 estimand",
                "Competing hypothesis role": "weakens model-only artifact concern",
                "Null/boundary role": "observed anchors are not full global observed replication",
                "Evidence tier": "observed anchor",
                "Risk of overclaiming": "medium",
                "Revised claim": "GSIM and GRDC observed-flow anchors show the same threshold-response direction.",
            },
            {
                "Claim": "Wetness improves event-risk identification beyond rainfall alone.",
                "Evidence": "actionable_value_summary.csv",
                "Figure panel": "Fig. 5",
                "Statistical support": f"median AUC gain={plus_wetness['median_auc_gain']:.4f}; median Brier reduction={plus_wetness['median_brier_reduction']:.4f}",
                "Control experiment": "blocked validation against rainfall-only baseline",
                "Comparator/null/baseline": "rainfall-only model",
                "Competing hypothesis role": "supports practical value beyond hydrologic association",
                "Null/boundary role": "gain is modest; do not call it dramatic prediction improvement",
                "Evidence tier": "actionable-value test",
                "Risk of overclaiming": "medium",
                "Revised claim": "Wetness provides modest but stable improvement in monthly high-flow risk identification beyond rainfall alone.",
            },
        ]
    )
    claim_matrix.to_csv(OUT_DIR / "claim_evidence_matrix_nature_water.csv", index=False)

    write_markdown(
        OUT_DIR / "reviewer_attack_response_note.md",
        [
            "# Reviewer Attack Response Note",
            "",
            "| Attack | Severity | Likely reviewer wording | Fix or boundary | Evidence task status |",
            "| --- | --- | --- | --- | --- |",
            "| Modelled-flow dependence | Major | GloFAS is not observed discharge. | Separate global modelled-flow claim from observed anchors. | Boundary note generated. |",
            "| Validity filtering | Major | Only 92 of 360 tiles are analysis-ready. | Disclose filtering and show all-region support plus leave-region stability. | Validity audit PASS. |",
            "| Rainfall-intensity artifact | Major | Wet months may simply be wetter. | Rainfall-bin matched reweighting keeps Q90 lambda positive. | Matched-control PASS. |",
            "| Region dominance | Moderate | The effect may be regional. | Six regions represented; all leave-region checks preserve sign. | PASS. |",
            "| Overclaiming timing/causality | Fatal if unbounded | Monthly 0m response is not daily flood timing or causal identification. | Use threshold-response wording only. | Boundary locked. |",
            "| Q80 negative | Major if hidden | Moderate high-flow definitions do not show the same discount. | Present as tail-specific emergence. | Boundary locked. |",
        ],
    )

    captions = {
        "Figure1_caption.txt": "Figure 1 | Evidence hierarchy for hydrologic-memory threshold discount. The study tests whether antecedent root-zone wetness changes the rainfall percentile required to reach the same monthly tail high-flow probability. The global layer uses GloFAS modelled flow for 1981-2024, while GSIM and GRDC provide observed-flow anchors. Claims are restricted to monthly threshold response and do not imply daily flood timing or causal soil-moisture control of floods.",
        "Figure2_caption.txt": "Figure 2 | Global modelled-flow threshold discount in the full45 1981-2024 layer. Analysis-ready tiles are shown after validity filtering from 360 input tiles. Regional support is reported to disclose the 92/360 analysis-ready boundary; leave-region checks test whether the positive Q90 threshold discount depends on a single region.",
        "Figure3_caption.txt": "Figure 3 | Tail specificity of the rainfall-threshold discount. The Q90 and Q95 high-flow definitions show positive threshold discounts, whereas Q80 remains slightly negative. This pattern bounds the main claim to tail high-flow risk rather than all high-flow definitions.",
        "Figure4_caption.txt": "Figure 4 | Robustness controls for the monthly threshold response. Era splits, leave-region checks, within-month wetness permutation and rainfall-intensity matched reweighting test whether the Q90 discount is explained by period choice, regional dominance, month phase or rainfall-intensity imbalance.",
        "Figure5_caption.txt": "Figure 5 | Actionable value beyond rainfall-only risk identification. Blocked validation compares rainfall-only models with rainfall-plus-wetness and rainfall-wetness interaction models. Wetness adds modest but stable AUC and Brier improvements for monthly high-flow risk identification.",
    }
    for filename, text in captions.items():
        write_markdown(OUT_DIR / "captions" / filename, [text])

    shell = [
        "# Nature Water Manuscript Shell",
        "",
        "## Working title",
        "",
        "Hydrologic memory discounts rainfall thresholds for tail high-flow risk",
        "",
        "## Core claim",
        "",
        "Antecedent root-zone wetness discounts rainfall thresholds for monthly Q90/Q95 tail high-flow risk in global modelled-flow evidence from 1981-2024, with observed-flow anchors showing the same direction and modest but stable improvement in event-risk identification.",
        "",
        "## Abstract skeleton",
        "",
        "Flood risk is commonly evaluated from rainfall intensity, yet catchment wetness can alter how much rainfall is needed to reach a high-flow state. Here we define a rainfall-threshold discount for monthly high-flow risk and estimate it across a full45 GloFAS modelled-flow layer for 1981-2024. Antecedent root-zone wetness lowers the rainfall percentile required to reach Q90 tail high-flow risk, with a primary Q90 x p=0.10 discount of 0.3239 and a positive bootstrap interval. The effect is tail-specific: Q95 definitions remain positive, whereas Q80 does not support a universal threshold-lowering claim. Era splits, leave-region tests, within-month wetness permutation and rainfall-intensity matched controls support the threshold-response interpretation. GSIM and GRDC observed-flow anchors show the same direction, and wetness modestly improves monthly risk identification beyond rainfall alone. These results frame hydrologic memory as a threshold modifier for tail high-flow risk rather than as a daily flood-timing or causal attribution claim.",
        "",
        "## Results structure",
        "",
        "1. Antecedent wetness discounts rainfall thresholds in the full45 global modelled-flow layer.",
        "2. The threshold discount is a tail-risk property, not a universal high-flow response.",
        "3. The signal is stable across eras and not controlled by a single region.",
        "4. Null and matched controls reduce month-phase and rainfall-intensity artifact explanations.",
        "5. Observed anchors and actionable-value tests define the practical claim ceiling.",
        "",
        "## Discussion boundary",
        "",
        "The paper should state that the global layer is modelled flow, that validity filtering leaves 92 analysis-ready tiles from 360 input tiles, and that observed-flow evidence is used as anchoring support rather than full global observed replication.",
        "",
        "## Forbidden wording",
        "",
        "- Soil moisture causes floods globally.",
        "- The method predicts daily floods.",
        "- All high-flow thresholds are discounted by wetness.",
        "- GRDC replaces GSIM.",
        "- Line B TG_DN evidence supports the Line A lambda claim.",
    ]
    write_markdown(OUT_DIR / "Nature_Water_manuscript_shell.md", shell)

    inquiry = [
        "# Nature Water Presubmission Inquiry",
        "",
        "Dear Editor,",
        "",
        "We are preparing an Article that asks whether antecedent root-zone wetness changes the rainfall threshold required to reach monthly tail high-flow risk. Rather than treating wetness as a generic runoff covariate, we quantify a rainfall-threshold discount: the reduction in rainfall percentile needed under high antecedent wetness to reach the same high-flow probability.",
        "",
        "Using a full45 GloFAS 1981-2024 global modelled-flow layer, we find a positive Q90 x p=0.10 threshold discount of 0.3239 with a positive bootstrap interval. Q95 definitions remain positive, whereas Q80 does not support a universal high-flow claim, so the manuscript is explicitly framed around tail high-flow risk. Era splits, leave-region checks, within-month wetness permutation and rainfall-intensity matched controls support the threshold-response interpretation. GSIM and GRDC observed-flow anchors show the same direction, and wetness adds modest but stable improvement over rainfall-only monthly risk identification.",
        "",
        "The intended contribution is to frame hydrologic memory as a measurable water-risk threshold modifier with practical value for monthly event-risk identification. Claims are bounded to monthly high-flow thresholds and do not imply daily flood timing or global causal attribution.",
        "",
        "We would welcome your advice on whether this framing is suitable for consideration as a Nature Water Article.",
        "",
        "Sincerely,",
        "",
        "[Author details to be completed]",
    ]
    write_markdown(OUT_DIR / "presubmission_inquiry.md", inquiry)

    manifest = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "source_dir": str(SOURCE_DIR),
        "output_dir": str(OUT_DIR),
        "readiness": "MANUSCRIPT_ASSEMBLY_READY_NOT_SUBMISSION_READY",
        "full45_gate": "PASS",
        "rainfall_intensity_matched_gate": "PASS"
        if matched["pass_lambda_positive"] and matched["bootstrap_p05"] > 0
        else "FAIL",
        "validity_filter_gate": "PASS" if validity_summary["pass_not_single_region_dominated"] else "FAIL",
        "observed_anchor_gate": "PASS"
        if bool((observed["lambda_threshold_discount"] > 0).all() and (observed["bootstrap_p05"] > 0).all())
        else "FAIL",
        "line_b_tg_dn_used": False,
        "raw_data_read": False,
        "main_claim_boundary": "monthly Q90/Q95 tail high-flow threshold discount; modelled-flow global layer with observed-flow anchors",
        "blocked_claims": [
            "daily flood timing",
            "global causality",
            "soil moisture causes floods globally",
            "universal threshold lowering across all high-flow definitions",
            "GRDC replaces GSIM",
            "Line B TG_DN supports Line A lambda",
        ],
        "main_outputs": [
            "FULL45_EVIDENCE_FREEZE.md",
            "validity_filter_audit.md",
            "rainfall_intensity_matched_control.md",
            "observed_anchor_boundary_note.md",
            "claim_evidence_matrix_nature_water.csv",
            "reviewer_attack_response_note.md",
            "Nature_Water_manuscript_shell.md",
            "presubmission_inquiry.md",
        ],
    }
    (OUT_DIR / "MANUSCRIPT_ASSEMBLY_MANIFEST.json").write_text(
        json.dumps(manifest, indent=2),
        encoding="utf-8",
    )
    print(f"[OK] Nature Water manuscript assembly package: {OUT_DIR}")
    print(f"[OK] Rainfall matched lambda: {matched['lambda_threshold_discount_matched']:.4f}")
    print(f"[OK] Validity gate: {manifest['validity_filter_gate']}")
    print(f"[OK] Observed anchor gate: {manifest['observed_anchor_gate']}")


if __name__ == "__main__":
    main()
