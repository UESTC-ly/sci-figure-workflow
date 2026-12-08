#!/usr/bin/env python3
"""Template 02: Real-Image-Embedded Proportional Neural Architecture SVG (Vision Mamba / MambaVision Style)."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image

from sci_fig import PALETTE, export_svg_document, get_preset, list_themes, primitives as P, set_theme

PT_PER_CM = 72.0 / 2.54

CAPTION = (
    "Multi-stage cross-modal neural architecture with embedded input/output patches and proportional resolution scaling. "
    "(a) Input sensor frame and sliced patch token strip feed three resolution-decreasing stages (H/4 → H/8 → H/16) "
    "bridged by downsampling trapezoids and a highlighted reliability-gated fusion block, producing the output response map."
)


def _make_demo_sensor_patches() -> tuple[Image.Image, Image.Image]:
    """Generate deterministic structured 2D surface + target patch and output response heatmap."""
    yy, xx = np.mgrid[0:96, 0:96]
    rng = np.random.default_rng(7)
    tex = 148.0 + 18.0 * np.sin(xx / 9.0) * np.cos(yy / 11.0) + rng.normal(0, 7.0, (96, 96))
    obj = np.exp(-((xx - 52.0) ** 2 + (yy - 44.0) ** 2) / (2.0 * 11.0**2))
    gray = np.clip(tex * (1.0 - 0.52 * obj) + 32.0 * obj, 20, 235).astype(np.uint8)
    in_img = Image.fromarray(np.stack([gray, gray, gray], axis=-1), mode="RGB")

    # Warm-cool probability heatmap matching active theme primary/crimson tones
    h_r = np.clip(38 + 205 * obj, 0, 255).astype(np.uint8)
    h_g = np.clip(54 + 115 * obj * (1.0 - 0.35 * obj), 0, 255).astype(np.uint8)
    h_b = np.clip(92 * (1.0 - 0.72 * obj) + 40, 0, 255).astype(np.uint8)
    out_img = Image.fromarray(np.stack([h_r, h_g, h_b], axis=-1), mode="RGB")
    return in_img, out_img


def render(out_dir: Path, preset: str = "ieee_double", theme: str | None = None) -> Path:
    if theme:
        set_theme(theme)
    spec = get_preset(preset)
    w_cm, h_cm = spec.width_cm, 6.2
    W, H = 515.62, 175.75
    w_pt, h_pt = w_cm * PT_PER_CM, h_cm * PT_PER_CM

    in_patch, out_heatmap = _make_demo_sensor_patches()

    svg: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_pt:.2f}pt" height="{h_pt:.2f}pt" '
        f'viewBox="0 0 {W:.2f} {H:.2f}" style="background:#FFFFFF;font-family:{P.FONT_SERIF};">',
        *P.svg_defs_arrows(),
        *P.zone_backdrop(6.0, 6.0, W - 12.0, H - 12.0, title="(a) Image-Embedded Proportional Multi-Stage Architecture", title_pt=7.8),
    ]

    cy = 88.0
    # 1. Embedded real input image + sliced patch token strip (Vision Mamba style)
    svg.extend(P.embedded_image_box(18.0, 38.0, 54.0, 54.0, in_patch))
    svg.append(f'  <text x="45.0" y="103.5" text-anchor="middle" font-size="6.0" fill="{P.INK}">Input H×W</text>')
    svg.extend(P.patch_token_strip(16.0, 114.0, 12.5, 12.5, in_patch, grid=(3, 3), show_head=2, show_tail=2, gap=1.8))
    svg.append(f'  <text x="45.0" y="137.0" text-anchor="middle" font-size="5.6" fill="{P.SUB}">Patch Tokens</text>')

    # 2. Proportional stages (MambaVision style: H/4 -> H/8 -> H/16 decreasing block heights)
    svg.extend(P.op_block(94.0, cy - 38.0, 50.0, 76.0, "Stage 1", sub_svg="H/4 · C", fill=P.PASTEL["mod_2d"], font_pt=6.8))
    svg.extend(P.trapezoid_block(156.0, cy - 38.0, 26.0, 76.0, 58.0, "Down 2×", fill=P.PASTEL["op_warm"], font_pt=5.8, vertical_text=True))

    svg.extend(P.op_block(194.0, cy - 29.0, 50.0, 58.0, "Stage 2", sub_svg="H/8 · 2C", fill=P.PASTEL["mod_3d"], font_pt=6.8))
    svg.extend(P.trapezoid_block(256.0, cy - 29.0, 26.0, 58.0, 44.0, "Down 2×", fill=P.PASTEL["op_warm"], font_pt=5.8, vertical_text=True))

    # 3. Single-point highlighted core innovation module (InternImage / OverLoCK style)
    svg.extend(
        P.op_block(
            294.0, cy - 22.0, 72.0, 44.0,
            "Gated Mixer", sub_svg="H/16 · 4C (Ours)",
            fill=P.PASTEL["mod_r3d"], stroke=PALETTE["navy"], stroke_w=1.25, font_pt=6.8,
        )
    )
    svg.extend(P.feature_cuboid(380.0, cy - 16.0, 22.0, 32.0, depth=7.0, face_fill=P.PASTEL["fused_face"], alt_face_fill=P.PASTEL["fused_alt"], top_fill=P.PASTEL["fused_top"], side_fill=P.PASTEL["fused_side"]))
    svg.append(f'  <text x="394.0" y="{cy + 29.0:.1f}" text-anchor="middle" font-size="5.7" fill="{P.SUB}">Fused RoI</text>')

    # 4. Embedded output prediction heatmap + RoI box
    svg.extend(P.embedded_image_box(430.0, cy - 27.0, 54.0, 54.0, out_heatmap, roi_norm=(0.34, 0.26, 0.38, 0.38), roi_color=PALETTE["crimson"]))
    svg.append(f'  <text x="457.0" y="{cy + 39.0:.1f}" text-anchor="middle" font-size="6.0" fill="{P.INK}">Output Map</text>')

    # Connectors
    svg.append(P.ortho_arrow([(72.0, 65.0), (93.0, 65.0)]))
    svg.append(P.ortho_arrow([(81.0, 120.0), (86.0, 120.0), (86.0, 104.0), (93.0, 104.0)], dashed=True, color=P.SUB, marker="arr-sub"))
    svg.append(P.ortho_arrow([(144.0, cy), (155.0, cy)]))
    svg.append(P.ortho_arrow([(182.0, cy), (193.0, cy)]))
    svg.append(P.ortho_arrow([(244.0, cy), (255.0, cy)]))
    svg.append(P.ortho_arrow([(282.0, cy), (293.0, cy)]))
    svg.append(P.ortho_arrow([(366.0, cy), (379.0, cy)]))
    svg.append(P.ortho_arrow([(408.0, cy), (429.0, cy)]))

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
