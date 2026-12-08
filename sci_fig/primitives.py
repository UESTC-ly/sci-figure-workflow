"""Top-venue (CVPR / NeurIPS / ICML / TPAMI / IJCV) vector & image-embedded SVG primitives.

Inspired by Vision Mamba (ICML'24), MambaVision (CVPR'25), VMamba (NeurIPS'24),
InternImage (TPAMI'23), LiDAR-3D (IJCV'25), OverLoCK (CVPR'25), and YOLOv10 (NeurIPS'24):
- Theme-synced soft pastel fills with crisp dark-ink borders (`sync_pastel_from_palette()`).
- First-class real-image embedding (`embedded_image_box`, `patch_token_strip`) via lossless
  inline base64 PNG data-URIs so neural architecture diagrams anchor abstract tensors in
  authentic input frames, sliced patch tokens, physical feature maps, and prediction heatmaps.
- Proportional spatial geometry: isometric 3D feature cuboids, downsampling trapezoids,
  and minimalist circle operators (C, +, ⊙, ⊗, σ).
"""

from __future__ import annotations

import base64
import io
from xml.sax.saxutils import escape

from PIL import Image

from .palette import PALETTE

INK = "#1F2937"
SUB = "#4B5563"


def _mix_white(hex_color: str, weight: float) -> str:
    """Blend hex_color with pure white (weight=1.0 -> pure hex_color, 0.0 -> white)."""
    h = hex_color.lstrip("#")
    r = int(round(int(h[0:2], 16) * weight + 255.0 * (1.0 - weight)))
    g = int(round(int(h[2:4], 16) * weight + 255.0 * (1.0 - weight)))
    b = int(round(int(h[4:6], 16) * weight + 255.0 * (1.0 - weight)))
    return f"#{r:02X}{g:02X}{b:02X}"


PASTEL: dict[str, str] = {}


def sync_pastel_from_palette(pal: dict[str, str] | None = None) -> dict[str, str]:
    """Derive soft architecture-grade pastel tints (face/top/side) from the active PALETTE."""
    p = pal or PALETTE
    global INK, SUB
    INK = p["ink"]
    SUB = p["sub"]
    PASTEL.clear()
    PASTEL.update({
        "zone_gray": _mix_white(p["gray"], 0.16),
        "zone_blue": _mix_white(p["navy"], 0.08),
        "mod_2d": _mix_white(p["navy"], 0.18),
        "mod_2d_top": _mix_white(p["navy"], 0.09),
        "mod_2d_side": _mix_white(p["navy"], 0.30),
        "mod_3d": _mix_white(p["teal"], 0.18),
        "mod_3d_top": _mix_white(p["teal"], 0.09),
        "mod_3d_side": _mix_white(p["teal"], 0.30),
        "mod_r3d": _mix_white(p["crimson"], 0.15),
        "mod_r3d_top": _mix_white(p["crimson"], 0.08),
        "mod_r3d_side": _mix_white(p["crimson"], 0.27),
        "fused_face": _mix_white(p["navy"], 0.18),
        "fused_alt": _mix_white(p["teal"], 0.18),
        "fused_top": _mix_white(p["navy"], 0.10),
        "fused_side": _mix_white(p["teal"], 0.28),
        "op_warm": _mix_white(p["ochre"], 0.18),
        "op_cool": _mix_white(p["navy"], 0.11),
        "op_lav": _mix_white(p["purple"], 0.14),
        "white": "#FFFFFF",
    })
    return PASTEL


sync_pastel_from_palette()

FONT_SANS = "'PingFang SC', 'Helvetica Neue', 'Arial', 'Noto Sans CJK SC', sans-serif"
FONT_SERIF = "'Times New Roman', 'STIXGeneral', 'Songti SC', serif"


