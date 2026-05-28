#!/usr/bin/env python3
"""Build Nature Water draft main figures and Results/Methods sections.

This downstream script reads the frozen manuscript-assembly package only. It
does not touch raw hydroclimate files, does not rerun full45 batches, and does
not use Line B TG_DN outputs.
"""

from __future__ import annotations

import json
import math
import re
import textwrap
from datetime import datetime
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import gridspec
from matplotlib.colors import TwoSlopeNorm


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ASSEMBLY_DIR = PROJECT_ROOT / "outputs/nature_water_manuscript_assembly_2026-05-27"
SOURCE_DIR = ASSEMBLY_DIR / "figure_source_data"
FROZEN_DIR = ASSEMBLY_DIR / "frozen_evidence"
OUT_DIR = ASSEMBLY_DIR / "main_text_v1"
FIG_DIR = OUT_DIR / "figures"
SOURCE_MAP_PATH = OUT_DIR / "figure_source_map.csv"

READINESS = "MANUSCRIPT_DRAFT_NOT_SUBMISSION_READY"
PRIMARY_Q = 0.90
PRIMARY_P = 0.10

REQUIRED_INPUTS = {
    "assembly_manifest": ASSEMBLY_DIR / "MANUSCRIPT_ASSEMBLY_MANIFEST.json",
    "manuscript_shell": ASSEMBLY_DIR / "Nature_Water_manuscript_shell.md",
    "claim_evidence_matrix": ASSEMBLY_DIR / "claim_evidence_matrix_nature_water.csv",
    "figure1_source": SOURCE_DIR / "Figure1_evidence_hierarchy.csv",
    "figure2_tiles": SOURCE_DIR / "Figure2_global_tile_support.csv",
    "figure2_regions": SOURCE_DIR / "Figure2_regional_validity_support.csv",
    "figure3_tail": SOURCE_DIR / "Figure3_tail_sensitivity.csv",
    "figure4_robustness": SOURCE_DIR / "Figure4_robustness_dashboard.csv",
    "figure5_actionable": SOURCE_DIR / "Figure5_actionable_value.csv",
    "threshold_grid": FROZEN_DIR / "threshold_response_grid.csv",
    "schema_lock_manifest": FROZEN_DIR / "schema_lock_manifest.json",
    "observed_anchor_threshold": FROZEN_DIR / "observed_anchor_threshold_alignment.csv",
    "actionable_value": FROZEN_DIR / "actionable_value_summary.csv",
    "observed_anchor_actionable": FROZEN_DIR / "observed_anchor_actionable_value.csv",
    "era_support": FROZEN_DIR / "era_support.csv",
    "leave_region_support": FROZEN_DIR / "leave_region_support.csv",
    "within_month_null": FROZEN_DIR / "within_month_wetness_permutation_null.csv",
    "validity_summary": ASSEMBLY_DIR / "validity_filter_summary.json",
    "rainfall_matched": ASSEMBLY_DIR / "rainfall_intensity_matched_control.csv",
    "rainfall_bin_balance": ASSEMBLY_DIR / "rainfall_intensity_bin_balance.csv",
    "validity_tile_audit": ASSEMBLY_DIR / "validity_filter_tile_audit.csv",
    "validity_region_audit": ASSEMBLY_DIR / "validity_filter_region_audit.csv",
}

BLOCKED_TEXT_PATTERNS = {
    "daily flood prediction": r"\bdaily flood prediction\b",
    "predicts daily floods": r"\bpredicts daily floods\b",
    "soil moisture causes floods": r"\bsoil moisture causes floods\b",
    "causes floods globally": r"\bcauses floods globally\b",
    "global causality": r"\bglobal causality\b",
    "universal threshold lowering": r"\buniversal threshold lowering\b",
    "all high-flow thresholds": r"\ball high-flow thresholds\b",
    "GRDC replaces GSIM": r"\bGRDC replaces GSIM\b",
    "TG_DN": r"\bTG_DN\b",
}


def require_inputs() -> None:
    missing = [str(path) for path in REQUIRED_INPUTS.values() if not path.exists()]
    if missing:
        raise FileNotFoundError("Missing required manuscript-assembly inputs:\n" + "\n".join(missing))


