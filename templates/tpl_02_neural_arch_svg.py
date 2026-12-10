#!/usr/bin/env python3
"""Template 02: Classic Opaque Serif Academic Neural Architecture SVG.

Canonical blueprint following `references/STYLE_PROFILE_CLASSIC_OPAQUE.md`
(YOLOv10 NeurIPS'24, InternImage TPAMI'23, RobustDet IJCV'25, BEVFusion ICRA'23):
- Pure `#FFFFFF` ground (zero translucent jelly backdrops, shadows, or gradients)
- Solid dark hero modules with crisp bold `#FFFFFF` text + opaque flat pastel micro-blocks
- Pure `#000000` strokes & primary arrows, single-point `#A62020` crimson gating stream
- Grid-free 3-face flat isometric 3D cuboids & crisp white black-bordered rule box
- Unified `Times New Roman` (+ `Songti SC` CJK fallback) serif with true baseline-shift scripts
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image

from sci_fig import export_svg_document, get_preset, list_themes, primitives as P, set_theme

PT_PER_CM = 72.0 / 2.54
C = P.CLASSIC_OPAQUE_COLORS

CAPTION = (
    "Classic Opaque Serif Academic macro-micro dual-stream architecture blueprint with embedded input/output patches. "
    "(a) Dual-stream encoder extracts multi-scale appearance features and auxiliary geometric reliability cues, fused by a "
    "zero-initialized gated mixer (highlighted) to predict the spatial response map; "
    "(b) Single-scale gated block detail (×3) and white-bordered fallback identity properties."
)


def _make_demo_sensor_patches() -> tuple[Image.Image, Image.Image]:
    """Generate deterministic structured 2D surface + target patch and output response heatmap."""
    yy, xx = np.mgrid[0:96, 0:96]
    rng = np.random.default_rng(7)
    tex = 148.0 + 18.0 * np.sin(xx / 9.0) * np.cos(yy / 11.0) + rng.normal(0, 7.0, (96, 96))
    obj = np.exp(-((xx - 52.0) ** 2 + (yy - 44.0) ** 2) / (2.0 * 11.0**2))
    gray = np.clip(tex * (1.0 - 0.52 * obj) + 32.0 * obj, 20, 235).astype(np.uint8)
    in_img = Image.fromarray(np.stack([gray, gray, gray], axis=-1), mode="RGB")

    h_r = np.clip(40 + 190 * obj, 0, 255).astype(np.uint8)
    h_g = np.clip(62 + 108 * obj * (1.0 - 0.35 * obj), 0, 255).astype(np.uint8)
    h_b = np.clip(102 * (1.0 - 0.72 * obj) + 38, 0, 255).astype(np.uint8)
    out_img = Image.fromarray(np.stack([h_r, h_g, h_b], axis=-1), mode="RGB")
    return in_img, out_img


def render(out_dir: Path, preset: str = "ieee_double", theme: str | None = None) -> Path:
    if theme:
        set_theme(theme)
    spec = get_preset(preset)
    w_cm, h_cm = spec.width_cm, 6.2
    W, H = w_cm * PT_PER_CM, h_cm * PT_PER_CM  # exact 1:1 printed pt coordinate space
    sx = W / 515.62  # cleanly scales when rendered with other column presets
    w_pt, h_pt = W, H
    W = 515.62
    H = h_pt / sx

    in_patch, out_heatmap = _make_demo_sensor_patches()
    mi, sub = P.svg_math_italic, P.svg_sub

    svg: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_pt:.2f}pt" height="{h_pt:.2f}pt" '
        f'viewBox="0 0 {W:.2f} {H:.2f}" style="background:#FFFFFF;font-family:{P.FONT_SERIF};">',
        f'  <rect x="0" y="0" width="{W:.2f}" height="{H:.2f}" fill="#FFFFFF"/>',
        *P.svg_defs_classic_arrows(),
        P.dashed_divider(344.0, 8.0, 344.0, 166.0, color=C["black"], stroke_w=0.80, dash="4.0,2.8"),
    ]

    # ---------------- Panel (a): RobustDet / BEVFusion macro dual-stream overview ----------------
    svg.extend(P.embedded_image_box(16.0, 34.0, 44.0, 44.0, in_patch, stroke=C["black"], stroke_w=0.82))
    svg.append(P.svg_text(38.0, 28.5, f"{sub(mi('I'), '2D', 6.2)}({mi('H')}×{mi('W')})", size=6.2, weight=700))
    svg.extend(P.patch_token_strip(8.0, 102.5, 10.2, 10.2, in_patch, grid=(3, 3), show_head=2, show_tail=2, gap=1.3, stroke=C["black"]))
    svg.append(P.svg_text(35.5, 123.0, "Patch Tokens", size=5.5))

    # Solid navy primary trapezoid backbone (white bold text)
    svg.append(P.classic_trapezoid(74.0, 32.0, 46.0, 48.0, inset=7.5, fill=C["hero_navy"]))
    svg.append(P.svg_text(96.0, 54.0, "2D", size=6.2, color=C["white"], weight=700))
    svg.append(P.svg_text(96.0, 62.8, "Backbone", size=5.8, color=C["white"], weight=700))
    svg.append(P.svg_text(97.0, 88.8, f"{mi('s')} = 4, 8, 16", size=5.3))

    # Flat grid-free cascading isometric 3D feature cuboids
    svg.extend(P.flat_isometric_cuboid(131.0, 39.0, 8.5, 34.0, depth=3.5))
    svg.extend(P.flat_isometric_cuboid(143.0, 44.0, 7.8, 24.0, depth=3.1))
    svg.extend(P.flat_isometric_cuboid(154.0, 48.0, 7.0, 16.0, depth=2.8))
    svg.append(P.svg_text(147.0, 32.5, f"{sub(mi('F'), '2D', 6.1)}({mi('s')})", size=6.1))

    # Solid olive auxiliary encoder branch (white bold text)
    svg.append(P.classic_box(74.0, 95.0, 46.0, 26.0, fill=C["hero_olive"], stroke_w=0.92))
    svg.append(P.svg_text(97.0, 106.4, "Aux. Enc.", size=5.8, color=C["white"], weight=700))
    svg.append(P.svg_text(97.0, 115.2, "Reliability", size=5.1, color=C["white"]))

    svg.append(P.classic_box(131.0, 97.0, 33.0, 22.0, fill=C["fill_green"], stroke_w=0.86))
    svg.append(P.svg_text(147.5, 110.2, f"{sub(mi('R'), '3D', 6.0)}({mi('s')})", size=6.0, weight=700))

    # Core innovation hero block (burnt sienna, white bold text)
    svg.append(P.classic_box(178.0, 42.0, 56.0, 66.0, fill=C["hero_orange"], stroke_w=1.02, rx=4.8))
    svg.append(P.svg_text(206.0, 62.5, "Gated", size=6.8, color=C["white"], weight=700))
    svg.append(P.svg_text(206.0, 72.0, "Mixer", size=6.8, color=C["white"], weight=700))
    svg.append('  <line x1="186.0" y1="79.5" x2="226.0" y2="79.5" stroke="#FFFFFF" stroke-width="0.6" stroke-dasharray="2.2,1.6"/>')
    svg.append(P.svg_text(206.0, 90.0, "Zero-Init", size=5.4, color=C["white"]))
    svg.append(P.svg_text(206.0, 98.8, "(Ours)", size=5.3, color=C["white"], weight=700))

    # Grid-free flat 3D fused cuboid
    svg.extend(P.flat_isometric_cuboid(246.0, 59.0, 24.0, 32.0, depth=5.2, front=C["fill_gray"], top=C["fill_gray_top"], side=C["fill_gray_side"]))
    svg.append(P.svg_text(258.0, 77.2, f"{sub(mi('F'), 'out', 6.2)}", size=6.2, weight=700))
    svg.append(P.svg_text(260.0, 100.5, f"{mi('C')}×{mi('H')}/4", size=5.2))

    # Embedded sharp output prediction map + crisp RoI box
    svg.extend(P.embedded_image_box(286.0, 53.0, 44.0, 44.0, out_heatmap, stroke=C["black"], stroke_w=0.82, roi_norm=(0.34, 0.26, 0.38, 0.38), roi_color=C["crimson"]))
    svg.append(P.svg_text(308.0, 107.0, f"{sub(mi('P'), 'fg', 6.0)} Map", size=6.0, weight=700))

    # Primary black & reliability crimson arrows
    svg.extend(P.classic_arrow([(60.0, 56.0), (73.2, 56.0)]))
    svg.extend(P.classic_arrow([(64.8, 107.6), (73.2, 107.6)], color=C["gray_dash"], stroke_w=0.80, dashed=True))
    svg.extend(P.classic_arrow([(120.0, 56.0), (130.2, 56.0)]))
    svg.extend(P.classic_arrow([(164.0, 56.0), (177.2, 56.0)]))
    svg.extend(P.classic_arrow([(120.0, 108.0), (130.2, 108.0)], color=C["crimson"], stroke_w=0.84))
    svg.extend(P.classic_arrow([(164.0, 108.0), (170.5, 108.0), (170.5, 92.0), (177.2, 92.0)], color=C["crimson"], stroke_w=0.84))
    svg.extend(P.classic_arrow([(234.0, 75.0), (245.2, 75.0)]))
    svg.extend(P.classic_arrow([(275.2, 75.0), (285.2, 75.0)]))

    # Compact RobustDet-style white dashed legend capsule
    svg.append(P.classic_legend_capsule(22.0, 134.0, 298.0, 16.0))
    ly = 142.0
    svg.extend(P.classic_arrow([(32.0, ly), (50.0, ly)], color=C["black"]))
    svg.append(P.svg_text(53.5, ly + 2.0, "Feature flow", size=5.3, anchor="start"))
    svg.extend(P.classic_arrow([(102.0, ly), (120.0, ly)], color=C["crimson"]))
    svg.append(P.svg_text(123.5, ly + 2.0, f"{sub(mi('R'), '3D', 5.3)} gate flow", size=5.3, anchor="start"))
    svg.extend(P.classic_arrow([(174.0, ly), (192.0, ly)], color=C["gray_dash"], dashed=True))
    svg.append(P.svg_text(195.5, ly + 2.0, "Patch tokens", size=5.3, anchor="start"))
    svg.append(P.classic_box(248.0, ly - 3.8, 10.0, 7.6, fill=C["hero_orange"], stroke_w=0.72, rx=1.4))
    svg.append(P.svg_text(261.5, ly + 2.0, "Core module", size=5.3, anchor="start"))

    # ---------------- Panel (b): YOLOv10 micro-block + InternImage rule box ----------------
    svg.extend(P.repeat_frame(358.0, 16.0, 142.0, 78.0, label_svg="×3", label_pt=5.4))
    svg.append(P.classic_box(370.0, 26.0, 48.0, 18.0, fill=C["fill_blue"], stroke_w=0.86))
    svg.append(P.svg_text(394.0, 37.0, "Conv 1×1", size=5.7, weight=700))
    svg.append(P.classic_box(370.0, 56.0, 48.0, 20.0, fill=C["crimson_fill"], stroke=C["crimson"], stroke_w=1.12))
    svg.append(P.svg_text(394.0, 65.0, f"Gate ({sub(mi('γ'), 'g', 5.4, italic=True)})", size=5.4, color=C["crimson_dark"], weight=700))
    svg.append(P.svg_text(394.0, 72.8, f"{sub('BN', '0', 4.9)} = 0", size=4.9, color=C["crimson_dark"]))
    svg.extend(P.classic_circle_op(448.0, 66.0, "⊙", r=5.6, size=7.8, dy=2.6))
    svg.extend(P.classic_circle_op(480.0, 66.0, "+", r=5.6, size=8.2, dy=2.7))
    svg.extend(P.classic_arrow([(394.0, 44.0), (394.0, 55.2)]))
    svg.extend(P.classic_arrow([(418.0, 66.0), (441.6, 66.0)]))
    svg.extend(P.classic_arrow([(453.6, 66.0), (473.6, 66.0)]))
    svg.extend(P.classic_arrow([(448.0, 34.0), (448.0, 59.6)], color=C["crimson"], stroke_w=0.82))
    svg.append(P.svg_text(448.0, 30.8, f"{sub(mi('R'), '3D', 5.4)}", size=5.4, color=C["crimson_dark"], weight=700))
    svg.extend(P.classic_arrow([(418.0, 35.0), (480.0, 35.0), (480.0, 59.6)], halo=True))

    svg.extend(P.classic_rule_box(358.0, 102.0, 142.0, 48.0, "Identity Guarantees", title_pt=6.2))
    svg.append(P.svg_text(366.0, 129.5, f"(1) Init: {sub(mi('γ'), 'g', 5.2, italic=True)} = 0 ⇒ {sub(mi('F'), 'out', 5.3)} ≡ {sub(mi('F'), '2D', 5.3)}", size=5.2, anchor="start"))
    svg.append(P.svg_text(366.0, 141.5, f"(2) Drop: {sub(mi('R'), '3D', 5.2)} = 0 ⇒ {sub(mi('F'), 'out', 5.3)} ≡ {sub(mi('F'), '2D', 5.3)}", size=5.2, anchor="start"))

    # Bottom-centered YOLOv10-style serif subfigure labels
    svg.append(P.svg_text(172.0, 165.0, "(a)", size=8.0))
    svg.append(P.svg_text(429.0, 165.0, "(b)", size=8.0))

    svg.append("</svg>")
    out_base = out_dir / "tpl_02_neural_arch_svg"
    export_svg_document(
        "\n".join(svg),
        out_base,
        preset=preset,
        width_cm=w_cm,
        height_cm=h_cm,
        generator_script=Path(__file__),
        figure_type="schematic",
        caption=CAPTION,
    )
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
