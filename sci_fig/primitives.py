"""Top-venue (CVPR / ICCV / NeurIPS / ICML / TPAMI / IJCV / ICRA) vector & image-embedded SVG primitives.

Default aesthetic follows `references/STYLE_PROFILE_CLASSIC_OPAQUE.md` (YOLOv10 NeurIPS'24,
InternImage TPAMI'23, RobustDet IJCV'25, BEVFusion ICRA'23, RepViT CVPR'24, Swin ICCV'21,
RepVGG/RepLKNet/UniRepLKNet):
- Pure `#FFFFFF` canvas without translucent jelly-colored backdrop swimlanes.
- Opaque dual-register fills (`CLASSIC_OPAQUE_COLORS`): high-contrast solid dark hero blocks with
  bold `#FFFFFF` text for macro frameworks, or crisp flat light pastel fills with pure `#000000`
  borders and single-point crimson (`#A62020`) accents for micro operator diagrams.
- Unified academic serif stack (`FONT_SERIF`: Times New Roman first, Songti SC for CJK fallback)
  with true `<tspan baseline-shift>` subscripts/superscripts (`svg_sub`, `svg_sup`) instead of
  Unicode subscript glyphs.
- Grid-free 3-face flat isometric 3D cuboids (`flat_isometric_cuboid`), sharp trapezoids,
  minimalist white circle operators (`C`, `+`, `⊙`, `⊗`, `∪`), and inline base64 real images.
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

# Verified QA-compliant (HSV S <= 0.82) opaque tokens for `Classic Opaque Serif Academic` style.
CLASSIC_OPAQUE_COLORS: dict[str, str] = {
    "black": "#000000",
    "white": "#FFFFFF",
    "gray_dash": "#595959",
    "crimson": "#A62020",
    "crimson_dark": "#8B1A1A",
    "crimson_fill": "#F6C8C8",
    "hero_orange": "#BA5A24",
    "hero_navy": "#1B4F7C",
    "hero_olive": "#4A7734",
    "fill_blue": "#DCE8F7",
    "fill_blue_top": "#EEF5FC",
    "fill_blue_side": "#9ABCE0",
    "fill_peach": "#FDE4D0",
    "fill_yellow": "#FFEBA1",
    "fill_lavender": "#DDD9F3",
    "fill_green": "#D9ECD0",
    "fill_gray": "#E6E6E6",
    "fill_gray_top": "#F5F5F5",
    "fill_gray_side": "#BEBEBE",
    "accent_orange": "#F2A365",
}

FONT_SANS = "'PingFang SC', 'Helvetica Neue', 'Arial', 'Noto Sans CJK SC', sans-serif"  # ppt_16x9 slides only
FONT_SERIF = "'Times New Roman', 'Songti SC', 'STIXGeneral', 'SimSun', serif"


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


def svg_math_italic(text: str) -> str:
    """Wrap scalar/tensor variable text in SVG italic tspan."""
    return f'<tspan font-style="italic">{escape(text)}</tspan>'


def svg_sub(base_svg: str, sub_text: str, base_pt: float, *, italic: bool = False) -> str:
    """Emit a true SVG baseline-shifted subscript (>= 4.82 pt); avoids Unicode subscript glitches."""
    st = ' font-style="italic"' if italic else ""
    sub_pt = max(base_pt * 0.72, 4.82)
    return f'{base_svg}<tspan font-size="{sub_pt:.2f}" baseline-shift="-24%"{st}>{escape(sub_text)}</tspan>'


def svg_sup(base_svg: str, sup_text: str, base_pt: float, *, italic: bool = False) -> str:
    """Emit a true SVG baseline-shifted superscript (>= 4.82 pt); avoids Unicode superscript glitches."""
    st = ' font-style="italic"' if italic else ""
    sup_pt = max(base_pt * 0.72, 4.82)
    return f'{base_svg}<tspan font-size="{sup_pt:.2f}" baseline-shift="34%"{st}>{escape(sup_text)}</tspan>'


def flat_isometric_cuboid(
    x: float,
    y: float,
    w: float,
    h: float,
    depth: float = 4.2,
    *,
    front: str = "#DCE8F7",
    top: str = "#EEF5FC",
    side: str = "#9ABCE0",
    stroke: str = "#000000",
    stroke_w: float = 0.78,
) -> list[str]:
    """RobustDet-style grid-free 3-face flat-shaded isometric 3D feature cuboid."""
    dx, dy = depth, -depth * 0.72
    top_pts = f"{x:.2f},{y:.2f} {x + dx:.2f},{y + dy:.2f} {x + w + dx:.2f},{y + dy:.2f} {x + w:.2f},{y:.2f}"
    side_pts = f"{x + w:.2f},{y:.2f} {x + w + dx:.2f},{y + dy:.2f} {x + w + dx:.2f},{y + h + dy:.2f} {x + w:.2f},{y + h:.2f}"
    return [
        f'  <polygon points="{top_pts}" fill="{top}" stroke="{stroke}" stroke-width="{stroke_w:.2f}" stroke-linejoin="round"/>',
        f'  <polygon points="{side_pts}" fill="{side}" stroke="{stroke}" stroke-width="{stroke_w:.2f}" stroke-linejoin="round"/>',
        f'  <rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{front}" stroke="{stroke}" stroke-width="{stroke_w:.2f}" stroke-linejoin="round"/>',
    ]


def dashed_divider(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    *,
    color: str = "#000000",
    stroke_w: float = 0.76,
    dash: str = "3.6,2.6",
) -> str:
    """YOLOv10 / RepViT / Swin pure-line dashed divider replacing tinted backdrop swimlanes."""
    return (
        f'  <line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
        f'stroke="{color}" stroke-width="{stroke_w:.2f}" stroke-dasharray="{dash}"/>'
    )


def svg_canvas_open(w_pt: float, h_pt: float, *, font_family: str = FONT_SERIF) -> list[str]:
    """Open an exact 1:1 printed-point pure-white SVG canvas for Classic Opaque schematics."""
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_pt:.2f}pt" height="{h_pt:.2f}pt" '
        f'viewBox="0 0 {w_pt:.2f} {h_pt:.2f}" style="background:#FFFFFF;font-family:{font_family};">',
        f'  <rect x="0" y="0" width="{w_pt:.2f}" height="{h_pt:.2f}" fill="#FFFFFF"/>',
    ]


def svg_defs_classic_arrows() -> list[str]:
    """Sharp concave filled arrowheads: #ak (black), #ar (crimson #A62020), #ag (gray #595959)."""
    specs = (("ak", "#000000"), ("ar", "#A62020"), ("ag", "#595959"))
    out = ["  <defs>"]
    for mid, col in specs:
        out.append(
            f'    <marker id="{mid}" viewBox="0 0 8 6" refX="7.0" refY="3.0" '
            f'markerWidth="4.6" markerHeight="3.6" orient="auto-start-reverse">'
            f'<path d="M 0.4 0.5 L 7.4 3.0 L 0.4 5.5 L 1.8 3.0 Z" fill="{col}"/></marker>'
        )
    out.append("  </defs>")
    return out


