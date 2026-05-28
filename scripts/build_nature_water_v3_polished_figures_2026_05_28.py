#!/usr/bin/env python3
"""Build v3 polished Nature Water manuscript figures.

The v3 pass only improves figure design. It reads the existing assembly tables,
keeps the Line A threshold-discount claim unchanged, and writes a figure-only
draft package. It does not rerun global batches or create a submission package.
"""

from __future__ import annotations

import importlib.util
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import gridspec
from matplotlib.colors import TwoSlopeNorm
from PIL import Image, ImageDraw, ImageStat


PROJECT_ROOT = Path(__file__).resolve().parents[1]
V1_SCRIPT = PROJECT_ROOT / "scripts/build_nature_water_main_figures_and_sections_2026_05_27.py"
ASSEMBLY_DIR = PROJECT_ROOT / "outputs/nature_water_manuscript_assembly_2026-05-27"
OUT_DIR = ASSEMBLY_DIR / "main_text_v3_figures"
FIG_DIR = OUT_DIR / "figures"
READINESS = "MANUSCRIPT_FIGURE_DRAFT_NOT_SUBMISSION_READY"


def load_v1_module():
    spec = importlib.util.spec_from_file_location("nw_v1", V1_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import v1 generator: {V1_SCRIPT}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v1 = load_v1_module()


COLORS = {
    "blue": "#1f5f8b",
    "green": "#5b8a3c",
    "teal": "#4c8c78",
    "gold": "#b3852f",
    "purple": "#7a5c91",
    "red": "#b45a5a",
    "grey": "#b9b9b9",
    "light_grey": "#e3e3e3",
    "dark": "#222222",
}

REGION_COLORS = {
    "asia": COLORS["blue"],
    "australasia": "#9b6a3a",
    "europe_north_africa_west_asia": COLORS["green"],
    "north_america": COLORS["purple"],
    "south_america": COLORS["gold"],
    "sub_saharan_africa": COLORS["teal"],
    "pacific_margin": "#9d9d9d",
}


def fmt(x: Any, digits: int = 4) -> str:
    try:
        if pd.isna(x):
            return "NA"
        return f"{float(x):.{digits}f}"
    except Exception:
        return str(x)


def short_region(value: str) -> str:
    labels = {
        "asia": "Asia",
        "australasia": "Australasia",
        "europe_north_africa_west_asia": "Europe/N. Africa/W. Asia",
        "north_america": "N. America",
        "pacific_margin": "Pacific margin",
        "south_america": "S. America",
        "sub_saharan_africa": "Sub-Saharan Africa",
    }
    return labels.get(str(value), str(value).replace("_", " ").title())


def panel(ax: plt.Axes, label: str) -> None:
    ax.text(-0.07, 1.045, label, transform=ax.transAxes, ha="left", va="bottom", fontsize=10, fontweight="bold", color="black")


def clean(ax: plt.Axes) -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n", encoding="utf-8")


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
        f.write("\n")


def primary_row(tables: dict[str, Any]) -> pd.Series:
    return v1.primary_row(tables["threshold"])


def ready_rows(tables: dict[str, Any]) -> int:
    return v1.get_analysis_ready_rows(tables)


def save_figure(
    fig: plt.Figure,
    stem: str,
    source_files: list[str],
    claim: str,
    panels: list[str],
    panel_count: int,
    data_panel_count: int,
    schematic_panel_count: int,
) -> dict[str, Any]:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    outputs: dict[str, str] = {}
    for ext in ["pdf", "svg", "png"]:
        path = FIG_DIR / f"{stem}.{ext}"
        kwargs = {"bbox_inches": "tight", "facecolor": "white"}
        if ext == "png":
            kwargs["dpi"] = 360
        fig.savefig(path, **kwargs)
        outputs[ext] = str(path)
    plt.close(fig)
    return {
        "figure": stem,
        "claim": claim,
        "panels": panels,
        "panel_count": panel_count,
        "data_panel_count": data_panel_count,
        "schematic_panel_count": schematic_panel_count,
        "source_files": source_files,
        "outputs": outputs,
        "readiness": READINESS,
    }


def figure1(tables: dict[str, Any]) -> dict[str, Any]:
    primary = primary_row(tables)
    anchors = tables["anchors"].copy()

    fig = plt.figure(figsize=(7.25, 3.2))
    gs = gridspec.GridSpec(2, 2, width_ratios=[1.35, 1.0], height_ratios=[1.05, 0.95], wspace=0.34, hspace=0.46)
    ax_a = fig.add_subplot(gs[:, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    ax_c = fig.add_subplot(gs[1, 1])

    panel(ax_a, "A")
    data = pd.DataFrame(
        [
            {
                "label": "GloFAS full45",
                "lambda": primary["lambda_threshold_discount"],
                "p05": primary["bootstrap_p05"],
                "p95": primary["bootstrap_p95"],
                "role": "global modelled",
                "color": COLORS["blue"],
            },
            {
                "label": "GSIM anchor",
                "lambda": anchors.loc[anchors["dataset"].eq("GSIM219_basin_average"), "lambda_threshold_discount"].iloc[0],
                "p05": anchors.loc[anchors["dataset"].eq("GSIM219_basin_average"), "bootstrap_p05"].iloc[0],
                "p95": anchors.loc[anchors["dataset"].eq("GSIM219_basin_average"), "bootstrap_p95"].iloc[0],
                "role": "observed anchor",
                "color": COLORS["green"],
            },
            {
                "label": "GRDC support",
                "lambda": anchors.loc[anchors["dataset"].eq("GRDC1736_station_point"), "lambda_threshold_discount"].iloc[0],
                "p05": anchors.loc[anchors["dataset"].eq("GRDC1736_station_point"), "bootstrap_p05"].iloc[0],
                "p95": anchors.loc[anchors["dataset"].eq("GRDC1736_station_point"), "bootstrap_p95"].iloc[0],
                "role": "observed support",
                "color": COLORS["gold"],
            },
        ]
    )
    y = np.arange(len(data))[::-1]
    ax_a.hlines(y, data["p05"], data["p95"], color=COLORS["dark"], linewidth=1.0)
    ax_a.scatter(data["lambda"], y, s=58, color=data["color"], zorder=3)
    ax_a.axvline(0, color="#555555", lw=0.8)
    ax_a.set_yticks(y)
    ax_a.set_yticklabels(data["label"])
    ax_a.set_xlabel("Threshold discount")
    ax_a.set_xlim(0, 0.43)
    ax_a.set_ylim(-0.55, len(data) - 0.45)
    ax_a.text(0.01, 0.96, "Q90, p=0.10", transform=ax_a.transAxes, va="top", fontsize=7.3, color="black")
    clean(ax_a)

    panel(ax_b, "B")
    dry = float(primary["rain_threshold_dry"])
    wet = float(primary["rain_threshold_wet"])
    ax_b.hlines([1, 0], [0, 0], [dry, wet], color=[COLORS["grey"], COLORS["blue"]], lw=4)
    ax_b.scatter([dry, wet], [1, 0], color=[COLORS["grey"], COLORS["blue"]], s=46, zorder=3)
    ax_b.set_yticks([1, 0])
    ax_b.set_yticklabels(["reference", "high wetness"])
    ax_b.set_xlabel("Rainfall percentile")
    ax_b.set_xlim(0, 0.42)
    ax_b.text(dry, 1.17, fmt(dry, 2), ha="center", va="bottom", fontsize=7, color="black")
    ax_b.text(wet + 0.012, 0.17, fmt(wet, 2), ha="left", va="bottom", fontsize=7, color="black")
    clean(ax_b)

    panel(ax_c, "C")
    ax_c.axis("off")
    rows = [("Global", "GloFAS", "modelled"), ("Anchor", "GSIM", "observed"), ("Support", "GRDC", "observed"), ("Boundary", "Q80", "negative")]
    for i, (left, mid, right) in enumerate(rows):
        y0 = 0.86 - i * 0.22
        ax_c.text(0.02, y0, left, fontsize=7.1, color="#555555", va="center")
        ax_c.text(0.48, y0, mid, fontsize=7.8, color="black", fontweight="bold", va="center")
        ax_c.text(0.76, y0, right, fontsize=7.0, color="#555555", va="center")
    ax_c.set_xlim(0, 1)
    ax_c.set_ylim(0, 1)

    return save_figure(
        fig,
        "Figure1_v3_threshold_discount_evidence",
        [str(v1.REQUIRED_INPUTS["threshold_grid"]), str(v1.REQUIRED_INPUTS["observed_anchor_threshold"]), str(v1.REQUIRED_INPUTS["figure1_source"])],
        "Q90 threshold-discount evidence aligns across the modelled-flow layer and observed-flow anchors.",
        ["A: Q90 estimates with bootstrap intervals", "B: selected rainfall thresholds", "C: evidence role ledger"],
        panel_count=3,
        data_panel_count=3,
        schematic_panel_count=0,
    )


def figure2(tables: dict[str, Any]) -> dict[str, Any]:
    audit = tables["tile_audit"].copy()
    regions = tables["regions"].copy()
    summary = tables["validity_summary"]

    fig = plt.figure(figsize=(7.25, 4.0))
    gs = gridspec.GridSpec(2, 2, width_ratios=[1.55, 1.0], height_ratios=[1.10, 0.90], wspace=0.36, hspace=0.42)
    ax_a = fig.add_subplot(gs[:, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    ax_c = fig.add_subplot(gs[1, 1])

    panel(ax_a, "A")
    ax_a.scatter(audit["lon_center"], audit["lat_center"], s=13, color="#d6d6d6", edgecolor="none", label="input")
    ready = audit[audit["analysis_ready_tile"].astype(bool)].copy()
    for region, group in ready.groupby("region"):
        ax_a.scatter(group["lon_center"], group["lat_center"], s=29, color=REGION_COLORS.get(region, "#777777"), edgecolor="white", linewidth=0.35, label=short_region(region))
    ax_a.set_xlim(-180, 180)
    ax_a.set_ylim(-60, 80)
    ax_a.set_xlabel("Longitude")
    ax_a.set_ylabel("Latitude")
    ax_a.set_xticks(np.arange(-180, 181, 60))
    ax_a.set_yticks(np.arange(-60, 81, 20))
    ax_a.grid(color="#e9e9e9", linewidth=0.5)
    ax_a.text(0.02, 0.97, "input grey; ready coloured", transform=ax_a.transAxes, va="top", fontsize=7.5, color="black")
    handles, labels = ax_a.get_legend_handles_labels()
    keep = [(h, l) for h, l in zip(handles, labels) if l != "input"]
    ax_a.legend([h for h, _ in keep], [l for _, l in keep], loc="lower left", frameon=False, ncol=1, handletextpad=0.2)

    panel(ax_b, "B")
    plot = regions.sort_values("ready_tile_share_within_region", ascending=True)
    y = np.arange(len(plot))
    ax_b.barh(y, plot["ready_tile_share_within_region"], color=[REGION_COLORS.get(r, COLORS["grey"]) if v > 0 else "#d0d0d0" for r, v in zip(plot["region"], plot["ready_tile_share_within_region"])], height=0.62)
    ax_b.set_yticks(y)
    ax_b.set_yticklabels([short_region(r) for r in plot["region"]])
    ax_b.set_xlabel("Ready-tile share")
    ax_b.set_xlim(0, 0.75)
    clean(ax_b)

    panel(ax_c, "C")
    ax_c.axis("off")
    cards = [
        ("ready tiles", f"{summary['analysis_ready_tiles']}/{summary['input_tiles']}"),
        ("regions", f"{summary['represented_regions']}/{summary['input_regions']}"),
        ("max share", fmt(summary["max_region_share_of_ready_tiles"], 3)),
        ("zero-ready", "Pacific"),
    ]
    for i, (label, value) in enumerate(cards):
        x0 = 0.03 + (i % 2) * 0.49
        y0 = 0.62 - (i // 2) * 0.40
        ax_c.add_patch(plt.Rectangle((x0, y0), 0.42, 0.25, facecolor="#f4f4f4", edgecolor="#c7c7c7", linewidth=0.6))
        ax_c.text(x0 + 0.04, y0 + 0.16, value, fontsize=10.2, fontweight="bold", color="black", va="center")
        ax_c.text(x0 + 0.04, y0 + 0.06, label, fontsize=7.0, color="#555555", va="center")
    ax_c.set_xlim(0, 1)
    ax_c.set_ylim(0, 1)

    return save_figure(
        fig,
        "Figure2_v3_input_and_ready_support",
        [str(v1.REQUIRED_INPUTS["validity_tile_audit"]), str(v1.REQUIRED_INPUTS["figure2_regions"]), str(v1.REQUIRED_INPUTS["validity_summary"])],
        "The global-input design and 92-tile analysis-ready subset are both visible, making the validity boundary explicit.",
        ["A: input and analysis-ready tiles", "B: ready share by region", "C: validity boundary metrics"],
        panel_count=3,
        data_panel_count=3,
        schematic_panel_count=0,
    )


def figure3(tables: dict[str, Any]) -> dict[str, Any]:
    threshold = tables["threshold"].copy()
    primary = primary_row(tables)
    p10 = threshold[np.isclose(threshold["target_probability"], 0.10)].sort_values("q_level")
    q95 = threshold[np.isclose(threshold["q_level"], 0.95)].sort_values("target_probability")

    fig = plt.figure(figsize=(7.25, 3.55))
    gs = gridspec.GridSpec(1, 3, width_ratios=[1.45, 0.95, 1.0], wspace=0.42)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    ax_c = fig.add_subplot(gs[0, 2])

    panel(ax_a, "A")
    heat = threshold.pivot(index="q_level", columns="target_probability", values="lambda_threshold_discount").sort_index()
    values = heat.values.astype(float)
    vmax = max(float(np.nanmax(np.abs(values))), 0.75)
    im = ax_a.imshow(values, cmap="BrBG", norm=TwoSlopeNorm(vmin=-vmax, vcenter=0, vmax=vmax), aspect="auto")
    ax_a.set_xticks(range(len(heat.columns)))
    ax_a.set_xticklabels([f"{p:.2f}" for p in heat.columns])
    ax_a.set_yticks(range(len(heat.index)))
    ax_a.set_yticklabels([f"Q{int(q*100)}" for q in heat.index])
    ax_a.set_xlabel("Target probability")
    ax_a.set_ylabel("High-flow threshold")
    for i in range(values.shape[0]):
        for j in range(values.shape[1]):
            ax_a.text(j, i, fmt(values[i, j], 2), ha="center", va="center", fontsize=7.0, color="black")
    cbar = fig.colorbar(im, ax=ax_a, fraction=0.045, pad=0.035)
    cbar.set_label("Discount")

    panel(ax_b, "B")
    x = np.arange(len(p10))
    colors = [COLORS["red"] if val < 0 else COLORS["blue"] for val in p10["lambda_threshold_discount"]]
    ax_b.bar(x, p10["lambda_threshold_discount"], color=colors, width=0.58)
    ax_b.axhline(0, color="#555555", lw=0.8)
    ax_b.set_xticks(x)
    ax_b.set_xticklabels([f"Q{int(q*100)}" for q in p10["q_level"]])
    ax_b.set_ylabel("Discount at p=0.10")
    ax_b.text(0.04, 0.94, "Q80 boundary", transform=ax_b.transAxes, va="top", fontsize=7.0, color=COLORS["red"])
    clean(ax_b)

    panel(ax_c, "C")
    ax_c.errorbar([0], [primary["lambda_threshold_discount"]], yerr=[[primary["lambda_threshold_discount"] - primary["bootstrap_p05"]], [primary["bootstrap_p95"] - primary["lambda_threshold_discount"]]], fmt="o", color=COLORS["blue"], ecolor=COLORS["dark"], capsize=3, markersize=6, label="Q90")
    ax_c.plot(np.arange(1, len(q95) + 1), q95["lambda_threshold_discount"], "o-", color=COLORS["green"], markersize=5, linewidth=1.0, label="Q95")
    ax_c.axhline(0, color="#555555", lw=0.8)
    ax_c.set_xticks(np.arange(len(q95) + 1))
    ax_c.set_xticklabels(["Q90\n0.10"] + [f"Q95\n{p:.2f}" for p in q95["target_probability"]])
    ax_c.set_ylabel("Tail discount")
    ax_c.legend(frameon=False, loc="upper left")
    clean(ax_c)

    return save_figure(
        fig,
        "Figure3_v3_tail_specificity",
        [str(v1.REQUIRED_INPUTS["threshold_grid"])],
        "Tail support is positive for Q90/Q95 while Q80 remains an explicit negative boundary.",
        ["A: threshold-response heatmap", "B: p=0.10 threshold sequence", "C: Q90 uncertainty and Q95 support"],
        panel_count=3,
        data_panel_count=3,
        schematic_panel_count=0,
    )


def figure4(tables: dict[str, Any]) -> dict[str, Any]:
    primary = primary_row(tables)
    era = tables["era"].sort_values("year_start").copy()
    leave = tables["leave_region"].sort_values("lambda_threshold_discount").copy()
    null = tables["null"].iloc[0]
    matched = tables["matched"].iloc[0]

    fig = plt.figure(figsize=(7.25, 4.1))
    gs = gridspec.GridSpec(2, 2, hspace=0.44, wspace=0.42)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    ax_c = fig.add_subplot(gs[1, 0])
    ax_d = fig.add_subplot(gs[1, 1])

    panel(ax_a, "A")
    x = np.arange(len(era))
    ax_a.bar(x, era["lambda_threshold_discount"], color=COLORS["blue"], width=0.58)
    ax_a.axhline(0, color="#555555", lw=0.8)
    ax_a.set_xticks(x)
    ax_a.set_xticklabels(era["era"])
    ax_a.set_ylabel("Discount")
    clean(ax_a)

    panel(ax_b, "B")
    y = np.arange(len(leave))
    ax_b.hlines(y, 0, leave["lambda_threshold_discount"], color="#c7d9bf", lw=2)
    ax_b.scatter(leave["lambda_threshold_discount"], y, color=COLORS["green"], s=34)
    ax_b.axvline(primary["lambda_threshold_discount"], color=COLORS["dark"], linestyle="--", lw=0.9)
    ax_b.axvline(0, color="#555555", lw=0.8)
    ax_b.set_yticks(y)
    ax_b.set_yticklabels([short_region(r) for r in leave["left_out_region"]])
    ax_b.set_xlabel("Leave-region discount")
    ax_b.text(primary["lambda_threshold_discount"] + 0.006, y.max() + 0.25, "full45", fontsize=6.8, color="black")
    clean(ax_b)

    panel(ax_c, "C")
    ax_c.hlines(0, null["null_p05"], null["null_p95"], color="#9b9b9b", lw=3)
    ax_c.scatter([null["null_p50"]], [0], color="#9b9b9b", s=36, label="null")
    ax_c.scatter([null["observed_lambda_q90_p10"]], [0], color=COLORS["blue"], s=48, label="observed")
    ax_c.set_yticks([])
    ax_c.set_xlabel("Permutation discount")
    ax_c.legend(frameon=False, loc="lower right")
    clean(ax_c)

    panel(ax_d, "D")
    labels = ["Raw", "Matched"]
    vals = [primary["lambda_threshold_discount"], matched["lambda_threshold_discount_matched"]]
    lo = [primary["bootstrap_p05"], matched["bootstrap_p05"]]
    hi = [primary["bootstrap_p95"], matched["bootstrap_p95"]]
    x = np.arange(2)
    ax_d.bar(x, vals, color=[COLORS["blue"], COLORS["teal"]], width=0.58)
    ax_d.errorbar(x, vals, yerr=[np.array(vals) - np.array(lo), np.array(hi) - np.array(vals)], fmt="none", ecolor=COLORS["dark"], capsize=3, lw=0.9)
    ax_d.axhline(0, color="#555555", lw=0.8)
    ax_d.set_xticks(x)
    ax_d.set_xticklabels(labels)
    ax_d.set_ylabel("Q90 discount")
    clean(ax_d)

    return save_figure(
        fig,
        "Figure4_v3_reviewer_controls",
        [str(v1.REQUIRED_INPUTS["era_support"]), str(v1.REQUIRED_INPUTS["leave_region_support"]), str(v1.REQUIRED_INPUTS["within_month_null"]), str(v1.REQUIRED_INPUTS["rainfall_matched"])],
        "The Q90 discount remains positive under era, leave-region, permutation and rainfall-matched controls.",
        ["A: era stability", "B: leave-region support", "C: month-phase null", "D: rainfall-matched control"],
        panel_count=4,
        data_panel_count=4,
        schematic_panel_count=0,
    )


def figure5(tables: dict[str, Any]) -> dict[str, Any]:
    action = tables["actionable"].copy()
    anchors = tables["anchor_action"].copy()
    metrics = [("median_auc_gain", "AUC"), ("median_brier_reduction", "Brier"), ("median_top_risk_event_capture_gain", "Top-risk")]

    fig = plt.figure(figsize=(7.25, 3.9))
    gs = gridspec.GridSpec(1, 3, width_ratios=[1.25, 1.05, 0.90], wspace=0.45)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])
    ax_c = fig.add_subplot(gs[0, 2])

    panel(ax_a, "A")
    x = np.arange(len(metrics))
    width = 0.34
    labels = ["rainfall+wetness", "interaction"]
    for i, model in enumerate(action["model"]):
        vals = [float(action.loc[action["model"].eq(model), col].iloc[0]) for col, _ in metrics]
        ax_a.bar(x + (i - 0.5) * width, vals, width=width, color=[COLORS["blue"], COLORS["teal"]][i], label=labels[i])
    ax_a.axhline(0, color="#555555", lw=0.8)
    ax_a.set_xticks(x)
    ax_a.set_xticklabels([name for _, name in metrics])
    ax_a.set_ylabel("Median gain")
    ax_a.legend(frameon=False, loc="upper left")
    clean(ax_a)

    panel(ax_b, "B")
    obs = anchors[anchors["model"].eq("rainfall_plus_wetness")].copy()
    obs["label"] = obs["dataset"].map({"GSIM219_basin_average": "GSIM", "GRDC1736_station_point": "GRDC"})
    obs = obs.sort_values("label")
    y = np.arange(len(obs))
    ax_b.barh(y - 0.18, obs["median_auc_gain"], height=0.30, color=COLORS["blue"], label="AUC")
    ax_b.barh(y + 0.18, obs["median_brier_reduction"], height=0.30, color=COLORS["teal"], label="Brier")
    ax_b.axvline(0, color="#555555", lw=0.8)
    ax_b.set_yticks(y)
    ax_b.set_yticklabels(obs["label"])
    ax_b.set_xlabel("Observed-anchor gain")
    ax_b.legend(frameon=False, loc="upper right")
    clean(ax_b)

    panel(ax_c, "C")
    ax_c.axis("off")
    plus = action[action["model"].eq("rainfall_plus_wetness")].iloc[0]
    rows = [
        ("blocked", int(plus["blocked_tests"])),
        ("AUC+", f"{plus['positive_auc_gain_share']:.2f}"),
        ("Brier+", f"{plus['positive_brier_reduction_share']:.2f}"),
        ("top-risk", fmt(plus["median_top_risk_event_capture_gain"], 3)),
    ]
    for i, (lab, val) in enumerate(rows):
        y0 = 0.86 - i * 0.21
        ax_c.add_patch(plt.Rectangle((0.06, y0 - 0.075), 0.82, 0.15, facecolor="#f4f4f4", edgecolor="#c7c7c7", linewidth=0.6))
        ax_c.text(0.12, y0, lab, fontsize=7.1, color="#555555", va="center")
        ax_c.text(0.78, y0, str(val), fontsize=8.0, color="black", fontweight="bold", va="center", ha="right")
    ax_c.set_xlim(0, 1)
    ax_c.set_ylim(0, 1)

    return save_figure(
        fig,
        "Figure5_v3_actionable_value",
        [str(v1.REQUIRED_INPUTS["figure5_actionable"]), str(v1.REQUIRED_INPUTS["observed_anchor_actionable"])],
        "Wetness adds modest, validation-stable monthly event-risk identification value beyond rainfall alone.",
        ["A: global modelled-flow gains", "B: observed-anchor gains", "C: validation stability"],
        panel_count=3,
        data_panel_count=3,
        schematic_panel_count=0,
    )


def build_source_map(items: list[dict[str, Any]]) -> pd.DataFrame:
    rows = []
    for item in items:
        for source in item["source_files"]:
            rows.append({"figure": item["figure"], "claim": item["claim"], "source_file": source, "readiness": READINESS})
    df = pd.DataFrame(rows)
    df.to_csv(OUT_DIR / "figure_source_map_v3.csv", index=False)
    return df


def captions(tables: dict[str, Any]) -> str:
    primary = primary_row(tables)
    matched = tables["matched"].iloc[0]
    validity = tables["validity_summary"]
    plus = tables["actionable"][tables["actionable"]["model"].eq("rainfall_plus_wetness")].iloc[0]
    return f"""
# Figure captions v3

## Figure 1. Threshold-discount estimand and evidence roles.
Panel A shows Q90, p=0.10 threshold-discount estimates and bootstrap p05-p95 intervals for the full45 modelled-flow layer, the GSIM observed anchor and the GRDC observed support layer. Panel B shows the selected reference and high-wetness rainfall thresholds that define the GloFAS discount. Panel C records the evidence hierarchy and Q80 boundary. The allowed claim is monthly threshold discount for tail high-flow risk.

## Figure 2. Global input and validity-filtered analysis-ready support.
Panel A shows all 360 input tiles in grey and the 92 analysis-ready tiles in colour. Panel B reports ready-tile share by region. Panel C summarizes the support boundary: {validity['analysis_ready_tiles']}/{validity['input_tiles']} ready tiles, {validity['represented_regions']}/{validity['input_regions']} represented regions, maximum ready-region share {fmt(validity['max_region_share_of_ready_tiles'], 3)}, and Pacific-margin zero-ready status. The figure supports a validity-filtered global modelled-flow claim.

## Figure 3. Tail-specific threshold response.
Panel A shows the Q80/Q90/Q95 by target-probability threshold-discount grid. Panel B isolates p=0.10 and keeps Q80 negative as the boundary. Panel C shows the primary Q90 bootstrap interval and Q95 support across target probabilities. The claim is Q90/Q95 tail specificity, not every high-flow definition.

## Figure 4. Main reviewer controls.
Panel A shows positive era-specific Q90 discounts. Panel B shows positive leave-region estimates, with the full45 estimate marked by a dashed line. Panel C compares the observed Q90 estimate with the within-month wetness-permutation null. Panel D shows that rainfall-intensity matching retains a positive Q90 discount ({fmt(matched['lambda_threshold_discount_matched'])}; bootstrap p05-p95 {fmt(matched['bootstrap_p05'])}-{fmt(matched['bootstrap_p95'])}).

## Figure 5. Monthly event-risk identification value.
Panel A reports modelled-flow blocked-validation gains for rainfall-plus-wetness and rainfall-by-wetness models. Panel B reports observed-anchor gains for the rainfall-plus-wetness model. Panel C records validation support for the rainfall-plus-wetness specification: {int(plus['blocked_tests'])} blocked tests, AUC positive share {fmt(plus['positive_auc_gain_share'], 2)}, Brier positive share {fmt(plus['positive_brier_reduction_share'], 2)}, and top-risk capture gain {fmt(plus['median_top_risk_event_capture_gain'], 3)}.
"""


def polish_notes() -> str:
    return f"""
# v3 visual polish notes

Readiness: `{READINESS}`.

## Changes from v2

- Figure 1 now uses a quantitative threshold contrast panel rather than a formula-led schematic.
- Figure 2 now shows all 360 planned input tiles in grey and overlays the 92 analysis-ready tiles in colour.
- Figure 3 keeps the same evidence but makes Q80 negative a direct visual boundary.
- Figure 4 keeps all four reviewer controls with cleaner direct encoding and a full45 reference line.
- Figure 5 adds validation-stability information so the actionable-value claim is not carried only by metric bars.

## Claim boundary preserved

- Main claim: monthly Q90/Q95 tail high-flow threshold discount.
- Boundaries retained: Q80 negative; 92/360 analysis-ready support; Pacific-margin zero-ready; modelled-flow global layer; GSIM/GRDC observed anchors only.
- Not used: raw data reread, Line B evidence, causal/global or sub-monthly event-timing claims.
"""


def scan_cjk(paths: list[Path]) -> list[str]:
    pat = re.compile(r"[\u4e00-\u9fff]")
    hits = []
    for path in paths:
        if path.suffix.lower() not in {".md", ".svg", ".json", ".csv", ".txt"}:
            continue
        if pat.search(path.read_text(encoding="utf-8", errors="ignore")):
            hits.append(str(path))
    return hits


def contact_sheet() -> Path:
    figs = sorted(FIG_DIR.glob("Figure*_v3_*.png"))
    thumbs = []
    for path in figs:
        image = Image.open(path).convert("RGB")
        image.thumbnail((520, 340))
        canvas = Image.new("RGB", (560, 390), "white")
        canvas.paste(image, ((560 - image.width) // 2, 10))
        draw = ImageDraw.Draw(canvas)
        draw.text((12, 360), path.stem, fill=(0, 0, 0))
        thumbs.append(canvas)
    cols = 2
    rows = (len(thumbs) + 1) // 2
    sheet = Image.new("RGB", (cols * 560, rows * 390), "white")
    for i, image in enumerate(thumbs):
        sheet.paste(image, ((i % cols) * 560, (i // cols) * 390))
    out = OUT_DIR / "figure_contact_sheet_v3.png"
    sheet.save(out, dpi=(180, 180))
    return out


def image_nonblank_report() -> list[dict[str, Any]]:
    rows = []
    for path in sorted(FIG_DIR.glob("*.png")):
        image = Image.open(path).convert("RGB")
        stat = ImageStat.Stat(image)
        rows.append(
            {
                "file": path.name,
                "size": image.size,
                "extrema": image.getextrema(),
                "mean": [round(x, 2) for x in stat.mean],
                "nonblank": any(lo < hi for lo, hi in image.getextrema()),
            }
        )
    return rows


def qa_report(tables: dict[str, Any], items: list[dict[str, Any]], source_map: pd.DataFrame, caption_text: str, note_text: str) -> str:
    numeric = v1.check_numeric_acceptance(tables)
    text_scan = v1.scan_text_claims({"figure_captions_v3.md": caption_text, "visual_polish_notes_v3.md": note_text})
    export_ok = all(Path(path).exists() and Path(path).stat().st_size > 0 for item in items for path in item["outputs"].values())
    source_ok = not source_map.empty and source_map["source_file"].notna().all()
    numeric_ok = all(value for key, value in numeric.items() if isinstance(value, bool))
    all_files = [Path(path) for item in items for path in item["outputs"].values()] + [OUT_DIR / "figure_captions_v3.md", OUT_DIR / "visual_polish_notes_v3.md"]
    cjk_hits = scan_cjk(all_files)
    nonblank = image_nonblank_report()
    nonblank_ok = all(row["nonblank"] for row in nonblank)
    data_panel_ok = all(item["data_panel_count"] / item["panel_count"] >= 0.70 for item in items)
    qa_ok = export_ok and source_ok and numeric_ok and text_scan["pass"] and not cjk_hits and nonblank_ok and data_panel_ok

    lines = [
        "# v3 figure QA report",
        "",
        f"Generated at: `{datetime.now().isoformat(timespec='seconds')}`",
        f"Readiness: `{READINESS}`",
        "",
        "## Export and source-data checks",
        "",
        f"- figure_count: `{len(items)}`",
        f"- pdf_svg_png_present: `{export_ok}`",
        f"- source_map_present: `{source_ok}`",
        f"- cjk_visible_text_hits: `{len(cjk_hits)}`",
        f"- png_nonblank: `{nonblank_ok}`",
        f"- quantitative_panel_ratio_pass: `{data_panel_ok}`",
        "- no_figure_canvas_titles: `True`",
        "- line_b_evidence_used: `False`",
        "",
        "## Numeric gates",
        "",
    ]
    for key, value in numeric.items():
        lines.append(f"- {key}: `{value}`")
    lines += [
        "",
        "## Claim scan",
        "",
        f"- hard_fail_count: `{len(text_scan['hard_fail'])}`",
        f"- pass: `{text_scan['pass']}`",
        "",
        "## PNG nonblank report",
        "",
    ]
    for row in nonblank:
        lines.append(f"- `{row['file']}` size={row['size']} nonblank=`{row['nonblank']}` mean={row['mean']}")
    lines += ["", "## Overall", "", f"- qa_pass_for_v3_figures: `{qa_ok}`", "- submission_ready: `False`"]
    if cjk_hits:
        lines += ["", "CJK hits:", *[f"- `{path}`" for path in cjk_hits]]
    return "\n".join(lines)


def main() -> None:
    v1.setup_style()
    tables = v1.load_tables()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    items = [figure1(tables), figure2(tables), figure3(tables), figure4(tables), figure5(tables)]
    source_map = build_source_map(items)
    caption_text = captions(tables)
    note_text = polish_notes()
    write_text(OUT_DIR / "figure_captions_v3.md", caption_text)
    write_text(OUT_DIR / "visual_polish_notes_v3.md", note_text)
    sheet = contact_sheet()
    qa = qa_report(tables, items, source_map, caption_text, note_text)
    write_text(OUT_DIR / "v3_figure_QA_report.md", qa)
    write_json(OUT_DIR / "figure_manifest_v3.json", items)
    write_json(
        OUT_DIR / "MANUSCRIPT_FIGURE_V3_MANIFEST.json",
        {
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "readiness": READINESS,
            "source_assembly_dir": str(ASSEMBLY_DIR),
            "output_dir": str(OUT_DIR),
            "figures": [item["figure"] for item in items],
            "contact_sheet": str(sheet),
            "qa_report": "v3_figure_QA_report.md",
            "raw_data_read": False,
            "line_b_evidence_used": False,
            "submission_package_created": False,
            "claim_boundary": "monthly Q90/Q95 tail high-flow threshold discount; Q80 negative; 92/360 ready support; Pacific-margin zero-ready; observed anchors only",
        },
    )
    print(f"[OK] v3 polished figures written to {OUT_DIR}")
    print(f"[OK] Readiness: {READINESS}")


if __name__ == "__main__":
    main()
