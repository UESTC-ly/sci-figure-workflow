"""Automated QA engine and CLI for publication-grade scientific figures (`python -m sci_fig.qa`).

Checks:
1. SVG editable-text verification, explicit viewBox/width/height, and 21-theme / HSV S <= 0.82 color check.
2. Anti-SaaS-card (rx/ry >= 8), anti-banner, anti-footnote (`注：` / `Note:`), anti-table-xref, and anti-in-canvas-title/credit checks.
3. PDF Type-42/vector font check, min font size (>= 4.8 pt), physical column width, boundary clipping, and pairwise text overlap audit (PyMuPDF).
4. PNG resolution & DPI verification.
5. `.meta.json` provenance completeness, SHA-256 source verification, 1.5 pt panel alignment gate, and anti-defensive caption linting.
"""

from __future__ import annotations

import argparse
import colorsys
import json
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pymupdf as fitz  # PyMuPDF
from PIL import Image

from .data_binding import file_sha256, find_project_root
from .palette import get_registered_hex_colors
from .presets import get_preset

PT_PER_CM = 72.0 / 2.54
CIRCLED_UI_BADGES = re.compile(r"[①②③④⑤⑥⑦⑧⑨⑩]")
CREDIT_PATTERN = re.compile(r"(adapted\s+from|cc\s+by|source\s*:|数据来源|引自)", re.IGNORECASE)
IN_CANVAS_TITLE_PATTERN = re.compile(r"^\s*(fig\.?\s*\d|figure\s*\d|图\s*\d)", re.IGNORECASE)
GLYPH_PATH_ID_PATTERN = re.compile(r"^(DejaVu|Times|STIX|Arial|Helvetica|Songti|PingFang).+-[0-9a-f]{2,}", re.IGNORECASE)
HEX_COLOR_PATTERN = re.compile(r"#([0-9a-fA-F]{6})\b")
IN_CANVAS_FOOTNOTE_PATTERN = re.compile(r"^\s*(注\s*[：:]|说明\s*[：:]|notes?\s*:)", re.IGNORECASE)
IN_CANVAS_XREF_PATTERN = re.compile(r"(见表\s*\d|表\s*\d+\s*[–\-—]\s*\d+|见第\s*\d+\s*章|Table\s+\d+|Sec\.\s*\d+)", re.IGNORECASE)
CJK_CHAR_PATTERN = re.compile(r"[\u4e00-\u9fff]")
MAX_ALLOWED_SATURATION = 0.82
MIN_VALUE_FOR_SAT_CHECK = 0.40
_REGISTERED_THEME_HEX = get_registered_hex_colors()

# Universal anti-defensive academic writing rules for figure captions
DEFENSIVE_CAPTION_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"证据边界|证据等级|证据链|证据可比性"), "删除审计元术语，直接平实陈述实验条件、主要局限或验证范围。"),
    (re.compile(r"严禁直接横向排名|不可直接横向排名|为避免虚假排名"), "删除预防性排名免责声明，直接写明各组数据集与评测协议差异。"),
    (re.compile(r"需要客观指出|需要特别说明的是|仅可用于参考"), "删除道歉式铺垫，直接平实陈述技术边界或运行条件。"),
    (re.compile(r"Limits of evidence|levels of evidence|cannot be ranked directly", re.IGNORECASE), "Replace defensive CYA phrasing with plain experimental scope."),
    (re.compile(r"初筛\s*\d+\s*篇|两轮筛选|剔除\s*\d+\s*篇"), "工程与计算机稿件不写 PRISMA 筛选流水账，仅交代检索源与分布。"),
)


@dataclass
class Finding:
    severity: str  # "ERROR" | "WARN"
    category: str
    message: str
    fix_hint: str = ""


@dataclass
class QAReport:
    figure_id: str
    preset: str | None
    findings: list[Finding] = field(default_factory=list)
    metrics: dict[str, Any] = field(default_factory=dict)

    @property
    def errors(self) -> list[Finding]:
        return [f for f in self.findings if f.severity == "ERROR"]

    @property
    def warnings(self) -> list[Finding]:
        return [f for f in self.findings if f.severity == "WARN"]

    def passed(self, strict: bool = False) -> bool:
        if self.errors:
            return False
        if strict and self.warnings:
            return False
        return True

    def to_dict(self) -> dict[str, Any]:
        return {
            "figure_id": self.figure_id,
            "preset": self.preset,
            "status": "PASS" if self.passed() else "FAIL",
            "error_count": len(self.errors),
            "warning_count": len(self.warnings),
            "metrics": self.metrics,
            "findings": [
                {
                    "severity": f.severity,
                    "category": f.category,
                    "message": f.message,
                    **({"fix_hint": f.fix_hint} if f.fix_hint else {}),
                }
                for f in self.findings
            ],
        }