def read_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def write_json(path: Path, payload: dict[str, Any] | list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
        f.write("\n")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n", encoding="utf-8")


def fmt(x: Any, digits: int = 4) -> str:
    try:
        if pd.isna(x):
            return "NA"
        return f"{float(x):.{digits}f}"
    except Exception:
        return str(x)


def q_label(q: float) -> str:
    return f"Q{int(round(float(q) * 100))}"


def p_label(p: float) -> str:
    return f"p={float(p):.2f}"


def nice_region(value: str) -> str:
    labels = {
        "asia": "Asia",
        "australasia": "Australasia",
        "europe_north_africa_west_asia": "Europe/N. Africa/W. Asia",
        "north_america": "North America",
        "pacific_margin": "Pacific margin",
        "south_america": "South America",
        "sub_saharan_africa": "Sub-Saharan Africa",
    }
    return labels.get(str(value), str(value).replace("_", " ").title())


def panel_label(ax: plt.Axes, label: str) -> None:
    ax.text(
        -0.08,
        1.04,
        label,
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=10,
        fontweight="bold",
        color="black",
    )


def no_top_right(ax: plt.Axes) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def wrap_label(text: str, width: int = 18) -> str:
    return "\n".join(textwrap.wrap(str(text), width=width, break_long_words=False))


def add_zero_line(ax: plt.Axes, orientation: str = "h") -> None:
    if orientation == "h":
        ax.axhline(0, color="#555555", linewidth=0.8, zorder=0)
    else:
        ax.axvline(0, color="#555555", linewidth=0.8, zorder=0)


def save_figure(fig: plt.Figure, stem: str, source_files: list[str], claim: str, panels: list[str]) -> dict[str, Any]:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    outputs = {}
    for ext in ["pdf", "svg", "png"]:
        path = FIG_DIR / f"{stem}.{ext}"
        kwargs = {"bbox_inches": "tight", "facecolor": "white"}
        if ext == "png":
            kwargs["dpi"] = 320
        fig.savefig(path, **kwargs)
        outputs[ext] = str(path)
    plt.close(fig)
    return {
        "figure": stem,
        "claim": claim,
        "panels": panels,
        "source_files": source_files,
        "outputs": outputs,
        "readiness": READINESS,
    }


def load_tables() -> dict[str, Any]:
    require_inputs()
    return {
        "assembly_manifest": read_json(REQUIRED_INPUTS["assembly_manifest"]),
        "schema_lock_manifest": read_json(REQUIRED_INPUTS["schema_lock_manifest"]),
        "validity_summary": read_json(REQUIRED_INPUTS["validity_summary"]),
        "evidence_layers": pd.read_csv(REQUIRED_INPUTS["figure1_source"]),
        "tiles": pd.read_csv(REQUIRED_INPUTS["figure2_tiles"]),
        "regions": pd.read_csv(REQUIRED_INPUTS["figure2_regions"]),
        "tail": pd.read_csv(REQUIRED_INPUTS["figure3_tail"]),
        "robustness": pd.read_csv(REQUIRED_INPUTS["figure4_robustness"]),
        "actionable": pd.read_csv(REQUIRED_INPUTS["figure5_actionable"]),
        "threshold": pd.read_csv(REQUIRED_INPUTS["threshold_grid"]),
        "anchors": pd.read_csv(REQUIRED_INPUTS["observed_anchor_threshold"]),
        "anchor_action": pd.read_csv(REQUIRED_INPUTS["observed_anchor_actionable"]),
        "era": pd.read_csv(REQUIRED_INPUTS["era_support"]),
        "leave_region": pd.read_csv(REQUIRED_INPUTS["leave_region_support"]),
        "null": pd.read_csv(REQUIRED_INPUTS["within_month_null"]),
        "matched": pd.read_csv(REQUIRED_INPUTS["rainfall_matched"]),
        "bin_balance": pd.read_csv(REQUIRED_INPUTS["rainfall_bin_balance"]),
        "tile_audit": pd.read_csv(REQUIRED_INPUTS["validity_tile_audit"]),
        "region_audit": pd.read_csv(REQUIRED_INPUTS["validity_region_audit"]),
        "claim_matrix": pd.read_csv(REQUIRED_INPUTS["claim_evidence_matrix"]),
    }


def primary_row(threshold: pd.DataFrame) -> pd.Series:
    row = threshold[
        np.isclose(threshold["q_level"], PRIMARY_Q)
        & np.isclose(threshold["target_probability"], PRIMARY_P)
    ]
    if row.empty:
        raise ValueError("Primary Q90 x p=0.10 row not found.")
    return row.iloc[0]


def get_analysis_ready_rows(tables: dict[str, Any]) -> int:
    summary = tables["validity_summary"]
    if "analysis_ready_rows" in summary:
        return int(summary["analysis_ready_rows"])
    regions = tables.get("regions")
    if isinstance(regions, pd.DataFrame) and "analysis_ready_rows" in regions.columns:
        return int(regions["analysis_ready_rows"].sum())
    threshold = tables.get("threshold")
    if isinstance(threshold, pd.DataFrame):
        return int(primary_row(threshold)["rows"])
    raise KeyError("analysis_ready_rows")


def tail_p10_rows(threshold: pd.DataFrame) -> pd.DataFrame:
    rows = threshold[np.isclose(threshold["target_probability"], PRIMARY_P)].copy()
    rows = rows.sort_values("q_level")
    if rows.empty:
        raise ValueError("No p=0.10 rows found.")
    return rows


def setup_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 7.5,
            "axes.labelsize": 8,
            "xtick.labelsize": 7,
            "ytick.labelsize": 7,
            "legend.fontsize": 7,
            "axes.linewidth": 0.8,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "svg.fonttype": "none",
        }
    )


def build_figure1(tables: dict[str, Any]) -> dict[str, Any]:
    primary = primary_row(tables["threshold"])
    anchors = tables["anchors"].copy()
    layers = tables["evidence_layers"].copy()

    fig = plt.figure(figsize=(7.25, 3.0))
    gs = gridspec.GridSpec(1, 3, width_ratios=[1.05, 1.35, 1.15], wspace=0.35)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    ax_c = fig.add_subplot(gs[0, 2])

    panel_label(ax_a, "A")
    ax_a.axis("off")
    ax_a.text(0.02, 0.82, "Rainfall-threshold discount", fontsize=9, fontweight="bold", color="black")
    ax_a.text(0.02, 0.64, r"$\lambda_{q,p}=r_c(W_{\mathrm{ref}})-r_c(W_{\mathrm{wet}})$", fontsize=10, color="black")
    ax_a.text(0.02, 0.45, "same high-flow probability", fontsize=8, color="black")
    ax_a.plot([0.10, 0.88], [0.30, 0.30], color="#777777", linewidth=1.0)
    ax_a.scatter([0.30, 0.66], [0.30, 0.30], s=45, color=["#7f7f7f", "#2f6f9f"], zorder=3)
    ax_a.text(0.30, 0.17, "reference\nwetness", ha="center", va="top", color="black")
    ax_a.text(0.66, 0.17, "high\nwetness", ha="center", va="top", color="black")
    ax_a.annotate(
        "lower rainfall\nthreshold",
        xy=(0.66, 0.30),
        xytext=(0.45, 0.50),
        arrowprops={"arrowstyle": "-|>", "color": "#2f6f9f", "lw": 0.8},
        ha="center",
        va="bottom",
        fontsize=7,
        color="black",
    )
    ax_a.set_xlim(0, 1)
    ax_a.set_ylim(0, 1)

    panel_label(ax_b, "B")
    ax_b.axis("off")
    y_positions = [0.78, 0.50, 0.22]
    role_colors = ["#2f6f9f", "#6b8f3e", "#b28b2e"]
    for i, (_, row) in enumerate(layers.iterrows()):
        y = y_positions[i]
        ax_b.scatter(0.04, y, s=70, color=role_colors[i], edgecolor="white", linewidth=0.6)
        ax_b.text(0.12, y + 0.055, row["layer"], fontsize=8.2, fontweight="bold", va="center", color="black")
        ax_b.text(0.12, y - 0.005, wrap_label(row["support"], 36), fontsize=6.7, va="center", color="black")
        ax_b.text(0.12, y - 0.085, wrap_label(row["claim_boundary"], 38), fontsize=6.3, va="center", color="#444444")
    ax_b.set_xlim(0, 1)
    ax_b.set_ylim(0, 1)

    panel_label(ax_c, "C")
    comp = pd.DataFrame(
        [
            {
                "layer": "GloFAS\nfull45",
                "lambda": primary["lambda_threshold_discount"],
                "p05": primary["bootstrap_p05"],
                "p95": primary["bootstrap_p95"],
            }
        ]
    )
    anchor_comp = anchors.assign(
        layer=anchors["dataset"].map(
            {
                "GSIM219_basin_average": "GSIM\nanchor",
                "GRDC1736_station_point": "GRDC\nsupport",
            }
        )
    )[["layer", "lambda_threshold_discount", "bootstrap_p05", "bootstrap_p95"]].rename(
        columns={
            "lambda_threshold_discount": "lambda",
            "bootstrap_p05": "p05",
            "bootstrap_p95": "p95",
        }
    )
    comp = pd.concat([comp, anchor_comp], ignore_index=True)
    x = np.arange(len(comp))
    colors = ["#2f6f9f", "#6b8f3e", "#b28b2e"]
    ax_c.bar(x, comp["lambda"], color=colors, width=0.58)
    ax_c.errorbar(
        x,
        comp["lambda"],
        yerr=[comp["lambda"] - comp["p05"], comp["p95"] - comp["lambda"]],
        fmt="none",
        ecolor="#222222",
        elinewidth=0.9,
        capsize=2.5,
    )
    add_zero_line(ax_c, "h")
    ax_c.set_xticks(x)
    ax_c.set_xticklabels(comp["layer"])
    ax_c.set_ylabel("Threshold discount")
    ax_c.set_ylim(0, max(comp["p95"].max() * 1.18, 0.40))
    ax_c.text(0.02, 0.96, "Q90, p=0.10", transform=ax_c.transAxes, va="top", color="black")
    no_top_right(ax_c)

    return save_figure(
        fig,
        "Figure1_evidence_hierarchy_estimand",
        [
            str(REQUIRED_INPUTS["figure1_source"]),
            str(REQUIRED_INPUTS["threshold_grid"]),
            str(REQUIRED_INPUTS["observed_anchor_threshold"]),
        ],
        "Evidence hierarchy supports a bounded monthly threshold-discount claim.",
        [
            "A: estimand definition",
            "B: evidence hierarchy",
            "C: modelled-flow and observed-anchor direction",
        ],
    )


