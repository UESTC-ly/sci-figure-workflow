#!/usr/bin/env python3
"""Template 03: Non-Bar Multi-Panel Idioms — Degradation Trajectory (±1 SD Ribbon) & Speed-Accuracy Pareto."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from sci_fig import (
    PALETTE,
    add_panel_label,
    apply_preset,
    assert_panel_alignment,
    create_figure,
    export_figure,
    get_focus_style,
    list_themes,
    load_json_dataset,
    set_theme,
)

CAPTION = (
    "Ordered corruption robustness trajectory and latency–accuracy Pareto trade-off (n = 5 seeds). "
    "(a) Accuracy across increasing corruption severity (solid/dashed curves denote mean, shaded ribbon ±1 SD); "
    "(b) Latency–accuracy Pareto frontier highlighting the proposed model family against prior baselines."
)


def render(out_dir: Path, preset: str = "ieee_double", theme: str | None = None) -> Path:
    if theme:
        set_theme(theme)
    spec = apply_preset(preset)
    ds = load_json_dataset(Path(__file__).resolve().parent / "sample_benchmark.json")

    fig = create_figure(preset, height_cm=6.9)
    gs = fig.add_gridspec(1, 2, left=0.08, right=0.97, bottom=0.19, top=0.88, wspace=0.34)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])

    levels = ds.data["degradation_levels"]
    xs = np.arange(len(levels))
    traj = ds.data["trajectories"]

    for idx, (name, is_ours) in enumerate((("Ours", True), ("Baseline_A", False), ("Baseline_B", False))):
        m = np.array(traj[name]["mean"], dtype=float)
        sd = np.array(traj[name]["sd"], dtype=float)
        st = get_focus_style(is_ours, max(0, idx - 1))
        lbl = "Ours" if is_ours else name.replace("_", " ")
        ax_a.plot(xs, m, label=lbl, **st)
        ax_a.fill_between(xs, m - sd, m + sd, color=st["color"], alpha=0.16 if is_ours else 0.08, linewidth=0)

    # ICML Vision Mamba style tail gain double-arrow annotation
    y_hi = traj["Ours"]["mean"][-1]
    y_lo = traj["Baseline_A"]["mean"][-1]
    ax_a.annotate(
        "",
        xy=(3.08, y_hi),
        xytext=(3.08, y_lo),
        arrowprops={"arrowstyle": "<->", "color": PALETTE["crimson"], "lw": 1.0},
    )
    ax_a.text(2.96, (y_hi + y_lo) / 2.0, f"+{y_hi - y_lo:.1f} pp", ha="right", va="center", fontsize=spec.annot_font_pt, fontweight="bold", color=PALETTE["crimson"])

    ax_a.set_xticks(xs, levels)
    ax_a.set_xlim(-0.2, 3.35)
    ax_a.set_ylim(56.0, 95.0)
    ax_a.set_xlabel("Corruption Severity")
    ax_a.set_ylabel("Accuracy (%)")
    ax_a.grid(axis="y", color=PALETTE["grid"], linewidth=0.55)
    ax_a.legend(loc="lower left")
    add_panel_label(ax_a, "a", preset=preset, x=-0.13, y=1.04)

    models = ds.data["pareto_models"]
    ours_pts = sorted([m for m in models if m["is_ours"]], key=lambda d: d["latency_ms"])
    base_pts = [m for m in models if not m["is_ours"]]

    ax_b.plot(
        [m["latency_ms"] for m in ours_pts],
        [m["acc"] for m in ours_pts],
        color=PALETTE["navy"],
        linewidth=1.18,
        marker="o",
        markersize=3.8,
        markeredgecolor="#FFFFFF",
        markeredgewidth=0.30,
        label="Ours Family",
        zorder=5,
    )
    for m in ours_pts:
        ax_b.text(m["latency_ms"] + 0.25, m["acc"] - 0.55, m["name"], fontsize=spec.annot_font_pt, fontweight="bold", color=PALETTE["navy"])

    ax_b.scatter(
        [m["latency_ms"] for m in base_pts],
        [m["acc"] for m in base_pts],
        color=PALETTE["gray_dark"],
        marker="s",
        s=26,
        label="Prior Baselines",
        zorder=3,
    )
    for m in base_pts:
        ax_b.text(m["latency_ms"] + 0.25, m["acc"] - 0.55, m["name"], fontsize=spec.annot_font_pt, color=PALETTE["sub"])

    ax_b.set_xlim(1.2, 16.5)
    ax_b.set_ylim(83.5, 94.2)
    ax_b.set_xlabel("Inference Latency (ms)")
    ax_b.set_ylabel("Accuracy (%)")
    ax_b.grid(True, color=PALETTE["grid"], linewidth=0.55)
    ax_b.legend(loc="lower right")
    add_panel_label(ax_b, "b", preset=preset, x=-0.13, y=1.04)

    align = assert_panel_alignment(fig, tolerance_pt=1.5)
    out_base = out_dir / "tpl_03_pareto_and_trajectory"
    export_figure(
        fig,
        out_base,
        preset=preset,
        figure_type="quantitative",
        generator_script=Path(__file__),
        sources=ds.sources,
        alignment_report=align,
        caption=CAPTION,
    )
    plt.close(fig)
    return out_base


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preset", default="ieee_double")
    parser.add_argument("--theme", default=None, choices=list_themes())
    parser.add_argument("--out-dir", type=Path, default=Path(__file__).resolve().parents[1] / "examples_out")
    args = parser.parse_args()
    render(args.out_dir, preset=args.preset, theme=args.theme)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
