"""Publication venue presets and Matplotlib rcParams for academic figures."""

from __future__ import annotations

import os
import tempfile
from dataclasses import dataclass

_MPL_CACHE = os.path.join(tempfile.gettempdir(), "sci_fig_mpl_cache")
os.makedirs(_MPL_CACHE, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", _MPL_CACHE)

import matplotlib as mpl  # noqa: E402
from matplotlib import font_manager as _fm  # noqa: E402

from .palette import PALETTE  # noqa: E402

_MATHTEXT_CJK_PATCHED = False
_MATHTEXT_GLYPH_CACHE: dict[tuple[tuple[str, ...], str | int, str, int], str | None] = {}


def _installed_font_chain(candidates: tuple[str, ...], generic: str) -> list[str]:
    """Filter optional font families to those installed locally, preserving priority order."""
    installed = {f.name for f in _fm.fontManager.ttflist}
    chain = [name for name in candidates if name in installed]
    if generic not in chain:
        chain.append(generic)
    return chain


def _enable_mathtext_cjk_fallback() -> None:
    """Walk ``default_font_prop`` families when Matplotlib mathtext parses mixed CJK + ``$...$``.

    Matplotlib's ``UnicodeFonts._get_glyph`` only inspects the first resolved font for literal
    runs outside ``$...$`` (``fontname == 'default'``), substituting ``U+00A4`` (``¤``) for CJK
    characters whenever a Latin serif such as Times New Roman precedes Songti/SimSun.
    """
    global _MATHTEXT_CJK_PATCHED
    if _MATHTEXT_CJK_PATCHED:
        return
    from matplotlib import _mathtext as _mt

    orig_get_glyph = _mt.UnicodeFonts._get_glyph

    def _get_glyph_with_family_fallback(self, fontname: str, font_class: str, sym: str):
        if fontname in ("default", "rm", "sf", "regular"):
            try:
                uniindex = _mt.get_unicode_index(sym)
            except ValueError:
                uniindex = -1
            if uniindex > 0:
                base_font = self._get_font(fontname)
                if base_font is None or base_font.get_char_index(uniindex) == 0:
                    prop = getattr(self, "default_font_prop", None)
                    if prop is not None and (fontname == "default" or uniindex >= 0x2E80):
                        families = tuple(prop.get_family())
                        weight = prop.get_weight()
                        style = prop.get_style()
                        key = (families, weight, style, uniindex)
                        if key not in _MATHTEXT_GLYPH_CACHE:
                            found_path: str | None = None
                            for fam in families[1:]:
                                try:
                                    cand = _fm.FontProperties(family=[fam], weight=weight, style=style)
                                    path = _fm.findfont(cand, fallback_to_default=False)
                                except ValueError:
                                    continue
                                ft = _fm.get_font(path)
                                if ft.get_char_index(uniindex) != 0:
                                    found_path = path
                                    break
                            _MATHTEXT_GLYPH_CACHE[key] = found_path
                        hit = _MATHTEXT_GLYPH_CACHE[key]
                        if hit is not None:
                            return _fm.get_font(hit), uniindex, False
        return orig_get_glyph(self, fontname, font_class, sym)

    _mt.UnicodeFonts._get_glyph = _get_glyph_with_family_fallback
    _MATHTEXT_CJK_PATCHED = True


@dataclass(frozen=True)
class PresetSpec:
    name: str
    description: str
    width_cm: float
    default_height_cm: float
    font_family: str
    font_list: tuple[str, ...]
    mathtext_fontset: str
    base_font_pt: float
    label_font_pt: float
    tick_font_pt: float
    legend_font_pt: float
    annot_font_pt: float
    panel_label_pt: float
    panel_label_parens: bool
    png_dpi: int
    axes_linewidth: float
    line_width: float
    marker_size: float
    lang: str


_ZH_FONTS = (
    "Times New Roman",
    "Songti SC",
    "SimSun",
    "STSong",
    "Noto Serif CJK SC",
    "STIXGeneral",
    "DejaVu Serif",
)

# Canonical slim stroke-width tokens (pt) for print/thesis/journal quantitative figures
CURVE_WIDTH_SPEC: dict[str, float] = {
    "primary": 1.18,
    "secondary": 0.88,
    "stem": 1.32,
    "ref_line": 0.78,
    "errorbar": 0.62,
    "grid": 0.45,
}

PRESETS: dict[str, PresetSpec] = {
    "thesis_cn": PresetSpec(
        name="thesis_cn",
        description="Chinese Master/PhD Thesis full-width (16.1 cm), Times New Roman + Songti serif, 600 DPI PNG + vector PDF/SVG",
        width_cm=16.1,
        default_height_cm=7.2,
        font_family="serif",
        font_list=_ZH_FONTS,
        mathtext_fontset="stix",
        base_font_pt=8.5,
        label_font_pt=9.0,
        tick_font_pt=8.0,
        legend_font_pt=8.0,
        annot_font_pt=7.5,
        panel_label_pt=10.0,
        panel_label_parens=True,
        png_dpi=600,
        axes_linewidth=0.68,
        line_width=1.15,
        marker_size=3.4,
        lang="zh",
    ),
    "thesis_cn_single": PresetSpec(
        name="thesis_cn_single",
        description="Chinese Master/PhD Thesis half-width / compact module (8.0 cm), Times New Roman + Songti serif",
        width_cm=8.0,
        default_height_cm=6.2,
        font_family="serif",
        font_list=_ZH_FONTS,
        mathtext_fontset="stix",
        base_font_pt=8.0,
        label_font_pt=8.5,
        tick_font_pt=7.5,
        legend_font_pt=7.5,
        annot_font_pt=7.0,
        panel_label_pt=9.0,
        panel_label_parens=True,
        png_dpi=600,
        axes_linewidth=0.65,
        line_width=1.05,
        marker_size=3.0,
        lang="zh",
    ),
    "ieee_single": PresetSpec(
        name="ieee_single",
        description="IEEEtran single-column (8.89 cm / 3.50 in), Times New Roman + STIX",
        width_cm=8.89,
        default_height_cm=6.2,
        font_family="serif",
        font_list=("Times New Roman", "STIXGeneral", "DejaVu Serif"),
        mathtext_fontset="stix",
        base_font_pt=7.5,
        label_font_pt=8.0,
        tick_font_pt=7.0,
        legend_font_pt=7.0,
        annot_font_pt=6.5,
        panel_label_pt=8.5,
        panel_label_parens=True,
        png_dpi=600,
        axes_linewidth=0.65,
        line_width=1.00,
        marker_size=3.0,
        lang="en",
    ),
    "ieee_double": PresetSpec(
        name="ieee_double",
        description="IEEEtran double-column full-width (18.19 cm / 7.16 in), Times New Roman + STIX",
        width_cm=18.19,
        default_height_cm=7.4,
        font_family="serif",
        font_list=("Times New Roman", "STIXGeneral", "DejaVu Serif"),
        mathtext_fontset="stix",
        base_font_pt=8.0,
        label_font_pt=8.5,
        tick_font_pt=7.5,
        legend_font_pt=7.5,
        annot_font_pt=7.0,
        panel_label_pt=9.5,
        panel_label_parens=True,
        png_dpi=600,
        axes_linewidth=0.68,
        line_width=1.15,
        marker_size=3.4,
        lang="en",
    ),
    "cvpr_single": PresetSpec(
        name="cvpr_single",
        description="CVPR / ICCV / ECCV single-column (8.30 cm / 3.27 in), Times/Helvetica clean",
        width_cm=8.30,
        default_height_cm=6.0,
        font_family="sans-serif",
        font_list=("Helvetica", "Arial", "DejaVu Sans"),
        mathtext_fontset="stixsans",
        base_font_pt=7.5,
        label_font_pt=8.0,
        tick_font_pt=7.0,
        legend_font_pt=7.0,
        annot_font_pt=6.5,
        panel_label_pt=8.5,
        panel_label_parens=True,
        png_dpi=600,
        axes_linewidth=0.64,
        line_width=1.00,
        marker_size=3.0,
        lang="en",
    ),
    "cvpr_double": PresetSpec(
        name="cvpr_double",
        description="CVPR / NeurIPS / ICML full-width (17.40 cm / 6.85 in)",
        width_cm=17.40,
        default_height_cm=7.2,
        font_family="sans-serif",
        font_list=("Helvetica", "Arial", "DejaVu Sans"),
        mathtext_fontset="stixsans",
        base_font_pt=8.0,
        label_font_pt=8.5,
        tick_font_pt=7.5,
        legend_font_pt=7.5,
        annot_font_pt=7.0,
        panel_label_pt=9.0,
        panel_label_parens=True,
        png_dpi=600,
        axes_linewidth=0.65,
        line_width=1.15,
        marker_size=3.3,
        lang="en",
    ),
    "journal_en": PresetSpec(
        name="journal_en",
        description="Nature / NMI / Science single-column (8.90 cm), sans-serif bold lowercase labels",
        width_cm=8.90,
        default_height_cm=6.4,
        font_family="sans-serif",
        font_list=("Arial", "Helvetica", "DejaVu Sans"),
        mathtext_fontset="dejavusans",
        base_font_pt=7.0,
        label_font_pt=7.5,
        tick_font_pt=6.5,
        legend_font_pt=6.5,
        annot_font_pt=6.0,
        panel_label_pt=8.0,
        panel_label_parens=False,
        png_dpi=600,
        axes_linewidth=0.62,
        line_width=0.98,
        marker_size=2.9,
        lang="en",
    ),
    "journal_en_double": PresetSpec(
        name="journal_en_double",
        description="Nature / NMI / Science full-width (18.00 cm), sans-serif bold lowercase labels",
        width_cm=18.00,
        default_height_cm=7.2,
        font_family="sans-serif",
        font_list=("Arial", "Helvetica", "DejaVu Sans"),
        mathtext_fontset="dejavusans",
        base_font_pt=7.5,
        label_font_pt=8.0,
        tick_font_pt=7.0,
        legend_font_pt=7.0,
        annot_font_pt=6.5,
        panel_label_pt=8.5,
        panel_label_parens=False,
        png_dpi=600,
        axes_linewidth=0.62,
        line_width=1.10,
        marker_size=3.2,
        lang="en",
    ),
    "ppt_16x9": PresetSpec(
        name="ppt_16x9",
        description="Academic talk / defense 16:9 widescreen (25.4 cm / 10.0 in)",
        width_cm=25.40,
        default_height_cm=11.5,
        font_family="sans-serif",
        font_list=("PingFang SC", "Hiragino Sans GB", "Arial", "Noto Sans CJK SC", "DejaVu Sans"),
        mathtext_fontset="dejavusans",
        base_font_pt=11.0,
        label_font_pt=12.0,
        tick_font_pt=10.5,
        legend_font_pt=10.5,
        annot_font_pt=10.0,
        panel_label_pt=13.0,
        panel_label_parens=True,
        png_dpi=300,
        axes_linewidth=1.00,
        line_width=1.90,
        marker_size=6.0,
        lang="zh",
    ),
}


def get_preset(name: str) -> PresetSpec:
    if name not in PRESETS:
        valid = ", ".join(sorted(PRESETS))
        raise KeyError(f"Unknown preset '{name}'. Valid presets: {valid}")
    return PRESETS[name]


def apply_preset(name: str = "ieee_double", tick_direction: str = "out") -> PresetSpec:
    """Configure headless Agg backend and publication rcParams for a venue preset."""
    spec = get_preset(name)
    mpl.use("Agg")

    font_key = "font.serif" if spec.font_family == "serif" else "font.sans-serif"
    # Filter to locally installed fonts and pass the explicit list to font.family so Matplotlib
    # chains per-glyph Latin (Times New Roman) -> CJK (Songti/SimSun) fallback without findfont spam.
    font_chain = _installed_font_chain(spec.font_list, spec.font_family)
    if spec.lang == "zh":
        _enable_mathtext_cjk_fallback()
    mpl.rcParams.update({
        "font.family": font_chain,
        font_key: font_chain,
        "mathtext.fontset": spec.mathtext_fontset,
        "font.size": spec.base_font_pt,
        "axes.labelsize": spec.label_font_pt,
        "axes.titlesize": spec.label_font_pt,
        "xtick.labelsize": spec.tick_font_pt,
        "ytick.labelsize": spec.tick_font_pt,
        "legend.fontsize": spec.legend_font_pt,
        "axes.linewidth": spec.axes_linewidth,
        "axes.edgecolor": PALETTE["spine"],
        "axes.labelcolor": PALETTE["ink"],
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.unicode_minus": True,
        "xtick.color": PALETTE["spine"],
        "ytick.color": PALETTE["spine"],
        "xtick.labelcolor": PALETTE["ink"],
        "ytick.labelcolor": PALETTE["ink"],
        "xtick.direction": tick_direction,
        "ytick.direction": tick_direction,
        "xtick.major.width": spec.axes_linewidth * 0.9,
        "ytick.major.width": spec.axes_linewidth * 0.9,
        "xtick.minor.width": spec.axes_linewidth * 0.6,
        "ytick.minor.width": spec.axes_linewidth * 0.6,
        "xtick.major.size": 3.2,
        "ytick.major.size": 3.2,
        "lines.linewidth": spec.line_width,
        "lines.markersize": spec.marker_size,
        "legend.frameon": False,
        "savefig.facecolor": "white",
        "figure.facecolor": "white",
        "svg.fonttype": "none",
        "svg.hashsalt": f"sci-fig-{spec.name}",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
    })
    return spec