def svg_defs_arrows(stroke: str | None = None) -> list[str]:
    """Standard crisp triangular arrowhead markers for top-venue architecture SVGs."""
    st = stroke or INK
    return [
        "  <defs>",
        '    <marker id="arr-k" viewBox="0 0 8 8" refX="7.2" refY="4" markerWidth="4.8" markerHeight="4.8" orient="auto">',
        f'      <path d="M 0 1 L 7.5 4 L 0 7 z" fill="{st}"/>',
        "    </marker>",
        '    <marker id="arr-sub" viewBox="0 0 8 8" refX="7.2" refY="4" markerWidth="4.6" markerHeight="4.6" orient="auto">',
        f'      <path d="M 0 1 L 7.5 4 L 0 7 z" fill="{SUB}"/>',
        "    </marker>",
        "  </defs>",
    ]


def pil_to_data_uri(img: Image.Image, max_side: int = 256) -> str:
    """Encode a PIL Image as a lossless inline PNG base64 data URI for vector SVGs."""
    im = img.copy()
    w, h = im.size
    if max(w, h) > max_side:
        scale = max_side / float(max(w, h))
        im = im.resize((max(1, int(round(w * scale))), max(1, int(round(h * scale)))), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def embedded_image_box(
    x: float,
    y: float,
    w: float,
    h: float,
    img: Image.Image,
    *,
    stroke: str | None = None,
    stroke_w: float = 0.80,
    roi_norm: tuple[float, float, float, float] | None = None,
    roi_color: str | None = None,
    max_side: int = 256,
) -> list[str]:
    """Embed a real sensor/feature/output image patch inside an SVG architecture diagram
    (Vision Mamba / MambaVision / OverLoCK style) with crisp border and optional RoI box.
    """
    st = stroke or INK
    uri = pil_to_data_uri(img, max_side=max_side)
    els = [
        f'  <image x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
        f'preserveAspectRatio="xMidYMid slice" href="{uri}"/>',
        f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
        f'fill="none" stroke="{st}" stroke-width="{stroke_w:.2f}"/>',
    ]
    if roi_norm is not None:
        rx0, ry0, rw, rh = roi_norm
        rc = roi_color or PALETTE["crimson"]
        els.append(
            f'  <rect x="{x + rx0 * w:.1f}" y="{y + ry0 * h:.1f}" '
            f'width="{rw * w:.1f}" height="{rh * h:.1f}" fill="none" '
            f'stroke="{rc}" stroke-width="0.95"/>'
        )
    return els


def patch_token_strip(
    x: float,
    y: float,
    tile_w: float,
    tile_h: float,
    img: Image.Image,
    *,
    grid: tuple[int, int] = (3, 3),
    show_head: int = 3,
    show_tail: int = 2,
    gap: float = 2.0,
    stroke: str | None = None,
) -> list[str]:
    """Slice a real image into a sequence of patch tokens with optional ellipsis
    (ICML 2024 Vision Mamba / NeurIPS 2024 VMamba style).
    """
    st = stroke or INK
    rows, cols = grid
    im_rgb = img.convert("RGB")
    iw, ih = im_rgb.size
    patches: list[Image.Image] = []
    for r in range(rows):
        for c in range(cols):
            box = (
                int(round(c * iw / cols)),
                int(round(r * ih / rows)),
                int(round((c + 1) * iw / cols)),
                int(round((r + 1) * ih / rows)),
            )
            patches.append(im_rgb.crop(box))

    total = len(patches)
    els: list[str] = []
    cur_x = x
    if show_head + show_tail >= total:
        indices: list[int | None] = list(range(total))
    else:
        indices = list(range(show_head)) + [None] + list(range(total - show_tail, total))

    for idx in indices:
        if idx is None:
            els.append(
                f'  <text x="{cur_x + tile_w * 0.45:.1f}" y="{y + tile_h * 0.64:.1f}" '
                f'text-anchor="middle" font-family="{FONT_SERIF}" font-size="7.2" '
                f'font-weight="700" fill="{SUB}">···</text>'
            )
            cur_x += tile_w * 0.90 + gap
        else:
            els.extend(embedded_image_box(cur_x, y, tile_w, tile_h, patches[idx], stroke=st, stroke_w=0.65, max_side=96))
            cur_x += tile_w + gap
    return els


def zone_backdrop(
    x: float,
    y: float,
    w: float,
    h: float,
    title: str = "",
    *,
    fill: str | None = None,
    border: str | None = "#D1D5DB",
    dashed: bool = False,
    title_font: str = FONT_SERIF,
    title_pt: float = 8.0,
) -> list[str]:
    """Soft pastel grouping zone (YOLOv10 / OverLoCK style, rx=3)."""
    fl = fill or PASTEL["zone_gray"]
    stroke_attr = f'stroke="{border}" stroke-width="0.75"' if border else 'stroke="none"'
    dash_attr = ' stroke-dasharray="3.5,2.5"' if (border and dashed) else ""
    out = [
        f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="3.0" ry="3.0" '
        f'fill="{fl}" {stroke_attr}{dash_attr}/>'
    ]
    if title:
        out.append(
            f'  <text x="{x + 7.0:.1f}" y="{y + 12.5:.1f}" font-family="{title_font}" '
            f'font-size="{title_pt:.1f}" font-weight="700" fill="{INK}">{escape(title)}</text>'
        )
    return out


def feature_cuboid(
    x: float,
    y: float,
    w: float,
    h: float,
    depth: float = 8.0,
    *,
    face_fill: str | None = None,
    top_fill: str | None = None,
    side_fill: str | None = None,
    alt_face_fill: str | None = None,
    grid_rows: int = 3,
    grid_cols: int = 3,
    stroke: str | None = None,
    stroke_w: float = 0.75,
) -> list[str]:
    """Isometric 3D feature tensor cube (BEVFusion / RobustDet style) with subtle spatial grid."""
    ff = face_fill or PASTEL["mod_2d"]
    tf = top_fill or PASTEL["mod_2d_top"]
    sf = side_fill or PASTEL["mod_2d_side"]
    st = stroke or INK
    dx = depth * 0.78
    dy = -depth * 0.56
    els: list[str] = []

    top_pts = f"{x:.1f},{y:.1f} {x + dx:.1f},{y + dy:.1f} {x + w + dx:.1f},{y + dy:.1f} {x + w:.1f},{y:.1f}"
    els.append(f'  <polygon points="{top_pts}" fill="{tf}" stroke="{st}" stroke-width="{stroke_w:.2f}" stroke-linejoin="round"/>')

    side_pts = f"{x + w:.1f},{y:.1f} {x + w + dx:.1f},{y + dy:.1f} {x + w + dx:.1f},{y + h + dy:.1f} {x + w:.1f},{y + h:.1f}"
    els.append(f'  <polygon points="{side_pts}" fill="{sf}" stroke="{st}" stroke-width="{stroke_w:.2f}" stroke-linejoin="round"/>')

    els.append(f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{ff}" stroke="{st}" stroke-width="{stroke_w:.2f}"/>')
    if alt_face_fill and grid_cols >= 2:
        cw = w / grid_cols
        for c in range(1, grid_cols, 2):
            els.append(f'  <rect x="{x + c * cw:.1f}" y="{y:.1f}" width="{cw:.1f}" height="{h:.1f}" fill="{alt_face_fill}" stroke="none"/>')

    for r in range(1, grid_rows):
        gy = y + h * r / grid_rows
        els.append(f'  <line x1="{x:.1f}" y1="{gy:.1f}" x2="{x + w:.1f}" y2="{gy:.1f}" stroke="{st}" stroke-width="0.35" opacity="0.38"/>')
    for c in range(1, grid_cols):
        gx = x + w * c / grid_cols
        els.append(f'  <line x1="{gx:.1f}" y1="{y:.1f}" x2="{gx:.1f}" y2="{y + h:.1f}" stroke="{st}" stroke-width="0.35" opacity="0.38"/>')

    els.append(f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="none" stroke="{st}" stroke-width="{stroke_w:.2f}"/>')
    return els


def op_block(
    x: float,
    y: float,
    w: float,
    h: float,
    label_svg: str,
    *,
    sub_svg: str = "",
    fill: str | None = None,
    stroke: str | None = None,
    stroke_w: float = 0.80,
    font_pt: float = 7.4,
    font_family: str = FONT_SERIF,
) -> list[str]:
    """Compact 1-to-3 word neural operator block (InternImage / YOLOv10 style)."""
    fl = fill or PASTEL["op_warm"]
    st = stroke or INK
    els = [
        f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="1.8" ry="1.8" '
        f'fill="{fl}" stroke="{st}" stroke-width="{stroke_w:.2f}"/>'
    ]
    cx = x + w / 2.0
    if sub_svg:
        els.append(
            f'  <text x="{cx:.1f}" y="{y + h * 0.43:.1f}" text-anchor="middle" '
            f'font-family="{font_family}" font-size="{font_pt:.1f}" font-weight="700" fill="{INK}">{label_svg}</text>'
        )
        els.append(
            f'  <text x="{cx:.1f}" y="{y + h * 0.77:.1f}" text-anchor="middle" '
            f'font-family="{font_family}" font-size="{font_pt - 1.1:.1f}" fill="{SUB}">{sub_svg}</text>'
        )
    else:
        els.append(
            f'  <text x="{cx:.1f}" y="{y + h * 0.58:.1f}" text-anchor="middle" '
            f'font-family="{font_family}" font-size="{font_pt:.1f}" font-weight="700" fill="{INK}">{label_svg}</text>'
        )
    return els


def op_circle(
    cx: float,
    cy: float,
    symbol: str,
    *,
    r: float = 6.8,
    fill: str | None = None,
    stroke: str | None = None,
) -> list[str]:
    """Minimalist black-and-white circle operator (C, +, ⊙, ⊗, σ — Vision Mamba / YOLOv10 style)."""
    fl = fill or PASTEL["white"]
    st = stroke or INK
    return [
        f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fl}" stroke="{st}" stroke-width="0.85"/>',
        f'  <text x="{cx:.1f}" y="{cy + 2.8:.1f}" text-anchor="middle" '
        f'font-family="{FONT_SERIF}" font-size="8.4" font-weight="700" fill="{st}">{escape(symbol)}</text>',
    ]


def trapezoid_block(
    x: float,
    y: float,
    w: float,
    h_left: float,
    h_right: float,
    label: str,
    *,
    fill: str | None = None,
    stroke: str | None = None,
    font_pt: float = 7.2,
    vertical_text: bool = False,
) -> list[str]:
    """Trapezoid backbone/downsampling block visually encoding spatial resolution shrinkage (MambaVision style)."""
    fl = fill or PASTEL["op_warm"]
    st = stroke or INK
    cy = y + max(h_left, h_right) / 2.0
    pts = (
        f"{x:.1f},{cy - h_left / 2:.1f} "
        f"{x + w:.1f},{cy - h_right / 2:.1f} "
        f"{x + w:.1f},{cy + h_right / 2:.1f} "
        f"{x:.1f},{cy + h_left / 2:.1f}"
    )
    tx = x + w / 2.0
    rot = f' transform="rotate(-90 {tx:.1f} {cy:.1f})"' if vertical_text else ""
    ty = cy + 2.3
    return [
        f'  <polygon points="{pts}" fill="{fl}" stroke="{st}" stroke-width="0.80" stroke-linejoin="round"/>',
        f'  <text x="{tx:.1f}" y="{ty:.1f}" text-anchor="middle"{rot} '
        f'font-family="{FONT_SERIF}" font-size="{font_pt:.1f}" font-weight="700" fill="{INK}">{escape(label)}</text>',
    ]


def ortho_arrow(
    points: list[tuple[float, float]],
    *,
    dashed: bool = False,
    color: str | None = None,
    marker: str = "arr-k",
    stroke_w: float = 0.85,
) -> str:
    """Clean orthogonal dark-ink arrow wire."""
    col = color or INK
    pts = " ".join(f"{px:.1f},{py:.1f}" for px, py in points)
    dash = ' stroke-dasharray="3.0,2.0"' if dashed else ""
    return (
        f'  <polyline points="{pts}" fill="none" stroke="{col}" stroke-width="{stroke_w:.2f}"'
        f'{dash} marker-end="url(#{marker})"/>'
    )


def junction_dot(cx: float, cy: float, r: float = 1.6, color: str | None = None) -> str:
    col = color or INK
    return f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{col}"/>'