def svg_text(
    x: float,
    y: float,
    inner_svg: str,
    *,
    size: float = 6.2,
    color: str = "#000000",
    weight: int = 400,
    anchor: str = "middle",
    font_family: str = FONT_SERIF,
) -> str:
    """Emit unified academic serif SVG text (pure black default, inline tspan markup allowed)."""
    return (
        f'  <text x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" '
        f'font-family="{font_family}" font-size="{size:.2f}" font-weight="{weight}" '
        f'fill="{color}">{inner_svg}</text>'
    )


def classic_box(
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    fill: str = "#FFFFFF",
    stroke: str = "#000000",
    stroke_w: float = 0.88,
    rx: float = 2.4,
    dashed: bool = False,
    dash: str = "3.0,2.2",
) -> str:
    """Opaque crisp-bordered rectangular block (zero drop shadow, zero translucency)."""
    da = f' stroke-dasharray="{dash}"' if dashed else ""
    return (
        f'  <rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
        f'rx="{rx:.2f}" ry="{rx:.2f}" fill="{fill}" stroke="{stroke}" '
        f'stroke-width="{stroke_w:.2f}"{da}/>'
    )


def classic_trapezoid(
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    inset: float = 6.0,
    fill: str = "#1B4F7C",
    stroke: str = "#000000",
    stroke_w: float = 0.92,
) -> str:
    """RobustDet-style sharp downsampling / RoI sampling trapezoid polygon."""
    pts = f"{x:.2f},{y:.2f} {x + w:.2f},{y + inset:.2f} {x + w:.2f},{y + h - inset:.2f} {x:.2f},{y + h:.2f}"
    return (
        f'  <polygon points="{pts}" fill="{fill}" stroke="{stroke}" '
        f'stroke-width="{stroke_w:.2f}" stroke-linejoin="round"/>'
    )


