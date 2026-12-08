#!/usr/bin/env python3
"""Render rich multi-chart visual comparison sheets for all 21 curated publication themes.

Outputs:
    references/palette_themes_showcase.png   (All 21 themes: 3x7 rich poster, 4 mini-charts per theme)
    references/palette_themes_cool.png       (Group A: 7 cool muted themes, 6 mini-charts per theme)
    references/palette_themes_warm_bio.png   (Group B: 7 warm/botanical muted themes, 6 mini-charts per theme)
    references/palette_themes_vivid.png      (Group C: 7 classic vivid journal themes, 6 mini-charts per theme)
"""

from __future__ import annotations

import colorsys
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Rectangle  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from sci_fig.palette import THEME_META, THEMES, list_themes  # noqa: E402
from sci_fig.presets import apply_preset  # noqa: E402

SWATCH_KEYS = [
    ("navy", "主色\nOurs"),
    ("navy_tint", "主浅\n基线"),
    ("teal", "副色\n变体"),
    ("teal_tint", "副浅\n基线"),
    ("crimson", "警示\n阈值"),
    ("ochre", "暖辅\n次要"),
    ("gray_dark", "深灰"),
    ("gray_mid", "中灰"),
    ("gray", "浅灰"),
]


def _hex_hsv_s(hx: str) -> float:
    hx = hx.lstrip("#")
    r, g, b = int(hx[0:2], 16) / 255.0, int(hx[2:4], 16) / 255.0, int(hx[4:6], 16) / 255.0
    _, s, _ = colorsys.rgb_to_hsv(r, g, b)
    return s


def _style_mini_ax(ax: plt.Axes, pal: dict[str, str], compact: bool = False) -> None:
    lw = 0.50 if compact else 0.60
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(pal["spine"])
    ax.spines["bottom"].set_color(pal["spine"])
    ax.spines["left"].set_linewidth(lw)
    ax.spines["bottom"].set_linewidth(lw)
    ax.tick_params(
        colors=pal["spine"],
        labelcolor=pal["ink"],
        width=lw,
        length=1.8 if compact else 2.5,
        pad=1.4 if compact else 2.0,
        labelsize=4.4 if compact else 5.5,
    )
    ax.set_axisbelow(True)


def draw_mini_bar(ax: plt.Axes, pal: dict[str, str], compact: bool = False) -> None:
    x = np.array([0.0, 1.0])
    bw = 0.195
    vals = [(41.4, 41.9), (57.4, 57.4), (39.0, 39.3), (55.8, 55.8)]
    errs = [(6.4, 6.6), (4.5, 4.5), (4.4, 4.3), (7.2, 7.1)]
    cols = [pal["navy_tint"], pal["navy"], pal["teal_tint"], pal["teal"]]
    for bi, (pair, ep, c) in enumerate(zip(vals, errs, cols)):
        dx = (bi - 1.5) * bw
        ax.bar(
            x + dx, pair, width=bw * 0.86, color=c, edgecolor="none",
            yerr=ep, capsize=1.1 if compact else 1.5,
            error_kw={"elinewidth": 0.48 if compact else 0.60, "ecolor": pal["spine"]},
            zorder=3,
        )
    ax.set_ylim(24, 70)
    ax.set_xticks(x)
    ax.set_xticklabels(["光照", "复合"], fontsize=4.6 if compact else 5.8)
    ax.set_yticks([30, 50, 70])
    if compact:
        ax.set_yticklabels(["30", "50", "70"])
    ax.grid(axis="y", color=pal["grid"], linewidth=0.40)
    _style_mini_ax(ax, pal, compact=compact)