def _parse_svg_number(raw: str | None) -> float | None:
    if not raw:
        return None
    m = re.match(r"^\s*([+-]?\d+(?:\.\d+)?)", raw)
    return float(m.group(1)) if m else None


def _strip_ns(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _parse_viewbox(raw: str | None) -> tuple[float, float, float, float] | None:
    if not raw:
        return None
    parts = [p for p in re.split(r"[\s,]+", raw.strip()) if p]
    if len(parts) != 4:
        return None
    try:
        return (float(parts[0]), float(parts[1]), float(parts[2]), float(parts[3]))
    except ValueError:
        return None


def _is_high_saturation_hex(hex6: str) -> bool:
    if f"#{hex6.upper()}" in _REGISTERED_THEME_HEX:
        return False
    r = int(hex6[0:2], 16) / 255.0
    g = int(hex6[2:4], 16) / 255.0
    b = int(hex6[4:6], 16) / 255.0
    _, s, v = colorsys.rgb_to_hsv(r, g, b)
    return s > MAX_ALLOWED_SATURATION and v > MIN_VALUE_FOR_SAT_CHECK


def _check_in_canvas_prose(txt: str, source_tag: str, report: QAReport) -> None:
    if IN_CANVAS_FOOTNOTE_PATTERN.search(txt):
        report.findings.append(
            Finding(
                "ERROR",
                "in_canvas_prose",
                f"In-canvas footnote detected in {source_tag}: '{txt[:50]}'",
                "Remove footnotes (注：/Note:) from the image canvas and place them in the figure caption or body text.",
            )
        )
    if IN_CANVAS_XREF_PATTERN.search(txt):
        report.findings.append(
            Finding(
                "ERROR",
                "in_canvas_prose",
                f"Table/section cross-reference inside {source_tag}: '{txt[:50]}'",
                "Move table/section cross-references (e.g., Table I / Sec. 3) out of the canvas into the caption or body text.",
            )
        )
    cjk_count = len(CJK_CHAR_PATTERN.findall(txt))
    if "。" in txt or "；" in txt or cjk_count >= 22:
        report.findings.append(
            Finding(
                "ERROR",
                "in_canvas_prose",
                f"Long explanatory prose inside {source_tag}: '{txt[:50]}'",
                "Keep in-figure text minimal (axes, units, short legend); move explanatory sentences to the caption or manuscript body.",
            )
        )


_UI_SANS_FONT_RE = re.compile(
    r"\b(PingFang\s+(?:SC|TC|HK)|Hiragino\s+Sans\s+GB|Helvetica\s+Neue|Calibri|Microsoft\s+YaHei|Segoe\s+UI|Arial)\b",
    re.IGNORECASE,
)
_FAKE_UNICODE_SCRIPT_RE = re.compile(r"[₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎⁺⁻⁼⁽⁾]")
_SVG_EFFECT_TAGS = frozenset({"feDropShadow", "feGaussianBlur", "linearGradient", "radialGradient"})
_WEB_SLATE_INK_HEX = frozenset({"#1E293B", "#334155", "#475569", "#1F2937", "#374151", "#4B5563"})
_RGBA_RE = re.compile(r"rgba\(\s*\d+\s*,\s*\d+\s*,\s*\d+\s*,\s*([0-9]*\.?[0-9]+)\s*\)", re.IGNORECASE)
_STYLE_PROP_RE = {
    "fill": re.compile(r"(?:^|;)\s*fill\s*:\s*([^;]+)", re.IGNORECASE),
    "font-family": re.compile(r"(?:^|;)\s*font-family\s*:\s*([^;]+)", re.IGNORECASE),
    "fill-opacity": re.compile(r"(?:^|;)\s*fill-opacity\s*:\s*([^;]+)", re.IGNORECASE),
    "opacity": re.compile(r"(?:^|;)\s*opacity\s*:\s*([^;]+)", re.IGNORECASE),
    "stroke": re.compile(r"(?:^|;)\s*stroke\s*:\s*([^;]+)", re.IGNORECASE),
    "stroke-width": re.compile(r"(?:^|;)\s*stroke-width\s*:\s*([^;]+)", re.IGNORECASE),
}


def _svg_prop(elem: ET.Element, name: str) -> str:
    val = elem.attrib.get(name)
    if val is not None:
        return val.strip()
    m = _STYLE_PROP_RE[name].search(elem.attrib.get("style", ""))
    return m.group(1).strip() if m else ""


def _check_classic_opaque_svg(
    root: ET.Element,
    vb: tuple[float, float, float, float] | None,
    report: QAReport,
) -> None:
    """Enforce `Classic Opaque Serif Academic` rules on publication schematic SVGs."""
    ui_fonts: set[str] = set()
    fake_scripts: list[str] = []
    effects: set[str] = set()
    jelly_rects = 0
    slate_inks: set[str] = set()
    hero_orange_rects = 0
    module_rects = 0
    has_non_rect_visual = False
    vb_w = vb[2] if vb is not None else 0.0
    vb_area = (vb[2] * vb[3]) if (vb is not None and vb[2] > 0 and vb[3] > 0) else 0.0

    for elem in root.iter():
        tag = _strip_ns(elem.tag)
        if tag in _SVG_EFFECT_TAGS:
            effects.add(tag)
        if tag in ("image", "polygon", "circle"):
            has_non_rect_visual = True
        if tag in ("svg", "text", "tspan"):
            ff = _svg_prop(elem, "font-family")
            for m in _UI_SANS_FONT_RE.finditer(ff):
                ui_fonts.add(m.group(1))
        if tag == "text":
            txt = "".join(elem.itertext())
            if _FAKE_UNICODE_SCRIPT_RE.search(txt):
                fake_scripts.append(txt.strip()[:36])
        if tag in ("rect", "path", "circle", "ellipse", "polygon", "polyline", "line", "text", "tspan"):
            blob = " ".join(elem.attrib.get(a, "") for a in ("fill", "stroke", "style"))
            for m in HEX_COLOR_PATTERN.finditer(blob):
                hx = f"#{m.group(1).upper()}"
                if hx in _WEB_SLATE_INK_HEX:
                    slate_inks.add(hx)
        if tag == "rect":
            fill_raw = _svg_prop(elem, "fill").lower()
            if fill_raw in ("", "none", "#fff", "#ffffff", "white"):
                continue
            w = _parse_svg_number(elem.attrib.get("width")) or 0.0
            h = _parse_svg_number(elem.attrib.get("height")) or 0.0
            if w < 20.0 or h < 12.0:
                continue
            module_rects += 1
            if fill_raw == "#ba5a24" and w >= 28.0 and h >= 20.0:
                hero_orange_rects += 1
            rgba_m = _RGBA_RE.search(fill_raw)
            f_op = _parse_svg_number(_svg_prop(elem, "fill-opacity"))
            op = _parse_svg_number(_svg_prop(elem, "opacity"))
            if (rgba_m and float(rgba_m.group(1)) < 0.90) or (f_op is not None and f_op < 0.90) or (op is not None and op < 0.90):
                jelly_rects += 1
                continue
            if vb_area > 0 and (w * h) / vb_area >= 0.18:
                hm = HEX_COLOR_PATTERN.search(fill_raw)
                if hm:
                    h6 = hm.group(1)
                    _, s, v = colorsys.rgb_to_hsv(int(h6[0:2], 16) / 255.0, int(h6[2:4], 16) / 255.0, int(h6[4:6], 16) / 255.0)
                    if v >= 0.88 and s <= 0.30:
                        jelly_rects += 1

    if ui_fonts:
        report.findings.append(
            Finding(
                "ERROR",
                "classic_ui_font",
                f"UI sans-serif font(s) detected in schematic SVG: {', '.join(sorted(ui_fonts))}",
                "Use primitives.FONT_SERIF (Times New Roman first, Songti SC for CJK fallback).",
            )
        )
    if fake_scripts:
        report.findings.append(
            Finding(
                "ERROR",
                "classic_fake_script",
                f"Unicode pseudo-sub/superscript glyph(s) found in SVG text: {fake_scripts[0]!r} ({len(fake_scripts)} node(s))",
                "Replace Unicode sub/superscript glyphs (e.g. ₃, ₀, ⁺) with primitives.svg_sub() / svg_sup() (<tspan baseline-shift>).",
            )
        )
    if effects:
        report.findings.append(
            Finding(
                "ERROR",
                "classic_svg_effects",
                f"Disallowed drop-shadow/blur/gradient SVG effect(s) in schematic: {', '.join(sorted(effects))}",
                "Use flat opaque fills (opacity=1) with crisp #000000 borders per STYLE_PROFILE_CLASSIC_OPAQUE.md.",
            )
        )
    if jelly_rects > 0:
        report.findings.append(
            Finding(
                "ERROR",
                "classic_jelly_backdrop",
                f"Detected {jelly_rects} translucent module rect(s) or large faint-tinted backdrop swimlane(s) (>=18% canvas).",
                "Keep canvas solid #FFFFFF; replace tinted swimlanes with whitespace, dashed_divider(), or white-interior repeat_frame().",
            )
        )
    if slate_inks:
        report.findings.append(
            Finding(
                "WARN",
                "classic_slate_ink",
                f"Low-contrast web slate ink color(s) detected in schematic SVG: {', '.join(sorted(slate_inks))}",
                "Use pure #000000 for text/borders/main arrows on light ground and #FFFFFF on solid dark hero blocks.",
            )
        )
    if hero_orange_rects > 3:
        report.findings.append(
            Finding(
                "WARN",
                "classic_hero_budget",
                f"Schematic contains {hero_orange_rects} solid focal #BA5A24 hero modules (recommended <= 2-3).",
                "Reserve #BA5A24 strictly for 1-3 core innovation modules; demote secondary blocks to #E6E6E6 or #FFFFFF.",
            )
        )
    if vb_w >= 320.0 and module_rects >= 8 and not has_non_rect_visual:
        report.findings.append(
            Finding(
                "WARN",
                "classic_all_box_monotony",
                f"Wide schematic ({vb_w:.0f} pt, {module_rects} boxes) uses only rectangles with no images, trapezoids, 3D cuboids, or circle operators.",
                "Break box monotony using embedded_image_box(), classic_trapezoid(), multiscale_cuboid_pyramid(), stacked_ratio_bar(), or classic_circle_op().",
            )
        )


def _check_quant_curve_widths(root: ET.Element, report: QAReport, max_lw_pt: float = 1.65) -> None:
    """Warn when multi-vertex data line curves exceed crisp publication stroke widths."""
    thick: list[float] = []

    def _walk(elem: ET.Element, in_legend: bool, in_line2d: bool) -> None:
        tag = _strip_ns(elem.tag)
        eid = elem.attrib.get("id", "")
        leg = in_legend or eid.startswith("legend_")
        l2d = in_line2d or eid.startswith("line2d_")
        if tag == "path" and l2d and not leg:
            fill = _svg_prop(elem, "fill").lower()
            stroke = _svg_prop(elem, "stroke").lower()
            sw = _parse_svg_number(_svg_prop(elem, "stroke-width"))
            d = elem.attrib.get("d", "")
            # Multi-vertex continuous data curves (>= 3 M/L vertices); skip white halo strokes and 2-point ticks/stems
            verts = len(re.findall(r"[ML]\s*-?\d", d))
            if (
                fill in ("", "none")
                and stroke not in ("", "none", "#fff", "#ffffff", "white")
                and sw is not None
                and sw > max_lw_pt
                and verts >= 3
            ):
                thick.append(round(sw, 2))
        for child in elem:
            _walk(child, leg, l2d)

    _walk(root, False, False)
    if thick:
        report.findings.append(
            Finding(
                "WARN",
                "quant_thick_curve",
                f"Detected {len(thick)} data curve(s) thicker than {max_lw_pt:.2f} pt (max {max(thick):.2f} pt).",
                "Use crisp publication linewidths from CURVE_WIDTH_SPEC (primary 1.05-1.25 pt, secondary 0.78-1.00 pt).",
            )
        )


def check_svg(
    svg_path: Path,
    report: QAReport,
    *,
    figure_type: str | None = None,
    preset_name: str | None = None,
) -> None:
    if not svg_path.is_file():
        report.findings.append(Finding("WARN", "svg", f"SVG file not found: {svg_path.name}"))
        return

    try:
        tree = ET.parse(svg_path)
        root = tree.getroot()
    except ET.ParseError as exc:
        report.findings.append(Finding("ERROR", "svg", f"Malformed SVG XML: {exc}"))
        return

    vb = _parse_viewbox(root.attrib.get("viewBox"))
    if figure_type == "schematic" and preset_name != "ppt_16x9":
        _check_classic_opaque_svg(root, vb, report)
    elif figure_type == "quantitative" and preset_name != "ppt_16x9":
        _check_quant_curve_widths(root, report)
    if vb is None:
        report.findings.append(Finding("ERROR", "svg", "SVG missing explicit viewBox attribute."))
    if not root.attrib.get("width") or not root.attrib.get("height"):
        report.findings.append(Finding("ERROR", "svg", "SVG missing explicit width/height attributes."))

    text_nodes: list[ET.Element] = []
    image_nodes = 0
    glyph_path_ids = 0
    saas_cards = 0
    banner_boxes = 0
    high_sat_colors: set[str] = set()

    for elem in root.iter():
        tag = _strip_ns(elem.tag)
        if tag in ("rect", "path", "circle", "ellipse", "polygon", "polyline", "line"):
            color_blob = " ".join(elem.attrib.get(attr, "") for attr in ("fill", "stroke", "style"))
            for m in HEX_COLOR_PATTERN.finditer(color_blob):
                hex6 = m.group(1)
                if _is_high_saturation_hex(hex6):
                    high_sat_colors.add(f"#{hex6.upper()}")

        if tag == "text":
            text_nodes.append(elem)
        elif tag == "image":
            image_nodes += 1
        elif tag == "path":
            eid = elem.attrib.get("id", "")
            if GLYPH_PATH_ID_PATTERN.match(eid):
                glyph_path_ids += 1
        elif tag == "rect":
            rx = _parse_svg_number(elem.attrib.get("rx")) or 0.0
            ry = _parse_svg_number(elem.attrib.get("ry")) or 0.0
            w = _parse_svg_number(elem.attrib.get("width")) or 0.0
            h = _parse_svg_number(elem.attrib.get("height")) or 0.0
            y_val = _parse_svg_number(elem.attrib.get("y")) or 0.0
            fill = (elem.attrib.get("fill") or "").strip().lower()
            style = (elem.attrib.get("style") or "").lower()
            is_filled = fill not in ("", "none", "#fff", "#ffffff", "white") or (
                "fill:" in style and "fill:none" not in style and "fill:#ffffff" not in style
            )
            if max(rx, ry) >= 8.0 and is_filled and w >= 60.0 and h >= 30.0:
                saas_cards += 1
            if vb is not None and is_filled:
                _, vb_y, vb_w, vb_h = vb
                rel_y = (y_val - vb_y) / max(vb_h, 1.0)
                if w >= 0.70 * vb_w and h <= 0.16 * vb_h and (rel_y <= 0.12 or rel_y >= 0.80):
                    banner_boxes += 1

    report.metrics["svg_text_count"] = len(text_nodes)
    report.metrics["svg_embedded_images"] = image_nodes
    report.metrics["svg_glyph_path_ids"] = glyph_path_ids
    report.metrics["svg_saas_cards"] = saas_cards
    report.metrics["svg_banner_boxes"] = banner_boxes
    report.metrics["svg_high_sat_colors"] = sorted(high_sat_colors)

    if glyph_path_ids > 0 and len(text_nodes) == 0:
        report.findings.append(
            Finding("ERROR", "svg_fonttype", f"Detected {glyph_path_ids} outlined glyph paths and 0 <text> nodes; set svg.fonttype='none'.")
        )
    elif len(text_nodes) == 0:
        report.findings.append(Finding("WARN", "svg_fonttype", "SVG contains 0 editable <text> nodes."))

    if saas_cards > 0:
        report.findings.append(
            Finding(
                "ERROR",
                "anti_saas",
                f"Detected {saas_cards} large rounded filled card(s) (rx/ry >= 8) violating anti-SaaS rule.",
                "Replace large rounded cards with crisp rx<=3 thin-bordered engineering frames or open axes.",
            )
        )
    if banner_boxes > 0:
        report.findings.append(
            Finding(
                "ERROR",
                "in_canvas_prose",
                f"Detected {banner_boxes} top/bottom explanatory banner box(es) inside canvas.",
                "Remove top/bottom banner strips from the figure and move explanations to the caption or manuscript body.",
            )
        )
    if high_sat_colors:
        sample = ", ".join(sorted(high_sat_colors)[:6])
        report.findings.append(
            Finding(
                "ERROR",
                "high_saturation_color",
                f"Unregistered high-saturation vector color(s) detected (HSV S > {MAX_ALLOWED_SATURATION:.2f}): {sample}",
                "Pick colors from any of the 21 registered themes in sci_fig.palette; avoid arbitrary neon/web hex colors.",
            )
        )

    for tnode in text_nodes:
        txt = "".join(tnode.itertext()).strip()
        if not txt:
            continue
        if CIRCLED_UI_BADGES.search(txt):
            report.findings.append(Finding("ERROR", "anti_saas", f"Circled UI badge glyph found in SVG text: '{txt[:40]}'"))
        if CREDIT_PATTERN.search(txt):
            report.findings.append(Finding("ERROR", "anti_saas", f"In-canvas source credit found in SVG text: '{txt[:50]}'"))
        if IN_CANVAS_TITLE_PATTERN.match(txt):
            report.findings.append(Finding("ERROR", "anti_saas", f"In-canvas figure title detected in SVG text: '{txt[:50]}'"))
        _check_in_canvas_prose(txt, "SVG", report)


def _rect_intersection_area(a: fitz.Rect, b: fitz.Rect) -> float:
    inter = a & b
    if inter.is_empty or inter.width <= 0 or inter.height <= 0:
        return 0.0
    return float(inter.width * inter.height)


def _inset_rect(r: fitz.Rect, inset: float) -> fitz.Rect:
    if r.width <= 2 * inset or r.height <= 2 * inset:
        return r
    return fitz.Rect(r.x0 + inset, r.y0 + inset, r.x1 - inset, r.y1 - inset)


def check_pdf(pdf_path: Path, report: QAReport, preset_name: str | None) -> None:
    if not pdf_path.is_file():
        report.findings.append(Finding("ERROR", "pdf", f"PDF file missing: {pdf_path.name}"))
        return

    doc = fitz.open(pdf_path)
    try:
        if len(doc) != 1:
            report.findings.append(Finding("WARN", "pdf", f"Expected 1-page PDF figure, got {len(doc)} pages."))
        page = doc[0]
        rect = page.rect
        width_cm = rect.width / PT_PER_CM
        height_cm = rect.height / PT_PER_CM
        report.metrics["pdf_width_cm"] = round(width_cm, 3)
        report.metrics["pdf_height_cm"] = round(height_cm, 3)

        if preset_name:
            spec = get_preset(preset_name)
            if abs(width_cm - spec.width_cm) > 0.30:
                report.findings.append(
                    Finding("ERROR", "pdf_size", f"PDF width {width_cm:.2f} cm deviates from preset '{preset_name}' ({spec.width_cm:.2f} cm).")
                )

        fonts = page.get_fonts(full=True)
        report.metrics["pdf_font_count"] = len(fonts)
        named_type3 = [f[3] for f in fonts if len(f) > 3 and str(f[2]).lower() == "type3" and str(f[3]).strip()]
        if named_type3:
            report.findings.append(Finding("ERROR", "pdf_fonts", f"Bitmap Type3 fonts detected in PDF: {named_type3}"))

        text_dict = page.get_text("dict")
        spans: list[tuple[str, float, fitz.Rect]] = []
        min_font_pt: float | None = None
        clip_tol = 0.5

        for block in text_dict.get("blocks", []):
            if block.get("type") != 0:
                continue
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    txt = (span.get("text") or "").strip()
                    if not txt:
                        continue
                    size = float(span.get("size", 0.0))
                    bbox = fitz.Rect(span["bbox"])
                    spans.append((txt, size, bbox))
                    if min_font_pt is None or size < min_font_pt:
                        min_font_pt = size

                    if (
                        bbox.x0 < rect.x0 - clip_tol
                        or bbox.y0 < rect.y0 - clip_tol
                        or bbox.x1 > rect.x1 + clip_tol
                        or bbox.y1 > rect.y1 + clip_tol
                    ):
                        report.findings.append(
                            Finding("ERROR", "pdf_clipping", f"Text '{txt[:30]}' clipped outside page boundary {tuple(round(v, 1) for v in bbox)}.")
                        )

                    if "\u00a4" in txt or "\ufffd" in txt:
                        report.findings.append(
                            Finding(
                                "ERROR",
                                "pdf_dummy_glyph",
                                f"Missing-font substitution glyph detected in PDF text: '{txt[:36]}'",
                                "Ensure apply_preset() runs before creating figures so mixed CJK + mathtext font fallback is active.",
                            )
                        )
                    if IN_CANVAS_TITLE_PATTERN.match(txt):
                        report.findings.append(Finding("ERROR", "anti_saas", f"In-canvas figure title detected in PDF: '{txt[:40]}'"))
                    if CREDIT_PATTERN.search(txt):
                        report.findings.append(Finding("ERROR", "anti_saas", f"In-canvas credit detected in PDF: '{txt[:40]}'"))
                    _check_in_canvas_prose(txt, "PDF", report)

        report.metrics["pdf_text_span_count"] = len(spans)
        if min_font_pt is not None:
            report.metrics["pdf_min_font_pt"] = round(min_font_pt, 2)
            if min_font_pt < 4.8:
                report.findings.append(
                    Finding("ERROR", "pdf_font_size", f"Minimum PDF font size {min_font_pt:.2f} pt is below 4.8 pt legibility floor.")
                )

        overlaps = 0
        for i in range(len(spans)):
            t1, _, r1 = spans[i]
            ir1 = _inset_rect(r1, 0.6)
            a1 = max(ir1.width * ir1.height, 1e-6)
            for j in range(i + 1, len(spans)):
                t2, _, r2 = spans[j]
                ir2 = _inset_rect(r2, 0.6)
                inter_area = _rect_intersection_area(ir1, ir2)
                if inter_area <= 0:
                    continue
                a2 = max(ir2.width * ir2.height, 1e-6)
                ratio = inter_area / min(a1, a2)
                if ratio >= 0.18:
                    overlaps += 1
                    report.findings.append(
                        Finding(
                            "ERROR",
                            "pdf_collision",
                            f"Text overlap ({ratio:.0%}): '{t1[:24]}' vs '{t2[:24]}'",
                            "Increase panel spacing, figure height, or nudge annotation offset to eliminate text overlap.",
                        )
                    )
        report.metrics["pdf_text_overlaps"] = overlaps
    finally:
        doc.close()


def check_png(png_path: Path, report: QAReport, preset_name: str | None) -> None:
    if not png_path.is_file():
        report.findings.append(Finding("ERROR", "png", f"PNG file missing: {png_path.name}"))
        return

    with Image.open(png_path) as img:
        w, h = img.size
        dpi = img.info.get("dpi")
        report.metrics["png_size_px"] = [w, h]
        if dpi:
            report.metrics["png_dpi"] = [round(float(dpi[0]), 1), round(float(dpi[1]), 1)]

        if preset_name:
            spec = get_preset(preset_name)
            expected_min_dpi = 300 if spec.name == "ppt_16x9" else 400
            if dpi and min(float(dpi[0]), float(dpi[1])) < expected_min_dpi - 1:
                report.findings.append(
                    Finding("ERROR", "png_dpi", f"PNG DPI {dpi} is below minimum {expected_min_dpi} DPI for '{preset_name}'.")
                )
            expected_w = spec.width_cm / 2.54 * expected_min_dpi * 0.90
            if w < expected_w:
                report.findings.append(
                    Finding("ERROR", "png_resolution", f"PNG width {w} px is below expected minimum {int(expected_w)} px.")
                )


def check_caption_text(
    caption: str,
    report: QAReport,
    extra_forbidden_patterns: tuple[tuple[re.Pattern[str], str], ...] = (),
) -> None:
    """Lint figure caption against anti-defensive writing and optional project terminology rules."""
    clean = caption.strip()
    report.metrics["caption_chars"] = len(clean)
    if not clean:
        report.findings.append(
            Finding(
                "WARN",
                "caption",
                "No caption recorded in .meta.json.",
                "Pass caption=... to export_figure()/export_svg_document() so caption is audited alongside the figure.",
            )
        )
        return

    for pat, hint in DEFENSIVE_CAPTION_PATTERNS:
        m = pat.search(clean)
        if m:
            report.findings.append(Finding("ERROR", "caption_anti_defensive", f"Defensive phrase in caption: '{m.group(0)}'", hint))
    for pat, hint in extra_forbidden_patterns:
        m = pat.search(clean)
        if m:
            report.findings.append(Finding("ERROR", "caption_terminology", f"Forbidden term in caption: '{m.group(0)}'", hint))


def _resolve_source_file(rel: str, meta_path: Path) -> Path:
    src_p = Path(rel)
    if src_p.is_absolute():
        return src_p
    skill_root = Path(__file__).resolve().parents[1]
    candidates = [
        find_project_root(meta_path.resolve()) / src_p,
        meta_path.resolve().parent / src_p,
        Path.cwd().resolve() / src_p,
        skill_root / src_p,
    ]
    for cand in candidates:
        if cand.is_file():
            return cand
    return candidates[0]


def check_meta(
    meta_path: Path,
    report: QAReport,
    extra_forbidden_patterns: tuple[tuple[re.Pattern[str], str], ...] = (),
) -> dict[str, Any] | None:
    if not meta_path.is_file():
        report.findings.append(Finding("ERROR", "meta", f"Provenance manifest missing: {meta_path.name}"))
        return None

    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        report.findings.append(Finding("ERROR", "meta", f"Invalid JSON in {meta_path.name}: {exc}"))
        return None

    required = (
        "schema_version",
        "figure_id",
        "figure_type",
        "preset",
        "width_cm",
        "height_cm",
        "dpi",
        "git_commit",
        "generator_script",
        "sources",
        "outputs",
        "panel_alignment",
    )
    for key in required:
        if key not in meta:
            report.findings.append(Finding("ERROR", "meta", f"Missing required field '{key}' in {meta_path.name}"))

    fig_type = meta.get("figure_type")
    sources = meta.get("sources", [])
    if fig_type == "quantitative" and not sources:
        report.findings.append(
            Finding("ERROR", "provenance", "Quantitative figure must bind at least 1 frozen source file in .meta.json.")
        )

    verified_sources = 0
    for src in sources:
        rel = src.get("path", "")
        expected_sha = src.get("sha256", "")
        abs_p = _resolve_source_file(rel, meta_path)
        if not abs_p.is_file():
            report.findings.append(Finding("ERROR", "provenance", f"Frozen source missing on disk: {rel}"))
            continue
        actual_sha = file_sha256(abs_p)
        if actual_sha != expected_sha:
            report.findings.append(Finding("ERROR", "provenance", f"SHA-256 mismatch for source {rel} (source data altered?)."))
        else:
            verified_sources += 1
    report.metrics["verified_sources"] = verified_sources

    align = meta.get("panel_alignment", {})
    align_status = align.get("status", "UNKNOWN")
    report.metrics["panel_alignment_status"] = align_status
    if align_status == "FAIL":
        report.findings.append(Finding("ERROR", "panel_alignment", f"Panel alignment failed: {align.get('findings')}"))
    elif "max_deviation_pt" in align and float(align["max_deviation_pt"]) > 1.5:
        report.findings.append(
            Finding("ERROR", "panel_alignment", f"Panel alignment deviation {align['max_deviation_pt']} pt exceeds 1.5 pt gate.")
        )

    if "caption" in meta:
        check_caption_text(str(meta.get("caption", "")), report, extra_forbidden_patterns=extra_forbidden_patterns)

    return meta


def audit_figure_base(
    base_path: Path,
    preset_override: str | None = None,
    extra_forbidden_patterns: tuple[tuple[re.Pattern[str], str], ...] = (),
) -> QAReport:
    """Run full QA suite on a figure base path (without extension)."""
    name = base_path.name
    for suffix in (".meta.json", ".svg", ".pdf", ".png"):
        if name.endswith(suffix):
            base_path = base_path.with_name(name[: -len(suffix)])
            break

    meta_path = Path(f"{base_path}.meta.json")
    svg_path = base_path.with_suffix(".svg")
    pdf_path = base_path.with_suffix(".pdf")
    png_path = base_path.with_suffix(".png")

    report = QAReport(figure_id=base_path.name, preset=preset_override)
    meta = check_meta(meta_path, report, extra_forbidden_patterns=extra_forbidden_patterns)
    preset_name = preset_override or (meta.get("preset") if meta else None)
    report.preset = preset_name

    fig_type = meta.get("figure_type") if meta else "quantitative"
    if fig_type != "qualitative" or svg_path.is_file():
        check_svg(svg_path, report, figure_type=fig_type, preset_name=preset_name)
    check_pdf(pdf_path, report, preset_name)
    check_png(png_path, report, preset_name)
    return report


def discover_figure_bases(target: Path, recursive: bool) -> list[Path]:
    if target.is_dir():
        pattern = "**/*.meta.json" if recursive else "*.meta.json"
        metas = sorted(target.glob(pattern))
        return [p.with_name(p.name[: -len(".meta.json")]) for p in metas]
    return [target]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Automated QA gate for publication-grade scientific figures.")
    parser.add_argument("target", type=Path, help="Figure base path (no ext), artifact file, or directory.")
    parser.add_argument("--preset", default=None, help="Override preset name for size/DPI verification.")
    parser.add_argument("--recursive", action="store_true", help="Recursively scan directory for .meta.json.")
    parser.add_argument("--strict", action="store_true", help="Treat WARN findings as blocking.")
    parser.add_argument("--json", action="store_true", help="Emit JSON summary.")
    args = parser.parse_args(argv)

    bases = discover_figure_bases(args.target, args.recursive)
    if not bases:
        print(f"No figure artifacts (.meta.json) found under {args.target}", file=sys.stderr)
        return 1

    reports = [audit_figure_base(base, preset_override=args.preset) for base in bases]
    all_passed = all(r.passed(strict=args.strict) for r in reports)

    if args.json:
        print(json.dumps([r.to_dict() for r in reports], indent=2, ensure_ascii=False))
    else:
        for r in reports:
            status = "PASS" if r.passed(strict=args.strict) else "FAIL"
            print(f"[{status}] {r.figure_id} (preset={r.preset}, errors={len(r.errors)}, warns={len(r.warnings)})")
            for k, v in r.metrics.items():
                print(f"       {k}: {v}")
            for f in r.findings:
                hint = f" -> FIX: {f.fix_hint}" if f.fix_hint else ""
                print(f"  - [{f.severity}] ({f.category}) {f.message}{hint}")
        print(
            "\n[Visual QA Reminder] Automated checks do NOT replace multimodal eye-check: "
            "inspect every rendered .png with read_file before final delivery."
        )

    return 0 if all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