def classic_arrow(
    points: list[tuple[float, float]],
    *,
    color: str = "#000000",
    stroke_w: float = 0.88,
    dashed: bool = False,
    marker_end: str | None = "auto",
    marker_start: str | None = None,
    halo: bool = False,
) -> list[str]:
    """Orthogonal sharp arrow with semantic marker routing and optional white crossover halo."""
    d = "M " + " L ".join(f"{px:.2f} {py:.2f}" for px, py in points)
    if marker_end == "auto":
        low = color.upper()
        marker_end = "ar" if low in ("#A62020", "#8B1A1A") else ("ag" if low == "#595959" else "ak")
    da = ' stroke-dasharray="3.0,2.1"' if dashed else ""
    me = f' marker-end="url(#{marker_end})"' if marker_end else ""
    ms = f' marker-start="url(#{marker_start})"' if marker_start else ""
    out: list[str] = []
    if halo:
        out.append(
            f'  <path d="{d}" fill="none" stroke="#FFFFFF" stroke-width="{stroke_w + 2.0:.2f}" '
            f'stroke-linejoin="miter" stroke-linecap="butt"/>'
        )
    out.append(
        f'  <path d="{d}" fill="none" stroke="{color}" stroke-width="{stroke_w:.2f}" '
        f'stroke-linejoin="miter" stroke-linecap="butt"{da}{ms}{me}/>'
    )
    return out


def classic_circle_op(
    cx: float,
    cy: float,
    symbol_svg: str,
    *,
    r: float = 5.8,
    size: float = 8.4,
    dy: float = 2.7,
    stroke: str = "#000000",
    stroke_w: float = 0.92,
) -> list[str]:
    """YOLOv10 / Swin pure-white bold operator circle (+, ⊕, ⊙, ⊗, C, ∪)."""
    return [
        f'  <circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="#FFFFFF" stroke="{stroke}" stroke-width="{stroke_w:.2f}"/>',
        svg_text(cx, cy + dy, symbol_svg, size=size, color=stroke, weight=700),
    ]


def repeat_frame(
    x: float,
    y: float,
    w: float,
    h: float,
    label_svg: str = "",
    *,
    rx: float = 4.0,
    color: str = "#595959",
    stroke_w: float = 0.88,
    dash: str = "4.0,2.8",
    label_pt: float = 5.5,
) -> list[str]:
    """White-interior dashed repeat/stage container (never filled with translucent tint)."""
    out = [classic_box(x, y, w, h, fill="#FFFFFF", stroke=color, stroke_w=stroke_w, rx=rx, dashed=True, dash=dash)]
    if label_svg:
        out.append(svg_text(x + w - 5.2, y + h - 4.2, label_svg, size=label_pt, color="#000000", anchor="end"))
    return out


