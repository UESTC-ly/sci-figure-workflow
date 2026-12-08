#!/usr/bin/env python3
"""Template 01: Borderless 2x2 Factorial Bar Plot + Paired 95% Student-t CI Forest Plot."""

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
    get_factorial_styles,
    list_themes,
    load_json_dataset,
    mean_sd,
    paired_diff_ci95,
    set_theme,
)

CAPTION = (
    "2×2 factorial attribution and paired 95% Student-t confidence intervals across five random seeds (n = 5). "
    "(a) Mean accuracy (±1 SD) of two backbones before and after physical augmentation; "
    "(b) Paired intervention gain Δ (percentage points) with two-sided 95% Student-t intervals."
)


def render(out_dir: Path, preset: str = "ieee_double", theme: str | None = None) -> Path:
    if theme:
        set_theme(theme)
    spec = apply_preset(preset)
    ds = load_json_dataset(Path(__file__).resolve().parent / "sample_benchmark.json")
    fac = ds.data["factorial_2x2"]

    fig = create_figure(preset, height_cm=6.8)
    gs = fig.add_gridspec(1, 2, left=0.08, right=0.97, bottom=0.19, top=0.88, wspace=0.36)
    ax_a = fig.add_subplot(gs[0, 0])
    ax_b = fig.add_subplot(gs[0, 1])

    keys = ("Backbone_Base", "Backbone_Plus", "Variant_Base", "Variant_Plus")
    labels = ("Backbone\n(Clean)", "Backbone\n(+Aug)", "Variant\n(Clean)", "Variant\n(+Aug)")
    styles = get_factorial_styles()
    xs = np.arange(len(keys))
    means, sds = zip(*(mean_sd(fac[k]) for k in keys))

    ax_a.bar(
        xs,
        means,
        width=0.56,
        color=[s.color for s in styles],
        edgecolor="none",
        yerr=sds,
        error_kw={"ecolor": PALETTE["spine"], "elinewidth": 0.85, "capsize": 2.6, "capthick": 0.85},
        zorder=3,
    )
    for x, m, sd in zip(xs, means, sds):
        ax_a.text(x, m + sd + 0.45, f"{m:.1f}", ha="center", va="bottom", fontsize=spec.annot_font_pt, color=PALETTE["ink"])
    ax_a.set_xticks(xs, labels)
    ax_a.set_ylim(75.0, 96.0)
    ax_a.set_ylabel("Accuracy (%)")
    ax_a.grid(axis="y", color=PALETTE["grid"], linewidth=0.55, zorder=0)
    add_panel_label(ax_a, "a", preset=preset, x=-0.13, y=1.04)

    d1 = paired_diff_ci95(fac["Backbone_Plus"], fac["Backbone_Base"])
    d2 = paired_diff_ci95(fac["Variant_Plus"], fac["Variant_Base"])
    d3 = paired_diff_ci95(fac["Variant_Plus"], fac["Backbone_Plus"])
    pairs = [("Backbone: +Aug vs Clean", d1, PALETTE["navy"]), ("Variant: +Aug vs Clean", d2, PALETTE["teal"]), ("+Aug: Variant vs Backbone", d3, PALETTE["crimson"])]

    ax_b.axvline(0.0, color=PALETTE["zero_line"], linestyle="--", linewidth=0.80, zorder=1)
    ys = np.arange(len(pairs))[::-1]
    for y, (lbl, stat, col) in zip(ys, pairs):
        m_d, lo, hi = stat["mean_diff"], stat["ci95_low"], stat["ci95_high"]
        ax_b.errorbar(
            m_d, y, xerr=[[m_d - lo], [hi - m_d]],
            fmt="o", color=col, markersize=5.0, elinewidth=1.25, capsize=3.0, capthick=1.0, zorder=4,
        )
        ax_b.text(hi + 0.22, y, f"+{m_d:.2f} pp", va="center", ha="left", fontsize=spec.annot_font_pt, color=PALETTE["ink"])

    ax_b.set_yticks(ys, [p[0] for p in pairs])
    ax_b.set_xlim(-0.8, 10.6)
    ax_b.set_ylim(-0.6, 2.6)
    ax_b.set_xlabel("Paired Gain Δ (percentage points)")
    ax_b.grid(axis="x", color=PALETTE["grid"], linewidth=0.55, zorder=0)
    add_panel_label(ax_b, "b", preset=preset, x=-0.28, y=1.04)

    align = assert_panel_alignment(fig, tolerance_pt=1.5)
    out_base = out_dir / "tpl_01_factorial_and_forest"
    export_figure(
        fig,
        out_base,
        preset=preset,
        figure_type="quantitative",
        generator_script=Path(__file__),
        sources=ds.sources,
        statistics={"n_seeds": len(ds.data["seeds"])},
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
