"""Publication venue presets and Matplotlib rcParams for academic figures."""

from __future__ import annotations

import os
import tempfile
from dataclasses import dataclass

_MPL_CACHE = os.path.join(tempfile.gettempdir(), "sci_fig_mpl_cache")
os.makedirs(_MPL_CACHE, exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", _MPL_CACHE)

import matplotlib as mpl  # noqa: E402

from .palette import PALETTE  # noqa: E402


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
    "STIXGeneral",
    "Songti SC",
    "SimSun",
    "STSong",
    "Noto Serif CJK SC",
    "DejaVu Serif",
)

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
        line_width=1.40,
        marker_size=4.5,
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
        line_width=1.30,
        marker_size=4.0,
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
        line_width=1.25,
        marker_size=4.0,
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
        line_width=1.35,
        marker_size=4.5,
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
        line_width=1.25,
        marker_size=4.0,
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
        line_width=1.35,
        marker_size=4.4,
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
        line_width=1.20,
        marker_size=3.8,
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
        line_width=1.25,
        marker_size=4.0,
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
    mpl.rcParams.update({
        "font.family": spec.font_family,
        font_key: list(spec.font_list),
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