def classic_rule_box(
    x: float,
    y: float,
    w: float,
    h: float,
    title_svg: str,
    *,
    rx: float = 2.2,
    stroke_w: float = 0.95,
    title_pt: float = 6.6,
) -> list[str]:
    """InternImage-style pure-white black-bordered mathematical properties / stacking rules box."""
    return [
        classic_box(x, y, w, h, fill="#FFFFFF", stroke="#000000", stroke_w=stroke_w, rx=rx),
        svg_text(x + w / 2.0, y + 12.2, title_svg, size=title_pt, color="#000000", weight=700),
        f'  <line x1="{x + 6.5:.2f}" y1="{y + 16.5:.2f}" x2="{x + w - 6.5:.2f}" y2="{y + 16.5:.2f}" '
        f'stroke="#000000" stroke-width="0.55"/>',
    ]


def classic_legend_capsule(
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    rx: float = 3.0,
    stroke: str = "#000000",
    stroke_w: float = 0.72,
    dash: str = "2.8,2.0",
) -> str:
    """RobustDet-style compact white dashed-border legend container."""
    return classic_box(x, y, w, h, fill="#FFFFFF", stroke=stroke, stroke_w=stroke_w, rx=rx, dashed=True, dash=dash)


def curly_brace_v(
    x: float,
    y0: float,
    y1: float,
    *,
    width: float = 5.5,
    side: str = "left",
    color: str = "#000000",
    stroke_w: float = 0.80,
) -> str:
    """InternImage / RepLKNet / UniRepLKNet vertical curly brace spanning [y0, y1]."""
    ym = 0.5 * (y0 + y1)
    s = -1.0 if side == "left" else 1.0
    xm = x + s * width * 0.5
    xt = x + s * width
    r = min(width * 0.95, abs(y1 - y0) * 0.22)
    d = (
        f"M {x:.2f} {y0:.2f} "
        f"C {xm:.2f} {y0:.2f}, {xm:.2f} {y0 + r:.2f}, {xm:.2f} {y0 + r:.2f} "
        f"L {xm:.2f} {ym - r:.2f} "
        f"C {xm:.2f} {ym:.2f}, {xt:.2f} {ym:.2f}, {xt:.2f} {ym:.2f} "
        f"C {xt:.2f} {ym:.2f}, {xm:.2f} {ym:.2f}, {xm:.2f} {ym + r:.2f} "
        f"L {xm:.2f} {y1 - r:.2f} "
        f"C {xm:.2f} {y1:.2f}, {x:.2f} {y1:.2f}, {x:.2f} {y1:.2f}"
    )
    return f'  <path d="{d}" fill="none" stroke="{color}" stroke-width="{stroke_w:.2f}" stroke-linecap="round"/>'


def block_reparam_arrow(
    x: float,
    y: float,
    length: float = 22.0,
    *,
    shaft_h: float = 4.2,
    head_w: float = 6.5,
    head_h: float = 8.8,
    fill: str = "#FFFFFF",
    stroke: str = "#000000",
    stroke_w: float = 0.84,
) -> str:
    """RepViT / RepVGG wide block arrow denoting structural re-parameterization or algebraic folding."""
    x_neck = x + max(length - head_w, 2.0)
    sh, hh = shaft_h / 2.0, head_h / 2.0
    pts = (
        f"{x:.2f},{y - sh:.2f} {x_neck:.2f},{y - sh:.2f} {x_neck:.2f},{y - hh:.2f} "
        f"{x + length:.2f},{y:.2f} {x_neck:.2f},{y + hh:.2f} {x_neck:.2f},{y + sh:.2f} "
        f"{x:.2f},{y + sh:.2f}"
    )
    return f'  <polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_w:.2f}" stroke-linejoin="miter"/>'