def draw_mini_slope(ax: plt.Axes, pal: dict[str, str], compact: bool = False) -> None:
    slopes = [
        (97.1, 97.1, pal["navy"], 1.55 if compact else 1.85, "Ours"),
        (95.8, 94.6, pal["gray_dark"], 0.80 if compact else 0.95, ""),
        (95.4, 86.9, pal["gray_mid"], 0.80 if compact else 0.95, ""),
        (80.4, 59.4, pal["crimson"], 1.15 if compact else 1.35, "26n"),
    ]
    for y0, y1, c, lw, tag in slopes:
        ax.plot([0, 1], [y0, y1], color=c, linewidth=lw, marker="o", markersize=2.3 if compact else 3.0, zorder=4 if tag else 3)
        if tag:
            ax.text(1.07, y1, tag, fontsize=4.2 if compact else 5.0, va="center", color=c, fontweight="bold" if tag == "Ours" else "normal")
    ax.set_xlim(-0.14, 1.38)
    ax.set_ylim(50, 105)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["0.08", "0.03"], fontsize=4.6 if compact else 5.8)
    ax.set_yticks([60, 80, 100])
    ax.grid(axis="y", color=pal["grid"], linewidth=0.40)
    _style_mini_ax(ax, pal, compact=compact)


def draw_mini_line(ax: plt.Axes, pal: dict[str, str], compact: bool = False) -> None:
    gx = np.arange(4)
    ms = 2.4 if compact else 3.1
    ax.plot(gx, [93.5, 93.4, 88.9, 65.5], color=pal["navy"], lw=1.45 if compact else 1.7, marker="o", ms=ms, zorder=5)
    ax.fill_between(gx, [91.5, 91.8, 87.5, 59.0], [95.5, 95.0, 90.3, 72.0], color=pal["navy_tint"], alpha=0.45, zorder=2)
    ax.plot(gx, [92.3, 92.4, 87.6, 68.8], color=pal["teal"], lw=1.15 if compact else 1.35, marker="D", ms=ms * 0.85, zorder=4)
    ax.plot(gx, [94.4, 88.6, 64.1, 34.5], color=pal["gray_mid"], lw=0.90 if compact else 1.1, ls="--", marker="s", ms=ms * 0.8, zorder=3)
    ax.axhline(80, color=pal["crimson"], lw=0.65 if compact else 0.78, ls=":", zorder=1)
    ax.set_xticks(gx)
    ax.set_xticklabels(["净", "光", "复", "极"], fontsize=4.6 if compact else 5.8)
    ax.set_ylim(22, 105)
    ax.set_yticks([40, 70, 100])
    ax.grid(axis="y", color=pal["grid"], linewidth=0.40)
    _style_mini_ax(ax, pal, compact=compact)


def draw_mini_forest(ax: plt.Axes, pal: dict[str, str], compact: bool = False) -> None:
    rows = [
        (15.6, 5.4, 25.8, pal["navy"], "o"),
        (16.6, 7.1, 26.1, pal["teal"], "D"),
        (16.1, 7.8, 24.4, pal["ink"], "s"),
        (-1.6, -13.1, 9.9, pal["crimson"], "^"),
    ]
    ax.axvline(0.0, color=pal["zero_line"], lw=0.65, ls="--", zorder=1)
    for yi, (mu, lo, hi, col, mk) in enumerate(rows):
        ax.hlines(yi, lo, hi, color=col, lw=1.25 if compact else 1.55, zorder=3)
        ax.plot(mu, yi, marker=mk, color=col, ms=3.0 if compact else 3.8, zorder=4)
    ax.set_yticks([0, 1, 2, 3])
    ax.set_yticklabels(["M4", "变体", "主效", "差值"], fontsize=4.3 if compact else 5.4)
    ax.invert_yaxis()
    ax.set_xlim(-17, 31)
    ax.set_xticks([-10, 0, 10, 20])
    ax.grid(axis="x", color=pal["grid"], linewidth=0.40)
    _style_mini_ax(ax, pal, compact=compact)