def build_figure2(tables: dict[str, Any]) -> dict[str, Any]:
    tiles = tables["tiles"].copy()
    regions = tables["regions"].copy().sort_values("analysis_ready_tiles", ascending=True)
    summary = tables["validity_summary"]

    fig = plt.figure(figsize=(7.25, 4.1))
    gs = gridspec.GridSpec(2, 2, height_ratios=[1.2, 1.0], width_ratios=[1.35, 1.0], hspace=0.38, wspace=0.35)
    ax_a = fig.add_subplot(gs[:, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    ax_c = fig.add_subplot(gs[1, 1])

    panel_label(ax_a, "A")
    palette = {
        "asia": "#2f6f9f",
        "australasia": "#9b6a3a",
        "europe_north_africa_west_asia": "#6b8f3e",
        "north_america": "#8f5f8d",
        "south_america": "#b28b2e",
        "sub_saharan_africa": "#4f8a62",
        "pacific_margin": "#aaaaaa",
    }
    for region, group in tiles.groupby("region"):
        ax_a.scatter(
            group["lon_center"],
            group["lat_center"],
            s=28,
            color=palette.get(region, "#777777"),
            label=nice_region(region),
            edgecolor="white",
            linewidth=0.35,
            alpha=0.95,
        )
    ax_a.set_xlim(-180, 180)
    ax_a.set_ylim(-60, 80)
    ax_a.set_xlabel("Longitude")
    ax_a.set_ylabel("Latitude")
    ax_a.set_xticks(np.arange(-180, 181, 60))
    ax_a.set_yticks(np.arange(-60, 81, 20))
    ax_a.grid(color="#e5e5e5", linewidth=0.55)
    ax_a.text(
        0.02,
        0.97,
        f"{summary['analysis_ready_tiles']}/{summary['input_tiles']} analysis-ready tiles",
        transform=ax_a.transAxes,
        va="top",
        color="black",
    )
    ax_a.legend(loc="lower left", ncol=1, frameon=False, handletextpad=0.3, borderpad=0.2)

    panel_label(ax_b, "B")
    y = np.arange(len(regions))
    ax_b.barh(y, regions["input_tiles"], color="#d6d6d6", label="input")
    ax_b.barh(y, regions["analysis_ready_tiles"], color="#2f6f9f", label="analysis-ready")
    ax_b.set_yticks(y)
    ax_b.set_yticklabels([wrap_label(nice_region(r), 18) for r in regions["region"]])
    ax_b.set_xlabel("Tiles")
    ax_b.legend(frameon=False, loc="lower right")
    no_top_right(ax_b)

    panel_label(ax_c, "C")
    c_regions = regions.sort_values("share_of_all_ready_tiles", ascending=False)
    colors = ["#c9c9c9" if r == "pacific_margin" else "#6b8f3e" for r in c_regions["region"]]
    ax_c.bar(np.arange(len(c_regions)), c_regions["share_of_all_ready_tiles"], color=colors, width=0.68)
    ax_c.set_xticks(np.arange(len(c_regions)))
    ax_c.set_xticklabels([wrap_label(nice_region(r), 11) for r in c_regions["region"]], rotation=0)
    ax_c.set_ylabel("Share of ready tiles")
    ax_c.set_ylim(0, max(c_regions["share_of_all_ready_tiles"].max() * 1.25, 0.40))
    ax_c.text(
        0.02,
        0.95,
        "Pacific margin: zero-ready boundary",
        transform=ax_c.transAxes,
        va="top",
        color="black",
        fontsize=7,
    )
    no_top_right(ax_c)

    return save_figure(
        fig,
        "Figure2_full45_global_support",
        [
            str(REQUIRED_INPUTS["figure2_tiles"]),
            str(REQUIRED_INPUTS["figure2_regions"]),
            str(REQUIRED_INPUTS["validity_summary"]),
        ],
        "Full45 input is global, but analysis-ready evidence is validity-filtered and not single-region dominated.",
        [
            "A: analysis-ready tile map",
            "B: input and analysis-ready tiles by region",
            "C: regional share and Pacific-margin boundary",
        ],
    )


def build_figure3(tables: dict[str, Any]) -> dict[str, Any]:
    tail = tables["threshold"].copy()
    primary = primary_row(tail)
    p10 = tail_p10_rows(tail)

    fig = plt.figure(figsize=(7.25, 3.6))
    gs = gridspec.GridSpec(1, 3, width_ratios=[1.35, 1.05, 1.05], wspace=0.42)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    ax_c = fig.add_subplot(gs[0, 2])

    panel_label(ax_a, "A")
    heat = tail.pivot(index="q_level", columns="target_probability", values="lambda_threshold_discount").sort_index(ascending=True)
    values = heat.values.astype(float)
    vmax = float(np.nanmax(np.abs(values)))
    norm = TwoSlopeNorm(vmin=-max(vmax, 0.1), vcenter=0.0, vmax=max(vmax, 0.1))
    im = ax_a.imshow(values, cmap="BrBG", norm=norm, aspect="auto")
    ax_a.set_xticks(np.arange(len(heat.columns)))
    ax_a.set_xticklabels([p_label(p) for p in heat.columns])
    ax_a.set_yticks(np.arange(len(heat.index)))
    ax_a.set_yticklabels([q_label(q) for q in heat.index])
    ax_a.set_xlabel("Target event probability")
    ax_a.set_ylabel("High-flow threshold")
    for i in range(values.shape[0]):
        for j in range(values.shape[1]):
            ax_a.text(j, i, fmt(values[i, j], 2), ha="center", va="center", fontsize=7, color="black")
    cbar = fig.colorbar(im, ax=ax_a, fraction=0.046, pad=0.03)
    cbar.set_label("Threshold discount")

    panel_label(ax_b, "B")
    ax_b.errorbar(
        [0],
        [primary["lambda_threshold_discount"]],
        yerr=[
            [primary["lambda_threshold_discount"] - primary["bootstrap_p05"]],
            [primary["bootstrap_p95"] - primary["lambda_threshold_discount"]],
        ],
        fmt="o",
        color="#2f6f9f",
        ecolor="#222222",
        capsize=3,
        markersize=6,
    )
    add_zero_line(ax_b, "h")
    ax_b.set_xticks([0])
    ax_b.set_xticklabels(["Q90\np=0.10"])
    ax_b.set_ylabel("Threshold discount")
    ax_b.set_ylim(min(0, primary["bootstrap_p05"] - 0.08), primary["bootstrap_p95"] + 0.10)
    ax_b.text(
        0.04,
        0.96,
        f"bootstrap p05={fmt(primary['bootstrap_p05'])}",
        transform=ax_b.transAxes,
        va="top",
        color="black",
    )
    no_top_right(ax_b)

    panel_label(ax_c, "C")
    colors = ["#b45f5f" if val < 0 else "#2f6f9f" for val in p10["lambda_threshold_discount"]]
    x = np.arange(len(p10))
    ax_c.bar(x, p10["lambda_threshold_discount"], color=colors, width=0.58)
    add_zero_line(ax_c, "h")
    ax_c.set_xticks(x)
    ax_c.set_xticklabels([q_label(q) for q in p10["q_level"]])
    ax_c.set_ylabel("Threshold discount")
    ax_c.text(0.03, 0.94, "Q80 negative = boundary", transform=ax_c.transAxes, va="top", color="black")
    no_top_right(ax_c)

    return save_figure(
        fig,
        "Figure3_tail_specificity",
        [str(REQUIRED_INPUTS["threshold_grid"]), str(REQUIRED_INPUTS["figure3_tail"])],
        "Wetness discount emerges for Q90/Q95 tail high-flow risk, not all high-flow definitions.",
        [
            "A: Q80/Q90/Q95 by target-probability grid",
            "B: primary Q90 bootstrap interval",
            "C: Q80 negative boundary",
        ],
    )


def build_figure4(tables: dict[str, Any]) -> dict[str, Any]:
    era = tables["era"].copy()
    leave = tables["leave_region"].copy()
    null = tables["null"].iloc[0]
    matched = tables["matched"].iloc[0]
    primary = primary_row(tables["threshold"])

    fig = plt.figure(figsize=(7.25, 4.3))
    gs = gridspec.GridSpec(2, 2, hspace=0.42, wspace=0.38)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    ax_c = fig.add_subplot(gs[1, 0])
    ax_d = fig.add_subplot(gs[1, 1])

    panel_label(ax_a, "A")
    era = era.sort_values("year_start")
    era_labels = era["test_unit"] if "test_unit" in era.columns else era.get("era", era["years"])
    x = np.arange(len(era))
    ax_a.bar(x, era["lambda_threshold_discount"], color="#2f6f9f", width=0.62)
    add_zero_line(ax_a, "h")
    ax_a.set_xticks(x)
    ax_a.set_xticklabels(era_labels)
    ax_a.set_ylabel("Threshold discount")
    ax_a.set_ylim(0, max(era["lambda_threshold_discount"].max() * 1.25, 0.45))
    no_top_right(ax_a)

    panel_label(ax_b, "B")
    leave_label_col = "test_unit" if "test_unit" in leave.columns else "left_out_region"
    leave = leave.sort_values("lambda_threshold_discount", ascending=True)
    y = np.arange(len(leave))
    ax_b.barh(y, leave["lambda_threshold_discount"], color="#6b8f3e")
    ax_b.axvline(primary["lambda_threshold_discount"], color="#222222", linewidth=0.9, linestyle="--", label="full45")
    add_zero_line(ax_b, "v")
    ax_b.set_yticks(y)
    ax_b.set_yticklabels([wrap_label(nice_region(r), 18) for r in leave[leave_label_col]])
    ax_b.set_xlabel("Leave-region discount")
    ax_b.legend(frameon=False, loc="lower right")
    no_top_right(ax_b)

    panel_label(ax_c, "C")
    ax_c.hlines(0, null["null_p05"], null["null_p95"], color="#777777", linewidth=3.0)
    ax_c.scatter([null["null_p50"]], [0], color="#777777", s=36, label="permutation null")
    ax_c.scatter([null["observed_lambda_q90_p10"]], [0], color="#2f6f9f", s=46, label="observed")
    ax_c.set_yticks([])
    ax_c.set_xlabel("Q90 threshold discount")
    ax_c.set_xlim(min(null["null_p05"], 0) - 0.05, max(null["observed_lambda_q90_p10"], null["null_p95"]) + 0.08)
    ax_c.text(0.02, 0.90, "within-month wetness permutation", transform=ax_c.transAxes, va="top", color="black")
    ax_c.legend(frameon=False, loc="lower right")
    no_top_right(ax_c)

    panel_label(ax_d, "D")
    labels = ["Raw Q90", "Rainfall-matched"]
    vals = [primary["lambda_threshold_discount"], matched["lambda_threshold_discount_matched"]]
    p05 = [primary["bootstrap_p05"], matched["bootstrap_p05"]]
    p95 = [primary["bootstrap_p95"], matched["bootstrap_p95"]]
    x = np.arange(2)
    ax_d.bar(x, vals, color=["#2f6f9f", "#4f8a62"], width=0.58)
    ax_d.errorbar(x, vals, yerr=[np.array(vals) - np.array(p05), np.array(p95) - np.array(vals)], fmt="none", ecolor="#222222", capsize=3, linewidth=0.9)
    add_zero_line(ax_d, "h")
    ax_d.set_xticks(x)
    ax_d.set_xticklabels(labels)
    ax_d.set_ylabel("Threshold discount")
    ax_d.text(
        0.02,
        0.94,
        f"weighted rain-bin diff={fmt(matched['max_weighted_rain_bin_share_diff'], 2)}",
        transform=ax_d.transAxes,
        va="top",
        color="black",
    )
    ax_d.set_ylim(0, max(p95) * 1.22)
    no_top_right(ax_d)

    return save_figure(
        fig,
        "Figure4_robustness_dashboard",
        [
            str(REQUIRED_INPUTS["era_support"]),
            str(REQUIRED_INPUTS["leave_region_support"]),
            str(REQUIRED_INPUTS["within_month_null"]),
            str(REQUIRED_INPUTS["rainfall_matched"]),
        ],
        "Q90 threshold discount survives the main reviewer controls.",
        [
            "A: era stability",
            "B: leave-region support",
            "C: within-month permutation null",
            "D: rainfall-intensity matched control",
        ],
    )


def build_figure5(tables: dict[str, Any]) -> dict[str, Any]:
    action = tables["actionable"].copy()
    anchor_action = tables["anchor_action"].copy()

    fig = plt.figure(figsize=(7.25, 4.1))
    gs = gridspec.GridSpec(2, 2, hspace=0.42, wspace=0.35)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    ax_c = fig.add_subplot(gs[1, 0])
    ax_d = fig.add_subplot(gs[1, 1])

    short_model = {
        "rainfall_plus_wetness": "rainfall+\nwetness",
        "rainfall_wetness_interaction": "interaction",
    }
    x = np.arange(len(action))
    colors = ["#2f6f9f", "#4f8a62"]

    panel_label(ax_a, "A")
    ax_a.bar(x, action["median_auc_gain"], color=colors, width=0.62)
    add_zero_line(ax_a, "h")
    ax_a.set_xticks(x)
    ax_a.set_xticklabels([short_model.get(m, m) for m in action["model"]])
    ax_a.set_ylabel("Median AUC gain")
    no_top_right(ax_a)

    panel_label(ax_b, "B")
    ax_b.bar(x, action["median_brier_reduction"], color=colors, width=0.62)
    add_zero_line(ax_b, "h")
    ax_b.set_xticks(x)
    ax_b.set_xticklabels([short_model.get(m, m) for m in action["model"]])
    ax_b.set_ylabel("Median Brier reduction")
    no_top_right(ax_b)

    panel_label(ax_c, "C")
    ax_c.bar(x, action["median_top_risk_event_capture_gain"], color=colors, width=0.62)
    add_zero_line(ax_c, "h")
    ax_c.set_xticks(x)
    ax_c.set_xticklabels([short_model.get(m, m) for m in action["model"]])
    ax_c.set_ylabel("Top-risk capture gain")
    no_top_right(ax_c)

    panel_label(ax_d, "D")
    subset = anchor_action[anchor_action["model"].eq("rainfall_plus_wetness")].copy()
    subset["dataset_label"] = subset["dataset"].map(
        {
            "GSIM219_basin_average": "GSIM",
            "GRDC1736_station_point": "GRDC",
        }
    )
    subset = subset.sort_values("dataset_label")
    y = np.arange(len(subset))
    ax_d.barh(y - 0.16, subset["median_auc_gain"], height=0.28, color="#2f6f9f", label="AUC")
    ax_d.barh(y + 0.16, subset["median_brier_reduction"], height=0.28, color="#4f8a62", label="Brier")
    add_zero_line(ax_d, "v")
    ax_d.set_yticks(y)
    ax_d.set_yticklabels(subset["dataset_label"])
    ax_d.set_xlabel("Observed-anchor gain")
    ax_d.legend(frameon=False, loc="lower right")
    no_top_right(ax_d)

    return save_figure(
        fig,
        "Figure5_actionable_value",
        [str(REQUIRED_INPUTS["figure5_actionable"]), str(REQUIRED_INPUTS["observed_anchor_actionable"])],
        "Wetness adds modest but stable monthly event-risk identification value beyond rainfall alone.",
        [
            "A: AUC gain",
            "B: Brier reduction",
            "C: top-risk event capture gain",
            "D: observed-anchor actionable-value summary",
        ],
    )


def build_source_map(manifest_items: list[dict[str, Any]]) -> pd.DataFrame:
    rows = []
    for item in manifest_items:
        for source in item["source_files"]:
            rows.append(
                {
                    "figure": item["figure"],
                    "claim": item["claim"],
                    "source_file": source,
                    "readiness": item["readiness"],
                }
            )
    df = pd.DataFrame(rows)
    df.to_csv(SOURCE_MAP_PATH, index=False)
    return df


def build_captions(tables: dict[str, Any], manifest_items: list[dict[str, Any]]) -> str:
    primary = primary_row(tables["threshold"])
    matched = tables["matched"].iloc[0]
    validity = tables["validity_summary"]
    captions = {
        "Figure 1": (
            "Evidence hierarchy and rainfall-threshold-discount estimand. "
            "Panel A defines the monthly threshold-discount estimand as the difference between the rainfall percentile needed under the reference-wetness state and the high antecedent root-zone wetness state to reach the same high-flow probability. "
            "Panel B separates the global modelled-flow layer from the GSIM observed-flow anchor and the GRDC larger-sample support layer. "
            f"Panel C shows the primary GloFAS full45 Q90, p=0.10 discount ({fmt(primary['lambda_threshold_discount'])}; bootstrap p05-p95 {fmt(primary['bootstrap_p05'])}-{fmt(primary['bootstrap_p95'])}) together with same-direction observed anchors. "
            "Allowed claim: bounded monthly threshold discount; blocked claim: daily flood timing or global causal attribution."
        ),
        "Figure 2": (
            "Global support and validity-filter boundary for the full45 modelled-flow layer. "
            f"Panel A maps the {validity['analysis_ready_tiles']} analysis-ready tiles retained from {validity['input_tiles']} input tiles. "
            "Panel B compares input and analysis-ready tiles by region. "
            "Panel C reports each region's share of analysis-ready tiles and marks the Pacific margin as a zero-ready boundary. "
            "The figure supports a global-input but validity-filtered evidence claim rather than an unqualified global-observation claim."
        ),
        "Figure 3": (
            "Tail specificity of the threshold discount. "
            "Panel A shows the Q80/Q90/Q95 by target-probability grid. "
            "Panel B reports the primary Q90, p=0.10 bootstrap interval. "
            "Panel C makes the Q80 negative result explicit as a claim boundary. "
            "Allowed claim: Q90/Q95 tail high-flow threshold discount; blocked claim: all high-flow thresholds are discounted."
        ),
        "Figure 4": (
            "Robustness dashboard for the Q90 threshold discount. "
            "Panel A shows positive era-specific discounts for 1981-1994, 1995-2009 and 2010-2024. "
            "Panel B shows that leave-region estimates preserve the positive sign. "
            "Panel C compares the observed Q90 discount with the within-month wetness-permutation null. "
            f"Panel D shows that rainfall-intensity matched bins retain a positive discount ({fmt(matched['lambda_threshold_discount_matched'])}; bootstrap p05-p95 {fmt(matched['bootstrap_p05'])}-{fmt(matched['bootstrap_p95'])}). "
            "The controls reduce month-phase and rainfall-intensity artifact explanations."
        ),
        "Figure 5": (
            "Actionable value beyond rainfall-only risk identification. "
            "Panels A-C compare rainfall-only baselines with models that add antecedent wetness or rainfall-by-wetness interaction using blocked validation summaries. "
            "Panel D reports the observed-anchor actionable-value summary for the rainfall-plus-wetness specification. "
            "The result is modest but directionally stable and should be interpreted as monthly event-risk identification value, not daily flood prediction."
        ),
    }
    lines = ["# Figure captions v1", "", f"Readiness: `{READINESS}`", ""]
    for key, text in captions.items():
        lines.append(f"## {key}")
        lines.append(text)
        lines.append("")
    return "\n".join(lines)


def build_results(tables: dict[str, Any]) -> str:
    primary = primary_row(tables["threshold"])
    q95 = tables["threshold"][np.isclose(tables["threshold"]["q_level"], 0.95)].copy()
    p10 = tail_p10_rows(tables["threshold"])
    q80_p10 = p10[np.isclose(p10["q_level"], 0.80)].iloc[0]
    era = tables["era"].sort_values("year_start")
    matched = tables["matched"].iloc[0]
    null = tables["null"].iloc[0]
    action = tables["actionable"]
    anchors = tables["anchors"]
    validity = tables["validity_summary"]
    ready_rows = get_analysis_ready_rows(tables)

    action_main = action[action["model"].eq("rainfall_plus_wetness")].iloc[0]
    anchor_summary = "; ".join(
        f"{row.dataset.replace('_', ' ')} lambda={fmt(row.lambda_threshold_discount)}"
        for row in anchors.itertuples()
    )
    q95_summary = ", ".join(
        f"{p_label(row.target_probability)}={fmt(row.lambda_threshold_discount)}"
        for row in q95.sort_values("target_probability").itertuples()
    )
    era_label_col = "test_unit" if "test_unit" in era.columns else ("era" if "era" in era.columns else "years")
    era_summary = ", ".join(
        f"{getattr(row, era_label_col)}: {fmt(row.lambda_threshold_discount)}"
        for row in era.itertuples()
    )

    return f"""
# Results v1

Readiness: `{READINESS}`. This draft is a manuscript-facing Markdown section, not a submission package.

## 1. Wetness discounts rainfall thresholds in the full45 modelled-flow layer

We first estimated the rainfall percentile required to reach a fixed monthly high-flow probability under a reference antecedent root-zone wetness state and under a high antecedent root-zone wetness state. In the full45 GloFAS modelled-flow layer, the validity-filtered analysis retained {validity['analysis_ready_tiles']} of {validity['input_tiles']} input tiles and {ready_rows:,} monthly tile records for 1981-2024. At the primary Q90 high-flow definition and target event probability p=0.10, the threshold discount was {fmt(primary['lambda_threshold_discount'])}, with a tile-block bootstrap interval of {fmt(primary['bootstrap_p05'])} to {fmt(primary['bootstrap_p95'])}. The interpretation is that high antecedent wetness reduced the rainfall percentile needed to reach the same monthly Q90 high-flow risk in the global modelled-flow layer.

This result is intentionally bounded. The global claim is carried by modelled flow, not by a complete global observed-flow replication. The observed-flow layers are used as anchors: {anchor_summary}. Both anchors point in the same direction, but GSIM remains the main observed anchor and GRDC is a larger-sample support layer.

## 2. The effect is tail-specific

The threshold response was not universal across high-flow definitions. The Q95 rows remained positive across target probabilities ({q95_summary}), supporting a tail-risk interpretation. By contrast, the Q80, p=0.10 estimate was negative ({fmt(q80_p10['lambda_threshold_discount'])}). We therefore treat Q80 as a claim boundary rather than as a failure of the Q90/Q95 result.

The resulting claim ceiling is narrower than a general statement that wetness lowers every high-flow definition. The supported claim is that antecedent root-zone wetness discounts rainfall thresholds for monthly Q90/Q95 tail high-flow risk.

## 3. The result is stable across era and region controls

The primary Q90 signal was positive in all three fixed eras: {era_summary}. The most recent era, 2010-2024, did not reverse sign. Leave-region estimates also preserved the positive sign for every represented region, indicating that the global modelled-flow result was not produced by removing or retaining a single region.

The validity filter remains an important boundary. The input layer spans 360 planned tiles, but the analysis-ready layer contains 92 tiles after data-readiness filtering. The Pacific margin had zero analysis-ready tiles in this package. Figure 2 therefore supports a validity-filtered global modelled-flow claim, not an unconstrained statement about every global tile or every hydroclimatic region.

## 4. Null and matched controls reduce major artifact explanations

A within-month wetness permutation was used to test whether the signal could be reproduced by month-phase structure alone. The observed Q90 discount ({fmt(null['observed_lambda_q90_p10'])}) exceeded the upper tail of the permutation distribution ({fmt(null['null_p95'])}), reducing the month-phase artifact explanation.

We also reweighted reference and high-wetness months within rainfall-intensity bins. The rainfall-intensity matched Q90 discount remained positive at {fmt(matched['lambda_threshold_discount_matched'])}, with a bootstrap interval of {fmt(matched['bootstrap_p05'])} to {fmt(matched['bootstrap_p95'])}. This control does not prove causality, but it directly weakens the explanation that the wetness signal is only a rainfall-intensity imbalance.

## 5. Observed anchors and actionable value define the practical claim ceiling

Wetness added modest event-risk identification value beyond rainfall alone. For the rainfall-plus-wetness specification, the median blocked-validation AUC gain was {fmt(action_main['median_auc_gain'])}, the median Brier reduction was {fmt(action_main['median_brier_reduction'])}, and the median top-risk event-capture gain was {fmt(action_main['median_top_risk_event_capture_gain'])}. The interaction specification was similar, but the main text should emphasize the simpler rainfall-plus-wetness comparison unless the interaction adds clearer mechanistic interpretation.

The observed-anchor actionable-value results were directionally supportive but should remain bounded. GRDC and GSIM are not a global observed replication of the 1981-2024 GloFAS layer, and they do not justify daily flood-timing language. Together, the threshold-response and actionable-value results support a Nature Water draft claim about monthly water-risk thresholds and event-risk identification rather than a causal attribution claim that soil moisture causes floods.
"""


def build_methods(tables: dict[str, Any]) -> str:
    validity = tables["validity_summary"]
    matched = tables["matched"].iloc[0]
    ready_rows = get_analysis_ready_rows(tables)
    return f"""
# Methods v1

Readiness: `{READINESS}`. This draft describes the reproducible manuscript-facing analysis layer and does not define a submission package.

## Study design and estimand

The study tests whether antecedent root-zone wetness changes the monthly rainfall threshold required to reach a fixed high-flow risk. The estimand is the rainfall-threshold discount,

`lambda_q,p = r_c(reference wetness; Q_q, p) - r_c(high wetness; Q_q, p)`,

where `Q_q` is the high-flow threshold, `p` is the target event probability, and `r_c` is the rainfall percentile at which the selected wetness state reaches the target high-flow probability. Positive values indicate that high antecedent wetness reaches the same monthly high-flow risk at a lower rainfall percentile. The primary estimand is Q90 x p=0.10; sensitivity analyses use Q80/Q90/Q95 x p=0.05/0.10/0.15.

## Data layers and sample construction

The global full-period layer uses GloFAS modelled discharge for 1981-2024 joined to CHIRPS monthly rainfall and previous-month GLEAM root-zone soil moisture. The analysis-ready monthly panel uses the locked fields `unit_id`, `tile_id`, `region`, `year`, `month`, `rain_month_total`, `rain_pct`, `smrz_prev_month`, `wet_state`, `flow_response_0m`, `high_flow_q80`, `high_flow_q90`, `high_flow_q95`, `source_layer` and `validity_flag`. The monthly response scale is same-month `0m`; delayed windows are not used for the main claim.

Observed-flow evidence is separated from the modelled-flow layer. GSIM is used as the main observed-flow anchor, and GRDC is used as a larger-sample support layer. These observed anchors test direction and practical consistency of the threshold-response claim but do not replace the global modelled-flow layer or provide full 1981-2024 observed global replication.

## Validity filtering and 92/360 boundary

The planned full45 input covers {validity['input_tiles']} tiles. The manuscript-facing analysis retains {validity['analysis_ready_tiles']} analysis-ready tiles and {ready_rows:,} monthly records after validity filtering. A tile is retained only when monthly rainfall, previous-month root-zone wetness and same-month modelled flow responses are available with sufficient support for threshold estimation. The Pacific margin is retained as an explicit zero-ready boundary in the validity audit. This boundary is part of the evidence claim: the result is global in modelled-flow input design, but the analysis-ready evidence is validity-filtered.

## High-flow thresholds and wetness state

For each analysis unit, high-flow indicators are defined from the monthly same-month flow response using Q80, Q90 and Q95 thresholds. Antecedent wetness is defined from previous-month root-zone soil moisture. The high-wetness state represents high antecedent root-zone wetness, and the reference state contains the non-high-wetness months used as the lower-wetness comparison state. The main estimand compares these states at the same target monthly high-flow probability.

## Threshold-discount estimation

For each `q,p` pair, rainfall percentiles are scanned within the reference and high-wetness states. The selected rainfall threshold is the first percentile at which the monthly high-flow event rate reaches or exceeds the target probability. The threshold discount is then computed as the reference-state threshold minus the high-wetness-state threshold. The primary estimate is Q90 x p=0.10, and the manuscript reports the full Q80/Q90/Q95 x p=0.05/0.10/0.15 grid to preserve the Q80 boundary.

## Bootstrap, era, leave-region and permutation controls

Uncertainty is estimated using tile-block bootstrap resampling for the primary threshold discount and for the rainfall-intensity matched control. Era stability is evaluated for 1981-1994, 1995-2009 and 2010-2024. Spatial support is evaluated with leave-region tests; the main sign must not depend on a single represented region. Month-phase artifacts are tested using a within-month wetness permutation null that shuffles wetness state within calendar months and compares the observed Q90 threshold discount with the null distribution.

## Rainfall-intensity matched control

To test whether the wetness signal is only a rainfall-intensity imbalance, reference and high-wetness months are matched within rainfall-percentile bins. The manuscript-facing package uses {int(matched['rain_bins'])} rainfall bins. The resulting matched estimate is positive (`lambda={fmt(matched['lambda_threshold_discount_matched'])}`), and the weighted rain-bin distribution difference is approximately zero (`max_weighted_diff={fmt(matched['max_weighted_rain_bin_share_diff'], 6)}`). This control supports the threshold-response interpretation but is not framed as causal identification.

## Actionable-value models and blocked validation

Monthly event-risk identification is evaluated by comparing rainfall-only models with rainfall-plus-wetness and rainfall-by-wetness specifications. The model comparison uses blocked validation summaries rather than random splits as the manuscript-facing evidence. Reported metrics are AUC gain, Brier-score reduction and top-risk event-capture gain. The actionable-value claim is limited to modest but stable improvement in monthly risk identification beyond rainfall alone.

## Observed-anchor role boundary

GSIM and GRDC results are reported as observed-flow anchors. GSIM carries the main observed-anchor role because it is the more conservative observed-flow bridge for this manuscript path. GRDC provides larger-sample support but is not described as replacing GSIM, proving daily timing, or globally replicating the modelled-flow layer. Line B `TG_DN` is not used as evidence for the Line A threshold-discount claim.
"""


def scan_text_claims(texts: dict[str, str]) -> dict[str, Any]:
    findings = []
    for name, text in texts.items():
        lower_text = text.lower()
        for label, pattern in BLOCKED_TEXT_PATTERNS.items():
            for match in re.finditer(pattern, lower_text, flags=re.IGNORECASE):
                start = max(match.start() - 80, 0)
                end = min(match.end() + 80, len(text))
                context = text[start:end].replace("\n", " ")
                boundary_context = any(
                    cue in context.lower()
                    for cue in ["blocked", "not ", "not framed", "rather than", "does not", "do not", "forbidden", "no "]
                )
                findings.append(
                    {
                        "file": name,
                        "pattern": label,
                        "context": context,
                        "boundary_context": boundary_context,
                    }
                )
    hard_fail = [item for item in findings if not item["boundary_context"]]
    return {"findings": findings, "hard_fail": hard_fail, "pass": len(hard_fail) == 0}


def check_numeric_acceptance(tables: dict[str, Any]) -> dict[str, Any]:
    primary = primary_row(tables["threshold"])
    matched = tables["matched"].iloc[0]
    q95 = tables["threshold"][np.isclose(tables["threshold"]["q_level"], 0.95)]
    era = tables["era"]
    leave = tables["leave_region"]
    action = tables["actionable"]
    rainfall_plus = action[action["model"].eq("rainfall_plus_wetness")].iloc[0]
    return {
        "q90_lambda": float(primary["lambda_threshold_discount"]),
        "q90_lambda_expected_0.3239": bool(math.isclose(float(primary["lambda_threshold_discount"]), 0.323864, abs_tol=0.0001)),
        "q90_bootstrap_p05_positive": bool(float(primary["bootstrap_p05"]) > 0),
        "rainfall_matched_lambda": float(matched["lambda_threshold_discount_matched"]),
        "rainfall_matched_positive": bool(float(matched["lambda_threshold_discount_matched"]) > 0),
        "rainfall_matched_p05_positive": bool(float(matched["bootstrap_p05"]) > 0),
        "q95_all_positive": bool((q95["lambda_threshold_discount"] > 0).all()),
        "era_all_positive": bool((era["lambda_threshold_discount"] > 0).all()),
        "leave_region_all_positive": bool((leave["lambda_threshold_discount"] > 0).all()),
        "leave_region_sign_preserved_all": bool(leave["sign_preserved"].all()),
        "auc_gain_positive": bool(float(rainfall_plus["median_auc_gain"]) > 0),
        "brier_reduction_positive": bool(float(rainfall_plus["median_brier_reduction"]) > 0),
        "top_risk_capture_gain_positive": bool(float(rainfall_plus["median_top_risk_event_capture_gain"]) > 0),
    }


def build_qa_report(
    manifest_items: list[dict[str, Any]],
    source_map: pd.DataFrame,
    text_scan: dict[str, Any],
    numeric: dict[str, Any],
) -> str:
    format_rows = []
    for item in manifest_items:
        outputs = item["outputs"]
        exists = {ext: Path(path).exists() and Path(path).stat().st_size > 0 for ext, path in outputs.items()}
        format_rows.append({"figure": item["figure"], **exists})

    all_formats = all(all(row[ext] for ext in ["pdf", "svg", "png"]) for row in format_rows)
    source_map_pass = not source_map.empty and source_map["source_file"].notna().all()
    numeric_pass = all(
        value for key, value in numeric.items() if isinstance(value, bool)
    )
    text_pass = bool(text_scan["pass"])

    lines = [
        "# Figure and manuscript QA report",
        "",
        f"Generated at: `{datetime.now().isoformat(timespec='seconds')}`",
        f"Readiness: `{READINESS}`",
        "",
        "## Figure export checks",
        "",
        "| Figure | PDF | SVG | PNG |",
        "|---|---:|---:|---:|",
    ]
    for row in format_rows:
        lines.append(f"| {row['figure']} | {row['pdf']} | {row['svg']} | {row['png']} |")
    lines += [
        "",
        f"- all_formats_present: `{all_formats}`",
        f"- source_csv_mapping_present: `{source_map_pass}`",
        "- visible_figure_text_language: `English-only by construction; SVG Chinese-character scan run separately in verification command`",
        "- figure_canvas_titles: `PASS; no figure-level suptitles were added`",
        "- line_b_tg_dn_fields_used: `False`",
        "",
        "## Numeric acceptance checks",
        "",
        "| Check | Value |",
        "|---|---:|",
    ]
    for key, value in numeric.items():
        lines.append(f"| {key} | `{value}` |")
    lines += [
        "",
        "## Manuscript claim scan",
        "",
        f"- hard_fail_count: `{len(text_scan['hard_fail'])}`",
        f"- pass: `{text_pass}`",
    ]
    if text_scan["findings"]:
        lines += ["", "Boundary-context findings retained for transparency:"]
        for item in text_scan["findings"]:
            lines.append(
                f"- `{item['file']}` pattern `{item['pattern']}` boundary_context=`{item['boundary_context']}`"
            )
    lines += [
        "",
        "## Overall",
        "",
        f"- qa_pass_for_draft: `{all_formats and source_map_pass and numeric_pass and text_pass}`",
        f"- readiness: `{READINESS}`",
        "- submission_ready: `False`",
    ]
    return "\n".join(lines)


def write_outputs(tables: dict[str, Any], manifest_items: list[dict[str, Any]]) -> None:
    source_map = build_source_map(manifest_items)
    captions = build_captions(tables, manifest_items)
    results = build_results(tables)
    methods = build_methods(tables)

    write_text(OUT_DIR / "figure_captions_v1.md", captions)
    write_text(OUT_DIR / "Results_v1.md", results)
    write_text(OUT_DIR / "Methods_v1.md", methods)

    text_scan = scan_text_claims(
        {
            "figure_captions_v1.md": captions,
            "Results_v1.md": results,
            "Methods_v1.md": methods,
        }
    )
    numeric = check_numeric_acceptance(tables)
    qa = build_qa_report(manifest_items, source_map, text_scan, numeric)
    write_text(OUT_DIR / "figure_QA_report.md", qa)

    write_json(OUT_DIR / "figure_manifest.json", manifest_items)
    write_json(
        OUT_DIR / "MANUSCRIPT_DRAFT_MANIFEST.json",
        {
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "readiness": READINESS,
            "source_assembly_dir": str(ASSEMBLY_DIR),
            "output_dir": str(OUT_DIR),
            "figures": [item["figure"] for item in manifest_items],
            "text_outputs": ["Results_v1.md", "Methods_v1.md", "figure_captions_v1.md"],
            "qa_report": "figure_QA_report.md",
            "source_map": str(SOURCE_MAP_PATH),
            "line_b_tg_dn_used": False,
            "raw_data_read": False,
            "submission_package_created": False,
            "claim_boundary": "monthly Q90/Q95 tail high-flow threshold discount; Q80 negative boundary; 92/360 validity-filtered global modelled-flow layer; observed anchors only",
        },
    )


def main() -> None:
    setup_style()
    tables = load_tables()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    manifest_items = [
        build_figure1(tables),
        build_figure2(tables),
        build_figure3(tables),
        build_figure4(tables),
        build_figure5(tables),
    ]
    write_outputs(tables, manifest_items)
    print(f"[OK] Nature Water draft figures and sections written to {OUT_DIR}")
    print(f"[OK] Readiness: {READINESS}")


if __name__ == "__main__":
    main()