def hero_module_box(
    x: float,
    y: float,
    w: float,
    h: float,
    top_lines: list[str] | tuple[str, ...],
    bottom_lines: list[str] | tuple[str, ...] = (),
    *,
    fill: str = CLASSIC_OPAQUE_COLORS["hero_orange"],
    text_color: str = "#FFFFFF",
    stroke: str = "#000000",
    stroke_w: float = 1.02,
    rx: float = 4.8,
    top_size: float = 6.2,
    bottom_size: float = 5.2,
    divider_ratio: float = 0.50,
    top_raw_svg: bool = False,
    bottom_raw_svg: bool = False,
) -> list[str]:
    """Two-zone high-contrast dark solid hero module (RobustDet / flagship macro archetype).

    Keep to <= 2-3 focal `#BA5A24` hero modules per schematic so hierarchy reads within 0.5 s.
    """
    els = [classic_box(x, y, w, h, fill=fill, stroke=stroke, stroke_w=stroke_w, rx=rx)]
    cx = x + w / 2.0

    def _emit_stack(lines: list[str] | tuple[str, ...], y_mid: float, size: float, weight: int, raw: bool) -> None:
        if not lines:
            return
        step = size * 1.48
        y0 = y_mid - step * (len(lines) - 1) / 2.0 + size * 0.34
        for idx, line in enumerate(lines):
            content = line if raw else escape(line)
            els.append(svg_text(cx, y0 + idx * step, content, size=size, color=text_color, weight=weight))

    if bottom_lines:
        dy = y + h * divider_ratio
        pad = max(6.0, w * 0.12)
        els.append(
            f'  <line x1="{x + pad:.2f}" y1="{dy:.2f}" x2="{x + w - pad:.2f}" y2="{dy:.2f}" '
            f'stroke="{text_color}" stroke-width="0.65" stroke-dasharray="2.6,1.8" opacity="0.88"/>'
        )
        _emit_stack(top_lines, (y + dy) / 2.0, top_size, 700, top_raw_svg)
        _emit_stack(bottom_lines, (dy + y + h) / 2.0, bottom_size, 400, bottom_raw_svg)
    else:
        _emit_stack(top_lines, y + h / 2.0, top_size, 700, top_raw_svg)
    return els


def stacked_ratio_bar(
    x: float,
    y: float,
    w: float,
    h: float,
    segments: list[tuple[float, str]] | tuple[tuple[float, str], ...],
    *,
    stroke: str = "#000000",
    stroke_w: float = 0.72,
    vertical: bool = True,
) -> list[str]:
    """Abutted proportional color strip encoding concatenated multi-branch feature vectors."""
    total = sum(max(val, 0.0) for val, _ in segments)
    if total <= 0.0:
        return []
    els: list[str] = []
    cursor = y if vertical else x
    for val, col in segments:
        frac = max(val, 0.0) / total
        if vertical:
            sh = h * frac
            els.append(
                f'  <rect x="{x:.2f}" y="{cursor:.2f}" width="{w:.2f}" height="{sh:.2f}" '
                f'fill="{col}" stroke="{stroke}" stroke-width="{stroke_w:.2f}"/>'
            )
            cursor += sh
        else:
            sw = w * frac
            els.append(
                f'  <rect x="{cursor:.2f}" y="{y:.2f}" width="{sw:.2f}" height="{h:.2f}" '
                f'fill="{col}" stroke="{stroke}" stroke-width="{stroke_w:.2f}"/>'
            )
            cursor += sw
    return els


def multiscale_cuboid_pyramid(
    x: float,
    y_bottom: float,
    widths: tuple[float, ...] = (9.0, 9.0, 9.0),
    heights: tuple[float, ...] = (38.0, 29.0, 20.0),
    depths: tuple[float, ...] | None = None,
    *,
    gap: float = 2.6,
    fill: str = CLASSIC_OPAQUE_COLORS["fill_blue"],
    top_fill: str = CLASSIC_OPAQUE_COLORS["fill_blue_top"],
    side_fill: str = CLASSIC_OPAQUE_COLORS["fill_blue_side"],
    stroke: str = "#000000",
    stroke_w: float = 0.74,
) -> list[str]:
    """Stepped multi-scale pyramid of grid-free flat-shaded isometric 3D feature cuboids."""
    d_list = depths if depths is not None else tuple(max(2.6, w * 0.34) for w in widths)
    els: list[str] = []
    cx = x
    for w, h, d in zip(widths, heights, d_list):
        els.extend(
            flat_isometric_cuboid(
                cx,
                y_bottom - h,
                w,
                h,
                depth=d,
                front=fill,
                top=top_fill,
                side=side_fill,
                stroke=stroke,
                stroke_w=stroke_w,
            )
        )
        cx += w + d + gap
    return els