def draw_mini_scatter(ax: plt.Axes, pal: dict[str, str], compact: bool = False) -> None:
    ax.axvline(0.08, color=pal["crimson"], lw=0.68, ls="--", zorder=1)
    pts = [
        (0.030, 49.1, pal["navy"], "o", 26 if compact else 38, True),
        (0.074, 56.5, pal["gray_dark"], "^", 12 if compact else 18, False),
        (0.074, 81.2, pal["gray_mid"], "^", 12 if compact else 18, False),
        (0.095, 71.5, pal["ochre"], "P", 13 if compact else 19, False),
        (0.085, 67.2, pal["crimson"], "v", 13 if compact else 19, False),
        (0.085, 91.5, pal["crimson_tint"], "v", 13 if compact else 19, False),
    ]
    for fx, fy, col, mk, sz, is_ours in pts:
        ax.scatter(
            fx, fy, s=sz, color=col, marker=mk,
            edgecolor=pal["ink"] if is_ours else "white",
            linewidth=0.5 if is_ours else 0.35,
            zorder=5 if is_ours else 3,
        )
    ax.set_xlim(0.005, 0.13)
    ax.set_ylim(42, 98)
    ax.set_xticks([0.02, 0.08])
    ax.set_xticklabels(["0.02", "0.08"], fontsize=4.5 if compact else 5.5)
    ax.set_yticks([50, 75, 95])
    ax.grid(True, color=pal["grid"], linewidth=0.38)
    _style_mini_ax(ax, pal, compact=compact)


def draw_mini_heatmap_arch(ax: plt.Axes, pal: dict[str, str]) -> None:
    """Combined mini matrix heatmap (top) + soft-tinted neural arch block flow (bottom)."""
    ax.set_xlim(0, 4.0)
    ax.set_ylim(0, 3.0)
    ax.axis("off")

    # Top half: 3x4 annotated matrix preview (linear colormap from white -> navy_tint -> navy)
    cmap = LinearSegmentedColormap.from_list("theme_seq", ["#F8FAFC", pal["navy_tint"], pal["navy"]])
    mat = np.array([
        [0.88, 0.62, 0.45, 0.78],
        [0.95, 0.84, 0.71, 0.91],
        [0.54, 0.32, 0.90, 0.68],
    ])
    for r in range(3):
        for c in range(4):
            val = mat[r, c]
            y0 = 1.55 + (2 - r) * 0.45
            ax.add_patch(Rectangle((c * 0.96 + 0.06, y0), 0.88, 0.40, facecolor=cmap(val), edgecolor="white", lw=0.4))
            txt_col = "white" if val > 0.76 else pal["ink"]
            ax.text(c * 0.96 + 0.50, y0 + 0.20, f"{int(val*100)}", fontsize=4.3, ha="center", va="center", color=txt_col)

    # Bottom half: 3-block mini architecture pipeline using pastel fills + theme borders
    blocks = [
        (0.08, "2D/3D\nEnc", pal["navy_light"], pal["navy"]),
        (1.48, "Gate\nFusion", pal["teal_light"], pal["teal"]),
        (2.88, "EDL\nHead", pal["crimson_light"], pal["crimson"]),
    ]
    for bx, label, fc, ec in blocks:
        ax.add_patch(FancyBboxPatch((bx, 0.18), 1.00, 0.86, boxstyle="round,pad=0.04,rounding_size=0.08",
                                    facecolor=fc, edgecolor=ec, linewidth=0.85))
        ax.text(bx + 0.50, 0.61, label, fontsize=4.4, ha="center", va="center", color=pal["ink"], fontweight="bold", linespacing=1.15)
    for ax0 in (1.13, 2.53):
        ax.annotate("", xy=(ax0 + 0.30, 0.61), xytext=(ax0, 0.61),
                    arrowprops=dict(arrowstyle="-|>", color=pal["spine"], lw=0.75, mutation_scale=6))


def render_detailed_sheet(names: list[str], sheet_title: str, out_path: Path) -> None:
    apply_preset("thesis_cn")
    n = len(names)
    fig = plt.figure(figsize=(31.5 / 2.54, (3.40 * n + 1.5) / 2.54), dpi=260, facecolor="white")
    fig.text(0.022, 0.972, sheet_title, fontsize=10.5, fontweight="bold", color="#1F2937", va="top")

    gs = fig.add_gridspec(
        n,
        7,
        width_ratios=[2.55, 0.88, 0.86, 0.92, 0.94, 0.88, 0.98],
        left=0.022,
        right=0.986,
        top=0.928,
        bottom=0.032,
        hspace=0.58,
        wspace=0.25,
    )
    headers = ["", "2×2 无框柱图", "坡度图 (Slope)", "折线 + 误差带", "95% CI 森林图", "帕累托散点", "热图 + 架构块"]

    for row, tname in enumerate(names):
        pal = THEMES[tname]
        meta = THEME_META[tname]
        max_s = max(_hex_hsv_s(pal[k]) for k, _ in SWATCH_KEYS)

        # Col 0: swatches + hex codes + theme title + tier badge
        ax_sw = fig.add_subplot(gs[row, 0])
        ax_sw.set_xlim(0, len(SWATCH_KEYS))
        ax_sw.set_ylim(0, 1.60)
        ax_sw.axis("off")
        ax_sw.text(0.0, 1.38, f"{tname}  |  {meta['label_zh']}", fontsize=8.0, fontweight="bold", color=pal["ink"], va="bottom")
        ax_sw.text(0.0, 1.15, f"[{meta['tier']}]  {meta['inspiration']}  (max HSV S = {max_s:.2f})", fontsize=5.7, color=pal["sub"], va="bottom")
        for ci, (k, lbl) in enumerate(SWATCH_KEYS):
            hx = pal[k]
            ax_sw.add_patch(Rectangle((ci + 0.08, 0.44), 0.84, 0.62, facecolor=hx, edgecolor="none"))
            ax_sw.text(ci + 0.5, 0.33, hx.upper(), fontsize=4.9, ha="center", va="top", color=pal["ink"], family="DejaVu Sans")
            if row == 0:
                ax_sw.text(ci + 0.5, 0.14, lbl, fontsize=4.6, ha="center", va="top", color=pal["sub"], linespacing=1.15)

        drawers = [
            (1, lambda a: draw_mini_bar(a, pal, compact=False)),
            (2, lambda a: draw_mini_slope(a, pal, compact=False)),
            (3, lambda a: draw_mini_line(a, pal, compact=False)),
            (4, lambda a: draw_mini_forest(a, pal, compact=False)),
            (5, lambda a: draw_mini_scatter(a, pal, compact=False)),
            (6, lambda a: draw_mini_heatmap_arch(a, pal)),
        ]
        for ci, fn in drawers:
            ax = fig.add_subplot(gs[row, ci])
            fn(ax)
            if row == 0:
                ax.set_title(headers[ci], fontsize=7.2, pad=7, color="#1F2937", fontweight="bold")

    fig.savefig(out_path, dpi=260, facecolor="white")
    plt.close(fig)
    print(f"Saved -> {out_path}")


def render_rich_overview_21(cool: list[str], warm: list[str], vivid: list[str], out_path: Path) -> None:
    """3-column x 7-row rich poster: EVERY theme card shows swatch ribbon + 5 real mini-charts."""
    apply_preset("thesis_cn")
    fig = plt.figure(figsize=(42.5 / 2.54, 31.8 / 2.54), dpi=220, facecolor="#F4F6F9")

    # Background axes behind all chart axes so white card frames never occlude plots
    bg_ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], zorder=-10)
    bg_ax.set_xlim(0.0, 1.0)
    bg_ax.set_ylim(0.0, 1.0)
    bg_ax.axis("off")

    col_groups = [
        ("A 组 · 冷色 / 经典低饱和工程系（7 套）", cool),
        ("B 组 · 绿调 / 暖调 / 紫调低饱和系（7 套）", warm),
        ("C 组 · 经典顶刊明快 / 非低饱和原色系（7 套）", vivid),
    ]
    outer = fig.add_gridspec(7, 3, left=0.015, right=0.985, top=0.942, bottom=0.016, hspace=0.14, wspace=0.048)

    for ci, (gtitle, gnames) in enumerate(col_groups):
        bbox_top = outer[0, ci].get_position(fig)
        bg_ax.text(
            bbox_top.x0, 0.956, gtitle,
            fontsize=10.5, fontweight="bold", color="#1E293B", va="bottom", ha="left",
        )
        for ri, tname in enumerate(gnames):
            pal = THEMES[tname]
            meta = THEME_META[tname]
            max_s = max(_hex_hsv_s(pal[k]) for k, _ in SWATCH_KEYS)
            pos = outer[ri, ci].get_position(fig)

            # White paper card frame on background layer (zorder=-5 < chart axes zorder=5)
            bg_ax.add_patch(
                Rectangle(
                    (pos.x0, pos.y0), pos.width, pos.height,
                    facecolor="white", edgecolor="#D8E0E8", linewidth=0.80, zorder=-5,
                )
            )

            # Header strip + 9-color ribbon + HEX codes inside top 36% of card
            h_ax = fig.add_axes([pos.x0 + 0.0055, pos.y0 + pos.height * 0.62, pos.width - 0.011, pos.height * 0.35], zorder=5)
            h_ax.set_xlim(0, 9.0)
            h_ax.set_ylim(0, 1.22)
            h_ax.axis("off")
            h_ax.text(0.0, 0.80, f"{tname}  |  {meta['label_zh']}", fontsize=6.4, fontweight="bold", color=pal["ink"], va="bottom")
            tier_bg = pal["navy_light"] if meta["group"] != "vivid" else pal["crimson_light"]
            tier_fg = pal["navy"] if meta["group"] != "vivid" else pal["crimson"]
            h_ax.text(
                8.97, 0.82, f"{meta['tier']} S={max_s:.2f}",
                fontsize=4.6, color=tier_fg, ha="right", va="bottom", fontweight="bold",
                bbox=dict(facecolor=tier_bg, edgecolor="none", pad=1.1),
            )
            for si, (k, _) in enumerate(SWATCH_KEYS):
                hx = pal[k]
                h_ax.add_patch(Rectangle((si + 0.04, 0.31), 0.92, 0.37, facecolor=hx, edgecolor="none"))
                h_ax.text(si + 0.50, 0.23, hx.upper(), fontsize=3.6, ha="center", va="top", color=pal["sub"], family="DejaVu Sans")

            # Bottom 58% of card: 5 real mini-charts (Bar | Line+CI | Forest | Scatter | Heatmap+Arch)
            y_bot = pos.y0 + pos.height * 0.11
            ch_h = pos.height * 0.44
            pad_l = 0.0145
            pad_r = 0.0055
            gap = 0.0125
            ch_w = (pos.width - pad_l - pad_r - 4 * gap) / 5.0

            specs = [
                (0, 0.0, "柱图", lambda a: draw_mini_bar(a, pal, compact=True)),
                (1, 0.0, "折线", lambda a: draw_mini_line(a, pal, compact=True)),
                (2, 0.003, "森林图", lambda a: draw_mini_forest(a, pal, compact=True)),
                (3, 0.0, "散点", lambda a: draw_mini_scatter(a, pal, compact=True)),
                (4, -0.004, "热图/架构", lambda a: draw_mini_heatmap_arch(a, pal)),
            ]
            for idx, x_nudge, mini_lbl, fn in specs:
                ax_m = fig.add_axes(
                    [pos.x0 + pad_l + (ch_w + gap) * idx + x_nudge, y_bot, ch_w - abs(x_nudge) * 0.35, ch_h],
                    zorder=5,
                )
                ax_m.set_facecolor("white")
                fn(ax_m)
                if ri == 0:
                    ax_m.set_title(mini_lbl, fontsize=4.6, pad=2.0, color="#475569")

    fig.savefig(out_path, dpi=220, facecolor="#F4F6F9")
    plt.close(fig)
    print(f"Saved -> {out_path}")


def main() -> None:
    out_dir = Path(__file__).resolve().parent
    cool = list_themes("cool")
    warm = list_themes("warm_bio")
    vivid = list_themes("vivid")

    render_detailed_sheet(cool, "A 组：冷色 / 经典低饱和顶刊与工程系（7 套 × 6 类实图预览）", out_dir / "palette_themes_cool.png")
    render_detailed_sheet(warm, "B 组：绿调 / 暖调 / 紫调 / 色盲安全低饱和系（7 套 × 6 类实图预览）", out_dir / "palette_themes_warm_bio.png")
    render_detailed_sheet(vivid, "C 组：经典顶刊明快 / 非低饱和高辨识度原色系（7 套 × 6 类实图预览）", out_dir / "palette_themes_vivid.png")
    render_rich_overview_21(cool, warm, vivid, out_dir / "palette_themes_showcase.png")


if __name__ == "__main__":
    main()
